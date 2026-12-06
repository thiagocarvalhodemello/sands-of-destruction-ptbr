"""Build patched pt-BR NDS ROM from translation/ JSON files and verify integrity."""

import glob
import json
import os
import struct
import ndspy.rom

from tools.arm9_patch import patch_arm9, verify_arm9_patched
from tools.iear import IearArchive
from tools.menu_gfx import PATCHED_MENU_TARGETS, export_menu_previews, patch_all_menus
from tools.nftr import NftrFont, patch_03_fonts
from tools.text_formats import (
    FormatATable,
    FormatBTable,
    parse_nc_player,
    parse_null_list,
    parse_ov2_strings,
    patch_nc_player,
    patch_ov2_strings,
    serialize_null_list,
)

CLEAN_ROM = "Sands of Destruction (USA).nds"
PATCHED_ROM = os.path.join("build", "Sands of Destruction (pt-BR).nds")


def load_json(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    os.makedirs("build", exist_ok=True)
    rom = ndspy.rom.NintendoDSRom.fromFile(CLEAN_ROM)

    # 1. Patch NFTR fonts in data/03.iear
    fid_03 = rom.filenames.idOf("data/03.iear")
    ar03 = IearArchive.from_bytes(bytes(rom.files[fid_03]))
    patch_03_fonts(ar03.entries)
    rom.files[fid_03] = ar03.to_bytes()

    # 2. Patch data/04.iear
    fid_04 = rom.filenames.idOf("data/04.iear")
    ar04 = IearArchive.from_bytes(bytes(rom.files[fid_04]))

    sys_data = load_json("translation/04_system.json")
    for idx, key in [(5, "5_field_system"), (8, "8_customize_ui"), (11, "11_save_shop_system")]:
        tbl = FormatBTable.from_bytes(ar04.entries[idx].payload)
        for item in sys_data[key]:
            tbl.entries[item["pos"]].text = item["pt"]
        ar04.entries[idx].payload = tbl.to_bytes()

    wb_data = load_json("translation/04_world_bio.json")
    t6 = FormatATable.from_bytes(ar04.entries[6].payload)
    for item in wb_data["locations_04_6"]:
        t6.strings[item["idx"]] = item["pt"]
    ar04.entries[6].payload = t6.to_bytes()

    t13 = FormatATable.from_bytes(ar04.entries[13].payload)
    for item in wb_data["profile_fields_04_13"]:
        t13.strings[item["idx"]] = item["pt"]
    for bio in wb_data["character_bios_04_13"]:
        for item in bio["lines"]:
            t13.strings[item["idx"]] = item["pt"]
    ar04.entries[13].payload = t13.to_bytes()

    sq_data = load_json("translation/04_skills_quips.json")
    shared_en_to_pt = {}

    t7 = FormatATable.from_bytes(ar04.entries[7].payload)
    for q in sq_data["quips_04_7"]:
        for k in ("name", "line1", "line2"):
            it = q[k]
            if it is not None:
                t7.strings[it["idx"]] = it["pt"]
                shared_en_to_pt.setdefault(it["en"], it["pt"])
    ar04.entries[7].payload = t7.to_bytes()

    t10 = FormatATable.from_bytes(ar04.entries[10].payload)
    for it in sq_data["attacks_04_10"]:
        t10.strings[it["idx"]] = it["pt"]
        shared_en_to_pt.setdefault(it["en"], it["pt"])
    ar04.entries[10].payload = t10.to_bytes()

    t12 = FormatATable.from_bytes(ar04.entries[12].payload)
    for sk in sq_data["skills_04_12"]:
        for k in ("name", "desc"):
            it = sk[k]
            if it is not None:
                t12.strings[it["idx"]] = it["pt"]
                shared_en_to_pt.setdefault(it["en"], it["pt"])
    ar04.entries[12].payload = t12.to_bytes()

    items_data = load_json("translation/04_items.json")
    t14 = FormatATable.from_bytes(ar04.entries[14].payload)
    for item in items_data["items_04_14"]:
        for k in ("name", "desc"):
            it = item[k]
            if it is not None:
                t14.strings[it["idx"]] = it["pt"]
    ar04.entries[14].payload = t14.to_bytes()

    rom.files[fid_04] = ar04.to_bytes()

    # 3. Patch data/31.iear, 31a.iear, 31b.iear
    dlg_archives = {}
    for name in ["data/31.iear", "data/31a.iear", "data/31b.iear"]:
        fid = rom.filenames.idOf(name)
        dlg_archives[name] = (fid, IearArchive.from_bytes(bytes(rom.files[fid])))

    for bpath in sorted(glob.glob("translation/dialogue/batch_*.json")):
        bdata = load_json(bpath)
        for sc in bdata["scenes"]:
            _, ar = dlg_archives[sc["archive"]]
            tbl = FormatBTable.from_bytes(ar.entries[sc["sub_idx"]].payload)
            for it in sc["entries"]:
                tbl.entries[it["pos"]].text = it["pt"]
            ar.entries[sc["sub_idx"]].payload = tbl.to_bytes()

    for name, (fid, ar) in dlg_archives.items():
        rom.files[fid] = ar.to_bytes()

    # 4. Patch data/32.iear[16, 17] and Overlay 2
    d32_ov2 = load_json("translation/32_and_ov2.json")
    fid_32 = rom.filenames.idOf("data/32.iear")
    ar32 = IearArchive.from_bytes(bytes(rom.files[fid_32]))

    s16, len16 = parse_null_list(ar32.entries[16].payload)
    for it in d32_ov2["field_prompts_32_16"]:
        s16[it["slot"]] = it["pt"]
    ar32.entries[16].payload = serialize_null_list(s16, min_size=len16)

    s17, len17 = parse_null_list(ar32.entries[17].payload)
    for it in d32_ov2["item_effects_32_17"]:
        s17[it["slot"]] = it["pt"]
    ar32.entries[17].payload = serialize_null_list(s17, min_size=len17)
    rom.files[fid_32] = ar32.to_bytes()

    ov2 = rom.loadArm9Overlays()[2]
    ov2_rep = {int(it["offset"], 16): it["pt"] for it in d32_ov2["ov2_battle"]}
    patched_ov2 = patch_ov2_strings(bytes(ov2.data), ov2_rep)
    assert len(patched_ov2) == len(ov2.data)
    rom.files[ov2.fileID] = patched_ov2

    # 5. Patch ParameterData/NC_player.str (shared 04.iear strings + nc_player.json)
    fid_nc = rom.filenames.idOf("ParameterData/NC_player.str")
    nc_orig = bytes(rom.files[fid_nc])
    nc_slots = parse_nc_player(nc_orig)
    nc_rep = {}

    # Auto-link shared strings from 04.iear[7,10,12]
    linked_count = 0
    for slot_idx, _, txt in nc_slots:
        if txt and txt in shared_en_to_pt:
            pt_val = shared_en_to_pt[txt]
            if len(pt_val.encode("cp1252")) <= 63:
                nc_rep[slot_idx] = pt_val
                linked_count += 1
            else:
                print(f"WARNING: shared NC_player slot {slot_idx} >63 bytes, keeping truncated/skipping: {pt_val!r}")

    nc_data = load_json("translation/nc_player.json")
    for it in nc_data["entries"]:
        for slot_idx in it["slots"]:
            nc_rep[slot_idx] = it["pt"]

    rom.files[fid_nc] = patch_nc_player(nc_orig, nc_rep)
    print(f"NC_player.str: patched {len(nc_rep)} slots ({linked_count} auto-linked from 04.iear)")

    # 6. Patch ARM9 (CP1252 unsigned char handling + bypass Shift-JIS lead-byte trap)
    rom.arm9 = patch_arm9(bytes(rom.arm9))
    print("ARM9: applied 13 CP1252 / unsigned-char patches")

    # 7. Patch menu graphics (25, 27, 37, 38, 39, 41, 43, 44, 47, 49 .iear)
    patch_all_menus(rom)
    print("Menus: translated 20 NCBR/NCGR menu graphics across 10 archives")

    rom.saveToFile(PATCHED_ROM)
    print(f"Saved patched ROM to {PATCHED_ROM}")

    # Export side-by-side menu preview PNGs
    clean_rom = ndspy.rom.NintendoDSRom.fromFile(CLEAN_ROM)
    export_menu_previews(clean_rom, rom, out_dir=os.path.join("build", "menu_preview"))

    # 8. Post-build verification on reloaded ROM
    verify_rom = ndspy.rom.NintendoDSRom.fromFile(PATCHED_ROM)
    verify_arm9_patched(bytes(verify_rom.arm9))

    for ar_name, g_idx, _, _ in PATCHED_MENU_TARGETS:
        fid_m = verify_rom.filenames.idOf(ar_name)
        ar_m_new = IearArchive.from_bytes(bytes(verify_rom.files[fid_m]))
        ar_m_old = IearArchive.from_bytes(bytes(clean_rom.files[fid_m]))
        p_new = ar_m_new.entries[g_idx].payload
        p_old = ar_m_old.entries[g_idx].payload
        assert len(p_new) == len(p_old), f"{ar_name}[{g_idx}] size changed"
        assert p_new != p_old, f"{ar_name}[{g_idx}] was not modified"
        assert p_new[:4] == b"RGCN" and b"RAHC" in p_new, f"{ar_name}[{g_idx}] invalid NCGR/NCBR header"

    z_orig = bytes(clean_rom.files[rom.filenames.idOf("data/z.iefs")])
    z_new = bytes(verify_rom.files[verify_rom.filenames.idOf("data/z.iefs")])
    assert z_orig == z_new

    v_ar03 = IearArchive.from_bytes(bytes(verify_rom.files[verify_rom.filenames.idOf("data/03.iear")]))
    for idx in [1, 2, 3]:
        f = NftrFont.from_bytes(v_ar03.entries[idx].payload)
        assert f.encoding == 3
        assert 0xE7 in f.char_map() and 0xC3 in f.char_map()

    v_ar04 = IearArchive.from_bytes(bytes(verify_rom.files[verify_rom.filenames.idOf("data/04.iear")]))
    v_t14 = FormatATable.from_bytes(v_ar04.entries[14].payload)
    v_t5 = FormatBTable.from_bytes(v_ar04.entries[5].payload)
    v_ar31 = IearArchive.from_bytes(bytes(verify_rom.files[verify_rom.filenames.idOf("data/31.iear")]))
    v_31_2 = FormatBTable.from_bytes(v_ar31.entries[2].payload)
    v_ar32 = IearArchive.from_bytes(bytes(verify_rom.files[verify_rom.filenames.idOf("data/32.iear")]))
    v_s16, _ = parse_null_list(v_ar32.entries[16].payload)
    v_ov2 = verify_rom.loadArm9Overlays()[2]
    assert v_ov2.ramAddress == ov2.ramAddress and len(v_ov2.data) == len(ov2.data) and not v_ov2.compressed
    v_ov2_strs = parse_ov2_strings(bytes(v_ov2.data))
    v_nc = parse_nc_player(bytes(verify_rom.files[verify_rom.filenames.idOf("ParameterData/NC_player.str")]))

    print("=== POST-BUILD VERIFICATION SAMPLES ===")
    print("  04.iear[5][1]  :", repr(v_t5.entries[1].text))
    print("  04.iear[14][0] :", repr(v_t14.strings[0]))
    print("  31.iear[2][0]  :", repr(v_31_2.entries[0].text))
    print("  32.iear[16][0] :", repr(v_s16[0]))
    print("  OV2[0..5]      :", [x["text"] for x in v_ov2_strs[:6]])
    print("  NC_player[4000]:", repr(v_nc[4000][2]))
    print("Post-build verification PASSED!")


if __name__ == "__main__":
    main()
