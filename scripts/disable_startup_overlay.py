import pathlib, sys

root = pathlib.Path(sys.argv[1])
main = root / "src" / "main.gd"
source = main.read_text(encoding="utf-8")

call = "\t_show_doom_lockdown_splash()"
count = source.count(call)
if count:
    source = source.replace(call + "\n", "", 1)
    main.write_text(source, encoding="utf-8")
    print("Removed the full-screen startup overlay call; main menu now appears immediately.")
else:
    print("No startup overlay call found; main menu already starts directly.")

if "func load_main_menu():" not in source:
    raise SystemExit("Expected load_main_menu() was not found.")
if "func _ready():" not in source or "load_main_menu()" not in source:
    raise SystemExit("Main scene startup path could not be verified.")
