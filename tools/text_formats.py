"""Parsers and serializers for all 5 text formats in Sands of Destruction (USA)."""

from dataclasses import dataclass
import re
import struct
from typing import Dict, List, Optional, Tuple


# Control-code mappings for Format B
CTRL_BIN_TO_TAG: Dict[bytes, str] = {
    b"\x01\x00\x00": "{STR0}",
    b"\x03\x00\x00": "{NUM0}",
    b"\x03\x01\x00": "{NUM1}",
    b"\x04\x01": "{/C}",
    b"\x04\x02": "{C2}",
    b"\x04\x04": "{C4}",
    b"\x04\x06": "{C6}",
    b"\x04\x07": "{C7}",
    b"\x04\x08": "{C8}",
}
CTRL_TAG_TO_BIN: Dict[str, bytes] = {v: k for k, v in CTRL_BIN_TO_TAG.items()}

CTRL_VAL_WEIGHTS: Dict[bytes, int] = {
    b"\x01\x00\x00": 9,
    b"\x03\x00\x00": 10,
    b"\x03\x01\x00": 10,
    b"\x04\x01": 10,
    b"\x04\x02": 11,
    b"\x04\x04": 9,
    b"\x04\x06": 9,
    b"\x04\x07": 10,
    b"\x04\x08": 10,
}

_TAG_RE = re.compile(r"(\{STR0\}|\{NUM0\}|\{NUM1\}|\{/C\}|\{C[24678]\})")


def decode_format_b_bytes(raw: bytes) -> str:
    """Decode raw Format B slice (up to null terminator outside control codes) to tagged text."""
    out: List[str] = []
    j = 0
    n = len(raw)
    while j < n:
        b = raw[j]
        if b == 0:
            break
        if b == 0x04 and j + 1 < n:
            seq = raw[j : j + 2]
            out.append(CTRL_BIN_TO_TAG.get(seq, f"{{RAW:{seq.hex()}}}"))
            j += 2
        elif b in (0x01, 0x03) and j + 2 < n:
            seq = raw[j : j + 3]
            out.append(CTRL_BIN_TO_TAG.get(seq, f"{{RAW:{seq.hex()}}}"))
            j += 3
        else:
            # Find run of plain bytes
            k = j + 1
            while k < n and raw[k] not in (0, 0x01, 0x03, 0x04):
                k += 1
            out.append(raw[j:k].decode("cp1252"))
            j = k
    return "".join(out)


def encode_format_b_text(text: str) -> Tuple[bytes, int]:
    """Encode tagged text to Format B CP1252 bytes (without trailing null) and compute val."""
    out = bytearray()
    val = 0
    parts = _TAG_RE.split(text)
    for part in parts:
        if not part:
            continue
        if part in CTRL_TAG_TO_BIN:
            seq = CTRL_TAG_TO_BIN[part]
            out.extend(seq)
            val += CTRL_VAL_WEIGHTS[seq]
        else:
            enc = part.encode("cp1252")
            out.extend(enc)
            val += len(enc)
    return bytes(out), val


# ---------------------------------------------------------------------------
# Format A: 04.iear[6, 7, 10, 12, 13, 14]
# ---------------------------------------------------------------------------
@dataclass
class FormatATable:
    unk: int
    strings: List[str]

    @classmethod
    def from_bytes(cls, data: bytes) -> "FormatATable":
        count, unk, _ = struct.unpack_from("<HHI", data, 0)
        offs = [struct.unpack_from("<I", data, 8 + i * 4)[0] for i in range(count)]
        strings: List[str] = []
        for o in offs:
            end = data.find(b"\x00", o)
            if end == -1:
                end = len(data)
            strings.append(data[o:end].decode("cp1252"))
        return cls(unk=unk, strings=strings)

    def to_bytes(self) -> bytes:
        count = len(self.strings)
        header_sz = 8 + count * 4
        out = bytearray(header_sz)
        struct.pack_into("<HHI", out, 0, count, self.unk, 0)
        for i, s in enumerate(self.strings):
            off = len(out)
            struct.pack_into("<I", out, 8 + i * 4, off)
            raw = s.encode("cp1252") + b"\x00"
            pad = (-len(raw)) & 3
            # Match original Format A 4-byte alignment (empty strings become 4 zero bytes)
            out.extend(raw)
            out.extend(b"\x00" * pad)
        pad16 = (-len(out)) & 15
        out.extend(b"\x00" * pad16)
        return bytes(out)


