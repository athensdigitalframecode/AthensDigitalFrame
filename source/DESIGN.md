# Athens Digital Frame: DESIGN.md (editorial system, 2026-11)

Dark, editorial, restrained, in the original black / cream / gold brand. **The sections "Dark studio system", "Hero cube", "Page order", "Case studies" below are current; where older lines disagree, they win.** (Earlier rules and the old generator are in git history, before commit "Remove unused legacy files".)
Every visual decision needs a purpose. No generic SaaS look: no gradient hero, no pills, no glass panels (header blur only), no icon cards, no floating decoration.

## Brand sources (checked, not approximated)
- Logo: the white "df" ligature with a small gold corner, on black (`favicon-192.png` / `apple-touch-icon.png`, and the 120x100 PNG embedded in the old home page). The original WhatsApp JPEG is not in the repo, so `assets/df-mark.png` (145x121, transparent) was extracted from the 192px icon with its own colours (white `#F4F4F6`, gold wedge). It is always shown on black: header, footer and mobile menu are black, so only this one variation is needed. Never redraw or recolour it.
- Colours from the original DESIGN.md and the logo: black `#0B0B0B`, cream `#F5F1E8`, gold `#C9A96E` (light `#D9BE86`, soft `#E6CF9F`). Wordmark font Marcellus.
- The gold Parthenon arch (formerly `legacy/frame.svg.txt`, now only in git history) was removed from the hero (decoration with no information). Do not reintroduce it.

