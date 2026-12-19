import pathlib, re, sys

root = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
lines = []
def add(title, body):
    lines.append("\n" + "=" * 24 + " " + title + " " + "=" * 24)
    lines.append(body)

project = root / "project.godot"
if project.exists():
    text = project.read_text(encoding="utf-8", errors="replace")
    add("PROJECT.GODOT", text[:30000])
scenes = sorted(root.rglob("*.tscn"))
add("SCENE INVENTORY", "\n".join(str(p.relative_to(root)) for p in scenes))
scripts = sorted(root.rglob("*.gd"))
add("SCRIPT INVENTORY", "\n".join(str(p.relative_to(root)) for p in scripts))
for p in scenes:
    rel = str(p.relative_to(root)).lower()
    if any(k in rel for k in ("menu", "main", "level", "world", "player", "hud", "ui")) or rel.startswith("scenes/characters/"):
        add("SCENE " + str(p.relative_to(root)), p.read_text(encoding="utf-8", errors="replace")[:16000])
for p in scripts:
    rel = str(p.relative_to(root)).lower()
    if any(k in rel for k in ("menu", "main", "player", "hud", "ui", "weapon", "game")) or rel.startswith("src/characters/") or rel.startswith("scenes/characters/"):
        add("SCRIPT " + str(p.relative_to(root)), p.read_text(encoding="utf-8", errors="replace")[:14000])
presets = root / "export_presets.cfg"
if presets.exists():
    add("EXPORT PRESETS", presets.read_text(encoding="utf-8", errors="replace")[:20000])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines), encoding="utf-8")
print(f"Project audit written: {out}; scenes={len(scenes)} scripts={len(scripts)}")
