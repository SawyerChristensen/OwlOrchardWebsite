# Owl Orchard — owlorchard.com

Marketing and support site for Owl Orchard LLC, covering all five apps. The deployed site is
plain static HTML sharing one stylesheet — **no build step at deploy time, no dependencies, no
JavaScript required to read any page.**

```
wrangler.jsonc                          Cloudflare Workers static-assets config
tools/build.py                          Page generator (see "Editing" below)
tools/shots.py                          Picture generator: listing slides, app icons, link previews
tools/shots-src/                        The two pictures that exist nowhere but the App Store
public/
  index.html                            Home — studio intro + all five apps, most downloaded first
  hex-chess.html                        Hex Chess (owlorchard.com/hexchess redirects here)
  hexchess/invite.html                  A Hex Chess game's invite, served for every /hexchess/join/<code>
  hexchess/support.html                 Support — Hex Chess (its App Store Support URL, from 2.0)
  politica.html                         Politica: Congress Tracker
  prism.html                            Prism — Music Visualizer
  card-games-for-imessage.html          Card Games for iMessage (owlorchard.com/cardgamesforimessage redirects here)
  pocketpoker.html                      Pocket Poker (owlorchard.com/pocketpoker)
  pocketpoker/support.html              Support — Pocket Poker (its App Store Support URL)
  pocketpoker/privacy.html              Privacy — Pocket Poker (its App Store Privacy Policy URL)
  support.html                          Support + per-app FAQ
  privacy.html                          Index of all five privacy policies
  privacy-hex-chess.html                Privacy — Hex Chess
  privacy-politica.html                 Privacy — Politica
  privacy-prism.html                    Privacy — Prism
  privacy-card-games.html               Privacy — Card Games
  404.html                              Not found
  style.css                             Shared styles (light + dark, per-app accents)
  robots.txt, sitemap.xml, app-ads.txt   app-ads.txt: Google AdMob, for Poker's ads
  _redirects                            Old addresses (/about → the home page, Poker's → /pocketpoker, its privacy
                                        → /pocketpoker/privacy),
                                        /hexchess and /cardgamesforimessage → those apps' pages (/hexchess is Hex
                                        Chess 2.0's App Store Marketing URL), and /hexchess/join/* → the invite
                                        page, the address kept (a 200 rewrite)
  _headers                              The association file's Content-Type (application/json)
  .well-known/apple-app-site-association  Which app opens which links here: Hex Chess, /hexchess/join/*
                                        and /hexchess/game
  assets/
    owl.svg, owl-192.png                Site mark / favicon / apple-touch-icon
    *-icon.png                          App icons, 384px, from each app's 1024px Liquid Glass render
    manrope-latin.woff2                 The heading typeface
    hexchess-invite-card.jpg            A Hex Chess invite's link preview, 1200 × 630, drawn by
                                        scripts/invite-card.swift in the app's repository
    shots/<app>/<lang>/<n>-<width>.webp One file per App Store slide, two widths, English and German
    og/*.jpg                            Link previews, 1200 × 630: the studio's and one per app
```

## Editing

Every page duplicates the same header and footer, because a static site has no includes.
`tools/build.py` is the single source of truth for that chrome and for page content — edit it and
re-run:

```
python3 tools/build.py
```

It rewrites every file in `public/` except `style.css` and `assets/`. **Hand-editing the HTML
works too, but the next `build.py` run overwrites it** — so put real changes in the generator.
`style.css` is maintained by hand and is never touched by the generator.

The apps, their order, their store links and their slides are the `APPS` list at the top of
`build.py`. The order is by downloads (first-time downloads in App Store Connect's sales reports,
December 2025 to November 2026: Card Games, Hex Chess, Prism, Politica, then Pocket Poker, which
launched in November 2026 and carries a "New" tag). Store links are country-neutral
(`apps.apple.com/app/<slug>/id<id>`), so each visitor lands in their own storefront.

## Pictures

The slides on each app's page, the five app icons and the link previews are made from each app's
App Store listing graphics by `tools/shots.py` (it needs Pillow), which reads them from where each
app's collection folder keeps them:

```
python3 tools/shots.py            # every app, or name one: python3 tools/shots.py poker
python3 tools/build.py
```

Run it when a listing's slides change. `SLIDES` in `shots.py` names the source files per app and
language; each app's `shots` in `build.py` names how many slides there are, which languages, and
their alt text.

