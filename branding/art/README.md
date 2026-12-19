# MurderFloor art handoff

Put the two supplied images at these exact repository paths:

1. `branding/art/murderfloor_app_icon.png`
   - Square 1024 x 1024 PNG, RGB or RGBA.
   - Use the supplied red/black hexagonal biohazard emblem image.
   - Keep the emblem centered with breathing room for Android launcher masks.

2. `branding/art/murderfloor_splash.png`
   - Landscape 16:9 PNG, recommended 1920 x 1080 (1536 x 864 is also accepted).
   - Use the supplied quarantine-zone battle scene.
   - Keep important subjects away from the extreme edges; game title is overlaid separately.

Build behavior:
- The workflow copies the icon to the Godot project root and sets `application/config/icon`.
- The splash is copied to `res://assets/textures/murderfloor_splash.png`.
- The same splash is used as the full-screen Sector 07 main-menu background at `res://assets/textures/sector07_menu_backdrop.png`.
- Until the PNGs exist, the build remains able to use the old SVG icon fallback. The raster-art warning in the Actions log means the supplied PNG is still missing.
- Push both files to `main`; the existing push trigger runs the Android build automatically. You can also use Actions → Build Murder Floor Android APK → Run workflow.

After upload, verify these log steps:
- Install supplied raster branding assets: no Missing-art warning.
- Apply branded intro and combat HUD polish: splash path points to murderfloor_splash.png.
- Import project resources: no missing texture/import errors.
- Export Android APK: output file exists and is uploaded as MurderFloor-Android-APK.


## Exact filename casing

GitHub Actions runs on Linux and paths are case-sensitive. The only accepted icon filename is
`murderfloor_app_icon.png` (all lowercase). `Murderfloor_app_icon.png` is NOT accepted.

If the file currently has the capital M, rename it with:

```bash
git mv branding/art/Murderfloor_app_icon.png branding/art/icon-temp.png
git mv branding/art/icon-temp.png branding/art/murderfloor_app_icon.png
```

The temporary name makes a case-only rename register reliably on case-insensitive devices.

Before pushing, verify:

```bash
git ls-files branding/art/
```

Expected image paths (exact case):

- `branding/art/murderfloor_app_icon.png`
- `branding/art/murderfloor_splash.png`

## Image validation

The workflow checks the PNG signature, IHDR dimensions, and PNG color type before copying.
RGB (color type 2) and RGBA (color type 6) are accepted for the icon.
The splash accepts RGB or RGBA at exactly 1920x1080 or 1536x864.
No manual crop or alpha-channel removal is required. Keep the complete supplied composition.
