"""Validate all pt-BR translation JSON files against ROM constraints and font widths."""

from collections import Counter
import glob
import json
import os
import re
import sys
from typing import Dict, List, Set, Tuple
import ndspy.rom

from tools.iear import IearArchive
from tools.nftr import NftrFont, patch_03_fonts

TAG_RE = re.compile(r"(\{STR0\}|\{NUM0\}|\{NUM1\}|\{/C\}|\{C[24678]\})")
COLOR_TAG_RE = re.compile(r"\{/C\}|\{C[24678]\}")
CTRL_TOKEN_RE = re.compile(r"\{[^}]+\}")

ROM_PATH = "Sands of Destruction (USA).nds"


def load_patched_fonts() -> Tuple[NftrFont, NftrFont, Set[int]]:
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM_PATH)
    ar = IearArchive.from_bytes(bytes(rom.files[rom.filenames.idOf("data/03.iear")]))
    patch_03_fonts(ar.entries)
    f2 = NftrFont.from_bytes(ar.entries[2].payload)
    f3 = NftrFont.from_bytes(ar.entries[3].payload)
    supported = set(f2.char_map().keys()) & set(f3.char_map().keys())
    return f2, f3, supported


def extract_tags(s: str) -> Counter:
    return Counter(TAG_RE.findall(s))


def check_text_common(
    loc: str,
    en: str,
    pt: str,
    supported_bytes: Set[int],
    is_format_b: bool,
    errors: List[str],
) -> None:
    if en and not pt:
        errors.append(f"{loc}: empty pt translation for {en!r}")
        return
    if not pt:
        return

    # Check unknown curly braces
    for tok in CTRL_TOKEN_RE.findall(pt):
        if not TAG_RE.fullmatch(tok):
            errors.append(f"{loc}: invalid tag {tok!r} in {pt!r}")

    if extract_tags(en) != extract_tags(pt):
        errors.append(
            f"{loc}: tag mismatch en={dict(extract_tags(en))} pt={dict(extract_tags(pt))}"
        )

    if is_format_b:
        # Check no bare \n or bare \r
        stripped = pt.replace("\r\n", "")
        if "\n" in stripped or "\r" in stripped:
            errors.append(f"{loc}: bare newline (use \\r\\n) in {pt!r}")
    else:
        if "\n" in pt or "\r" in pt:
            errors.append(f"{loc}: unexpected newline in non-Format-B string {pt!r}")

    plain = TAG_RE.sub("", pt).replace("\r", "").replace("\n", "")
    try:
        enc = plain.encode("cp1252")
    except UnicodeEncodeError as exc:
        errors.append(f"{loc}: non-CP1252 char in {pt!r}: {exc}")
        return

    for b in enc:
        if b not in supported_bytes:
            errors.append(
                f"{loc}: char {bytes([b]).decode('cp1252')!r} (0x{b:02x}) missing from font CMAP in {pt!r}"
            )


def check_dialogue_lines(
    loc: str, pt: str, f3: NftrFont, errors: List[str]
) -> None:
    lines = pt.split("\r\n")
    if len(lines) > 3:
        errors.append(f"{loc}: {len(lines)} lines (>3) in {pt!r}")
        return
    for li, ln in enumerate(lines, 1):
        no_color = COLOR_TAG_RE.sub("", ln)
        vis = no_color.replace("{STR0}", "MMMMMMMMMM").replace("{NUM0}", "99999").replace("{NUM1}", "99999")
        if len(vis) > 30:
            errors.append(f"{loc} line {li}: {len(vis)} chars (>30): {ln!r}")
        else:
            try:
                px = f3.string_pixel_width(vis)
                if px > 180:
                    errors.append(f"{loc} line {li}: {px}px (>180px): {ln!r}")
            except UnicodeEncodeError:
                pass


