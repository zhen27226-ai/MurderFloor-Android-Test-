import pathlib
import shutil
import subprocess
import sys

root = pathlib.Path(sys.argv[1]).resolve()
vector_root = root / "assets/textures/kenney_splatpack/Vector"
if not vector_root.exists():
    print("No Kenney vector folder; SVG conversion not required")
    raise SystemExit(0)

archive_root = root.parent / "_legacy_svg_source"
converted = []
for svg in sorted(vector_root.rglob("*.svg")):
    relative = svg.relative_to(root)
    png = svg.with_suffix(".png")
    result = subprocess.run(
        ["rsvg-convert", "--format", "png", "--output", str(png), str(svg)],
        capture_output=True, text=True
    )
    if result.returncode != 0 or not png.exists() or png.stat().st_size == 0:
        raise SystemExit("SVG conversion failed for " + str(relative) + "\n" + result.stderr)
    converted.append((relative.as_posix(), png.relative_to(root).as_posix()))
    archive = archive_root / relative
    archive.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(svg), str(archive))

# Point every Godot text resource at the rasterized equivalent.
text_extensions = {".gd", ".tscn", ".tres", ".godot", ".cfg", ".import", ".json", ".txt"}
updated = 0
for path in root.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in text_extensions:
        continue
    try:
        source = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    original = source
    for old, new in converted:
        source = source.replace(old, new)
    if source != original:
        path.write_text(source, encoding="utf-8")
        updated += 1

print(f"Converted {len(converted)} Kenney SVG files to PNG; updated {updated} Godot text resources.")
print(f"Original editable SVG sources preserved outside the Godot project at: {archive_root}")
