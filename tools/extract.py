"""Extract all translatable text from Sands of Destruction (USA).nds into translation/."""

import hashlib
import json
import os
import re
import zlib
import ndspy.rom

from tools.iear import IearArchive
from tools.text_formats import (
    FormatATable,
    FormatBTable,
    parse_nc_player,
    parse_null_list,
    parse_ov2_strings,
)

ROM_PATH = "Sands of Destruction (USA).nds"
OUT_DIR = "translation"

DEV_NC_RE = re.compile(
    r"^(?:\(Reserved\)|0|-|.*(?:/Weak \d.*|/Strong \d.*|/Flurry \d.*|/Blow \d.*|Followup/(?:Ground|Air)|Special Attack|Ground Combo \d|Agan Combo \d|Taupy Combo \d|Rhi'a Combo \d|Ground Flurry \d|Ground Blow \d|Ground Followup|Air Followup))$"
)

SKIP_04_MARKERS = {"", "(Reserved)", "(BACKUP)", "ENEMY ONLY. DEBUG TEXT."}

BIO_RANGES = [
    ("Kyrie 1 (Barni)", 90, 94),
    ("Kyrie 2 (Destruct)", 95, 99),
    ("Kyrie 3 (Reborn)", 100, 103),
    ("Morte 1 (Front)", 104, 110),
    ("Morte 2 (Heartbroken)", 111, 117),
    ("Morte 3 (Reborn)", 119, 124),
    ("Agan 1 (Golden Lions)", 125, 131),
    ("Agan 2 (Betrayal)", 132, 138),
    ("Agan 3 (Struggle)", 139, 144),
    ("Naja 1 (Doubt)", 145, 150),
    ("Naja 2 (Joined)", 151, 157),
    ("Rhi'a 1 (Dragonkin)", 158, 160),
    ("Rhi'a 2 (Joined)", 161, 167),
    ("Taupy 1 (Bounty Hunter)", 168, 173),
    ("Taupy 2 (Front)", 174, 180),
    ("Taupy 3 (Loyal)", 181, 186),
]


def compute_rom_hashes(path: str) -> dict:
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    crc = 0
    size = 0
    with open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            md5.update(chunk)
            sha1.update(chunk)
            sha256.update(chunk)
            crc = zlib.crc32(chunk, crc)
            size += len(chunk)
    return {
        "filename": os.path.basename(path),
        "size": size,
        "crc32": f"{crc & 0xffffffff:08x}",
        "md5": md5.hexdigest(),
        "sha1": sha1.hexdigest(),
        "sha256": sha256.hexdigest(),
    }


