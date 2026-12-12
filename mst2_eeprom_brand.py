#!/usr/bin/env python3
"""
MIB2 STD (MST2) - change vehicle brand in M95512 EEPROM.

!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
!!!!! FREE FOR ALL BY LOLS11 !!!!!
!!!! https://linktr.ee/lols11 !!!!
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

Usage: mst2_eeprom_brand.py <in.bin> <out.bin> [vw|seat|skoda]
Writes <out.bin> and <out.hex> (same text format as the dump tool). Input file is never modified.
"""
import struct
import sys

COPIES = (0x0080, 0x9980, 0xF300)
BRAND_MASK = {"vw": 0x01, "seat": 0x04, "skoda": 0x08}


def crc32_mpeg2(data: bytes) -> int:
    crc = 0xFFFFFFFF
    for b in data:
        crc ^= b << 24
        for _ in range(8):
            crc = ((crc << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if crc & 0x80000000 else (crc << 1) & 0xFFFFFFFF
    return crc


def write_hex(path: str, img: bytes) -> None:
    with open(path, "w") as f:
        for off in range(0, len(img), 32):
            f.write("%04X: %s\n" % (off, " ".join("%02X" % b for b in img[off:off + 32])))


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    src, dst = sys.argv[1], sys.argv[2]
    brand = (sys.argv[3] if len(sys.argv) > 3 else "vw").lower()
    if brand not in BRAND_MASK:
        print("brand must be one of", list(BRAND_MASK))
        return 1

    img = bytearray(open(src, "rb").read())
    if len(img) != 0x10000:
        print("expected 64 KiB M95512 image, got", len(img))
        return 1

    # Validate all three copies before touching anything.
    ref = None
    for a in COPIES:
        data, crc = bytes(img[a:a + 4]), struct.unpack_from("<I", img, a + 4)[0]
        ok = crc32_mpeg2(data) == crc
        print("copy @0x%04X: data=%s crc=%08X %s" % (a, data.hex(" "), crc, "OK" if ok else "BAD"))
        if not ok:
            print("CRC mismatch - refusing to patch")
            return 2
        if ref is None:
            ref = data
        elif data != ref:
            print("copies differ - refusing to patch")
            return 2

    new = bytearray(ref)
    new[2] = BRAND_MASK[brand]
    new_crc = crc32_mpeg2(bytes(new))
    for a in COPIES:
        img[a:a + 4] = new
        struct.pack_into("<I", img, a + 4, new_crc)
        print("patched @0x%04X: %s crc=%08X" % (a, bytes(new).hex(" "), new_crc))

    open(dst, "wb").write(img)
    hex_path = dst[:-4] + ".hex" if dst.lower().endswith(".bin") else dst + ".hex"
    write_hex(hex_path, img)
    print("written:", dst, hex_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