**German slides.** A slide that exists in German (Card Games, Hex Chess, Pocket Poker, and Prism's
title slide) carries `data-langs="de"`, and a small script in the page's head points it at the
German file when the browser's first-choice language is German, before the picture is fetched. It
goes by the browser's language (`navigator.languages`), not the visitor's address. Add `?lang=de`
to any address to see it. Another language is one more entry in `SLIDES` and its code in that
app's `langs`.

## Local preview

```
python3 -m http.server 8931 --directory public
```

Then open http://localhost:8931. Links use absolute paths (`/style.css`), so open it through a
server rather than double-clicking the files. `.claude/launch.json` runs the same command.

That server knows nothing of `_redirects` or the 404 page. `npx wrangler dev --port 8931` serves the
site as Cloudflare does: `/hexchess` redirects, `/hexchess/join/<code>` shows the invite page, and
addresses work without `.html`.

## Deploy (Cloudflare Workers — static assets)

Connected to this repo. Pushing to `main` deploys automatically.

- Build command: *(empty)*
- Deploy command: `npx wrangler deploy`

`wrangler.jsonc` serves `./public` with no server code and falls back to `public/404.html`.

## App links

Hex Chess's Share Code sends `https://owlorchard.com/hexchess/join/ABCDEF` (`GameLink` in the Chexx
repository), as Pocket Poker's invites go out on pocketpoker.app from its own server. Where Hex Chess
is installed, iOS hands the link straight to the app, which joins the game: the app's Associated
Domains entitlement (`applinks:owlorchard.com`) and `.well-known/apple-app-site-association` here,
which Apple's servers fetch (a change to it can take a day or two to reach phones). Everywhere else
the link lands on `hexchess/invite.html`, which reads the code out of the address by script and
offers the App Store. Another app's links go in as another entry in the association file
(`APPLE_APP_SITE_ASSOCIATION` in `tools/build.py`); an Android app's go in
`.well-known/assetlinks.json`.

A finished game's Share sends `https://owlorchard.com/hexchess/game?g=glinski&m=…` (`SharedGame` in
the Chexx repository): the whole game is in the link. The association file hands it to the app too,
which shows the game to step through. This site has no page for it: a Worker of the Chexx
repository's, `hexchess-share` (its route is `owlorchard.com/hexchess/game*`), stands in front of the
site for those addresses and answers a page whose link preview is the game's board, drawn from the
link. Anything else under that address it hands on to this site.

## Design notes

- **Palette.** Pages are neutral: white, or near-black (`#0a0a0c`) in dark mode, with ink
  (text-coloured) pill buttons. The brand colour is the logo's emerald (`#0f8a5c` light,
  `#45cf94` dark), used for links, eyebrows and the mark. Headings are Manrope; body text is the
  system face.
- **Per-app tints.** `style.css` defines `--accent`, `--tint-a` and `--tint-b` per app via
  `.t-cardgames`, `.t-hexchess`, `.t-prism`, `.t-politica`, `.t-poker`. Put the class on a section
  (or card) and its eyebrow, links, and background wash pick it up. Both light and dark values
  are defined.
- **Slides, not panoramas.** Each app page shows its App Store slides as separate pictures in a
  horizontally scrolling strip (`gallery()` in `build.py`, `.gallery` / `.shots` in `style.css`):
  scroll-snapped, full-bleed, lined up with the page's left edge, with rounded corners and a gap
  between slides. The joined panorama banners are gone, and with them the seams where slides that
  were never meant to touch met. Each card on the home page shows three of its app's slides (two for
  Prism, whose slides are landscape): `pick` in that app's `shots`.
- **App icons are the Liquid Glass renders**, 384px with transparent squircle corners and a
  baked-in bevel and shadow, so CSS adds no border, radius, or box-shadow of its own. All five are
  scaled from 1024px renders by `tools/shots.py` and fill their canvas alike. Card Games' render
  is paler than its icon on the store, so its icon is the store's artwork cut to the same shape.
- **The App Store badges are Apple's own**, loaded from Apple's marketing toolbox, never copied
  or redrawn.
- **The owl mark** in `assets/owl.svg` and inline in the page header is exact vector geometry
  read off the live shape layers in `Documents/OwlOrchard/owlOrchardLogo.psd`: two tangent rings
  (r=375, stroke 100, centres 750 apart), two eyebrow bars flush with the ring tops, and a
  200×200 square beak rotated 45°, on a 1600×1083.17 viewBox. Coordinates are the PSD's own less
  (200, 575), which puts the artwork's bounding box at the origin. The inline copy uses
  `currentColor` so it follows the theme. The geometry lives only in the `OWL` and `OWL_FILE`
  constants in `tools/build.py`; `assets/owl-192.png` is the apple-touch-icon, rendered from
  `assets/owl.svg` at 192px (see "Regenerating icons"). Hex Chess's pages name the app's flat
  icon for both instead (`assets/hexchess-flat-192.png`).
