#!/usr/bin/env python3
"""Merge multiple Minecraft resourcepacks into a single pack for a fixed format."""
import argparse
import json
import shutil
import zipfile
from pathlib import Path

TARGET_FORMAT = 84

MERGE_HANDLERS = {
    "assets/minecraft/atlases/blocks.json": "sources",
    "assets/minecraft/atlases/items.json": "sources",
    "assets/minecraft/atlases/armor_trims.json": "sources",
    "assets/minecraft/items/structure_block.json": ("model", "entries"),
}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def parse_version(value):
    """Return a comparable tuple from a pack version value."""
    if isinstance(value, int):
        return (value, 0)
    if isinstance(value, list):
        major = value[0]
        minor = value[1] if len(value) > 1 else 0
        return (major, minor)
    return (0, 0)


def version_in_range(fmt: int, entry: dict) -> bool:
    """Check whether a single pack format integer is covered by an overlay entry."""
    target = (fmt, 0)

    # "formats" key: int, [int, int], or {min_inclusive, max_inclusive}
    formats = entry.get("formats")
    if formats is not None:
        if isinstance(formats, int):
            return target == parse_version(formats)
        if isinstance(formats, list):
            low = parse_version(formats[0])
            high = parse_version(formats[1]) if len(formats) > 1 else low
            return low <= target <= high
        if isinstance(formats, dict):
            low = parse_version(formats.get("min_inclusive", 0))
            high = parse_version(formats.get("max_inclusive", 0))
            return low <= target <= high

    # Fallback to min_format / max_format
    low = parse_version(entry.get("min_format", 0))
    high = parse_version(entry.get("max_format", 0))
    return low <= target <= high


def apply_overlay(overlay_dir: Path, target_assets: Path, merge_handlers: dict):
    """Copy overlay assets into target_assets, merging JSONs where configured."""
    if not overlay_dir.exists():
        return
    for src_file in overlay_dir.rglob("*"):
        if not src_file.is_file():
            continue
        rel = src_file.relative_to(overlay_dir).as_posix()
        dest_file = target_assets / rel

        handler = merge_handlers.get(rel)
        if handler == "sources":
            merged = merge_atlas(dest_file, src_file)
            write_json(dest_file, merged)
        elif isinstance(handler, tuple) and len(handler) == 2:
            merged = merge_nested_array(dest_file, src_file, handler[0], handler[1])
            write_json(dest_file, merged)
        else:
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dest_file)


def merge_atlas(dest_file: Path, src_file: Path):
    base = read_json(dest_file) if dest_file.exists() else {"sources": []}
    add = read_json(src_file)
    base["sources"] = base.get("sources", []) + add.get("sources", [])
    return base


def merge_nested_array(dest_file: Path, src_file: Path, key1: str, key2: str):
    base = read_json(dest_file) if dest_file.exists() else {}
    add = read_json(src_file)
    base[key1] = base.get(key1, {})
    base[key1][key2] = base[key1].get(key2, []) + add.get(key1, {}).get(key2, [])
    return base


def extract_pack(zip_path: Path, dest: Path):
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest)


def copy_pack_assets(pack_dir: Path, target_assets: Path, merge_handlers: dict):
    """Copy base assets and active overlays into target_assets."""
    base_assets = pack_dir / "assets"
    if base_assets.exists():
        apply_overlay(base_assets, target_assets, merge_handlers)

    pack_mcmeta = pack_dir / "pack.mcmeta"
    if not pack_mcmeta.exists():
        return

    mcmeta = read_json(pack_mcmeta)
    overlays = mcmeta.get("overlays", {}).get("entries", [])
    for entry in overlays:
        directory = entry.get("directory")
        if not directory:
            continue
        if not version_in_range(TARGET_FORMAT, entry):
            continue
        overlay_dir = pack_dir / directory / "assets"
        if overlay_dir.exists():
            apply_overlay(overlay_dir, target_assets, merge_handlers)


def main():
    parser = argparse.ArgumentParser(description="Merge Minecraft resourcepacks")
    parser.add_argument("output_zip", type=Path, help="Output combined resourcepack zip")
    parser.add_argument("pack_zips", nargs="+", type=Path, help="Input resourcepack zips")
    parser.add_argument("--work-dir", type=Path, default=Path("/tmp/merge_resourcepacks"))
    parser.add_argument("--pack-png-from", type=int, default=0, help="Index of zip to use for pack.png")
    args = parser.parse_args()

    work_dir = args.work_dir
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True)
    src_dir = work_dir / "src"
    out_dir = work_dir / "out"
    src_dir.mkdir()
    out_dir.mkdir()
    out_assets = out_dir / "assets"
    out_assets.mkdir()

    for i, zip_path in enumerate(args.pack_zips):
        pack_dest = src_dir / f"pack_{i}"
        extract_pack(zip_path, pack_dest)
        copy_pack_assets(pack_dest, out_assets, MERGE_HANDLERS)

    # pack.mcmeta
    pack_names = [z.stem for z in args.pack_zips]
    description = [
        {"text": f"Combined resourcepack for mine2026", "color": "gold"},
        {"text": f" - {', '.join(pack_names[:3])}", "color": "gray"},
    ]
    pack_mcmeta = {
        "pack": {
            "pack_format": TARGET_FORMAT,
            "supported_formats": [TARGET_FORMAT, TARGET_FORMAT],
            "description": description,
        }
    }
    (out_dir / "pack.mcmeta").write_text(json.dumps(pack_mcmeta, indent=2, ensure_ascii=False), encoding="utf-8")

    # pack.png
    png_source = src_dir / f"pack_{args.pack_png_from}" / "pack.png"
    if png_source.exists():
        shutil.copy2(png_source, out_dir / "pack.png")

    # Build zip
    if args.output_zip.exists():
        args.output_zip.unlink()
    with zipfile.ZipFile(args.output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in out_dir.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(out_dir))

    print(f"Created: {args.output_zip}")


if __name__ == "__main__":
    main()