# ---------------------------------------------------------------------------
# Format B: 04.iear[5, 8, 11] and 31*.iear[*]
# ---------------------------------------------------------------------------
@dataclass
class FormatBEntry:
    sid: int
    val: int
    text: Optional[str]  # None means offset >= len(data) (empty/unallocated pointer)


@dataclass
class FormatBTable:
    raw_fallback: Optional[bytes]  # used when table is empty/stub (e.g. 16-byte empty dat)
    entries: List[FormatBEntry]

    @classmethod
    def from_bytes(cls, data: bytes) -> "FormatBTable":
        if len(data) < 8:
            return cls(raw_fallback=data, entries=[])
        count, z = struct.unpack_from("<II", data, 0)
        if count == 0 or len(data) < 8 + count * 8:
            return cls(raw_fallback=data, entries=[])

        entries: List[FormatBEntry] = []
        for i in range(count):
            sid, val, soff = struct.unpack_from("<HHI", data, 8 + i * 8)
            if soff >= len(data):
                entries.append(FormatBEntry(sid=sid, val=val, text=None))
                continue
            # Find next valid offset to bound slice
            nxt = len(data)
            for j in range(i + 1, count):
                n_off = struct.unpack_from("<I", data, 8 + j * 8 + 4)[0]
                if n_off <= len(data) and n_off >= soff:
                    nxt = n_off
                    break
            raw = data[soff:nxt]
            txt = decode_format_b_bytes(raw)
            entries.append(FormatBEntry(sid=sid, val=val, text=txt))
        return cls(raw_fallback=None, entries=entries)

    def to_bytes(self, preserve_empty_val: bool = True) -> bytes:
        if self.raw_fallback is not None:
            return self.raw_fallback

        count = len(self.entries)
        header_sz = 8 + count * 8
        out = bytearray(header_sz)
        struct.pack_into("<II", out, 0, count, 0)

        # Pass 1: encode non-None entries; track whether any valid entry exists
        encoded: List[Optional[Tuple[bytes, int]]] = []
        for e in self.entries:
            if e.text is None:
                encoded.append(None)
            else:
                encoded.append(encode_format_b_text(e.text))

        # Write strings in order; None entries point to current end of table (which equals final len if trailing)
        none_indices: List[int] = []
        for i, e in enumerate(self.entries):
            enc = encoded[i]
            if enc is None:
                none_indices.append(i)
                struct.pack_into("<HHI", out, 8 + i * 8, e.sid, e.val, len(out))
            else:
                raw, new_val = enc
                use_val = e.val if (preserve_empty_val and raw == b"") else new_val
                off = len(out)
                struct.pack_into("<HHI", out, 8 + i * 8, e.sid, use_val, off)
                chunk = raw + b"\x00"
                pad = (-len(chunk)) & 3
                out.extend(chunk)
                out.extend(b"\x00" * pad)

        pad16 = (-len(out)) & 15
        out.extend(b"\x00" * pad16)

        # If all entries were None (like 31.iear[0]), their soff points to len(out)
        if all(x is None for x in encoded):
            for i in none_indices:
                struct.pack_into("<I", out, 8 + i * 8 + 4, len(out))
        return bytes(out)


# ---------------------------------------------------------------------------
# Null-list format: 32.iear[16] and 32.iear[17]
# ---------------------------------------------------------------------------
def parse_null_list(data: bytes) -> Tuple[List[str], int]:
    """Return list of strings (preserving internal empty slots) and original byte length."""
    # Trim trailing 0x00 padding, keeping 1 null per string
    trimmed = data.rstrip(b"\x00")
    if not trimmed:
        return [], len(data)
    parts = trimmed.split(b"\x00")
    return [p.decode("cp1252") for p in parts], len(data)