- **Progressive enhancement.** The only JavaScript is a scroll-reveal animation, the gallery's
  previous / next arrows, and the German slide swap. All three no-op without JS (the gallery still
  scrolls by touch, trackpad or keyboard), and the animation respects `prefers-reduced-motion`.

## Regenerating icons

`assets/owl-192.png` is just `assets/owl.svg` rasterised, so redo it whenever the mark changes:

```
python3 -c "import cairosvg; cairosvg.svg2png(url='public/assets/owl.svg', \
  write_to='public/assets/owl-192.png', output_width=192, output_height=192)"
```

`assets/hexchess-flat-192.png` is Hex Chess's favicon and apple-touch-icon: the app's icon, flat
and square to its corners (a phone rounds them itself), in place of the owl on Hex Chess's pages,
so that an invite's link in Messages has the app's icon beside it. It is
`~/HexChessCollection/flatIcon512.png` made smaller:

```
sips -s format png -z 192 192 ~/HexChessCollection/flatIcon512.png \
  --out public/assets/hexchess-flat-192.png
```

Another app gets the same by a `favicon` in its `APPS` entry (`FAVICON` in `tools/build.py`). The
page a finished Hex Chess game's link opens is not this site's: the Worker `hexchess-share`, in
the Chexx repository, answers `/hexchess/game*` in front of it and serves the same icon itself.

The five app icons come from `tools/shots.py`, which scales each app's 1024px Liquid Glass render
(`ICONS` in that file) to 384px. A new app's goes in the same way: export its icon from Icon
Composer at 1024px, name the file in `ICONS`, and re-run `tools/shots.py`.

`actool` can also render a `.icon` bundle (a Liquid Glass icon cannot be rendered by hand), and
the macOS target is the one that emits transparent rounded corners, but the largest it emits is
256px, smaller than the site now uses:

```
xcrun actool --app-icon <Name> --compile <outdir> --platform macosx \
  --minimum-deployment-target 26.0 --target-device mac \
  --output-partial-info-plist /tmp/p.plist <path>/<Name>.icon
iconutil -c iconset <outdir>/<Name>.icns -o <outdir>/set.iconset
# set.iconset/icon_128x128@2x.png — 256px, the largest actool emits
```

Pass absolute paths; `actool` caches a working directory via `ibtoold` and will silently write
somewhere else if you rely on `cd`.

## App Store Connect URLs

| App | Support URL | Marketing URL | Privacy Policy URL |
|---|---|---|---|
| Hex Chess | `/support.html#hex-chess` | `/hex-chess.html` | `/privacy-hex-chess.html` |
| Politica (set from 1.1) | `/support#politica` | `/politica` | `/privacy-politica` |
| Prism | `/support.html#prism` | `/prism.html` | `/privacy-prism.html` |
| Card Games | `/support.html#card-games` | `/card-games-for-imessage.html` | `/privacy-card-games.html` |
| Pocket Poker | `/pocketpoker/support.html` | `/pocketpoker.html` | `/pocketpoker/privacy.html` |

All relative to `https://owlorchard.com`.

## Open items

- **`support@owlorchard.com` must receive mail** before these URLs go into App Store Connect.
  Set up Cloudflare Email Routing to forward it.
- **The old GitHub Pages micro-sites are now superseded** — `hexchess-support`,
  `PoliticaSupport`, `PrismSupport`, `PocketPokerSupport`, `DeckedOutSupport`,
  `PoliticaPrivacyPolicy`, `PrismPrivacyPolicy`, `PocketPokerPrivacyPolicy`. Their content was
  carried over and expanded here. Point App Store Connect at this site, then archive them.
- **Privacy claims are per-app, deliberately.** Only the two iMessage apps claim "no networking
  code." Hex Chess (Firebase), Politica (government APIs), and Prism (ReccoBeats) each describe
  what actually leaves the device. If any app's behaviour changes, its policy must change too.
- **Hex Chess's page describes 2.0**, which was waiting for App Review on 12 December 2026 while
  the store still served 1.4.0. Its slides are 2.0's listing. Nothing to do once 2.0 is out.
- **Politica's page describes 1.1**, which was not yet on the App Store on 22 December 2026, while the
  store still served 1.0. Its slides are still 1.0's listing: re-run `tools/shots.py politica` when
  1.1's are ready.
- **Politica has no German slides**, and Prism only its title slide: the others have no words on
  them or were never localized. Those pages stay English for a German browser.