## Tokens (all in `editorial/site.css` :root)
- Brand name in the header/footer lockup: Marcellus 400, 15px, letter-spacing .18em, uppercase (Sora was tried on 2026-11-12 and reverted at the owner's request). Brand: `--black`, `--cream`, `--gold`, `--gold-lt`, `--gold-soft`. Derived: `--gold-deep #7A5F22` (gold for small text on cream, 5.3:1 on cream, 4.8:1 on paper), `--paper #ECE4D3`, `--muted #5C584D`, hairlines `--line` and `--line-gold`. Error `#9B2D20`. Do not add colours.
- Rhythm: all surfaces are graphite (`--s0..--s4`); cream is text only. Sections alternate `sec paper` / `sec`, `sec dark` for process and contact.
- Gold is selective: primary CTA (solid gold, black text), eyebrow rules and small labels, numerals, crop marks, cube edges, price notes, hover states. Headings stay cream; only the one italic emphasis word goes gold (`--gold-lt`).
- Type: headlines Noto Serif Display 500 (italic 400 for emphasis), body Manrope 400-700, wordmark Marcellus. All self-hosted in `/fonts`. Scale `--fs-0..4` (clamp).
- Spacing 4/8/12/16/24/32/48/72/112, container 1200px + `--pad`, radius 2px, hairline borders.
- Breakpoints: 560, 760, 900, 1000, 1040 (desktop nav).

## Frame motif
`.fr` = offset gold outline + four gold crop-mark corners around images and device mockups. Use it for project previews, not for text cards.

## Components
Buttons: Editorial Ink V3 (2026-11-23), see Controls below. Tags `.tag2` (`req` filled = mandatory, `opt` dashed = optional). Rows `.row` for prices. Details/summary FAQ. Tabs with arrow-key support for the process. Index lists `.caps` (services, case components) instead of cards.

## Motion
Fade/lift on reveal (`.rv`), image clip reveal, section ruler draws in from the left on first reveal, project previews open from the centre and settle from 1.06, crop marks close in 6px on hover/focus of a framed link, cross-document View Transitions (pages cross-fade, a project preview morphs into its case study), FAQ height ease, footer link hairline, pricing row lit across the three plans, footer wordmark sign-off, process line and steps follow the scroll (brief 5.4), hero entrance (one staggered rise on load), the cube (see below), nav dock (desktop header links swell up to 1.2x and lift by distance from the cursor, text only, no icons), project preview tilt (home Selected Work previews tilt toward the mouse, max 6°, ease back on leave). Dock and tilt are mouse only (`site.js`). Everything off under `prefers-reduced-motion`. No parallax, no scroll hijack, no custom cursor.

## Content rules
- Prices (do not change without the owner): website 300 EUR (up to 3 pages), hosting+domain 50 EUR/year (required), maintenance 20 EUR/month (optional), e-shop setup 200-300 EUR, subscription 30-50 EUR/month with 12-month minimum, first-year e-shop 560-900 EUR, Skroutz 150, BOX NOW 120, referral 50 EUR or 2 months free (friend 10% off). No VAT.
- Never invent clients, reviews, results, founders or history. Olivane, Arclines and ENUMA ELISH (`/enuma/`) are labelled self-initiated fictional concepts. The ENUMA demo keeps its bag in localStorage and loads Google Fonts; the privacy page says so.
- The contact form has no backend: it hands a prepared message to WhatsApp or the mail app and says so.
- Legal: `privacy.html` (EL/EN, `Page.build_privacy()`) describes what the site actually does (no cookies, form stores nothing, no analytics, Google Fonts on the two demos). If the code changes any of that, change the text in the same commit. Terms do not exist yet: the footer shows a marked "coming soon" placeholder, not a link.
- Every page exists in Greek (root) and English (`/en/`), both generated; keep copy in sync via `t(el, en)`.

## Atmosphere layer (added after the arc was removed)
The gold arc behind the hero was removed: it was decoration with no information. Depth now comes from light and material, all in `site.css` under "atmosphere":
- **One key light.** Dark surfaces get a warm gold light from above-right (`.dark::before`); the hero light sits behind the mockups, breathes (16s opacity), and drifts a few px with the pointer (desktop, motion allowed, transform only).
- **Grain.** A fine SVG noise (data URI, `--grain-l` on dark, `--grain-d` on light, 3.5-6% opacity) removes the flat digital fill.
- **Structure, not ornament.** Four hairline column rules in the hero follow the layout grid and fade out downward; hidden under 700px.
- **Grounded objects.** The hero mockups stand on a thin gold floor line with a soft pool of light.
- **Seams.** Hero ends with a gold hairline and inner shade; cream/paper sections get a faint top light instead of a flat fill.
- **Small details.** Gold text selection, glass header after scroll with a gold reading-progress hairline, one light sweep on the gold button hover.
All motion is compositor-only and disabled under `prefers-reduced-motion`.


## Dark studio system (supersedes the cream/black alternation)
The whole site is now dark. Cream is text only, never a surface.
- **Surfaces:** layered graphite tokens `--s0` (deepest: hero, process, contact, footer) to `--s4`. Sections alternate `--s1`/`--s2`; each gets a faint top edge light, one warm gold radial and one cool graphite radial (alternating left/right), and fine grain. No flat fills.
- **Geometry:** every section opens with a hairline ruler with five registration ticks (the frame motif, rectilinear, no arcs); the hero keeps four column rules. Frame outlines and crop marks stay on project previews, which are lit from behind.
- **Text:** body `--cream`, secondary `--muted` (cream 68%), small accents `--gold` (7:1+ on all surfaces), italic headline word `--gold-lt`. Errors `--err` (#F29A8A).
- **Controls:** rectilinear, 2px radius, like the frame (`--pill` is now 2px; the name is kept so one token still drives buttons, tabs, chips, radios, language switch). Buttons follow **Editorial Ink V3**: primary `.btn.gold` = solid gold label + a separate arrow rail (56px, 44px in the header) with a hairline ink divider and a clipped top-right corner; on hover only the rail inverts to ink with a gold outline and the arrow tilts up-right (~4px), the label stays still; pressed is a tonal shift, never a scale. Secondary `.btn` = frameless label + arrow on a hairline rule whose gold segment extends on hover. Tertiary `.btn.tl` = small caps link, rule revealed on hover. Arrows are the inline SVGs `ARROW` / `ARROW_X` (external) in build.py. On phones button rows stack full width. Filters, tabs, nav and the cube controls keep their own styles. No pills, no circles.
- **Navigation:** glass bar (the only blur on the site); centred plain-text nav with scroll-spy (active link turns gold with a dot); mobile sheet with display links and a gold corner light.
- **Forms/cards:** flat graphite (`--s2`) with a hairline border and 2px radius, no glass, no drop shadow; inputs are dark wells with a gold focus ring.
- Changed 2026-11-11 on the owner's decision, following the master brief's "avoid" list (rounded cards, glassmorphism, gradients).
Tokens live in `:root`; the dark system block is at the end of `site.css`.

## Hero cube (2026-11, brief section 4)
The hero's right column is the brand cube; the device mock-ups moved out of the hero (the projects section still shows them).
- **What it is:** six faces = six services (Discover, Design, Develop, E-commerce, Visibility, Support; Greek titles on the Greek site). Data and copy live in `SERVICES` in `build.py`; `Page.cube()` emits the markup.
- **Logo:** `assets/df-logo-1024.jpg` (owner's original, unmodified) on a black plate on the front face. At rest the plate is up; on interaction it recedes and DISCOVER shows. Six faces, never a seventh.
- **Look:** graphite faces, gold bevelled edges, crop marks in every corner, one warm key light from above right (same light as the hero). No glow, no particles.
- **Behaviour (`editorial/cube.js`):** on page open (one timeline, plays once, about 1.9 s to the lock) the cube assembles as a "dimensional fold": the six faces hang apart, half-clear, while a tesseract (4D hypercube) wireframe in brand gold turns around them; opposite faces come in as pairs on curved paths, flip the last 90° just before contact and lock with a small magnetic snap and recoil (top and bottom, then the sides, then front and back); each lock sends one faint ring out in the plane of the face; the cage flattens onto the cube's twelve edges and fades, one rim light crosses the finished cube and a gold light pool fades in under it. The view starts slightly further back and turned and eases to rest. The assembled cube is unchanged. The hero headline rises right after page load and never waits for the cube; CSS cube: the same fold without cage, rings and rim light; weak phones: no cage or rings. `?fold=slow` plays it at quarter speed, `?cage=0` hides the cage (inspection only); then the logo plate pops in (0.75 s) and holds 1.5 s, then the logo fades and the cube turns to the next service every 3 s (01 → 06, then 01 again), orbiting slowly (6°/s, WebGL and CSS, not on weak phones) so it never stops between faces; the orbit eases out on hover, focus, drag or a pinned service. Hover or keyboard focus pauses it on the face in front; leaving resumes. Drag (mouse/touch, inertia, snaps to the nearest face) or a click pins a face; it resumes when the pointer leaves. A service picked from the list stays until "Reset view" (Επαναφορά) or Esc. It also pauses off screen and in background tabs. Automatic changes are not announced to screen readers; user choices are. Reduced motion: no intro, no cycle, no tweens. At rest after the intro the logo drifts a few degrees; with a mouse over the cube it leans a few degrees toward it and a soft gloss follows the cursor across the faces (WebGL only). Weak phones (coarse pointer, ≤4 GB or ≤4 cores) skip the pool and the drift. On phones the intro waits until the cube is on screen.
- **Docked navigation cube** (`navcube()` in build.py, end of cube.js): on screens ≥1440 px with a mouse (narrower, it would cover the right edge of the content), once the hero has scrolled away, an 88 px CSS cube sits bottom-right. Faces: Services, Olivane, Arclines, Process, Pricing, Contact, placed on a path of neighbours so each step down the page is a quarter turn. It turns to the section being read (no scroll hijack), a click on a face goes there, and the two concept faces grow their image to the full window and open the demo. Hidden from assistive tech: the header menu is the real navigation. The intro waits while the tab is hidden. Touch drag is horizontal only so the page still scrolls. The two project faces are shared by four concepts (Olivane/ENUMA ELISH on one, Arclines/Last Train on the other); the concept being read is the one shown, so the cube turns once per project as you scroll.
- **Living logo:** in WebGL one soft reflection crosses the mark every 11–17 s (about 1.4 s long) over a faint, steady gold halo; all light is masked by the logo's own luminance, so shape and colours stay the original's. The canvas is redrawn (~30 fps) only while something moves (the sweep, the cursor light settling, a turn); otherwise it draws once and stops. CSS cube: the same sweep via a luminance mask, every 14 s. Static under reduced motion.
- **Surface (WebGL only):** the dark faces carry a fine brushed-metal grain baked into the atlas (steady under mipmaps) and pick up a faint gold sheen as they turn away; a bevel that turns into the key light flashes a thin gold glint, so the orbit makes the glint travel from edge to edge. When the tour or a pick settles on a face, one light crosses its title and a gold hairline draws in under it from the left (like the section rulers), then both fade (1.4 s). The CSS cube and the logo plate stay as they are.
- **Rendering:** `editorial/cube-gl.js` (raw WebGL, no library) when available; otherwise the CSS 3D cube in `site.css` (`.cb-*`). The WebGL faces are painted from the DOM faces, so there is one source of text. `?nogl` forces CSS, `?selftest` checks the face targets.
- **Accessibility:** the 3D object is `aria-hidden`; the list of six buttons and the description (`aria-live`) are the real content. Without JS the cube is hidden and all six descriptions are listed. Reduced motion: no tour, no tweens.
- Sizes are tied to `--cs` (viewport-height aware) so the hero still fits the first screen.

## Page order and heading scale (2026-11, brief 8.1)
Home follows the client's journey: hero (cube) -> 01 Why us (short positioning; not "Studio", which 06 About uses in Greek) -> 02 Services (six capabilities) -> 03 Projects -> 04 Process -> 05 Pricing (the only place with prices: three packages compared row by row) -> 06 About (philosophy, the five points, base/languages) -> 07 FAQ (group filter) -> 08 Contact. The header nav uses the same order. Section backgrounds alternate `sec paper` / `sec`, with `sec dark` for Process and Contact.
`.h2` is `clamp(28px, min(3vw + 14px, 6.4vh), 64px)`: editorial scale on wide screens, and the vh cap keeps it below the hero `h1`, which is itself capped by viewport height.

## Case studies (2026-11, brief section 6)
`work/<key>.html` and `en/work/<key>.html`, generated by `Page.build_case()` from `CASES` in `build.py`. One template for every project: hero (concept chip, sector, name, lead, View live) -> framed preview -> 01 Brief (+ facts) -> 02 Direction (real palette and fonts from the demo, optional image strip) -> 03 Components -> 04 Phone, motion, what is sample -> 05 free-demo CTA and link to the next concept.
It reuses `.phero`, `.about`, `.facts`, `.caps`, `.pv`; only `.cs-pv`, `.sw` (swatches) and `.stages` are new.
Rules: every statement must be checkable in the demo's code; no metrics, awards, clients or testimonials; the concept chip and the "Client: none; fictional company" row stay until a real project replaces them.  `sitemap.xml` is generated by `build.py` from the same page list.
