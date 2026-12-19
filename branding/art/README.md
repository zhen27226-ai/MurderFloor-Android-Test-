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
