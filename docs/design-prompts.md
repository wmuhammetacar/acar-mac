# Acar: yeni tasarım için prompt seti

Bu dosyadaki prompt'ları bir görsel/tasarım yapay zekâsına (Midjourney, DALL·E, Ideogram, Figma AI, v0, Claude vb.) ver.
Prompt'lar İngilizce, çünkü bu araçlar İngilizceyle daha iyi sonuç veriyor. Açıklamalar Türkçe.

**Nasıl kullanılır**
1. Önce **0. Marka özeti**ni oku ve bir stil yönü seç (A, B veya C). Seçtiğin yönün paragrafını her prompt'un başına yapıştır.
2. Sırayla üret: logo → uygulama ikonu → renk paleti → arayüz ekranları → README görselleri.
3. Beğendiğin sonuçları bana getir (PNG/SVG + renk kodları). Renkleri `ui/tokens.css`'e, ekranları `ui/*.html`'e ben işlerim.

> Teknik kısıt: Arayüzdeki her renk `ui/tokens.css`'ten geliyor; sayfalara düz renk yazılırsa `tests/test_design_ratchet.py` hata veriyor.
> Bu yüzden ürettiğin tasarımın **sınırlı, adlandırılmış bir paleti** olsun (aşağıdaki 3. bölüm bunu üretiyor).

---

## 0. Marka özeti (her prompt'un başına ekle)

```text
BRAND BRIEF — "Acar"
Acar is a free, open-source voice assistant for macOS 26. The user holds Control+Option+Space, speaks one sentence,
and lets go; Acar arranges windows, finds files, reads the screen, answers questions, and runs background agents.
It also supports circling anything on screen and asking about it, dictation into any text field, a wake word,
and a meeting copilot. It runs fully on the user's Mac with on-device speech; privacy is a core value.
The name "Acar" is Turkish and means brave, bold, quick and capable. The product should feel:
fast, calm, trustworthy, quietly confident, native to macOS — never noisy, never "AI-hype" purple gradients.
Audience: Mac power users, developers, students, professionals; English and Turkish speakers.
Platform conventions: Apple Human Interface Guidelines, SF Pro typography, macOS 26 "Liquid Glass" materials,
rounded continuous corners, generous spacing, full light and dark mode support.
```

### Stil yönü (birini seç, özetin altına ekle)

**A: Sakin & yerel (önerilen)**
```text
STYLE DIRECTION A — Calm native: feels like a first-party Apple utility. Frosted glass surfaces, soft depth,
neutral graphite and white, a single confident accent color (deep electric blue or a warm amber), subtle motion,
SF Pro, lots of negative space. Reference mood: Apple Spotlight, Raycast, Arc browser's calm moments.
```

**B: Cesur & sıcak**
```text
STYLE DIRECTION B — Bold and warm: inspired by the meaning "brave". Deep charcoal base, a warm signature accent
(burnt orange / copper, around #FF6A2B), crisp geometric shapes, confident heavy headline weight, playful but precise
micro-illustrations. Reference mood: Linear, Teenage Engineering, modern Turkish graphic design.
```

**C: Teknik & minimal**
```text
STYLE DIRECTION C — Technical minimal: monochrome with one neon-mint accent (around #3DF5B0), thin 1px lines,
monospace details for numbers and shortcuts, grid-based layouts, terminal-inspired but friendly.
Reference mood: Vercel, Warp terminal, Nothing OS.
```

---

## 1. Logo / marka işareti

```text
[BRAND BRIEF + STYLE DIRECTION]

Design a logo system for "Acar".
Deliver:
1. A symbol (brand mark) that works alone at 16px and at 1024px. Concept ideas to explore — pick the strongest:
   - a sound wave that forms a forward-leaning "A" (speech becoming action),
   - a circle with a small gap and a forward arrow (the circling gesture + "go"),
   - an abstract spark / quick stroke suggesting bravery and speed,
   - a ring of short radial dashes that breathes (it matches the app's existing listening animation).
2. A wordmark "Acar" in a custom-tuned geometric sans (tight but readable kerning, slightly bold).
3. A horizontal lockup (symbol + wordmark) and a stacked lockup.
Rules: flat vector, no gradients in the master version, no text other than "Acar", no microphone clichés,
no robot faces, no brain icons, no sparkles emoji. Must read in one color (black on white and white on black).
Show: the mark on light, on dark, at 16/32/128px, plus the clear-space rule.
Output: clean presentation board, white background, vector style.
```

## 2. macOS uygulama ikonu

```text
[BRAND BRIEF + STYLE DIRECTION]

Design the macOS 26 app icon for "Acar" using the brand mark from the logo.
Requirements:
- Apple macOS 26 icon grid: rounded-square (squircle) shape, 1024×1024 master, content centered with standard padding.
- Layered "Liquid Glass" look: a background layer, a mid layer, and the symbol on top with soft depth and a light highlight.
- Must stay recognizable at 16×16 in the menu bar list and 32×32 in Finder.
- Provide light, dark, and tinted (monochrome) variants as macOS 26 supports.
- Also provide a separate menu-bar template icon: 18×18pt, single-color black glyph on transparent background, no squircle.
Avoid: microphones, chat bubbles, robots, text, rainbow gradients.
Output: the icon at 1024, 512, 128, 32, 16 side by side, on light and dark desktop backgrounds.
```