def serialize_null_list(
    strings: List[str], pad_to_16: bool = True, min_size: int = 0
) -> bytes:
    out = b"\x00".join(s.encode("cp1252") for s in strings) + b"\x00"
    if len(out) < min_size:
        out += b"\x00" * (min_size - len(out))
    if pad_to_16:
        out += b"\x00" * ((-len(out)) & 15)
    return out


# ---------------------------------------------------------------------------
# Fixed 64-byte slots: ParameterData/NC_player.str
# ---------------------------------------------------------------------------
def parse_nc_player(data: bytes) -> List[Tuple[int, bytes, str]]:
    """Return list of (slot_idx, raw_64_bytes, decoded_str_or_empty)."""
    if len(data) % 64 != 0:
        raise ValueError(f"NC_player.str size {len(data)} not multiple of 64")
    slots: List[Tuple[int, bytes, str]] = []
    for i in range(0, len(data), 64):
        chunk = data[i : i + 64]
        raw = chunk.split(b"\x00", 1)[0]
        try:
            txt = raw.decode("ascii")
        except UnicodeDecodeError:
            txt = ""  # Untranslated leftover Shift-JIS dev note
        slots.append((i // 64, chunk, txt))
    return slots


def patch_nc_player(orig_data: bytes, replacements: Dict[int, str]) -> bytes:
    """Patch specific 64-byte slots in NC_player.str, preserving untouched slots verbatim."""
    buf = bytearray(orig_data)
    total_slots = len(orig_data) // 64
    for idx, text in replacements.items():
        if not (0 <= idx < total_slots):
            raise IndexError(f"NC_player slot {idx} out of range")
        enc = text.encode("cp1252")
        if len(enc) > 63:
            raise ValueError(f"NC_player slot {idx} exceeds 63 bytes ({len(enc)}): {text!r}")
        buf[idx * 64 : (idx + 1) * 64] = b"\x00" * 64
        buf[idx * 64 : idx * 64 + len(enc)] = enc
    return bytes(buf)


# ---------------------------------------------------------------------------
# Overlay 2 in-place strings
# ---------------------------------------------------------------------------
OV2_STRING_OFFSETS: List[int] = [
    0x08D4E8, 0x08D4F0, 0x08D4F8, 0x08D500, 0x08D50C, 0x08D51C,
    0x08D908, 0x08D910, 0x08D920, 0x08D928, 0x08D930, 0x08D938,
    0x08D944, 0x08D950, 0x08D95C, 0x08D968, 0x08D974, 0x08D980,
    0x08D98C, 0x08D998, 0x08D9A4, 0x08D9B0, 0x08D9BC, 0x08D9C8,
    0x08D9D4, 0x08D9EC, 0x08D9F8, 0x08DA08, 0x08DA18,
]


def parse_ov2_strings(ov2_data: bytes) -> List[Dict]:
    res = []
    for off in OV2_STRING_OFFSETS:
        end = ov2_data.find(b"\x00", off)
        nxt = end + 1
        while nxt < len(ov2_data) and ov2_data[nxt] == 0:
            nxt += 1
        max_len = nxt - off - 1
        res.append(
            {
                "offset": off,
                "max_len": max_len,
                "text": ov2_data[off:end].decode("cp1252"),
            }
        )
    return res


def patch_ov2_strings(ov2_data: bytes, replacements: Dict[int, str]) -> bytes:
    buf = bytearray(ov2_data)
    for info in parse_ov2_strings(ov2_data):
        off = info["offset"]
        max_len = info["max_len"]
        if off not in replacements:
            continue
        enc = replacements[off].encode("cp1252")
        if len(enc) > max_len:
            raise ValueError(
                f"OV2 string at 0x{off:06x} exceeds max_len={max_len}: {len(enc)} ({replacements[off]!r})"
            )
        buf[off : off + max_len + 1] = b"\x00" * (max_len + 1)
        buf[off : off + len(enc)] = enc
    return bytes(buf)