def write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main() -> None:
    os.makedirs(os.path.join(OUT_DIR, "dialogue"), exist_ok=True)
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM_PATH)
    hashes = compute_rom_hashes(ROM_PATH)

    ar04 = IearArchive.from_bytes(bytes(rom.files[rom.filenames.idOf("data/04.iear")]))

    # 1. 04_system.json: 04.iear[5, 8, 11]
    sys_data = {}
    for idx, label in [(5, "field_system"), (8, "customize_ui"), (11, "save_shop_system")]:
        tbl = FormatBTable.from_bytes(ar04.entries[idx].payload)
        items = []
        for pos, e in enumerate(tbl.entries):
            if e.text:
                items.append({"pos": pos, "sid": e.sid, "en": e.text, "pt": ""})
        sys_data[f"{idx}_{label}"] = items
    write_json(os.path.join(OUT_DIR, "04_system.json"), sys_data)

    # 2. 04_world_bio.json: 04.iear[6] locations + 04.iear[13] profiles & bios
    t6 = FormatATable.from_bytes(ar04.entries[6].payload).strings
    locations = [{"idx": i, "en": s, "pt": ""} for i, s in enumerate(t6) if s]

    t13 = FormatATable.from_bytes(ar04.entries[13].payload).strings
    bio_indices = set()
    bios = []
    for title, start, end in BIO_RANGES:
        lines = []
        for idx in range(start, end + 1):
            bio_indices.add(idx)
            lines.append({"idx": idx, "en": t13[idx], "pt": ""})
        bios.append({"character": title, "lines": lines})

    profile_misc = [
        {"idx": i, "en": s, "pt": ""}
        for i, s in enumerate(t13)
        if s and i not in bio_indices
    ]
    write_json(
        os.path.join(OUT_DIR, "04_world_bio.json"),
        {"locations_04_6": locations, "profile_fields_04_13": profile_misc, "character_bios_04_13": bios},
    )

    # 3. 04_skills_quips.json: 04.iear[7] triples + 04.iear[10] + 04.iear[12]
    t7 = FormatATable.from_bytes(ar04.entries[7].payload).strings
    quips = []
    for i in range(170):
        name = t7[i]
        l1 = t7[i + 170]
        l2 = t7[i + 340] if (i + 340) < len(t7) else None
        if name in SKIP_04_MARKERS and l1 in SKIP_04_MARKERS and (l2 is None or l2 in SKIP_04_MARKERS):
            continue
        quips.append(
            {
                "id": i,
                "name": {"idx": i, "en": name, "pt": ""} if name not in SKIP_04_MARKERS else None,
                "line1": {"idx": i + 170, "en": l1, "pt": ""} if l1 not in SKIP_04_MARKERS else None,
                "line2": {"idx": i + 340, "en": l2, "pt": ""} if (l2 is not None and l2 not in SKIP_04_MARKERS) else None,
            }
        )

    t10 = FormatATable.from_bytes(ar04.entries[10].payload).strings
    attacks = [{"idx": i, "en": s, "pt": ""} for i, s in enumerate(t10) if s not in SKIP_04_MARKERS]

    t12 = FormatATable.from_bytes(ar04.entries[12].payload).strings
    skills_12 = []
    for i in range(175):
        n = t12[i]
        d = t12[i + 175]
        if n in SKIP_04_MARKERS and d in SKIP_04_MARKERS:
            continue
        skills_12.append(
            {
                "id": i,
                "name": {"idx": i, "en": n, "pt": ""} if n not in SKIP_04_MARKERS else None,
                "desc": {"idx": i + 175, "en": d, "pt": ""} if d not in SKIP_04_MARKERS else None,
            }
        )
    write_json(
        os.path.join(OUT_DIR, "04_skills_quips.json"),
        {"quips_04_7": quips, "attacks_04_10": attacks, "skills_04_12": skills_12},
    )

    # 4. 04_items.json: 04.iear[14] pairs
    t14 = FormatATable.from_bytes(ar04.entries[14].payload).strings
    items_14 = []
    for i in range(0, len(t14), 2):
        n = t14[i]
        d = t14[i + 1] if i + 1 < len(t14) else ""
        if n in SKIP_04_MARKERS and d in SKIP_04_MARKERS:
            continue
        items_14.append(
            {
                "id": i // 2,
                "name": {"idx": i, "en": n, "pt": ""} if n not in SKIP_04_MARKERS else None,
                "desc": {"idx": i + 1, "en": d, "pt": ""} if d not in SKIP_04_MARKERS else None,
            }
        )
    write_json(os.path.join(OUT_DIR, "04_items.json"), {"items_04_14": items_14})

    # 5. 32_and_ov2.json
    ar32 = IearArchive.from_bytes(bytes(rom.files[rom.filenames.idOf("data/32.iear")]))
    s32_16, _ = parse_null_list(ar32.entries[16].payload)
    s32_17, _ = parse_null_list(ar32.entries[17].payload)
    ov2_data = bytes(rom.loadArm9Overlays()[2].data)
    ov2_entries = parse_ov2_strings(ov2_data)
    write_json(
        os.path.join(OUT_DIR, "32_and_ov2.json"),
        {
            "field_prompts_32_16": [{"slot": i, "en": s, "pt": ""} for i, s in enumerate(s32_16) if s],
            "item_effects_32_17": [{"slot": i, "en": s, "pt": ""} for i, s in enumerate(s32_17) if s],
            "ov2_battle": [
                {"offset": f"0x{x['offset']:06x}", "max_len": x["max_len"], "en": x["text"], "pt": ""}
                for x in ov2_entries
            ],
        },
    )

    # 6. nc_player.json (deduplicated, excluding 04.iear strings & dev-only strings)
    known_04 = set(t7) | set(t10) | set(t12)
    nc_raw = bytes(rom.files[rom.filenames.idOf("ParameterData/NC_player.str")])
    nc_slots = parse_nc_player(nc_raw)
    nc_map = {}
    for slot_idx, _, txt in nc_slots:
        if not txt or txt in known_04 or DEV_NC_RE.match(txt):
            continue
        nc_map.setdefault(txt, []).append(slot_idx)
    nc_list = [
        {"en": en, "pt": "", "max_len": 63, "slots": s_list}
        for en, s_list in nc_map.items()
    ]
    write_json(os.path.join(OUT_DIR, "nc_player.json"), {"entries": nc_list})

    # 7. dialogue/batch_01..14.json
    scenes = []
    total_dlg_entries = 0
    for iear_name in ["data/31.iear", "data/31a.iear", "data/31b.iear"]:
        ar = IearArchive.from_bytes(bytes(rom.files[rom.filenames.idOf(iear_name)]))
        for sub_idx, e in enumerate(ar.entries):
            if e.magic != b"dat\x00":
                continue
            tbl = FormatBTable.from_bytes(e.payload)
            if tbl.raw_fallback is not None:
                continue
            entries = [
                {"pos": p, "sid": ent.sid, "en": ent.text, "pt": ""}
                for p, ent in enumerate(tbl.entries)
                if ent.text
            ]
            if entries:
                scenes.append({"archive": iear_name, "sub_idx": sub_idx, "entries": entries})
                total_dlg_entries += len(entries)

    # Partition scenes into 14 balanced batches
    num_batches = 14
    target = (total_dlg_entries + num_batches - 1) // num_batches
    batches = []
    cur_batch = []
    cur_count = 0
    for sc in scenes:
        if cur_count >= target and len(batches) < num_batches - 1:
            batches.append(cur_batch)
            cur_batch = []
            cur_count = 0
        cur_batch.append(sc)
        cur_count += len(sc["entries"])
    if cur_batch:
        batches.append(cur_batch)

    for b_idx, b_scenes in enumerate(batches, 1):
        b_cnt = sum(len(s["entries"]) for s in b_scenes)
        write_json(
            os.path.join(OUT_DIR, "dialogue", f"batch_{b_idx:02d}.json"),
            {"batch": b_idx, "entry_count": b_cnt, "scenes": b_scenes},
        )

    meta = {
        "source_rom": hashes,
        "counts": {
            "04_system": sum(len(v) for v in sys_data.values()),
            "04_locations": len(locations),
            "04_profile_misc": len(profile_misc),
            "04_bio_lines": len(bio_indices),
            "04_quips": len(quips),
            "04_attacks": len(attacks),
            "04_skills_12": len(skills_12),
            "04_items_14": len(items_14),
            "32_16": len([s for s in s32_16 if s]),
            "32_17": len([s for s in s32_17 if s]),
            "ov2_battle": len(ov2_entries),
            "nc_player_unique_new": len(nc_list),
            "dialogue_scenes": len(scenes),
            "dialogue_entries": total_dlg_entries,
            "dialogue_batches": len(batches),
        },
    }
    write_json(os.path.join(OUT_DIR, "meta.json"), meta)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
