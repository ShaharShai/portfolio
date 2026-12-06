# Homepage Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace `index.html` with the m65 design from `docs/superpowers/specs/2026-12-06-portfolio-redesign-design.md`: a light and a dark theme, a "lights off" pull-cord, five works above the fold, a behind-the-scenes stepper, client works with filters, a case study, proof, About and a WhatsApp CTA.

**Architecture:** One static `index.html` with inline CSS and JS, the same pattern as `nadlan/` and `events/`. Theme colors are CSS variables on `:root`, overridden by `html.dark`. All media cards are `<button>` elements with `data-file` (local mp4) or `data-ig` (Instagram reel id), and one shared lightbox plays them. The visual reference is `website-redesign/mockups/m65-lights-blue.html` and its `-dark` twin.

**Tech Stack:** HTML, CSS, vanilla JS, Google Fonts (Heebo, JetBrains Mono, Frank Ruhl Libre), View Transitions API, Playwright (Python) for checks.

---

## File map

| File | Responsibility |
|---|---|
| `index.html` (rewrite) | The whole homepage: markup, styles, theme toggle, lightbox, filters, stepper |
| `assets/me-cutout.webp` (new) | Black-and-white cutout photo for the hero, from `mockups/img/h_noir_cut.png` |
| `assets/me.jpg` (new) | About photo, from `mockups/img/h_full.jpg`, 800px wide |
| `tests/check_home.py` (new) | Playwright check: structure, links, media paths, toggle, lightbox, both viewports |

The existing assets are referenced in place and not copied:
- `nadlan/assets/` (p-main, p-alma, p-losky, p-pov, p-reel-shauli, p-reel-wall, step-plot, step-render, step-film, 88-main.mp4, alma.mp4, losky.mp4, pov2006.mp4)
- `events/assets/` (p-shifra, p-dana, shifra-entrance.mp4, dana-clip.mp4)
- `assets/posters/` (reel2 Goldstar, reel3 Yuval & Mor, reel4 bubbles)

## Task 1: Check script (written first, expected to fail)

**Files:** Create `tests/check_home.py`

- [ ] Step 1. The script serves the repo folder with `http.server` on port 8765 and opens `/index.html` in Chromium at 1440x900 and at 375x812. It asserts:
  - The anchors exist: `#bts`, `#work`, `#case`, `#about`, `#contact`.
  - There are exactly 5 `.hero-works button` elements.
  - Every `img[src]` and every `[data-file]` returns HTTP 200.
  - There are no console errors.
  - Clicking `#cord`:
    - adds `dark` to `<html>`;
    - stores `localStorage.theme == "dark"`;
    - leaves `dark` in place after a reload.
  - Clicking the first hero card opens `#lb` with a `<video>`. `Escape` closes it, and the video is paused.
  - The filter buttons hide the other categories.
  - At 375px the document width is at most 375, so there is no horizontal scroll.
  - It saves 4 screenshots (light and dark × desktop and mobile) into `tests/shots/`.
- [ ] Step 2. Run `python tests/check_home.py`. It is expected to FAIL on the old page (no `#bts`).

## Task 2: Media

- [ ] Use Pillow to convert `h_noir_cut.png` to `assets/me-cutout.webp` (quality 85, alpha kept).
- [ ] Resize `h_full.jpg` to 800px wide and save it as `assets/me.jpg` (quality 82).

## Task 3: Markup and theme

**Files:** Rewrite `index.html`

- [ ] `<head>`:
  - meta tags and og tags, kept from the old page, with the title "שחר · יוצר סרטוני AI";
  - fonts;
  - an inline script that adds `dark` before the page paints, if `localStorage.theme === 'dark'`.
- [ ] Sections in spec order:
  1. nav
  2. hero (headline, cutout, box, bubble, handwriting, HUD, NIGHT SHIFT, stat, CTA, 5 cards)
  3. `#bts` player with 5 steps
  4. `#work` with filters and 3 categories
  5. `#case`
  6. proof
  7. `#about`
  8. `#contact`
  9. footer
- [ ] CSS variables for light and dark exactly as in the spec table. Components are restyled from the m65 CSS, without the mockup's override layers.
- [ ] Every English name inside Hebrew text is wrapped in `<bdi>`.

## Task 4: Behavior

- [ ] `#cord` is a `<button aria-pressed>`. On click it:
  - plays the pull animation;
  - plays the click sound (skipped under reduced motion);
  - runs the View Transitions circle from the click point (instant under reduced motion or when the API is unsupported);
  - writes the theme to `localStorage`.
- [ ] Lightbox: `openMedia(btn)` reads `data-file`, `data-poster`, `data-ig`, `data-title` and `data-tall`. `closeMedia()` empties the frame, which stops playback. It closes on Esc, on a backdrop click and on ✕.
- [ ] Filters: `.cats button[data-f]` toggles `hidden` on `.cat[data-cat]`. The value `all` shows everything.
- [ ] Stepper: `.st[data-i]` sets the screen image or note and the label "שלב N · …". Step 5 swaps the screen to the 88 main video.

## Task 5: Mobile (≤ 760px)

- [ ] Hero:
  - drops the absolute layout and flows in a column;
  - the cutout goes to 420px tall;
  - the bubble and handwriting get smaller;
  - the stat and CTA are inline;
  - the cards become a horizontal scroll-snap strip.
- [ ] The nav hides the anchor pill. The cord moves to `left:150px`.
- [ ] The rows, the case study, About and proof become 1–2 columns. The stepper scrolls horizontally.

## Task 6: Verify and commit

- [ ] Run `python tests/check_home.py` and expect PASS. Look at the 4 screenshots.
- [ ] Commit `index.html`, `assets/me-cutout.webp`, `assets/me.jpg` and `tests/check_home.py`. Do not commit `tests/shots/`; add it to `.gitignore`.
