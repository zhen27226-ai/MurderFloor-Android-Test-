import pathlib, re, sys
root = pathlib.Path(sys.argv[1])

def edit(rel, fn):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    n = fn(s)
    if n != s:
        p.write_text(n, encoding="utf-8")
        print("Refined", rel)

def slot(s):
    if "DOOM LOCKDOWN compact equipment slot" in s:
        return s
    s = s.replace(
        "func _ready():\n\tlabel.text = text\n\ttexture_rect.texture = icon\n\tset_selected(selected)",
        """func _ready():
	# DOOM LOCKDOWN compact equipment slot
	custom_minimum_size = Vector2(78, 78)
	label.text = text
	label.add_theme_font_size_override("font_size", 12)
	label.add_theme_color_override("font_color", Color(0.88, 0.91, 0.87, 1))
	texture_rect.texture = icon
	texture_rect.custom_minimum_size = Vector2(48, 48)
	texture_rect.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	texture_rect.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	set_selected(selected)"""
    )
    start = s.find("func set_selected(")
    if start >= 0:
        s = s[:start] + """func set_selected(_selected:bool = true):
	selected = _selected
	var stylebox = StyleBoxFlat.new()
	stylebox.bg_color = Color(0.025, 0.045, 0.05, 0.88)
	stylebox.set_border_width_all(1)
	stylebox.border_color = Color(0.30, 0.38, 0.37, 0.9)
	stylebox.set_corner_radius_all(5)
	stylebox.content_margin_left = 5
	stylebox.content_margin_right = 5
	stylebox.content_margin_top = 5
	stylebox.content_margin_bottom = 5
	if selected:
		stylebox.bg_color = Color(0.12, 0.055, 0.05, 0.96)
		stylebox.border_color = Color(0.90, 0.24, 0.16, 1)
		stylebox.set_border_width_all(2)
		stylebox.shadow_color = Color(0.72, 0.12, 0.08, 0.35)
		stylebox.shadow_size = 8
	add_theme_stylebox_override("panel", stylebox)
"""
    return s

def quick(s):
    if "DOOM LOCKDOWN quick-slot spacing" in s:
        return s
    s = s.replace(
        "func _ready():",
        """func _ready():
	# DOOM LOCKDOWN quick-slot spacing
	hud_slots.add_theme_constant_override("separation", 8)
	"""
        .rstrip(),
        1
    )
    s = s.replace("show_for_duration(1.0)", "show_for_duration(1.6)")
    return s

edit("src/hud/hud_inventory_slot.gd", slot)
edit("src/hud/hud_quick_select.gd", quick)
print("Applied compact equipment strip styling")
