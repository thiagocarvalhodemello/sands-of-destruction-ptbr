"""NFTR v1.01 parser, serializer, and pt-BR CP1252 glyph patcher."""

from dataclasses import dataclass
import struct
from typing import Dict, List, Tuple


PTBR_GLYPHS_5x11: Dict[int, Tuple[Tuple[int, int, int], List[str]]] = {
    # Lowercase vowels (rows 3..9 body, rows 0..2 accent, row 10 descender)
    0xE1: ((1, 5, 6), ["...#.", "..#..", ".....", ".###.", "#...#", "....#", ".####", "#...#", "#...#", ".####", "....."]),  # á
    0xE0: ((1, 5, 6), [".#...", "..#..", ".....", ".###.", "#...#", "....#", ".####", "#...#", "#...#", ".####", "....."]),  # à
    0xE2: ((1, 5, 6), ["..#..", ".#.#.", ".....", ".###.", "#...#", "....#", ".####", "#...#", "#...#", ".####", "....."]),  # â
    0xE3: ((1, 5, 6), [".#.#.", "#.#..", ".....", ".###.", "#...#", "....#", ".####", "#...#", "#...#", ".####", "....."]),  # ã
    0xE9: ((1, 5, 6), ["...#.", "..#..", ".....", ".###.", "#...#", "#...#", "#####", "#....", "#...#", ".###.", "....."]),  # é
    0xEA: ((1, 5, 6), ["..#..", ".#.#.", ".....", ".###.", "#...#", "#...#", "#####", "#....", "#...#", ".###.", "....."]),  # ê
    0xED: ((1, 3, 4), ["..#..", ".#...", ".....", ".#...", ".#...", ".#...", ".#...", ".#...", ".#...", ".#...", "....."]),  # í
    0xF3: ((1, 5, 6), ["...#.", "..#..", ".....", ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # ó
    0xF4: ((1, 5, 6), ["..#..", ".#.#.", ".....", ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # ô
    0xF5: ((1, 5, 6), [".#.#.", "#.#..", ".....", ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # õ
    0xFA: ((1, 5, 6), ["...#.", "..#..", ".....", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".####", "....."]),  # ú
    0xFC: ((1, 5, 6), [".#.#.", ".....", ".....", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".####", "....."]),  # ü
    0xE7: ((1, 5, 6), [".....", ".....", ".....", ".###.", "#...#", "#....", "#....", "#...#", ".###.", "..#..", ".#..."]),  # ç
    # Uppercase vowels (rows 0..1 accent, rows 3..9 body)
    0xC1: ((1, 5, 6), ["...#.", "..#..", ".....", "..#..", ".#.#.", ".#.#.", "#...#", "#####", "#...#", "#...#", "....."]),  # Á
    0xC0: ((1, 5, 6), [".#...", "..#..", ".....", "..#..", ".#.#.", ".#.#.", "#...#", "#####", "#...#", "#...#", "....."]),  # À
    0xC2: ((1, 5, 6), ["..#..", ".#.#.", ".....", "..#..", ".#.#.", ".#.#.", "#...#", "#####", "#...#", "#...#", "....."]),  # Â
    0xC3: ((1, 5, 6), [".#.#.", "#.#..", ".....", "..#..", ".#.#.", ".#.#.", "#...#", "#####", "#...#", "#...#", "....."]),  # Ã
    0xC9: ((1, 5, 6), ["...#.", "..#..", ".....", "#####", "#....", "#....", "####.", "#....", "#....", "#####", "....."]),  # É
    0xCA: ((1, 5, 6), ["..#..", ".#.#.", ".....", "#####", "#....", "#....", "####.", "#....", "#....", "#####", "....."]),  # Ê
    0xCD: ((1, 3, 4), ["..#..", ".#...", ".....", "###..", ".#...", ".#...", ".#...", ".#...", ".#...", "###..", "....."]),  # Í
    0xD3: ((1, 5, 6), ["...#.", "..#..", ".....", ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # Ó
    0xD4: ((1, 5, 6), ["..#..", ".#.#.", ".....", ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # Ô
    0xD5: ((1, 5, 6), [".#.#.", "#.#..", ".....", ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # Õ
    0xDA: ((1, 5, 6), ["...#.", "..#..", ".....", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # Ú
    0xDC: ((1, 5, 6), [".#.#.", ".....", ".....", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."]),  # Ü
    0xC7: ((1, 5, 6), [".###.", "#...#", "#....", "#....", "#....", "#....", "#....", "#...#", ".###.", "..#..", ".#..."]),  # Ç
    # Ordinals
    0xAA: ((1, 4, 5), [".##..", "#..#.", ".###.", ".....", "####.", ".....", ".....", ".....", ".....", ".....", "....."]),  # ª
    0xBA: ((1, 4, 5), [".##..", "#..#.", ".##..", ".....", "####.", ".....", ".....", ".....", ".....", ".....", "....."]),  # º
}

PTBR_GLYPHS_4x9: Dict[int, Tuple[Tuple[int, int, int], List[str]]] = {
    # Lowercase (rows 2..8 body, rows 0..1 accent)
    0xE1: ((1, 4, 5), ["..#.", ".#..", ".##.", "#..#", "...#", ".###", "#..#", "#..#", ".###"]),  # á
    0xE0: ((1, 4, 5), [".#..", "..#.", ".##.", "#..#", "...#", ".###", "#..#", "#..#", ".###"]),  # à
    0xE2: ((1, 4, 5), [".#..", "#.#.", ".##.", "#..#", "...#", ".###", "#..#", "#..#", ".###"]),  # â
    0xE3: ((1, 4, 5), [".#.#", "#.#.", ".##.", "#..#", "...#", ".###", "#..#", "#..#", ".###"]),  # ã
    0xE9: ((1, 4, 5), ["..#.", ".#..", ".##.", "#..#", "#..#", "####", "#...", "#...", ".###"]),  # é
    0xEA: ((1, 4, 5), [".#..", "#.#.", ".##.", "#..#", "#..#", "####", "#...", "#...", ".###"]),  # ê
    0xED: ((1, 2, 3), [".#..", "#...", "#...", "#...", "#...", "#...", "#...", "#...", "#..."]),  # í
    0xF3: ((1, 4, 5), ["..#.", ".#..", ".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # ó
    0xF4: ((1, 4, 5), [".#..", "#.#.", ".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # ô
    0xF5: ((1, 4, 5), [".#.#", "#.#.", ".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # õ
    0xFA: ((1, 4, 5), ["..#.", ".#..", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".###"]),  # ú
    0xFC: ((1, 4, 5), ["#..#", "....", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".###"]),  # ü
    0xE7: ((1, 4, 5), ["....", "....", ".##.", "#..#", "#...", "#..#", ".##.", "..#.", ".#.."]),  # ç
    # Uppercase (rows 0..1 accent, rows 2..8 body)
    0xC1: ((1, 4, 5), ["..#.", ".#..", ".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#"]),  # Á
    0xC0: ((1, 4, 5), [".#..", "..#.", ".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#"]),  # À
    0xC2: ((1, 4, 5), [".#..", "#.#.", ".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#"]),  # Â
    0xC3: ((1, 4, 5), [".#.#", "#.#.", ".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#"]),  # Ã
    0xC9: ((1, 4, 5), ["..#.", ".#..", "####", "#...", "#...", "###.", "#...", "#...", "####"]),  # É
    0xCA: ((1, 4, 5), [".#..", "#.#.", "####", "#...", "#...", "###.", "#...", "#...", "####"]),  # Ê
    0xCD: ((1, 3, 4), ["..#.", ".#..", "###.", ".#..", ".#..", ".#..", ".#..", ".#..", "###."]),  # Í
    0xD3: ((1, 4, 5), ["..#.", ".#..", ".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # Ó
    0xD4: ((1, 4, 5), [".#..", "#.#.", ".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # Ô
    0xD5: ((1, 4, 5), [".#.#", "#.#.", ".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # Õ
    0xDA: ((1, 4, 5), ["..#.", ".#..", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # Ú
    0xDC: ((1, 4, 5), ["#..#", "....", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."]),  # Ü
    0xC7: ((1, 4, 5), [".##.", "#..#", "#...", "#...", "#...", "#..#", ".##.", "..#.", ".#.."]),  # Ç
    # Ordinals
    0xAA: ((1, 4, 5), [".##.", "#..#", ".###", "....", "####", "....", "....", "....", "...."]),  # ª
    0xBA: ((1, 4, 5), [".##.", "#..#", ".##.", "....", "####", "....", "....", "....", "...."]),  # º
}

PTBR_GLYPHS_5x9: Dict[int, Tuple[Tuple[int, int, int], List[str]]] = {
    # Lowercase (rows 3..7 body, rows 0..2 accent, row 8 cedilla)
    0xE1: ((0, 4, 4), ["..#..", ".#...", ".....", "###..", "...#.", ".###.", "#..#.", ".###.", "....."]),  # á
    0xE0: ((0, 4, 4), [".#...", "..#..", ".....", "###..", "...#.", ".###.", "#..#.", ".###.", "....."]),  # à
    0xE2: ((0, 4, 4), [".##..", "#..#.", ".....", "###..", "...#.", ".###.", "#..#.", ".###.", "....."]),  # â
    0xE3: ((0, 4, 4), [".#.#.", "#.#..", ".....", "###..", "...#.", ".###.", "#..#.", ".###.", "....."]),  # ã
    0xE9: ((0, 4, 4), ["..#..", ".#...", ".....", ".##..", "#..#.", "####.", "#....", ".###.", "....."]),  # é
    0xEA: ((0, 4, 4), [".##..", "#..#.", ".....", ".##..", "#..#.", "####.", "#....", ".###.", "....."]),  # ê
    0xED: ((0, 2, 2), [".#...", "#....", ".....", "#....", "#....", "#....", "#....", "#....", "....."]),  # í
    0xF3: ((0, 4, 4), ["..#..", ".#...", ".....", ".##..", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # ó
    0xF4: ((0, 4, 4), [".##..", "#..#.", ".....", ".##..", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # ô
    0xF5: ((0, 4, 4), [".#.#.", "#.#..", ".....", ".##..", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # õ
    0xFA: ((0, 4, 4), ["..#..", ".#...", ".....", "#..#.", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # ú
    0xFC: ((0, 4, 4), ["#..#.", ".....", ".....", "#..#.", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # ü
    0xE7: ((0, 4, 4), [".....", ".....", ".....", ".##..", "#....", "#....", "#..#.", ".##..", ".#..."]),  # ç
    # Uppercase (rows 0..1 accent, rows 2..7 body)
    0xC1: ((0, 4, 4), ["..#..", ".#...", ".##..", "#..#.", "####.", "#..#.", "#..#.", "#..#.", "....."]),  # Á
    0xC0: ((0, 4, 4), [".#...", "..#..", ".##..", "#..#.", "####.", "#..#.", "#..#.", "#..#.", "....."]),  # À
    0xC2: ((0, 4, 4), [".#...", "#.#..", ".##..", "#..#.", "####.", "#..#.", "#..#.", "#..#.", "....."]),  # Â
    0xC3: ((0, 4, 4), [".#.#.", "#.#..", ".##..", "#..#.", "####.", "#..#.", "#..#.", "#..#.", "....."]),  # Ã
    0xC9: ((0, 4, 4), ["..#..", ".#...", "####.", "#....", "###..", "#....", "#....", "####.", "....."]),  # É
    0xCA: ((0, 4, 4), [".##..", "#..#.", "####.", "#....", "###..", "#....", "#....", "####.", "....."]),  # Ê
    0xCD: ((0, 3, 3), ["..#..", ".#...", "###..", ".#...", ".#...", ".#...", ".#...", "###..", "....."]),  # Í
    0xD3: ((0, 4, 4), ["..#..", ".#...", ".##..", "#..#.", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # Ó
    0xD4: ((0, 4, 4), [".##..", "#..#.", ".##..", "#..#.", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # Ô
    0xD5: ((0, 4, 4), [".#.#.", "#.#..", ".##..", "#..#.", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # Õ
    0xDA: ((0, 4, 4), ["..#..", ".#...", "#..#.", "#..#.", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # Ú
    0xDC: ((0, 4, 4), ["#..#.", ".....", "#..#.", "#..#.", "#..#.", "#..#.", "#..#.", ".##..", "....."]),  # Ü
    0xC7: ((0, 4, 4), [".##..", "#..#.", "#....", "#....", "#....", "#..#.", ".##..", "..#..", ".#..."]),  # Ç
    # Ordinals
    0xAA: ((0, 4, 4), [".##..", "#..#.", ".###.", "....", "####.", ".....", ".....", ".....", "....."]),  # ª
    0xBA: ((0, 4, 4), [".##..", "#..#.", ".##..", "....", "####.", ".....", ".....", ".....", "....."]),  # º
}


def encode_1bpp_glyph(rows: List[str], cell_w: int, cell_h: int, cell_len: int) -> bytes:
    if len(rows) != cell_h:
        raise ValueError(f"Expected {cell_h} rows, got {len(rows)}")
    bits = []
    for r in rows:
        if len(r) < cell_w:
            r = r.ljust(cell_w, ".")
        for ch in r[:cell_w]:
            bits.append("1" if ch == "#" else "0")
    bit_str = "".join(bits)
    pad_bits = cell_len * 8 - len(bit_str)
    if pad_bits < 0:
        raise ValueError("Glyph exceeds cell_len")
    bit_str += "0" * pad_bits
    return bytes(int(bit_str[i : i + 8], 2) for i in range(0, len(bit_str), 8))


@dataclass
class NftrFont:
    bom: int
    version: int
    finf_body: bytes  # 20 bytes after FINF tag+size
    cell_w: int
    cell_h: int
    cell_len: int
    baseline: int
    max_w: int
    bpp: int
    flags: int
    glyphs: List[bytes]
    widths: List[Tuple[int, int, int]]
    cmaps: List[bytes]  # raw PAMC blocks (including PAMC + size)

    @property
    def encoding(self) -> int:
        return self.finf_body[7]

    @encoding.setter
    def encoding(self, value: int) -> None:
        b = bytearray(self.finf_body)
        b[7] = value
        self.finf_body = bytes(b)

    @classmethod
    def from_bytes(cls, data: bytes) -> "NftrFont":
        if data[:4] != b"RTFN":
            raise ValueError(f"Not RTFN: {data[:4]!r}")
        bom, ver, fsize, hdr_sz, nblocks = struct.unpack_from("<HHIHH", data, 4)
        finf_off = hdr_sz
        assert data[finf_off : finf_off + 4] == b"FNIF"
        finf_sz = struct.unpack_from("<I", data, finf_off + 4)[0]
        finf_body = data[finf_off + 8 : finf_off + finf_sz]

        cglp_off = struct.unpack_from("<I", finf_body, 8)[0] - 8
        cwdh_off = struct.unpack_from("<I", finf_body, 12)[0] - 8
        cmap_off = struct.unpack_from("<I", finf_body, 16)[0] - 8

        assert data[cglp_off : cglp_off + 4] == b"PLGC"
        cglp_sz = struct.unpack_from("<I", data, cglp_off + 4)[0]
        cw, ch, clen, base, maxw, bpp, flags = struct.unpack_from(
            "<BBHBBBB", data, cglp_off + 8
        )
        nglyphs = (cglp_sz - 16) // clen
        glyphs = [
            data[cglp_off + 16 + i * clen : cglp_off + 16 + (i + 1) * clen]
            for i in range(nglyphs)
        ]

        assert data[cwdh_off : cwdh_off + 4] == b"HDWC"
        fidx, lidx, _ = struct.unpack_from("<HHI", data, cwdh_off + 8)
        widths = [
            struct.unpack_from("<bBB", data, cwdh_off + 16 + i * 3)
            for i in range(lidx - fidx + 1)
        ]

        cmaps = []
        cur = cmap_off
        while cur:
            assert data[cur : cur + 4] == b"PAMC"
            csz = struct.unpack_from("<I", data, cur + 4)[0]
            cmaps.append(data[cur : cur + csz])
            nxt = struct.unpack_from("<I", data, cur + 16)[0]
            cur = (nxt - 8) if nxt else 0

        return cls(
            bom=bom,
            version=ver,
            finf_body=finf_body,
            cell_w=cw,
            cell_h=ch,
            cell_len=clen,
            baseline=base,
            max_w=maxw,
            bpp=bpp,
            flags=flags,
            glyphs=glyphs,
            widths=widths,
            cmaps=cmaps,
        )

    def char_map(self) -> Dict[int, int]:
        c2g: Dict[int, int] = {}
        for cm in self.cmaps:
            cf, cl, ct, _ = struct.unpack_from("<HHHH", cm, 8)
            if ct == 0:
                g0 = struct.unpack_from("<H", cm, 20)[0]
                for c in range(cf, cl + 1):
                    c2g[c] = g0 + (c - cf)
            elif ct == 1:
                for j in range(cl - cf + 1):
                    g = struct.unpack_from("<H", cm, 20 + j * 2)[0]
                    if g != 0xFFFF:
                        c2g[cf + j] = g
            elif ct == 2:
                nc = struct.unpack_from("<H", cm, 20)[0]
                for j in range(nc):
                    cc, g = struct.unpack_from("<HH", cm, 22 + j * 4)
                    c2g[cc] = g
        return c2g

    def add_glyphs_cp1252(
        self, spec: Dict[int, Tuple[Tuple[int, int, int], List[str]]]
    ) -> None:
        """Switch encoding to CP1252 (3) and append missing pt-BR glyphs."""
        self.encoding = 3
        existing = self.char_map()
        added: List[Tuple[int, int]] = []
        for code in sorted(spec.keys()):
            if code in existing:
                continue
            w_tuple, rows = spec[code]
            gbytes = encode_1bpp_glyph(rows, self.cell_w, self.cell_h, self.cell_len)
            gidx = len(self.glyphs)
            self.glyphs.append(gbytes)
            self.widths.append(w_tuple)
            if w_tuple[2] > self.max_w:
                self.max_w = w_tuple[2]
            added.append((code, gidx))

        if added:
            # Build Type-2 scan PAMC block
            body = bytearray()
            body.extend(struct.pack("<HHHHI", added[0][0], added[-1][0], 2, 0, 0))
            body.extend(struct.pack("<H", len(added)))
            for cc, gi in added:
                body.extend(struct.pack("<HH", cc, gi))
            raw_len = 8 + len(body)
            pad = (-raw_len) & 3
            block = bytearray(b"PAMC")
            block.extend(struct.pack("<I", raw_len + pad))
            block.extend(body)
            block.extend(b"\x00" * pad)
            self.cmaps.append(bytes(block))

    def to_bytes(self) -> bytes:
        hdr_sz = 16
        finf_sz = 8 + len(self.finf_body)

        cglp_off = hdr_sz + finf_sz
        cglp_raw = 16 + len(self.glyphs) * self.cell_len
        cglp_sz = (cglp_raw + 3) & ~3

        cwdh_off = cglp_off + cglp_sz
        cwdh_raw = 16 + len(self.widths) * 3
        cwdh_sz = (cwdh_raw + 3) & ~3

        cmap_off = cwdh_off + cwdh_sz
        cmap_offsets = []
        cur = cmap_off
        for cm in self.cmaps:
            cmap_offsets.append(cur)
            cur += len(cm)
        total_sz = cur
        nblocks = 3 + len(self.cmaps)

        out = bytearray()
        out.extend(b"RTFN")
        out.extend(struct.pack("<HHIHH", self.bom, self.version, total_sz, hdr_sz, nblocks))

        # FINF
        finf = bytearray(self.finf_body)
        struct.pack_into("<III", finf, 8, cglp_off + 8, cwdh_off + 8, cmap_off + 8)
        out.extend(b"FNIF")
        out.extend(struct.pack("<I", finf_sz))
        out.extend(finf)

        # CGLP
        out.extend(b"PLGC")
        out.extend(struct.pack("<I", cglp_sz))
        out.extend(
            struct.pack(
                "<BBHBBBB",
                self.cell_w,
                self.cell_h,
                self.cell_len,
                self.baseline,
                self.max_w,
                self.bpp,
                self.flags,
            )
        )
        for g in self.glyphs:
            out.extend(g)
        out.extend(b"\x00" * (cglp_sz - cglp_raw))

        # CWDH
        out.extend(b"HDWC")
        out.extend(struct.pack("<I", cwdh_sz))
        out.extend(struct.pack("<HHI", 0, len(self.widths) - 1, 0))
        for wl, wg, wc in self.widths:
            out.extend(struct.pack("<bBB", wl, wg, wc))
        out.extend(b"\x00" * (cwdh_sz - cwdh_raw))

        # CMAP chain
        for i, cm in enumerate(self.cmaps):
            block = bytearray(cm)
            nxt = (cmap_offsets[i + 1] + 8) if i + 1 < len(self.cmaps) else 0
            struct.pack_into("<I", block, 16, nxt)
            out.extend(block)

        return bytes(out)

    def string_pixel_width(self, text: str) -> int:
        c2g = self.char_map()
        fallback = struct.unpack_from("<H", self.finf_body, 2)[0]
        w = 0
        for ch in text.encode("cp1252"):
            g = c2g.get(ch, fallback)
            if g < len(self.widths):
                w += self.widths[g][2]
        return w


def patch_03_fonts(iear_entries) -> None:
    """Patch 03.iear entries 1, 2, 3 in place with pt-BR CP1252 glyphs."""
    specs = {
        1: PTBR_GLYPHS_5x9,
        2: PTBR_GLYPHS_4x9,
        3: PTBR_GLYPHS_5x11,
    }
    for idx, spec in specs.items():
        font = NftrFont.from_bytes(iear_entries[idx].payload)
        font.add_glyphs_cp1252(spec)
        iear_entries[idx].payload = font.to_bytes()