## 3. Renk paleti ve tasarım değişkenleri (tokens)

```text
[BRAND BRIEF + STYLE DIRECTION]

Create a complete color system for the Acar macOS app, in light and dark mode, as a design-token table.
Semantic tokens needed (give HEX and RGB for each, light and dark):
- fg (primary text), fg2 (secondary text), fg3 (tertiary text)
- bg (window background), card (raised surface), ctl (control fill), well (inset area), field (text input)
- line (hairline divider), sel (selection), track (switch/slider track), side (sidebar tint), pop (popover)
- accent (primary brand action), accent-hover, link
- ok-text (success), warn (warning), danger (destructive)
- glow (the listening halo around the voice indicator)
- key-top, key-bot, key-edge (keyboard keycap illustration)
Also the overlay palette (the floating answer box is ALWAYS dark, over any wallpaper): its own fg, fg2, card, line, accent.
Rules: all text pairs meet WCAG AA 4.5:1; the accent works on both light and dark; at most 1 brand accent plus
status colors (green/orange/red); a neutral gray ramp of about 12 steps.
Output: a swatch sheet with token names, HEX values, contrast ratios, and a small UI sample using them.
```

## 4. Arayüz ekranları

Her prompt'tan önce şunu da ekle:
```text
UI RULES: macOS 26 native app, SF Pro, 8pt spacing grid, continuous corner radii (12–20pt for panels, 8pt for controls),
Liquid Glass translucent materials, crisp 1px hairlines, real-looking content (no lorem ipsum), English UI copy,
show both light and dark mode unless the screen is marked "always dark". High-fidelity UI mockup, pixel-perfect.
```

### 4.1 Ana overlay: konuşma kutusu (her zaman koyu)
```text
Design Acar's main floating overlay, which appears near the top-center of the screen while the user holds
Control+Option+Space. ALWAYS DARK, translucent glass over a busy desktop wallpaper.
Show these states in one board, as a sequence:
1. Listening — a small pill with an animated voice indicator (a ring of short radial dashes that pulses with the voice),
   live transcript text appearing word by word: "Spotify on the left, Chrome on the right".
2. Thinking — the indicator turns into a calm orbiting motion; status text "Arranging windows…".
3. Done — a compact answer card: a check mark, "Done. Spotify is on the left, Chrome on the right.", and
   small actions: Undo, Copy.
4. Ask-first card — for risky actions: "Delete 3 files from Downloads?" with Allow / Don't buttons, Allow as primary.
5. Long answer — an expanded card with markdown: a heading, a short list, an inline code block, a source link row.
6. Minimized — the box shrinks to a small glowing circle docked at the top of the screen.
Width about 560pt expanded. The box must feel light, never block the user's work, and look premium.
```

### 4.2 Ekranı daire içine al ve sor
```text
Design the "circle it, ask about it" interaction for Acar. On a real-looking Mac screen (a photo in Preview),
the user draws a freehand circle around a plant with the mouse while holding the shortcut.
Show: the hand-drawn stroke (smooth, glowing accent color, slightly sketchy), the area inside gently highlighted,
everything else slightly dimmed, then the dark overlay answer card anchored next to the circle:
"This is a Monstera deliciosa. Water it when the top 2–3 cm of soil is dry."
Also show "Point at your screen": a pulsing accent dot and a short label pointing at the Night Shift toggle
in System Settings, with step "1 of 3" and Back / Next.
```

### 4.3 Ayarlar penceresi
```text
Design Acar's Settings window (macOS 26, light and dark). Sidebar on the left with icons + labels:
General, Intelligence, Voice & Sound, Box & Display, Dictation, Meeting Copilot, Routines, Account & Access, About.
Show the "Intelligence" page selected:
- AI client picker as cards: Claude, Codex, Devin, Pi, Local model — each with a status dot ("Signed in", "Set up").
- A segmented control: Cheapest / Balanced / Most capable, with one-line explanation under it.
- Model dropdown and a "How hard it thinks" slider.
Also show "Voice & Sound": shortcut recorder showing ⌃ ⌥ Space as keycaps, wake word switch ("Say 'Acar'"),
language picker (English, Türkçe, Deutsch, Español, Français, Italiano), voice feedback switch.
Grouped inset rows, switches on the right, small helper text in secondary color. Calm, spacious, native.
```

