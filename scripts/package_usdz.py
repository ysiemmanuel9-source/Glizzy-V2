"""Create an Apple-compatible, 64-byte-aligned USDZ archive."""
import os
import struct
import sys
import zipfile


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(ROOT, "ThreeOneOSFive")
OUTPUT = os.path.join(ASSET_DIR, "glizzy_character.usdz")


def padding_for(offset, filename_length):
    base = offset + 30 + filename_length
    padding = (-base) % 64
    if padding < 4:
        padding += 64
    return struct.pack("<HH", 0xFFFF, padding - 4) + (b"\0" * (padding - 4))


files = [
    os.path.join(ASSET_DIR, "glizzy_character.usda"),
    *sorted(
        os.path.join(ASSET_DIR, "textures", name)
        for name in os.listdir(os.path.join(ASSET_DIR, "textures"))
        if name.lower().endswith((".png", ".jpg", ".jpeg", ".exr", ".avif"))
    ),
]

offset = 0
with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_STORED, allowZip64=False) as archive:
    for path in files:
        name = os.path.relpath(path, ASSET_DIR).replace(os.sep, "/")
        extra = padding_for(offset, len(name.encode("utf-8")))
        info = zipfile.ZipInfo(name)
        info.date_time = (1980, 1, 1, 0, 0, 0)
        info.compress_type = zipfile.ZIP_STORED
        info.extra = extra
        data = open(path, "rb").read()
        archive.writestr(info, data)
        offset += 30 + len(name.encode("utf-8")) + len(extra) + len(data)

print(f"USDZ_EXPORT {OUTPUT}")
