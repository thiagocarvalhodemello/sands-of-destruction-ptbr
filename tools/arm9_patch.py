"""ARM9 binary patches for full CP1252 / pt-BR accented character support."""

from typing import List, Tuple

ARM9_RAM_BASE = 0x02000000

# (ram_addr, orig_bytes_hex, patched_bytes_hex, description)
ARM9_PATCHES: List[Tuple[int, str, str, str]] = [
    (
        0x0203AB34,
        "2400008a",
        "240000ea",
        "Dialogue main loop: bypass Shift-JIS 2-byte branch (bhi -> b #0x203abcc)",
    ),
    (
        0x0203B1E4,
        "800056e3",
        "ff0056e3",
        "Format-B line/length counter: treat 0x81..0xFF as 1-byte (cmp r6, #0x80 -> #0xff)",
    ),
    (
        0x0203B3A0,
        "800054e3",
        "ff0054e3",
        "Format-B typewriter stepper: treat 0x81..0xFF as 1-byte (cmp r4, #0x80 -> #0xff)",
    ),
    (
        0x0203A894,
        "d000d6e1",
        "0000d6e5",
        "Dialogue {STR0} drawer: unsigned byte load (ldrsb r0,[r6] -> ldrb r0,[r6])",
    ),
    (
        0x0203B53C,
        "d000d9e1",
        "0000d9e5",
        "UI width measurer (0x0203b500): unsigned byte load (ldrsb r0,[sb] -> ldrb r0,[sb])",
    ),
    (
        0x0203B584,
        "d010d9e1",
        "0010d9e5",
        "UI width measurer (0x0203b500): unsigned byte load (ldrsb r1,[sb] -> ldrb r1,[sb])",
    ),
    (
        0x0203B5F4,
        "d100f9e1",
        "0100f9e5",
        "UI width measurer loop: unsigned byte load (ldrsb r0,[sb,#1]! -> ldrb r0,[sb,#1]!)",
    ),
    (
        0x02065484,
        "d000d4e1",
        "0000d4e5",
        "UI text drawer (0x02065458): unsigned byte load (ldrsb r0,[r4] -> ldrb r0,[r4])",
    ),
    (
        0x0206549C,
        "d000d4e1",
        "0000d4e5",
        "UI text drawer (0x02065458): unsigned byte load (ldrsb r0,[r4] -> ldrb r0,[r4])",
    ),
    (
        0x02065534,
        "d010d4e1",
        "0010d4e5",
        "UI text drawer (0x02065458): unsigned byte load (ldrsb r1,[r4] -> ldrb r1,[r4])",
    ),
    (
        0x0206555C,
        "d010d4e1",
        "0010d4e5",
        "UI text drawer (0x02065458): unsigned byte load (ldrsb r1,[r4] -> ldrb r1,[r4])",
    ),
    (
        0x02065578,
        "d100f4e1",
        "0100f4e5",
        "UI text drawer loop: unsigned byte load (ldrsb r0,[r4,#1]! -> ldrb r0,[r4,#1]!)",
    ),
    (
        0x020514C4,
        "1af8feeb",
        "23f8feeb",
        "Font loader 0x0205146c: call FontInitCP1252 (0x200f558) instead of FontInitSJIS",
    ),
]


def patch_arm9(arm9_bytes: bytes) -> bytes:
    """Apply all CP1252 / unsigned-char fixes to uncompressed ARM9 binary."""
    buf = bytearray(arm9_bytes)
    for ram_addr, orig_hex, new_hex, desc in ARM9_PATCHES:
        off = ram_addr - ARM9_RAM_BASE
        orig = bytes.fromhex(orig_hex)
        new = bytes.fromhex(new_hex)
        if len(orig) != 4 or len(new) != 4:
            raise ValueError(f"Invalid patch size at 0x{ram_addr:08x}")
        actual = bytes(buf[off : off + 4])
        if actual != orig:
            raise ValueError(
                f"ARM9 mismatch at 0x{ram_addr:08x} ({desc}): "
                f"expected {orig.hex()}, got {actual.hex()}"
            )
        buf[off : off + 4] = new
    return bytes(buf)


def verify_arm9_patched(arm9_bytes: bytes) -> None:
    """Verify all expected ARM9 patches are present in the built ROM."""
    for ram_addr, _, new_hex, desc in ARM9_PATCHES:
        off = ram_addr - ARM9_RAM_BASE
        expected = bytes.fromhex(new_hex)
        actual = arm9_bytes[off : off + 4]
        if actual != expected:
            raise AssertionError(
                f"ARM9 verification failed at 0x{ram_addr:08x} ({desc}): "
                f"expected {expected.hex()}, got {actual.hex()}"
            )
