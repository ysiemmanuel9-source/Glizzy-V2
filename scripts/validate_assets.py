#!/usr/bin/env python3
"""Validate iOS asset catalogs before invoking Xcode."""
from pathlib import Path
import json
import struct
import sys
import zipfile


ROOT = Path("ThreeOneOSFive/Assets.xcassets")


def png_info(path: Path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("invalid PNG signature")
    length = struct.unpack(">I", data[8:12])[0]
    if data[12:16] != b"IHDR" or length < 13:
        raise ValueError("missing PNG IHDR")
    width, height, bit_depth, color_type, *_ = struct.unpack(">IIBBBBB", data[16:29])
    return width, height, bit_depth, color_type


errors = []
for png in ROOT.rglob("*.png"):
    try:
        width, height, bit_depth, _ = png_info(png)
        if width < 1 or height < 1:
            errors.append(f"{png}: invalid dimensions {width}x{height}")
        if bit_depth not in (8, 16):
            errors.append(f"{png}: unsupported bit depth {bit_depth}")
    except Exception as exc:
        errors.append(f"{png}: {exc}")

for appicon in ROOT.rglob("*.appiconset"):
    contents = appicon / "Contents.json"
    if not contents.is_file():
        errors.append(f"{appicon}: missing Contents.json")
        continue
    try:
        manifest = json.loads(contents.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{contents}: invalid JSON ({exc})")
        continue
    for image in manifest.get("images", []):
        filename = image.get("filename")
        if not filename:
            continue
        path = appicon / filename
        if not path.is_file():
            errors.append(f"{contents}: missing {filename}")
            continue
        try:
            width, height, bit_depth, color_type = png_info(path)
        except Exception as exc:
            errors.append(f"{path}: {exc}")
            continue
        if width != 1024 or height != 1024:
            errors.append(f"{path}: {width}x{height}; expected 1024x1024")
        # PNG color type 4/6 carries an alpha channel. App icons must be opaque.
        if color_type in (4, 6):
            errors.append(f"{path}: contains an alpha channel")
        if bit_depth not in (8, 16):
            errors.append(f"{path}: unsupported bit depth {bit_depth}")

model = Path("ThreeOneOSFive/glizzy_character.usdz")
if not model.is_file():
    errors.append(f"{model}: missing 3D model")
else:
    try:
        with zipfile.ZipFile(model) as archive:
            entries = archive.infolist()
            if not entries or entries[0].filename != "glizzy_character.usda":
                errors.append(f"{model}: first entry must be glizzy_character.usda")
            for entry in entries:
                data_offset = entry.header_offset + 30 + len(entry.filename.encode("utf-8")) + len(entry.extra)
                if data_offset % 64 != 0:
                    errors.append(f"{model}: {entry.filename} is not 64-byte aligned")
            archive.testzip()
    except Exception as exc:
        errors.append(f"{model}: invalid USDZ ({exc})")

if errors:
    print("Asset validation failed:", file=sys.stderr)
    print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
    raise SystemExit(1)

print("Asset validation passed: app icons and the aligned USDZ model are valid.")
