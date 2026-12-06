"""Parser and repacker for Imageepoch .iear archives in Sands of Destruction."""

from dataclasses import dataclass
import struct
from typing import List


@dataclass
class IearEntry:
    """Single subfile inside an .iear archive."""

    magic: bytes  # 4 bytes, e.g. b"dat\x00", b"NFTR", b"bin\x00"
    payload: bytes  # unpadded or 16-byte-padded payload


@dataclass
class IearArchive:
    """Parsed .iear archive."""

    entries: List[IearEntry]
    has_endt: bool = True

    @classmethod
    def from_bytes(cls, data: bytes) -> "IearArchive":
        if data[:4] != b"MAIN":
            raise ValueError(f"Expected MAIN magic, got {data[:4]!r}")
        count = struct.unpack_from("<I", data, 4)[0]
        if data[16:20] != b"JTBL":
            raise ValueError(f"Expected JTBL magic, got {data[16:20]!r}")

        entries: List[IearEntry] = []
        last_end = (32 + count * 8 + 15) & ~15
        for i in range(count):
            off, sz = struct.unpack_from("<II", data, 32 + i * 8)
            magic = data[off : off + 4]
            payload_sz = struct.unpack_from("<I", data, off + 4)[0]
            if sz != payload_sz + 16:
                raise ValueError(
                    f"Entry {i}: size {sz} != payload_sz+16 ({payload_sz + 16})"
                )
            entries.append(IearEntry(magic=magic, payload=data[off + 16 : off + sz]))
            last_end = off + sz

        has_endt = data[last_end : last_end + 4] == b"ENDT"
        return cls(entries=entries, has_endt=has_endt)

    def to_bytes(self) -> bytes:
        count = len(self.entries)
        table_end = 32 + count * 8
        first_off = (table_end + 15) & ~15
        jtbl_words = (first_off - 32) // 4

        out = bytearray()
        out.extend(b"MAIN")
        out.extend(struct.pack("<III", count, 0, 0))
        out.extend(b"JTBL")
        out.extend(struct.pack("<III", jtbl_words, 0, 0))

        # Reserve jump table + alignment padding
        out.extend(b"\x00" * (first_off - 32))

        cur = first_off
        for i, entry in enumerate(self.entries):
            if len(entry.magic) != 4:
                raise ValueError(f"Entry {i} magic must be 4 bytes: {entry.magic!r}")
            pad = (-len(entry.payload)) & 15
            padded_payload = entry.payload + (b"\x00" * pad)
            psz = len(padded_payload)
            sz = 16 + psz
            struct.pack_into("<II", out, 32 + i * 8, cur, sz)

            out.extend(entry.magic)
            out.extend(struct.pack("<III", psz, 0, 0))
            out.extend(padded_payload)
            cur += sz

        if self.has_endt:
            out.extend(b"ENDT" + (b"\x00" * 12))

        return bytes(out)