def validate_file(
    path: str, f2: NftrFont, f3: NftrFont, supported: Set[int]
) -> Tuple[int, List[str]]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    errors: List[str] = []
    count = 0
    norm = path.replace("\\", "/")

    if norm.endswith("04_system.json"):
        for sec, items in data.items():
            for it in items:
                count += 1
                check_text_common(f"{sec}[{it['pos']}]", it["en"], it["pt"], supported, True, errors)

    elif norm.endswith("04_world_bio.json"):
        for it in data["locations_04_6"]:
            count += 1
            check_text_common(f"loc[{it['idx']}]", it["en"], it["pt"], supported, False, errors)
        for it in data["profile_fields_04_13"]:
            count += 1
            check_text_common(f"prof[{it['idx']}]", it["en"], it["pt"], supported, False, errors)
        for bio in data["character_bios_04_13"]:
            for it in bio["lines"]:
                count += 1
                loc = f"bio[{bio['character']}][{it['idx']}]"
                check_text_common(loc, it["en"], it["pt"], supported, False, errors)
                if len(it["pt"]) > 44:
                    errors.append(f"{loc}: bio line {len(it['pt'])} chars (>44): {it['pt']!r}")

    elif norm.endswith("04_skills_quips.json"):
        for q in data["quips_04_7"]:
            for k in ("name", "line1", "line2"):
                it = q[k]
                if it is None:
                    continue
                count += 1
                loc = f"quip[{q['id']}].{k}"
                check_text_common(loc, it["en"], it["pt"], supported, False, errors)
                if k in ("line1", "line2") and len(it["pt"]) > 44:
                    errors.append(f"{loc}: {len(it['pt'])} chars (>44): {it['pt']!r}")
        for it in data["attacks_04_10"]:
            count += 1
            check_text_common(f"atk[{it['idx']}]", it["en"], it["pt"], supported, False, errors)
        for sk in data["skills_04_12"]:
            for k in ("name", "desc"):
                it = sk[k]
                if it is None:
                    continue
                count += 1
                check_text_common(f"sk12[{sk['id']}].{k}", it["en"], it["pt"], supported, False, errors)

    elif norm.endswith("04_items.json"):
        for item in data["items_04_14"]:
            for k in ("name", "desc"):
                it = item[k]
                if it is None:
                    continue
                count += 1
                check_text_common(f"item[{item['id']}].{k}", it["en"], it["pt"], supported, False, errors)

    elif norm.endswith("32_and_ov2.json"):
        for it in data["field_prompts_32_16"]:
            count += 1
            check_text_common(f"32_16[{it['slot']}]", it["en"], it["pt"], supported, False, errors)
        for it in data["item_effects_32_17"]:
            count += 1
            check_text_common(f"32_17[{it['slot']}]", it["en"], it["pt"], supported, False, errors)
        for it in data["ov2_battle"]:
            count += 1
            loc = f"ov2[{it['offset']}]"
            check_text_common(loc, it["en"], it["pt"], supported, False, errors)
            try:
                blen = len(it["pt"].encode("cp1252"))
                if blen > it["max_len"]:
                    errors.append(f"{loc}: {blen} bytes > max_len {it['max_len']} ({it['pt']!r})")
            except UnicodeEncodeError:
                pass

    elif norm.endswith("nc_player.json"):
        for i, it in enumerate(data["entries"]):
            count += 1
            loc = f"nc[{i}]"
            check_text_common(loc, it["en"], it["pt"], supported, False, errors)
            try:
                blen = len(it["pt"].encode("cp1252"))
                if blen > it["max_len"]:
                    errors.append(f"{loc}: {blen} bytes > max_len {it['max_len']} ({it['pt']!r})")
            except UnicodeEncodeError:
                pass

    elif "/dialogue/" in norm:
        for sc in data["scenes"]:
            for it in sc["entries"]:
                count += 1
                loc = f"{sc['archive']}[{sc['sub_idx']}][{it['pos']}]"
                check_text_common(loc, it["en"], it["pt"], supported, True, errors)
                if it["pt"]:
                    check_dialogue_lines(loc, it["pt"], f3, errors)

    else:
        raise ValueError(f"Unknown translation file format: {path}")

    return count, errors


def main() -> int:
    targets = sys.argv[1:]
    if not targets:
        targets = [
            "translation/04_system.json",
            "translation/04_world_bio.json",
            "translation/04_skills_quips.json",
            "translation/04_items.json",
            "translation/32_and_ov2.json",
            "translation/nc_player.json",
        ] + sorted(glob.glob("translation/dialogue/batch_*.json"))

    f2, f3, supported = load_patched_fonts()
    total_entries = 0
    total_errors = 0

    for path in targets:
        cnt, errs = validate_file(path, f2, f3, supported)
        total_entries += cnt
        total_errors += len(errs)
        status = "OK" if not errs else f"FAIL ({len(errs)} errors)"
        print(f"{path:42s} {cnt:5d} entries -> {status}")
        for e in errs[:15]:
            print(f"   ! {e}")
        if len(errs) > 15:
            print(f"   ... and {len(errs) - 15} more errors")

    print(f"\nTOTAL: {total_entries} entries, {total_errors} errors")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
