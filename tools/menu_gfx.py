"""Menu and UI 4bpp NCBR/NCGR graphics translation for Sands of Destruction (pt-BR)."""

import os
import struct
from typing import Dict, List, Optional, Sequence, Tuple
from PIL import Image, ImageDraw, ImageFont

from tools.iear import IearArchive


# ---------------------------------------------------------------------------
# Compact 1-bit pixel font (height 7px; lowercase/uppercase + pt-BR accents)
# Matches the 3x7 / 4x7 pixel font used in 38.iear[6], 47.iear[14], 37.iear[94].
# ---------------------------------------------------------------------------
PIXEL_FONT_7: Dict[str, List[str]] = {
    " ": ["..", "..", "..", "..", "..", "..", ".."],
    ".": ["..", "..", "..", "..", "..", "..", "#."],
    ":": ["..", "..", "#.", "..", "#.", "..", ".."],
    "+": ["...", "..#..", "..#..", "#####", "..#..", "..#..", "..."],
    "-": ["...", "...", "...", "###", "...", "...", "..."],
    "/": ["..#", "..#", ".#.", ".#.", ".#.", "#..", "#.."],
    "A": [".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
    "B": ["##.", "#.#", "#.#", "##.", "#.#", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "#..", "##.", "#..", "#..", "###"],
    "F": ["###", "#..", "#..", "##.", "#..", "#..", "#.."],
    "G": [".##", "#..", "#..", "#.#", "#.#", "#.#", ".##"],
    "H": ["#.#", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "..#", "#.#", "#.#", ".#."],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#", "#..#", "#..#"],
    "O": [".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
    "P": ["##.", "#.#", "#.#", "##.", "#..", "#..", "#.."],
    "Q": [".#.", "#.#", "#.#", "#.#", "#.#", ".##", "..#"],
    "R": ["##.", "#.#", "#.#", "##.", "#.#", "#.#", "#.#"],
    "S": [".##", "#..", "#..", ".#.", "..#", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
    "V": ["#.#", "#.#", "#.#", "#.#", "#.#", ".#.", ".#."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#.#", "#.#", ".#.", ".#.", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", "#.#", ".#.", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", "..#", ".#.", "#..", "#..", "###"],
    "a": ["...", "...", ".##", "..#", ".##", "#.#", ".##"],
    "b": ["#..", "#..", "##.", "#.#", "#.#", "#.#", "##."],
    "c": ["...", "...", ".##", "#..", "#..", "#..", ".##"],
    "d": ["..#", "..#", ".##", "#.#", "#.#", "#.#", ".##"],
    "e": ["...", "...", ".#.", "#.#", "###", "#..", ".##"],
    "f": [".##", "#..", "###", "#..", "#..", "#..", "#.."],
    "g": ["...", "...", ".##", "#.#", ".##", "..#", "##."],
    "h": ["#..", "#..", "##.", "#.#", "#.#", "#.#", "#.#"],
    "i": [".#.", "...", ".#.", ".#.", ".#.", ".#.", ".#."],
    "j": ["..#", "...", "..#", "..#", "..#", "#.#", ".#."],
    "k": ["#..", "#..", "#.#", "##.", "#.#", "#.#", "#.#"],
    "l": ["#.", "#.", "#.", "#.", "#.", "#.", "#."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#...#", "#...#"],
    "n": ["...", "...", "##.", "#.#", "#.#", "#.#", "#.#"],
    "o": ["...", "...", ".#.", "#.#", "#.#", "#.#", ".#."],
    "p": ["...", "...", "##.", "#.#", "##.", "#..", "#.."],
    "q": ["...", "...", ".##", "#.#", ".##", "..#", "..#"],
    "r": ["..", "..", "##", "#.", "#.", "#.", "#."],
    "s": ["...", "...", ".##", "#..", ".#.", "..#", "##."],
    "t": [".#.", ".#.", "###", ".#.", ".#.", ".#.", "..#"],
    "u": ["...", "...", "#.#", "#.#", "#.#", "#.#", ".##"],
    "v": ["...", "...", "#.#", "#.#", "#.#", ".#.", ".#."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "x": ["...", "...", "#.#", ".#.", ".#.", ".#.", "#.#"],
    "y": ["...", "...", "#.#", "#.#", ".##", "..#", "##."],
    "z": ["...", "...", "###", "..#", ".#.", "#..", "###"],
    # Accented pt-BR glyphs (fit inside 7px height; acute/tilde/circumflex on rows 0-1)
    "á": ["..#", ".#.", ".##", "..#", ".##", "#.#", ".##"],
    "à": ["#..", ".#.", ".##", "..#", ".##", "#.#", ".##"],
    "â": [".#.", "#.#", ".##", "..#", ".##", "#.#", ".##"],
    "ã": ["##.", ".##", ".##", "..#", ".##", "#.#", ".##"],
    "é": ["..#", ".#.", ".#.", "#.#", "###", "#..", ".##"],
    "ê": [".#.", "#.#", ".#.", "#.#", "###", "#..", ".##"],
    "í": ["..#", ".#.", ".#.", ".#.", ".#.", ".#.", ".#."],
    "ó": ["..#", ".#.", ".#.", "#.#", "#.#", "#.#", ".#."],
    "ô": [".#.", "#.#", ".#.", "#.#", "#.#", "#.#", ".#."],
    "õ": ["##.", ".##", ".#.", "#.#", "#.#", "#.#", ".#."],
    "ú": ["..#", ".#.", "#.#", "#.#", "#.#", "#.#", ".##"],
    "ç": ["...", "...", ".##", "#..", "#..", ".##", ".#."],
    "Á": ["..#", ".#.", ".#.", "#.#", "###", "#.#", "#.#"],
    "É": ["..#", ".#.", "###", "#..", "##.", "#..", "###"],
    "Í": ["..#", ".#.", "###", ".#.", ".#.", ".#.", "###"],
    "Ó": ["..#", ".#.", ".#.", "#.#", "#.#", "#.#", ".#."],
    "Ú": ["..#", ".#.", "#.#", "#.#", "#.#", "#.#", ".#."],
    "Ã": ["##.", ".##", ".#.", "#.#", "###", "#.#", "#.#"],
    "Õ": ["##.", ".##", ".#.", "#.#", "#.#", "#.#", ".#."],
    "Ç": [".##", "#..", "#..", "#..", ".##", ".#.", "#.."],
}


def measure_pixel_text(text: str, spacing: int = 1) -> int:
    if not text:
        return 0
    w = 0
    for i, ch in enumerate(text):
        rows = PIXEL_FONT_7[ch]
        w += len(rows[0])
        if i + 1 < len(text):
            w += spacing
    return w


def draw_pixel_text(
    grid: List[List[int]],
    x: int,
    y: int,
    text: str,
    fg_idx: int,
    spacing: int = 1,
) -> int:
    """Draw 7px tall 1-bit pixel text onto grid; return pixel width drawn."""
    cx = x
    for i, ch in enumerate(text):
        rows = PIXEL_FONT_7[ch]
        gw = len(rows[0])
        for dy, row in enumerate(rows):
            py = y + dy
            if not (0 <= py < len(grid)):
                continue
            for dx, bit in enumerate(row):
                if bit == "#":
                    px = cx + dx
                    if 0 <= px < len(grid[0]):
                        grid[py][px] = fg_idx
        cx += gw + (spacing if i + 1 < len(text) else 0)
    return cx - x


# ---------------------------------------------------------------------------
# NCGR / NCBR / NCLR / NCER helpers
# ---------------------------------------------------------------------------
_SERIF_FONT_PATH = r"C:\Windows\Fonts\georgia.ttf"
_SERIF_BOLD_FONT_PATH = r"C:\Windows\Fonts\georgiab.ttf"
_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}


def _get_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def parse_nclr(data: bytes) -> List[Tuple[int, int, int]]:
    off = data.find(b"TTLP")
    if off == -1:
        return [(i * 16, i * 16, i * 16) for i in range(16)]
    plen = struct.unpack_from("<I", data, off + 16)[0]
    poff = struct.unpack_from("<I", data, off + 20)[0]
    pstart = off + 8 + poff
    cols = []
    for i in range(0, min(plen, len(data) - pstart), 2):
        v = struct.unpack_from("<H", data, pstart + i)[0]
        cols.append(
            (
                (v & 31) * 255 // 31,
                ((v >> 5) & 31) * 255 // 31,
                ((v >> 10) & 31) * 255 // 31,
            )
        )
    return cols


def decode_ncgr_4bpp(payload: bytes) -> Tuple[int, int, List[List[int]]]:
    """Decode 4bpp NCBR (cfmt=1) or 2D tiled NCGR (cfmt=0) into (W, H, grid)."""
    off = payload.find(b"RAHC")
    if off == -1:
        raise ValueError("RAHC chunk not found")
    h_t, w_t = struct.unpack_from("<HH", payload, off + 8)
    fmt, _, cfmt, dlen, doff = struct.unpack_from("<IIIII", payload, off + 12)
    if fmt != 3:
        raise ValueError(f"Expected 4bpp (fmt=3), got {fmt}")
    raw = payload[off + 8 + doff : off + 8 + doff + dlen]
    W, H = w_t * 8, h_t * 8
    grid = [[0] * W for _ in range(H)]
    if cfmt == 1:
        for i, b in enumerate(raw):
            idx0 = i * 2
            grid[idx0 // W][idx0 % W] = b & 0xF
            idx1 = idx0 + 1
            grid[idx1 // W][idx1 % W] = b >> 4
    else:
        for t in range(w_t * h_t):
            tx, ty = (t % w_t) * 8, (t // w_t) * 8
            tile = raw[t * 32 : (t + 1) * 32]
            for yy in range(8):
                for xx in range(4):
                    b = tile[yy * 4 + xx]
                    grid[ty + yy][tx + xx * 2] = b & 0xF
                    grid[ty + yy][tx + xx * 2 + 1] = b >> 4
    return W, H, grid


def encode_ncgr_4bpp(orig_payload: bytes, grid: List[List[int]]) -> bytes:
    """Re-encode 4bpp grid into NCBR/NCGR preserving all headers and exact length."""
    off = orig_payload.find(b"RAHC")
    h_t, w_t = struct.unpack_from("<HH", orig_payload, off + 8)
    cfmt = struct.unpack_from("<I", orig_payload, off + 20)[0]
    dlen, doff = struct.unpack_from("<II", orig_payload, off + 24)
    W, H = w_t * 8, h_t * 8
    assert len(grid) == H and len(grid[0]) == W

    raw = bytearray(dlen)
    if cfmt == 1:
        for y in range(H):
            row = grid[y]
            for x in range(0, W, 2):
                raw[(y * W + x) // 2] = (row[x] & 0xF) | ((row[x + 1] & 0xF) << 4)
    else:
        for t in range(w_t * h_t):
            tx, ty = (t % w_t) * 8, (t // w_t) * 8
            base = t * 32
            for yy in range(8):
                row = grid[ty + yy]
                for xx in range(4):
                    raw[base + yy * 4 + xx] = (row[tx + xx * 2] & 0xF) | (
                        (row[tx + xx * 2 + 1] & 0xF) << 4
                    )

    buf = bytearray(orig_payload)
    start = off + 8 + doff
    buf[start : start + dlen] = raw
    return bytes(buf)


def clear_rect(grid: List[List[int]], x0: int, y0: int, x1: int, y1: int, val: int = 0) -> None:
    for y in range(max(0, y0), min(len(grid), y1)):
        row = grid[y]
        for x in range(max(0, x0), min(len(row), x1)):
            row[x] = val


def render_serif_alpha(
    text: str,
    font_size: int = 11,
    bold: bool = False,
    track_adjust: int = 0,
    max_width: Optional[int] = None,
) -> Image.Image:
    """Render text to an L-mode alpha mask using Georgia, tightening tracking/size if needed."""
    path = _SERIF_BOLD_FONT_PATH if bold else _SERIF_FONT_PATH
    cur_size = font_size
    cur_track = track_adjust

    def _render_once(sz: int, trk: int) -> Image.Image:
        font = _get_font(path, sz)
        # Render glyph-by-glyph to support custom tracking and tight cropping
        glyph_imgs: List[Tuple[Image.Image, int]] = []
        for ch in text:
            if ch == " ":
                sp_w = max(3, int(round(font.getlength(" "))) + trk)
                glyph_imgs.append((Image.new("L", (sp_w, sz + 8), 0), sp_w))
                continue
            tmp = Image.new("L", (sz * 2 + 8, sz * 2 + 8), 0)
            d = ImageDraw.Draw(tmp)
            d.text((2, 2), ch, fill=255, font=font)
            adv = max(1, int(round(font.getlength(ch))) + trk)
            glyph_imgs.append((tmp, adv))

        total_w = sum(a for _, a in glyph_imgs) + 8
        canvas = Image.new("L", (total_w, sz * 2 + 8), 0)
        cx = 2
        for gim, adv in glyph_imgs:
            canvas = Image.composite(
                gim.crop((0, 0, min(gim.width, canvas.width - cx), canvas.height)),
                canvas,
                gim.crop((0, 0, min(gim.width, canvas.width - cx), canvas.height)),
            ) if False else canvas
            # Paste max alpha
            gw, gh = gim.size
            cpx = canvas.load()
            gpx = gim.load()
            for yy in range(min(gh, canvas.height)):
                for xx in range(min(gw, canvas.width - cx)):
                    v = gpx[xx, yy]
                    if v > cpx[cx + xx, yy]:
                        cpx[cx + xx, yy] = v
            cx += adv
        bbox = canvas.getbbox()
        if not bbox:
            return Image.new("L", (1, 1), 0)
        return canvas.crop(bbox)

    img = _render_once(cur_size, cur_track)
    while max_width is not None and img.width > max_width:
        if cur_track > -1:
            cur_track -= 1
            img = _render_once(cur_size, cur_track)
        elif cur_size > 8:
            cur_size -= 1
            cur_track = track_adjust
            img = _render_once(cur_size, cur_track)
        else:
            break
    # Final fallback: crisp nearest/bilinear squeeze if 1-2px over
    if max_width is not None and img.width > max_width:
        img = img.resize((max_width, img.height), Image.BILINEAR)
    return img


def composite_ramp(
    grid: List[List[int]],
    mask: Image.Image,
    x: int,
    y: int,
    ramp: Sequence[int],
    alpha_thresh: int = 36,
) -> None:
    """Composite L-mode alpha mask onto grid using ramp[0..N-1] (lightest->darkest or edge->core)."""
    px = mask.load()
    W_m, H_m = mask.size
    H_g, W_g = len(grid), len(grid[0])
    n = len(ramp)
    for dy in range(H_m):
        gy = y + dy
        if not (0 <= gy < H_g):
            continue
        for dx in range(W_m):
            gx = x + dx
            if not (0 <= gx < W_g):
                continue
            a = px[dx, dy]
            if a < alpha_thresh:
                continue
            norm = (a - alpha_thresh) / max(1, 255 - alpha_thresh)
            idx = min(n - 1, int(norm * n))
            grid[gy][gx] = ramp[idx]


def draw_serif_label(
    grid: List[List[int]],
    text: str,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: Sequence[int],
    align: str = "left",
    font_size: int = 10,
    bold: bool = False,
    track_adjust: int = 0,
    alpha_thresh: int = 44,
) -> Tuple[int, int]:
    """Render serif text inside [x0..x1, y0..y1], returning (w, h)."""
    max_w = max(1, x1 - x0)
    mask = render_serif_alpha(
        text,
        font_size=font_size,
        bold=bold,
        track_adjust=track_adjust,
        max_width=max_w,
    )
    if align == "center":
        px = x0 + max(0, (max_w - mask.width) // 2)
    elif align == "right":
        px = max(x0, x1 - mask.width)
    else:
        px = x0
    py = y0 + max(0, (y1 - y0 - mask.height) // 2)
    composite_ramp(grid, mask, px, py, ramp, alpha_thresh=alpha_thresh)
    return mask.size


# ---------------------------------------------------------------------------
# Individual Menu Patchers
# ---------------------------------------------------------------------------
def _patch_title_25(ar25: IearArchive) -> None:
    """Patch 25.iear[36] (NCBR 1D) and 25.iear[38] (NCGR 1D) cells 5..8."""
    ncer = ar25.entries[37].payload
    cebk = ncer.find(b"KBEC")
    ncells, bank_attr, cell_off, map_mode = struct.unpack_from("<HHII", ncer, cebk + 8)
    cbase = cebk + 8 + cell_off
    csize = 16 if (bank_attr & 1) else 8
    shapes = {
        (0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
        (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
        (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64),
    }

    labels = {
        5: "Novo Jogo",
        6: "Carregar",
        7: "Opções",
        8: "Menu de Som",
    }

    p36 = bytearray(ar25.entries[36].payload)
    p38 = bytearray(ar25.entries[38].payload)
    off36 = p36.find(b"RAHC")
    off38 = p38.find(b"RAHC")
    dlen36, doff36 = struct.unpack_from("<II", p36, off36 + 24)
    dlen38, doff38 = struct.unpack_from("<II", p38, off38 + 24)
    raw36 = bytearray(p36[off36 + 8 + doff36 : off36 + 8 + doff36 + dlen36])
    raw38 = bytearray(p38[off38 + 8 + doff38 : off38 + 8 + doff38 + dlen38])

    for cell_idx, text in labels.items():
        noam, _, oam_off = struct.unpack_from("<HHI", ncer, cbase + cell_idx * csize)
        oam_start = cbase + ncells * csize + oam_off
        oams = []
        for k in range(noam):
            a0, a1, a2 = struct.unpack_from("<HHH", ncer, oam_start + k * 6)
            y = a0 & 0xFF
            if y >= 128:
                y -= 256
            x = a1 & 0x1FF
            if x >= 256:
                x -= 512
            w, h = shapes[((a0 >> 14) & 3, (a1 >> 14) & 3)]
            tile = a2 & 0x3FF
            oams.append((x, y, w, h, tile))

        min_x = min(x for x, _, _, _, _ in oams)
        min_y = min(y for _, y, _, _, _ in oams)
        max_x = max(x + w for x, _, w, _, _ in oams)
        max_y = max(y + h for _, y, _, h, _ in oams)
        cw, ch = max_x - min_x, max_y - min_y

        # Render text into cell canvas (cw x ch) with +1,+1 shadow + cream foreground
        cell_grid = [[0] * cw for _ in range(ch)]
        mask = render_serif_alpha(
            text, font_size=11, bold=True, track_adjust=0, max_width=cw - 2
        )
        tx = max(0, (cw - 1 - mask.width) // 2)
        ty = max(0, (ch - 1 - mask.height) // 2)
        # Drop shadow at (+1, +1)
        composite_ramp(cell_grid, mask, tx + 1, ty + 1, [1, 2, 3, 4], alpha_thresh=55)
        # Foreground cream (palette 8..15 -> solid 15)
        composite_ramp(cell_grid, mask, tx, ty, [9, 11, 13, 15, 15], alpha_thresh=55)

        # Write back into raw36 (1D linear per OAM) and raw38 (1D tiled per OAM)
        for ox, oy, w, h, tile in oams:
            t_start = tile * (32 << map_mode)
            gx0 = ox - min_x
            gy0 = oy - min_y
            # raw36: linear row-by-row inside OAM
            for yy in range(h):
                for xx in range(0, w, 2):
                    c0 = cell_grid[gy0 + yy][gx0 + xx]
                    c1 = cell_grid[gy0 + yy][gx0 + xx + 1]
                    raw36[t_start + (yy * w + xx) // 2] = (c0 & 0xF) | ((c1 & 0xF) << 4)
            # raw38: 8x8 tiles in row-major order inside OAM
            tw = w // 8
            for ty_i in range(h // 8):
                for tx_i in range(tw):
                    t_off = t_start + (ty_i * tw + tx_i) * 32
                    for yy in range(8):
                        for xx in range(4):
                            c0 = cell_grid[gy0 + ty_i * 8 + yy][gx0 + tx_i * 8 + xx * 2]
                            c1 = cell_grid[gy0 + ty_i * 8 + yy][gx0 + tx_i * 8 + xx * 2 + 1]
                            raw38[t_off + yy * 4 + xx] = (c0 & 0xF) | ((c1 & 0xF) << 4)

    p36[off36 + 8 + doff36 : off36 + 8 + doff36 + dlen36] = raw36
    p38[off38 + 8 + doff38 : off38 + 8 + doff38 + dlen38] = raw38
    ar25.entries[36].payload = bytes(p36)
    ar25.entries[38].payload = bytes(p38)


def _patch_options_43(ar43: IearArchive) -> None:
    """Patch 43.iear[0] Options menu (128x128 NCBR)."""
    orig = ar43.entries[0].payload
    _, _, grid = decode_ncgr_4bpp(orig)
    # Clear left-column text (preserve speaker icons x>=98,y<60 and bottom shapes y>=110)
    clear_rect(grid, 0, 10, 96, 102, 0)
    # Clear ON/OFF in right column (y=58..88, x=98..128)
    clear_rect(grid, 98, 58, 128, 88, 0)

    # Palette ramp: 1=darkest teal, 11=lightest teal
    ramp = [11, 9, 7, 5, 3, 2, 1]
    left_items = [
        ("Música", 11, 22),
        ("Efeitos Sonoros", 23, 34),
        ("Vozes Batalha", 34, 45),
        ("Vozes Eventos", 46, 57),
        ("Restaurar Padrão", 60, 72),
        ("Concluir", 73, 84),
        ("Apagar Dados", 88, 100),
    ]
    for txt, y0, y1 in left_items:
        draw_serif_label(grid, txt, 1, y0, 95, y1, ramp, align="left", font_size=10, track_adjust=0)

    draw_serif_label(grid, "SIM", 99, 60, 126, 72, ramp, align="center", font_size=10)
    draw_serif_label(grid, "NÃO", 99, 73, 126, 86, ramp, align="center", font_size=10)

    ar43.entries[0].payload = encode_ncgr_4bpp(orig, grid)


def _patch_38(ar38: IearArchive) -> None:
    """Patch 38.iear[6] button pills, [8] item submenu, and [12] main menu headers."""
    # [12] Main menu & screen headers (128x128)
    orig12 = ar38.entries[12].payload
    _, _, grid12 = decode_ncgr_4bpp(orig12)
    clear_rect(grid12, 0, 15, 128, 100, 0)
    # Palette 10=darkest, 11=mid, 12=light, 13=lightest
    ramp12 = [13, 12, 11, 10, 10]
    headers = [
        ("Inventário", 16, 27),
        ("Habilidades", 27, 38),
        ("Grupo", 38, 49),
        ("Equipamento", 49, 60),
        ("Perfil", 60, 71),
        ("Opções", 71, 82),
        ("Customizar", 82, 93),
    ]
    for txt, y0, y1 in headers:
        draw_serif_label(grid12, txt, 1, y0, 62, y1, ramp12, align="left", font_size=10)
    ar38.entries[12].payload = encode_ncgr_4bpp(orig12, grid12)

    # [8] Item action submenu (32x64)
    orig8 = ar38.entries[8].payload
    _, _, grid8 = decode_ncgr_4bpp(orig8)
    clear_rect(grid8, 0, 0, 32, 48, 0)
    ramp8 = [7, 6, 5, 4, 3, 2, 1]
    sub_items = [
        ("Usar", 0, 10),
        ("Largar", 12, 22),
        ("Voltar", 24, 34),
        ("Equipar", 36, 47),
    ]
    for txt, y0, y1 in sub_items:
        draw_serif_label(grid8, txt, 0, y0, 32, y1, ramp8, align="left", font_size=10)
    ar38.entries[8].payload = encode_ncgr_4bpp(orig8, grid8)

    # [6] Button prompt pills (128x256, 18 rows of 11px)
    orig6 = ar38.entries[6].payload
    W6, H6, grid6 = decode_ncgr_4bpp(orig6)
    # Row -> (x_start_text, new_text); preserve button icon and pill borders untouched
    pill_rows: Dict[int, Tuple[int, str]] = {
        0: (14, "Voltar"),
        1: (14, "Fechar"),
        2: (15, "Detalhes"),
        3: (23, "Trocar"),
        4: (14, "Próx."),
        5: (14, "Pular"),
        6: (14, "Pronto"),
        7: (14, "Trocar"),
        # 8 (+), 9 (-) untouched
        10: (14, "Aceitar"),
        11: (14, "Habil."),
        # 12 (Status) untouched
        13: (38, "Tocar"),
        14: (40, "Repetir"),
        15: (14, "Tocar"),
        16: (40, "Voltar"),
        17: (14, "Voltar"),
    }
    for row_idx, (tx, new_txt) in pill_rows.items():
        y0 = row_idx * 11
        y1 = y0 + 11
        # Erase only existing dark text pixels (idx == 1) inside pill text zone
        for y in range(y0 + 1, y1 - 1):
            for x in range(tx - 1, W6):
                if grid6[y][x] == 1:
                    grid6[y][x] = 5
        # Find right edge of pill interior (last col with idx == 5)
        right_edge = max(x for x in range(tx, W6) if grid6[y0 + 5][x] == 5)
        avail = right_edge - tx
        tw = measure_pixel_text(new_txt, spacing=1)
        if tw > avail:
            raise ValueError(f"38.iear[6] row {row_idx} {new_txt!r} ({tw}px) > avail {avail}px")
        dx = tx + max(0, (avail - tw) // 2)
        # Center 7px glyph vertically inside 11px pill (y0+2..y0+8; accented caps/lowercase sit cleanly at y0+2)
        draw_pixel_text(grid6, dx, y0 + 2, new_txt, fg_idx=1, spacing=1)

    ar38.entries[6].payload = encode_ncgr_4bpp(orig6, grid6)


def _patch_inventory_41(ar41: IearArchive) -> None:
    """Patch 41.iear[0] Inventory tabs & Stock label (128x64)."""
    orig = ar41.entries[0].payload
    _, _, grid = decode_ncgr_4bpp(orig)
    # Clear category text area (x=25..120, y=0..43), preserving top-right corner x>=120,y<=14 and Stock arrow x=92..98,y=33..41
    clear_rect(grid, 25, 0, 120, 33, 0)
    clear_rect(grid, 25, 33, 90, 44, 0)
    clear_rect(grid, 100, 33, 128, 44, 0)

    ramp = [9, 8, 7, 6, 5, 4, 3, 1]
    left_tabs = [
        ("Tudo", 0, 10),
        ("Itens", 11, 21),
        ("Armas", 22, 32),
    ]
    right_tabs = [
        ("Armad.", 0, 10),
        ("Materiais", 11, 21),
        ("Valiosos", 22, 32),
    ]
    for txt, y0, y1 in left_tabs:
        draw_serif_label(grid, txt, 26, y0, 72, y1, ramp, align="center", font_size=10)
    for txt, y0, y1 in right_tabs:
        draw_serif_label(grid, txt, 73, y0, 119, y1, ramp, align="center", font_size=10)

    # Stock -> Qtd. (compact pixel font in idx 3)
    draw_pixel_text(grid, 102, 34, "Qtd.", fg_idx=3, spacing=1)
    ar41.entries[0].payload = encode_ncgr_4bpp(orig, grid)


def _patch_gameover_27(ar27: IearArchive) -> None:
    """Patch 27.iear[6] Game Over options (128x32)."""
    orig = ar27.entries[6].payload
    _, _, grid = decode_ncgr_4bpp(orig)
    # Preserve white block at x=120..127, y=0..15
    clear_rect(grid, 0, 0, 119, 16, 0)
    clear_rect(grid, 0, 16, 128, 32, 0)
    ramp = [14, 12, 10, 8, 6, 4, 2, 1]
    draw_serif_label(grid, "Carregar Jogo", 2, 1, 118, 15, ramp, align="center", font_size=10)
    draw_serif_label(grid, "Voltar ao Título", 2, 17, 118, 30, ramp, align="center", font_size=10)
    ar27.entries[6].payload = encode_ncgr_4bpp(orig, grid)


def _patch_load_save_39(ar39: IearArchive) -> None:
    """Patch 39.iear[6] (Load) and 39.iear[12] (Save) header banners (256x192 NCGR)."""
    # Load -> Carregar (y=2..11, x=100..156 is banner fill 0xf)
    orig6 = ar39.entries[6].payload
    _, _, g6 = decode_ncgr_4bpp(orig6)
    clear_rect(g6, 99, 2, 157, 12, 0xF)
    ramp6 = [0xE, 0xC, 0x7, 0x2, 0x1]
    draw_serif_label(g6, "Carregar", 100, 1, 156, 12, ramp6, align="center", font_size=10, bold=True)
    ar39.entries[6].payload = encode_ncgr_4bpp(orig6, g6)

    # Save -> Salvar (y=2..11, x=100..156 is banner fill 0xf)
    orig12 = ar39.entries[12].payload
    _, _, g12 = decode_ncgr_4bpp(orig12)
    clear_rect(g12, 99, 2, 157, 12, 0xF)
    ramp12 = [0xD, 0x5, 0x3, 0x1]
    draw_serif_label(g12, "Salvar", 100, 1, 156, 12, ramp12, align="center", font_size=10, bold=True)
    ar39.entries[12].payload = encode_ncgr_4bpp(orig12, g12)


def _patch_saveslot_44(ar44: IearArchive) -> None:
    """Patch 44.iear[28] NO DATA -> SEM DADOS (128x64 NCBR)."""
    orig = ar44.entries[28].payload
    _, _, grid = decode_ncgr_4bpp(orig)
    clear_rect(grid, 38, 31, 91, 46, 0)

    # Draw 1-bit pixel text (scaled slightly in width? No, 7px + 1px outline = 9px tall inside y=32..42!)
    txt = "SEM DADOS"
    tw = measure_pixel_text(txt, spacing=2)  # ~50px max
    if tw > 49:
        tw = measure_pixel_text(txt, spacing=1)
        sp = 1
    else:
        sp = 2
    sx = 39 + max(0, (51 - tw) // 2)
    sy = 33
    # First draw white core into temp mask, then 1px outline (idx 9) + core (idx 0xf)
    H, W = len(grid), len(grid[0])
    core = [[0] * W for _ in range(H)]
    draw_pixel_text(core, sx, sy, txt, fg_idx=1, spacing=sp)
    for y in range(31, 45):
        for x in range(38, 91):
            if core[y][x]:
                continue
            # 8-neighbor outline
            has_nb = any(
                core[y + dy][x + dx]
                for dy in (-1, 0, 1)
                for dx in (-1, 0, 1)
                if (dx or dy) and 0 <= y + dy < H and 0 <= x + dx < W
            )
            if has_nb:
                grid[y][x] = 9
    for y in range(31, 45):
        for x in range(38, 91):
            if core[y][x]:
                grid[y][x] = 0xF

    ar44.entries[28].payload = encode_ncgr_4bpp(orig, grid)


def _patch_shops_47(ar47: IearArchive) -> None:
    """Patch 47.iear[6, 8, 10, 14, 33] shop/inn/smithy labels."""
    # [6] Shop screen titles & subtitles (64x128)
    orig6 = ar47.entries[6].payload
    _, _, g6 = decode_ncgr_4bpp(orig6)
    # Ramp: 1=darkest teal, 14=lightest cream-teal
    ramp6 = [13, 11, 9, 7, 5, 3, 1]
    # Keep row 0 ("Arsenal") untouched; replace rows 1..10
    clear_rect(g6, 0, 11, 64, 128, 0)
    shop_labels = [
        ("Armaduras", 11, 21),
        ("Loja", 22, 32),
        ("Ferreiro", 33, 44),
        ("Imbuir", 44, 55),
        ("Extrair", 55, 65),
        ("Lotado", 65, 76),
        ("Pousada", 77, 87),
        ("Mercador", 87, 98),
        ("Comprar", 99, 109),
        ("Vender", 110, 121),
    ]
    for txt, y0, y1 in shop_labels:
        draw_serif_label(g6, txt, 1, y0, 63, y1, ramp6, align="left", font_size=10)
    ar47.entries[6].payload = encode_ncgr_4bpp(orig6, g6)

    # [8] Held : -> Posse: (64x16)
    orig8 = ar47.entries[8].payload
    _, _, g8 = decode_ncgr_4bpp(orig8)
    clear_rect(g8, 0, 0, 64, 16, 0)
    ramp8 = [5, 4, 3, 2, 1]
    draw_serif_label(g8, "Posse:", 1, 0, 62, 12, ramp8, align="left", font_size=10)
    ar47.entries[8].payload = encode_ncgr_4bpp(orig8, g8)

    # [10] Shop options (64x128, preserve top-right decor y=0..18, x=40..63)
    orig10 = ar47.entries[10].payload
    _, _, g10 = decode_ncgr_4bpp(orig10)
    clear_rect(g10, 0, 19, 64, 128, 0)
    shop_opts = [
        ("Sim", 20, 31),
        ("Não", 33, 44),
        ("Comprar", 46, 58),
        ("Vender", 58, 70),
        ("Dormir", 72, 84),
        ("Imbuir", 84, 96),
        ("Extrair", 98, 109),
        ("Sair", 111, 122),
    ]
    for txt, y0, y1 in shop_opts:
        draw_serif_label(g10, txt, 2, y0, 56, y1, ramp6, align="center", font_size=10)
    ar47.entries[10].payload = encode_ncgr_4bpp(orig10, g10)

    # [14] Quantity -> Quant. (32x64, preserve icons y=0..28 and Total y=40..46)
    orig14 = ar47.entries[14].payload
    _, _, g14 = decode_ncgr_4bpp(orig14)
    clear_rect(g14, 0, 31, 32, 39, 0)
    draw_pixel_text(g14, 1, 31, "Quant.", fg_idx=7, spacing=1)
    ar47.entries[14].payload = encode_ncgr_4bpp(orig14, g14)

    # [33] SOLD OUT -> ESGOTADO (64x16; 0=transp, 1=red, 2=pink AA, 3=cream)
    orig33 = ar47.entries[33].payload
    _, _, g33 = decode_ncgr_4bpp(orig33)
    # Build clean angled red badge matching original stamp geometry
    clear_rect(g33, 0, 0, 64, 16, 0)
    badge = Image.new("L", (64, 16), 0)
    bd = ImageDraw.Draw(badge)
    bd.rectangle((5, 2, 58, 13), fill=255)
    badge_rot = badge.rotate(10, resample=Image.BILINEAR, expand=False)
    bpx = badge_rot.load()
    for y in range(16):
        for x in range(64):
            if bpx[x, y] >= 120:
                g33[y][x] = 1
    # Draw crisp ESGOTADO rotated at 10 deg in cream (idx 3) with AA (idx 2)
    timg = Image.new("L", (64, 16), 0)
    td = ImageDraw.Draw(timg)
    txt = "ESGOTADO"
    tw = measure_pixel_text(txt, spacing=1)
    sx = max(0, (64 - tw) // 2)
    for i, ch in enumerate(txt):
        rows = PIXEL_FONT_7[ch]
        for dy, r in enumerate(rows):
            for dx, bit in enumerate(r):
                if bit == "#":
                    td.point((sx + dx, 4 + dy), fill=255)
        sx += len(rows[0]) + 1
    trot = timg.rotate(10, resample=Image.BILINEAR, expand=False)
    tpx = trot.load()
    for y in range(16):
        for x in range(64):
            if g33[y][x] == 1:
                v = tpx[x, y]
                if v >= 130:
                    g33[y][x] = 3
                elif v >= 55:
                    g33[y][x] = 2
    ar47.entries[33].payload = encode_ncgr_4bpp(orig33, g33)


def _patch_char_menu_37(ar37: IearArchive) -> None:
    """Patch 37.iear[55] Equipment, [68] Status buttons, and [94] Quips labels."""
    # [55] Equipment (64x16)
    orig55 = ar37.entries[55].payload
    _, _, g55 = decode_ncgr_4bpp(orig55)
    clear_rect(g55, 0, 0, 64, 16, 0)
    ramp55 = [11, 9, 7, 5, 3, 1]
    draw_serif_label(g55, "Equipamento", 1, 1, 63, 13, ramp55, align="left", font_size=10)
    ar37.entries[55].payload = encode_ncgr_4bpp(orig55, g55)

    # [68] Equip / Customize / Quips / Background buttons (128x64, normal + selected)
    orig68 = ar37.entries[68].payload
    _, _, g68 = decode_ncgr_4bpp(orig68)
    ramp68 = [8, 6, 4, 2, 1]
    buttons = [
        # (text, x_text0, x_text1, y0, y1, is_selected)
        ("Equipar", 14, 44, 2, 11, False),
        ("Customizar", 63, 117, 2, 11, False),
        ("Frases", 14, 44, 18, 27, False),
        ("Perfil", 63, 123, 18, 27, False),
        ("Equipar", 14, 44, 34, 43, True),
        ("Customizar", 63, 117, 34, 43, True),
        ("Frases", 14, 44, 50, 59, True),
        ("Perfil", 63, 123, 50, 59, True),
    ]
    for txt, x0, x1, y0, y1, sel in buttons:
        # Restore clean pill interior using top clean row (y0-1)
        clean_y = y0 - 1
        for y in range(y0, y1):
            for x in range(13 if x0 == 14 else x0, 46 if x1 == 44 else x1):
                g68[y][x] = g68[clean_y][x] if sel else 0xF
        draw_serif_label(
            g68,
            txt,
            x0,
            y0,
            x1,
            y1,
            ramp68,
            align="center",
            font_size=10,
            alpha_thresh=48,
        )
    ar37.entries[68].payload = encode_ncgr_4bpp(orig68, g68)

    # [94] Quips screen labels (128x64)
    orig94 = ar37.entries[94].payload
    _, _, g94 = decode_ncgr_4bpp(orig94)
    # 1) Play (y=0..10, x=34..58) -> Tocar
    for y in range(1, 10):
        for x in range(34, 59):
            if g94[y][x] == 8:
                g94[y][x] = 0xE
    draw_pixel_text(g94, 34 + (25 - measure_pixel_text("Tocar")) // 2, 2, "Tocar", fg_idx=8)
    # 2) Back (y=0..10, x=73..99) -> Voltar
    for y in range(1, 10):
        for x in range(73, 100):
            if g94[y][x] == 8:
                g94[y][x] = 0xE
    draw_pixel_text(g94, 73 + (27 - measure_pixel_text("Voltar")) // 2, 2, "Voltar", fg_idx=8)
    # 3) Replay (y=11..21, x=36..70) -> Repetir
    for y in range(12, 21):
        for x in range(36, 71):
            if g94[y][x] == 8:
                g94[y][x] = 0xE
    draw_pixel_text(g94, 36 + (35 - measure_pixel_text("Repetir")) // 2, 13, "Repetir", fg_idx=8)
    # 4) Trigger (y=12..19, x=76..108) -> Gatilho
    clear_rect(g94, 76, 12, 109, 19, 0)
    draw_pixel_text(g94, 77, 12, "Gatilho", fg_idx=0xA)
    # 5) Effect (y=20..27, x=76..108) -> Efeito
    clear_rect(g94, 76, 20, 109, 27, 0)
    draw_pixel_text(g94, 77, 20, "Efeito", fg_idx=0xA)
    # 6) QUIPS (y=34..46, x=18..76) -> FRASES
    clear_rect(g94, 18, 34, 77, 47, 0)
    draw_serif_label(g94, "FRASES", 18, 34, 76, 46, [7, 5, 3, 2, 1], align="left", font_size=11, bold=True)
    ar37.entries[94].payload = encode_ncgr_4bpp(orig94, g94)


def _patch_invfull_49(ar49: IearArchive) -> None:
    """Patch 49.iear[4] Inventory Full banner (256x192 NCGR)."""
    orig = ar49.entries[4].payload
    _, _, g4 = decode_ncgr_4bpp(orig)
    clear_rect(g4, 14, 2, 93, 13, 0xE)
    ramp4 = [0xD, 0xA, 0x6, 0x3, 0x2, 0x1]
    draw_serif_label(g4, "Inventário Cheio", 13, 1, 92, 12, ramp4, align="left", font_size=10, bold=True)
    ar49.entries[4].payload = encode_ncgr_4bpp(orig, g4)


# ---------------------------------------------------------------------------
# Public Entry Point & Visual Preview Generator
# ---------------------------------------------------------------------------
PATCHED_MENU_TARGETS: List[Tuple[str, int, int, str]] = [
    ("data/25.iear", 36, 39, "25_36_title_ncbr"),
    ("data/25.iear", 38, 39, "25_38_title_ncgr"),
    ("data/43.iear", 0, 1, "43_0_options"),
    ("data/38.iear", 12, 13, "38_12_headers"),
    ("data/38.iear", 6, 7, "38_6_prompts"),
    ("data/38.iear", 8, 9, "38_8_itemsub"),
    ("data/41.iear", 0, 1, "41_0_inventory"),
    ("data/27.iear", 6, 7, "27_6_gameover"),
    ("data/39.iear", 6, 7, "39_6_load"),
    ("data/39.iear", 12, 13, "39_12_save"),
    ("data/44.iear", 28, 29, "44_28_saveslot"),
    ("data/47.iear", 6, 7, "47_6_shops"),
    ("data/47.iear", 8, 9, "47_8_held"),
    ("data/47.iear", 10, 11, "47_10_shop_opts"),
    ("data/47.iear", 14, 15, "47_14_quantity"),
    ("data/47.iear", 33, 34, "47_33_soldout"),
    ("data/37.iear", 55, 56, "37_55_equip"),
    ("data/37.iear", 68, 69, "37_68_char_btns"),
    ("data/37.iear", 94, 95, "37_94_quips"),
    ("data/49.iear", 4, 5, "49_4_invfull"),
]


def patch_all_menus(rom) -> None:
    """Translate all menu graphics inside ROM .iear archives."""
    handlers = {
        "data/25.iear": _patch_title_25,
        "data/43.iear": _patch_options_43,
        "data/38.iear": _patch_38,
        "data/41.iear": _patch_inventory_41,
        "data/27.iear": _patch_gameover_27,
        "data/39.iear": _patch_load_save_39,
        "data/44.iear": _patch_saveslot_44,
        "data/47.iear": _patch_shops_47,
        "data/37.iear": _patch_char_menu_37,
        "data/49.iear": _patch_invfull_49,
    }
    for ar_name, fn in handlers.items():
        fid = rom.filenames.idOf(ar_name)
        ar = IearArchive.from_bytes(bytes(rom.files[fid]))
        orig_sizes = [len(e.payload) for e in ar.entries]
        fn(ar)
        new_sizes = [len(e.payload) for e in ar.entries]
        if orig_sizes != new_sizes:
            raise AssertionError(f"{ar_name} entry sizes changed!")
        rom.files[fid] = ar.to_bytes()


def _render_grid_rgb(grid: List[List[int]], pal: List[Tuple[int, int, int]]) -> Image.Image:
    H, W = len(grid), len(grid[0])
    im = Image.new("RGB", (W, H), (22, 24, 34))
    px = im.load()
    for y in range(H):
        for x in range(W):
            c = grid[y][x]
            if c != 0:
                px[x, y] = pal[c] if c < len(pal) else (255, 0, 255)
    return im


def _render_25_cells(ar: IearArchive, g_idx: int) -> Image.Image:
    ncer = ar.entries[37].payload
    pal = parse_nclr(ar.entries[39].payload)
    g = ar.entries[g_idx].payload
    off = g.find(b"RAHC")
    cfmt, dlen, doff = struct.unpack_from("<III", g, off + 20)
    raw = g[off + 8 + doff : off + 8 + doff + dlen]
    cebk = ncer.find(b"KBEC")
    ncells, bank_attr, cell_off, map_mode = struct.unpack_from("<HHII", ncer, cebk + 8)
    cbase = cebk + 8 + cell_off
    csize = 16 if (bank_attr & 1) else 8
    shapes = {
        (0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
        (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
        (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64),
    }
    im = Image.new("RGB", (96, 80), (22, 24, 34))
    px = im.load()
    for idx_pos, c in enumerate((5, 6, 7, 8)):
        noam, _, oam_off = struct.unpack_from("<HHI", ncer, cbase + c * csize)
        oam_start = cbase + ncells * csize + oam_off
        for k in range(noam):
            a0, a1, a2 = struct.unpack_from("<HHH", ncer, oam_start + k * 6)
            oy = a0 & 0xFF
            if oy >= 128:
                oy -= 256
            ox = a1 & 0x1FF
            if ox >= 256:
                ox -= 512
            w, h = shapes[((a0 >> 14) & 3, (a1 >> 14) & 3)]
            t_start = (a2 & 0x3FF) * (32 << map_mode)
            bx, by = 8 + ox, 4 + idx_pos * 19 + oy
            if cfmt == 1:
                for yy in range(h):
                    for xx in range(w):
                        b = raw[t_start + (yy * w + xx) // 2]
                        ci = (b & 0xF) if ((xx & 1) == 0) else (b >> 4)
                        if ci != 0 and 0 <= bx + xx < 96 and 0 <= by + yy < 80:
                            px[bx + xx, by + yy] = pal[ci]
            else:
                tw = w // 8
                for ty_i in range(h // 8):
                    for tx_i in range(tw):
                        ti = t_start + (ty_i * tw + tx_i) * 32
                        for yy in range(8):
                            for xx in range(4):
                                b = raw[ti + yy * 4 + xx]
                                for sub, ci in ((0, b & 0xF), (1, b >> 4)):
                                    if ci != 0:
                                        dx, dy = bx + tx_i * 8 + xx * 2 + sub, by + ty_i * 8 + yy
                                        if 0 <= dx < 96 and 0 <= dy < 80:
                                            px[dx, dy] = pal[ci]
    return im


def export_menu_previews(rom_clean, rom_patched, out_dir: str = "build/menu_preview") -> None:
    """Export before/after zoomed comparison PNGs for all patched menu graphics."""
    os.makedirs(out_dir, exist_ok=True)
    for ar_name, g_idx, p_idx, tag in PATCHED_MENU_TARGETS:
        fid = rom_clean.filenames.idOf(ar_name)
        ar_c = IearArchive.from_bytes(bytes(rom_clean.files[fid]))
        ar_p = IearArchive.from_bytes(bytes(rom_patched.files[fid]))
        if ar_name == "data/25.iear":
            im_c = _render_25_cells(ar_c, g_idx)
            im_p = _render_25_cells(ar_p, g_idx)
        else:
            pal = parse_nclr(ar_c.entries[p_idx].payload)
            _, _, gc = decode_ncgr_4bpp(ar_c.entries[g_idx].payload)
            _, _, gp = decode_ncgr_4bpp(ar_p.entries[g_idx].payload)
            im_c = _render_grid_rgb(gc, pal)
            im_p = _render_grid_rgb(gp, pal)
            if tag in ("39_6_load", "39_12_save", "49_4_invfull"):
                im_c = im_c.crop((0, 0, 256, 20))
                im_p = im_p.crop((0, 0, 256, 20))

        zoom = 2 if im_c.width >= 128 or im_c.height >= 128 else 3
        im_c = im_c.resize((im_c.width * zoom, im_c.height * zoom), Image.NEAREST)
        im_p = im_p.resize((im_p.width * zoom, im_p.height * zoom), Image.NEAREST)
        gap = 12
        comp = Image.new("RGB", (im_c.width + im_p.width + gap, max(im_c.height, im_p.height) + 16), (12, 12, 18))
        d = ImageDraw.Draw(comp)
        d.text((4, 2), f"{tag} [EN]", fill=(180, 180, 180))
        d.text((im_c.width + gap + 4, 2), f"{tag} [pt-BR]", fill=(120, 255, 160))
        comp.paste(im_c, (0, 14))
        comp.paste(im_p, (im_c.width + gap, 14))
        comp.save(os.path.join(out_dir, f"{tag}.png"))
