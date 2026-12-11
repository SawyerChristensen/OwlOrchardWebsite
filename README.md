# Owl Orchard — owlorchard.com

Marketing and support site for Owl Orchard LLC, covering all five apps. The deployed site is
plain static HTML sharing one stylesheet — **no build step at deploy time, no dependencies, no
JavaScript required to read any page.**

```
wrangler.jsonc                          Cloudflare Workers static-assets config
tools/build.py                          Page generator (see "Editing" below)
public/
  index.html                            Home — studio intro + all five apps
  hex-chess.html                        Hex Chess (owlorchard.com/hexchess redirects here)
  hexchess/invite.html                  A Hex Chess game's invite, served for every /hexchess/join/<code>
  hexchess/support.html                 Support — Hex Chess (its App Store Support URL, from 2.0)
  politica.html                         Politica: Congress Tracker
  prism.html                            Prism — Music Visualizer
  card-games-for-imessage.html          Card Games for iMessage
  pocketpoker.html                      Pocket Poker (owlorchard.com/pocketpoker)
  pocketpoker/support.html              Support — Pocket Poker (its App Store Support URL)
  pocketpoker/privacy.html              Privacy — Pocket Poker (its App Store Privacy Policy URL)
  about.html                            About the studio
  support.html                          Support + per-app FAQ
  privacy.html                          Index of all five privacy policies
  privacy-hex-chess.html                Privacy — Hex Chess
  privacy-politica.html                 Privacy — Politica
  privacy-prism.html                    Privacy — Prism
  privacy-card-games.html               Privacy — Card Games
  404.html                              Not found
  style.css                             Shared styles (light + dark, per-app accents)
  robots.txt, sitemap.xml, app-ads.txt   app-ads.txt: Google AdMob, for Poker's ads
  _redirects                            Old addresses (Poker's → /pocketpoker, its privacy → /pocketpoker/privacy),
                                        and /hexchess/join/* → the invite page, the address kept (a 200 rewrite)
  _headers                              The association file's Content-Type (application/json)
  .well-known/apple-app-site-association  Which app opens which links here: Hex Chess, /hexchess/join/*
                                        and /hexchess/game
  assets/
    owl.svg, owl-192.png                Site mark / favicon / apple-touch-icon
    *-icon.png                          App icons, 512px, from each project's asset catalog
    hexchess-invite-card.jpg            A Hex Chess invite's link preview, 1200 × 630, drawn by
                                        scripts/invite-card.swift in the app's repository
    pano/*.jpg                          Full App Store panorama banner per app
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
`style.css` and everything in `assets/` are maintained by hand and are never touched by the
generator.

## Local preview

```
python3 -m http.server 8931 --directory public
```

Then open http://localhost:8931. Links use absolute paths (`/style.css`), so open it through a
server rather than double-clicking the files. `.claude/launch.json` runs the same command.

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

- **Per-app accents.** `style.css` defines `--accent` per app via `.t-hexchess`, `.t-politica`,
  `.t-prism`, `.t-cardgames`, `.t-poker`. Put the class on a section (or card) and buttons,
  pills, rules, and hero tints pick it up. Both light and dark values are defined.
- **Panorama banners.** Each app page shows its full App Store panorama at a fixed height in a
  horizontally scrollable, full-bleed strip, rather than sliced screenshots. `pano/*.jpg` are
  1000px tall. The "scroll sideways" hint below each one is shown by script only when the
  banner actually overflows, so it never lies on a wide screen.
- **App icons are the Liquid Glass renders**, 256px with transparent squircle corners and a
  baked-in bevel and shadow — so CSS adds no border, radius, or box-shadow of its own. Prism and
  Poker came from the rendered PNGs in their collection folders; Hex Chess, Politica, and Card
  Games were rendered from their `.icon` bundles with `actool` (see "Regenerating icons").
- **The owl mark** in `assets/owl.svg` and inline in the page header is exact vector geometry
  read off the live shape layers in `Documents/OwlOrchard/owlOrchardLogo.psd`: two tangent rings
  (r=375, stroke 100, centres 750 apart), two eyebrow bars flush with the ring tops, and a
  200×200 square beak rotated 45°, on a 1600×1083.17 viewBox. Coordinates are the PSD's own less
  (200, 575), which puts the artwork's bounding box at the origin. The inline copy uses
  `currentColor` so it follows the theme. The geometry lives only in the `OWL` and `OWL_FILE`
  constants in `tools/build.py`; `assets/owl-192.png` is the apple-touch-icon, rendered from
  `assets/owl.svg` at 192px (see "Regenerating icons"). Hex Chess's pages name the app's flat
  icon for both instead (`assets/hexchess-flat-192.png`).
- **Progressive enhancement.** The only JavaScript is a scroll-reveal animation and the pano
  hint. Both no-op without JS, and both respect `prefers-reduced-motion`.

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

Liquid Glass icons cannot be rendered from a `.icon` bundle by hand — `actool` does it. The
macOS target is the one that emits transparent rounded corners:

```
xcrun actool --app-icon <Name> --compile <outdir> --platform macosx \
  --minimum-deployment-target 26.0 --target-device mac \
  --output-partial-info-plist /tmp/p.plist <path>/<Name>.icon
iconutil -c iconset <outdir>/<Name>.icns -o <outdir>/set.iconset
# use set.iconset/icon_128x128@2x.png — 256px, the largest actool emits
```

Pass absolute paths; `actool` caches a working directory via `ibtoold` and will silently write
somewhere else if you rely on `cd`. 256px is enough for every size the site displays (largest is
116px, so 2× is covered), but a 512px or 1024px export straight out of Icon Composer would be
better if you ever want one — drop it in `public/assets/<app>-icon.png` and nothing else changes.

## App Store Connect URLs

| App | Support URL | Marketing URL | Privacy Policy URL |
|---|---|---|---|
| Hex Chess | `/support.html#hex-chess` | `/hex-chess.html` | `/privacy-hex-chess.html` |
| Politica | `/support.html#politica` | `/politica.html` | `/privacy-politica.html` |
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
- **App Store developer name is "Sawyer Christensen", not "Owl Orchard LLC".** The site treats
  Owl Orchard as the studio and names Sawyer as the developer, which is accurate either way —
  but if the App Store listings should read "Owl Orchard LLC", that is an App Store Connect
  change, and the three non-LLC privacy policies should be reworded to match.
- **Privacy claims are per-app, deliberately.** Only the two iMessage apps claim "no networking
  code." Hex Chess (Firebase), Politica (government APIs), and Prism (ReccoBeats) each describe
  what actually leaves the device. If any app's behaviour changes, its policy must change too.
- **Poker for iMessage** is marked "Coming soon". Once it is live, add its App Store URL to
  `APPS` in `tools/build.py` and re-run the generator — the button, badge, and structured data
  all update from that one field.
