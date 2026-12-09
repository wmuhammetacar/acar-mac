# Acar brand files

| File | Use |
|---|---|
| `acar-mark.svg` | The symbol in Electric Blue `#0A5CFF`. The main logo. |
| `acar-mark-black.svg`, `acar-mark-white.svg`, `acar-mark-amber.svg` | One-colour versions for light, dark and alternate backgrounds. |
| `acar-lockup-horizontal.svg`, `acar-lockup-stacked.svg` (+ `-dark`) | Symbol + "Acar" wordmark. |
| `acar-app-icon.svg`, `acar-app-icon-dark.svg` | App icon masters (1024 canvas, macOS grid). PNG renders sit next to them. |

All files are plain SVG: drag one into Figma and it opens as editable vector layers.
The wordmark in the lockups is live text (Inter Extra Bold, free under the SIL Open Font License); outline it in Figma
(Flatten / Outline stroke) before sending it to print, so it looks the same on machines without that font.

The Figma source is the **Acar — Brand** file: `Logo/Mark`, `Logo/Lockup` and `App Icon` components, and the colour
system as variables (`Primitives`, `Color` with Light/Dark modes, `Overlay (always dark)`), each with its CSS name.

`ui/AppIcon.icns` is built from `acar-app-icon.svg`. To rebuild it after changing the SVG, render the SVG to a 1024 px PNG
(export from Figma, for example), then:

```bash
mkdir AppIcon.iconset
for s in 16 32 128 256 512; do sips -z $s $s icon1024.png --out AppIcon.iconset/icon_${s}x${s}.png; sips -z $((s*2)) $((s*2)) icon1024.png --out AppIcon.iconset/icon_${s}x${s}@2x.png; done
iconutil -c icns AppIcon.iconset -o ui/AppIcon.icns
```