### 4.4 İlk kurulum (onboarding)
```text
Design Acar's first-run onboarding, 5 steps in a centered 720×520pt window (light and dark):
1. Welcome — large brand mark, "Your whole Mac, one sentence away.", one primary button "Get started".
2. Pick your AI — cards for Claude, Codex, Devin, Pi, Local model; "No API key needed — use your existing plan."
3. Permissions — a checklist with live status: Microphone, Speech Recognition, Accessibility, Screen Recording,
   Automation. Each row: icon, one-line reason in plain words, "Allow" button turning into a green check.
4. Try it — a big animated keycap illustration ⌃ ⌥ Space with "Hold these keys and say: Open Spotify".
5. Ready — "You're set." with 3 example sentences as tappable chips.
Progress dots at the bottom, Back/Continue. Friendly, confident, zero clutter.
```

### 4.5 Arka plan ajanları paneli (her zaman koyu)
```text
Design Acar's Background Agents panel, ALWAYS DARK, a floating glass panel about 420pt wide.
List of agent cards, each with: task title ("Turn these photos into one PDF"), live status
(Running / Waiting for you / Done / Failed), the current step ("Reading bestbuy.com"), elapsed time,
a thin progress line, and favicon chips for sources it used. The running card is expanded and shows its last 3 steps.
A "Done" card shows the produced file (PDF thumbnail) with Open and Show in Finder.
A "Waiting for you" card shows a question with two buttons.
Bottom: a text field "Give an agent a job…".
```

### 4.6 Toplantı asistanı (her zaman koyu)
```text
Design Acar's Meeting Copilot, ALWAYS DARK, a slim panel docked to the right edge of the screen during a video call.
Sections: live transcript with speaker labels, "Suggested answer" card highlighted with the accent color
(triggered by ⌘↩, show the keycap hint), "Notes" auto-summary with bullet points, and a "Brief" tab with meeting
background (attendees, goals). A small privacy line: "Audio stays on this Mac." Compact, readable at a glance.
```

### 4.7 Dikte (fn tuşu)
```text
Design Acar's dictation indicator: when the user holds the fn key, a tiny capsule appears just below the text cursor
in any app (show it inside a Mail compose window). Capsule: voice-level bars + "Listening". After release it morphs
into "Cleaning up…" then disappears while the cleaned text appears in the field. Minimal, 28pt tall, light and dark.
```

## 5. README ve tanıtım görselleri

### 5.1 README banner (2400×800)
```text
[BRAND BRIEF + STYLE DIRECTION]

Create a wide hero banner, 2400×800 px, for the GitHub README of "Acar".
Left: the Acar brand mark large, with a soft glow. Right: the wordmark "Acar" big and bold, under it the tagline
"Your whole Mac, one sentence away.", and under that three keycaps: "⌃ control", "⌥ option", "space".
Soft, light background with a very subtle gradient and grain. Must look good on GitHub's white and dark themes
(provide both variants). The ONLY text allowed: "Acar", the tagline, and the three keycap labels — spell them exactly.
```

### 5.2 Özellik görselleri (README GIF'lerinin yerine, 1600×1000)
Üç ayrı görsel üret. Sonra istersen bunları ekran kaydıyla GIF'e çeviririz.
```text
[BRAND BRIEF + STYLE DIRECTION]

Create a product marketing still, 1600×1000 px, showing a realistic macOS 26 desktop with Acar in action.
Scene: <SAHNE>.
Clean modern wallpaper, Acar's dark glass overlay visible at the top center with the spoken sentence as the live
transcript, a subtle motion trail showing what changed. No real company logos except generic app windows;
no human hands; crisp UI typography; text in the scene must be spelled exactly.
```
`<SAHNE>` yerine sırayla:
- `The user circled a plant in a photo; the answer card says "This is a Monstera deliciosa."`
- `Two windows snapping into place: a music app on the left half and a web browser on the right half; transcript "Spotify on the left, Chrome on the right."`
- `Three photos in a Finder window flowing into a single PDF file icon; an agent card says "Done. photos.pdf is ready."`

### 5.3 Sosyal medya / GitHub önizleme görseli (1280×640)
```text
[BRAND BRIEF + STYLE DIRECTION]

Create a GitHub social preview image, 1280×640 px: brand mark + "Acar" wordmark centered-left, tagline
"Your whole Mac, one sentence away." and a small line "Free · Open source · macOS 26". Right side: a cropped,
angled view of the dark overlay card. Keep important content inside the central safe area.
```

---

## Bana getireceklerin (kontrol listesi)

- [ ] Logo: SVG (sembol, yazı, yatay ve dikey kombinasyon)
- [ ] Uygulama ikonu: 1024 px PNG (açık, koyu, tek renk) ve menü çubuğu SVG'si
- [ ] Renk tablosu: tüm değişkenlerin (token) açık ve koyu HEX değerleri
- [ ] Arayüz ekranları: 4.1–4.7, PNG
- [ ] Banner, özellik görselleri, sosyal medya görseli: PNG

Bunları `docs/` altına koyarsan ikonu `ui/AppIcon.icns`'e çeviririm, renkleri `ui/tokens.css`'e işlerim, ekranları da `ui/*.html`'e uygularım.
