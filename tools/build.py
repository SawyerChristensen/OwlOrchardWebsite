#!/usr/bin/env python3
"""Generate owlorchard.com.

Emits plain static HTML into public/. The deployed site has no build step; this exists
only so the shared header, footer, and page chrome stay identical across every page.
Run it from anywhere:  python3 tools/build.py

It rewrites every .html file in public/ plus robots.txt, sitemap.xml, app-ads.txt, _redirects,
_headers, .well-known/apple-app-site-association, and assets/owl.svg.
It never touches public/style.css or the images in public/assets/."""

import json, os, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "public"
SITE = "https://owlorchard.com"
EMAIL = "support@owlorchard.com"
GH = "https://github.com/SawyerChristensen"

# Exact geometry from the vector original, Documents/OwlOrchard/owlOrchardLogo.psd
# (live Photoshop shape layers, read straight off their vector masks): two tangent rings
# (r=375, stroke 100, centres 750 apart), two eyebrow bars flush with the ring tops, and
# a downward-pointing triangular beak (apex at 800,730; 200-wide base flush with the ring
# bottoms at y=850). PSD coordinates less (200, 575), which puts the artwork's own bounding
# box at the origin. Uses currentColor so it inherits the theme.
OWL = (
    '<svg viewBox="0 0 1600 850" aria-hidden="true" focusable="false">'
    '<g fill="currentColor">'
    '<rect width="425" height="100"/>'
    '<rect x="1175" width="425" height="100"/>'
    '<path d="M800 730 900 850 700 850Z"/>'
    '</g>'
    '<g fill="none" stroke="currentColor" stroke-width="100">'
    '<circle cx="425" cy="425" r="375"/>'
    '<circle cx="1175" cy="425" r="375"/>'
    '</g>'
    "</svg>"
)

# ---------------------------------------------------------------- app catalog

# The App Store, with no country in the address: Apple sends each visitor to their own storefront.
STORE = "https://apps.apple.com/app/"
DEVELOPER = "https://apps.apple.com/developer/owl-orchard-llc/id1803902058"

# The most popular app first: all-time App Store downloads, counted from the sales reports on
# 12 December 2026 (Card Games far ahead; then Hex Chess, Prism, Politica; Pocket Poker, a month old,
# last). Every list of the apps follows this order: the home page, the footer, the sitemap.
#
# `shots` is the app's App Store listing, as tools/shots.py cut it into public/assets/shots/<key>/:
#   size   one slide, in the larger of its two files (720 px wide; 1600 for a Mac app's)
#   alts   what each slide shows, in the store's order: one per slide
#   langs  the other languages there are slides in, and how many of the slides each has
#   pick   the three slides on the app's card on the home page
#   wide   a Mac app: landscape slides
APPS = [
    dict(
        key="cardgames", slug="card-games-for-imessage.html", theme="t-cardgames",
        name="Card Games for iMessage", short="Card Games",
        tagline="Gin Rummy, Crazy 8s and Golf, played right in your conversations.",
        icon="/assets/cardgames-icon.png",
        sub="iMessage app", platforms="iPhone &middot; iPad &middot; Messages", badge="ios",
        store=STORE + "card-games-for-imessage/id6757935828",
        blurb="Three classic card games, played a turn at a time inside your text threads and group "
              "chats. No accounts and no lobby: a game is just another message.",
        privacy="/privacy-card-games.html",
        meta_desc="Gin Rummy, Crazy 8s, and Golf played turn by turn inside your iMessage threads. "
                  "Free, no ads, no accounts, no tracking.",
        category="GameApplication", os="iOS 17.0 or later",
        shots=dict(size=(720, 1558), langs={"de": 6}, pick=(1, 2, 3), alts=[
            "Play cards in iMessage!",
            "Crazy 8s, Gin Rummy and Golf",
            "Simply text a game: a game of Gin Rummy sent in a Messages conversation",
            "Customize your deck: a choice of card backs",
            "One on one or a group chat: from texts to tournaments",
            "A winning hand of Gin Rummy",
        ]),
    ),
    dict(
        key="hexchess", slug="hex-chess.html", theme="t-hexchess",
        name="Hex Chess", short="Hex Chess",
        tagline="Chess on 91 hexagons. Same pieces, new board.",
        icon="/assets/hexchess-icon.png",
        favicon="/assets/hexchess-flat-192.png",
        sub="iPhone, iPad &amp; Mac", platforms="iPhone &middot; iPad &middot; Mac", badge="ios",
        store=STORE + "hex-chess/id6743667749",
        blurb="Gli&#324;ski&rsquo;s hexagonal chess. Rated online games, a computer opponent with four "
              "difficulties, a daily checkmate puzzle, and games with friends by invite link, "
              "Bluetooth, SharePlay or iMessage.",
        privacy="/privacy-hex-chess.html",
        support="/hexchess/support.html",
        updated="December 11, 2026",
        meta_desc="Hex Chess brings Gli&#324;ski&rsquo;s hexagonal chess to iPhone, iPad and Mac: rated "
                  "online games, a computer opponent, a daily puzzle, and games with friends. Free.",
        category="GameApplication", os="iOS 17.0 or later",
        shots=dict(size=(720, 1561), langs={"de": 5}, pick=(1, 2, 4), alts=[
            "Hex Chess. Chess 2: The Sequel! The main menu on an iPhone",
            "Same game, new board: a game under way on the hexagonal board",
            "Unlock achievements: a profile with an Elo rating and its achievements",
            "A new puzzle every day: White to move, mate in two",
            "Learn to play in minutes: how the rook moves on hexagons",
        ]),
    ),
    dict(
        key="prism", slug="prism.html", theme="t-prism",
        name="Prism: Music Visualizer", short="Prism",
        tagline="Whatever your Mac is playing, turned into light.",
        icon="/assets/prism-icon.png",
        sub="Mac", platforms="Mac", badge="mac",
        store=STORE + "prism-music-visualizer/id6798428433?mt=12",
        blurb="Turns whatever is playing on your Mac into real-time MilkDrop visuals, with more than "
              "7,500 presets, beat-synced album art, and a matching screen saver.",
        privacy="/privacy-prism.html",
        updated="November 30, 2026",
        meta_desc="Prism renders classic Milkdrop visuals live from any audio playing on your Mac — "
                  "7,500+ .milk presets, beat-synced album art, plus a matching screen saver. Free.",
        category="MobileApplication", os="macOS 26.0 or later",
        shots=dict(size=(1600, 1000), wide=True, langs={"de": 1}, pick=(1, 3), alts=[
            "Prism, music visualizer: 7,500+ presets",
            "A preset in Prism: blue waves rolling across a red field",
            "A preset in Prism: a pink and yellow kaleidoscope",
            "A preset in Prism: rings of white light",
        ]),
    ),
    dict(
        key="politica", slug="politica.html", theme="t-politica",
        name="Politica: Congress Tracker", short="Politica",
        tagline="Your representatives, their votes, and who funds them.",
        icon="/assets/politica-icon.png",
        sub="iPhone &amp; iPad", platforms="iPhone &middot; iPad", badge="ios",
        store=STORE + "politica-congress-tracker/id6786447664",
        blurb="Follow the U.S. Congress: who represents you, how often they vote your way, what is "
              "coming to the floor, and the money behind their campaigns.",
        privacy="/privacy-politica.html",
        updated="December 22, 2026",
        meta_desc="Politica tracks the U.S. Congress on your iPhone: see how often your representatives "
                  "vote your way, what is coming to the floor, and who funds them. Free.",
        category="MobileApplication", os="iOS 18.0 or later",
        shots=dict(size=(720, 1558), pick=(1, 2, 3), alts=[
            "See bills in Congress: the feed of recent bills",
            "Discover district maps: every congressional district on a map",
            "Meet your representatives: two senators and a House member",
            "Track their votes: a representative&rsquo;s voting history",
            "Follow the money: a campaign&rsquo;s top PAC and individual funders",
            "With Politica! Download on the App Store",
        ]),
    ),
    dict(
        key="poker", slug="pocketpoker.html", theme="t-poker",
        name="Pocket Poker", short="Pocket Poker",
        tagline="Texas Hold&rsquo;em, Omaha and 7 Card Stud, online or in the group chat.",
        icon="/assets/poker-icon.png",
        sub="iPhone &amp; iPad", platforms="iPhone &middot; iPad &middot; Messages", badge="ios",
        new=True,
        store=STORE + "pocket-poker-texas-holdem/id6804515003",
        blurb="Quick online tables, private games with friends, or a hand dealt into any group chat. "
              "Ten leagues to climb, with lessons and puzzles along the way.",
        privacy="/pocketpoker/privacy.html",
        support="/pocketpoker/support.html",
        updated="November 25, 2026",
        meta_desc="Texas Hold'em, Omaha, and 7 Card Stud: fast online tables, private games with "
                  "friends, or a hand dealt into your iMessage threads. Free to play, no real money.",
        category="GameApplication", os="iOS 26.0 or later",
        shots=dict(size=(720, 1565), langs={"de": 8}, pick=(1, 2, 3), alts=[
            "Online poker in seconds: a Quick Play table. Tap to play",
            "Poker night with friends: a private table joined with a code. No sign-up",
            "Get better every hand: the dealer explains the best play",
            "Ten leagues to unlock",
            "Chips refill every day: the daily chips",
            "Dress your deck: card backs to choose from",
            "Know your game: your playing style and statistics",
            "Pocket Poker: 10,000 chips every day!",
        ]),
    ),
]

BY = {a["key"]: a for a in APPS}

# A page's icon in a browser's tab and beside its link in a message. An app with a flat icon of
# its own (`favicon`: the app's icon, square to its corners, with no glass) has that on its pages,
# in place of the icon they are given and of the studio's owl. `head()` names it twice, since
# Messages and the share sheet take the apple-touch-icon before the icon: with the owl there, a
# Hex Chess invite's link had the owl for its icon.
FAVICON = {a["icon"]: a["favicon"] for a in APPS if "favicon" in a}

NAV = [("/#apps", "Apps"), ("/support.html", "Support")]


# ---------------------------------------------------------------- page chrome

# In the <head>, before anything is drawn. `js` on <html> lets the stylesheet hide what only a script
# shows. The rest gives a visitor the listing's slides in their own language, where there are slides in
# it: each <img> names the languages it has (data-langs), and the first of the browser's languages
# (navigator.languages, in the visitor's order) that is one of them wins, unless English comes first.
# It watches the page being read and changes each picture's address as the picture arrives, before the
# browser has drawn anything, so a lazy picture is fetched once, in the right language. (Changing them
# from a script after the gallery fetched the English ones first, then the others.)
# ?lang=de on any address shows that language whatever the browser's is, to check one.
HEAD_JS = """<script>
document.documentElement.className += " js";
(function () {
  var asked = /[?&]lang=([a-z]{2})/.exec(location.search);
  var want = asked ? [asked[1]] : (navigator.languages || [navigator.language || "en"]);
  if (!want.length || /^en/i.test(want[0]) || !("MutationObserver" in window)) return;
  function localize(img) {
    var have = img.getAttribute("data-langs").split(" ");
    for (var i = 0; i < want.length; i++) {
      var code = String(want[i]).toLowerCase().split("-")[0];
      if (code === "en") return;
      if (have.indexOf(code) < 0) continue;
      img.setAttribute("srcset", img.getAttribute("srcset").replace(/\\/en\\//g, "/" + code + "/"));
      img.setAttribute("src", img.getAttribute("src").replace("/en/", "/" + code + "/"));
      return;
    }
  }
  var watch = new MutationObserver(function (changes) {
    for (var i = 0; i < changes.length; i++) {
      var added = changes[i].addedNodes;
      for (var j = 0; j < added.length; j++) {
        if (added[j].nodeName === "IMG" && added[j].hasAttribute("data-langs")) localize(added[j]);
      }
    }
  });
  watch.observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener("DOMContentLoaded", function () { watch.disconnect(); });
})();
</script>"""


def head(title, desc, canonical, theme="", icon="/assets/owl.svg", jsonld=None, extra="", card="summary",
         image="/assets/og/owlorchard.jpg"):
    """`canonical` None: a page served at many addresses, each its own (an invite), names none.
    `image` is the picture a link to the page is previewed with, 1200 x 630 (tools/shots.py makes one for
    the studio and one for each app); None for a page that names its own in `extra`, with `card` saying
    how a preview lays it out: "summary_large_image" for a wide picture."""
    ld = ""
    if jsonld:
        ld = ('\n<script type="application/ld+json">'
              + json.dumps(jsonld, separators=(",", ":")) + "</script>")
    og_image = ""
    if image:
        card = "summary_large_image"
        og_image = (f'<meta property="og:image" content="{SITE}{image}">\n'
                    '<meta property="og:image:width" content="1200">\n'
                    '<meta property="og:image:height" content="630">\n')
    touch_icon = FAVICON.get(icon, "/assets/owl-192.png")
    icon = FAVICON.get(icon, icon)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{f'<link rel="canonical" href="{SITE}{canonical}">' + chr(10) if canonical else ""}<link rel="preload" href="/assets/manrope-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
<link rel="icon" href="{icon}" type="{'image/svg+xml' if icon.endswith('.svg') else 'image/png'}">
<link rel="apple-touch-icon" href="{touch_icon}">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a0a0c" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Owl Orchard">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{f'<meta property="og:url" content="{SITE}{canonical}">' + chr(10) if canonical else ""}{og_image}<meta name="twitter:card" content="{card}">{ld}{extra}
{HEAD_JS}
</head>
<body{f' class="{theme}"' if theme else ''}>

<a class="skip" href="#main">Skip to content</a>
"""


def header(current):
    links = "".join(
        f'\n      <a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a>'
        for href, label in NAV
    )
    return f"""
<header class="site">
  <div class="wrap">
    <a class="brand" href="/">{OWL}<span>Owl Orchard</span></a>
    <nav class="site" aria-label="Primary">{links}
    </nav>
  </div>
</header>
"""


def footer():
    apps = "".join(f'\n        <li><a href="/{a["slug"]}">{a["short"]}</a></li>' for a in APPS)
    return f"""
<footer class="site">
  <div class="wrap">
    <div class="foot-grid">

      <div>
        <span class="foot-brand">{OWL}<span>Owl Orchard</span></span>
        <p>An independent studio building native apps for iPhone, iPad and Mac.</p>
      </div>

      <div>
        <h4>Apps</h4>
        <ul>{apps}
        </ul>
      </div>

      <div>
        <h4>Studio</h4>
        <ul>
          <li><a href="/support.html">Support</a></li>
          <li><a href="{DEVELOPER}" rel="noopener">App Store</a></li>
          <li><a href="{GH}" rel="noopener">GitHub</a></li>
        </ul>
      </div>

      <div>
        <h4>Legal</h4>
        <ul>
          <li><a href="/privacy.html">Privacy policies</a></li>
          <li><a href="/support.html#refunds">Refunds</a></li>
        </ul>
      </div>

    </div>

    <div class="foot-legal">
      <p>&copy; 2026 Owl Orchard LLC</p>
      <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </div>
</footer>
"""


REVEAL_JS = """
<script>
(function () {
  var els = document.querySelectorAll(".reveal");
  if (!els.length) return;
  if (!("IntersectionObserver" in window) ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    for (var i = 0; i < els.length; i++) els[i].classList.add("in");
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    });
  }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
  els.forEach(function (el) { io.observe(el); });
})();

// A gallery's two arrows: shown by the stylesheet only where the strip overflows and there is a
// mouse; each steps most of a screenful, and goes away at its own end of the strip.
(function () {
  var boxes = document.querySelectorAll(".gallery");
  for (var i = 0; i < boxes.length; i++) arrows(boxes[i]);
  function arrows(box) {
    var strip = box.querySelector(".shots");
    var prev = box.querySelector(".gal-prev"), next = box.querySelector(".gal-next");
    if (!strip || !prev || !next) return;
    function sync() {
      var most = strip.scrollWidth - strip.clientWidth;
      box.classList.toggle("can-scroll", most > 8);
      prev.disabled = strip.scrollLeft < 8;
      next.disabled = strip.scrollLeft > most - 8;
    }
    function step(way) {
      strip.scrollBy({ left: way * Math.max(240, strip.clientWidth * 0.7), behavior: "smooth" });
    }
    prev.addEventListener("click", function () { step(-1); });
    next.addEventListener("click", function () { step(1); });
    strip.addEventListener("scroll", sync, { passive: true });
    window.addEventListener("resize", sync);
    window.addEventListener("load", sync);
    sync();
  }
})();
</script>
"""


def page(path, title, desc, body, current="", theme="", icon="/assets/owl.svg", jsonld=None, extra_head="",
         has_address=True, card="summary", image="/assets/og/owlorchard.jpg"):
    canonical = None if not has_address else "/" + path if path != "index.html" else "/"
    html = (head(title, desc, canonical, theme, icon, jsonld, extra_head, card, image)
            + header(current)
            + '\n<main id="main">\n' + body + "\n</main>\n"
            + footer() + REVEAL_JS + "\n</body>\n</html>\n")
    (OUT / path).parent.mkdir(parents=True, exist_ok=True)
    (OUT / path).write_text(html, encoding="utf-8")
    print(f"  {path:32s} {len(html):>6,} bytes")


# ---------------------------------------------------------------- an app's pictures

# How wide a slide is drawn, for the browser to pick a file by: (in a gallery, on a home-page card).
SHOT_SIZES = {
    False: ("(min-width: 1260px) 268px, (min-width: 830px) 21vw, 176px", "(min-width: 860px) 170px, 30vw"),
    True:  ("(min-width: 1180px) 752px, 64vw", "(min-width: 860px) 420px, 76vw"),
}
SHOT_WIDTHS = {False: (400, 720), True: (800, 1600)}     # the two files of a slide, as shots.py makes them


def shot(app, n, home=False):
    """Slide `n` of the app's listing (from 1): one picture, never part of a joined strip. On a home
    page card it is decoration beside the app's name, so it has no alt text there."""
    s = app["shots"]
    wide = bool(s.get("wide"))
    small, big = SHOT_WIDTHS[wide]
    w, h = s["size"]
    base = f"/assets/shots/{app['key']}/en/{n}"
    langs = " ".join(lang for lang, count in s.get("langs", {}).items() if n <= count)
    return (f'<img src="{base}-{big}.webp" srcset="{base}-{small}.webp {small}w, {base}-{big}.webp {big}w" '
            f'sizes="{SHOT_SIZES[wide][home]}" width="{w}" height="{h}" '
            f'alt="{"" if home else s["alts"][n - 1]}" loading="lazy" decoding="async"'
            + (f' data-langs="{langs}"' if langs else "") + ">")


CHEVRON = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
           'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="{}"/></svg>')


def gallery(app):
    """The app's listing: every slide its own picture, side by side with a gap, in a strip that scrolls
    sideways. It reads and scrolls without the script; the arrows are the script's."""
    s = app["shots"]
    slides = "".join(f"\n    <li>{shot(app, n)}</li>" for n in range(1, len(s["alts"]) + 1))
    return f"""
<section class="gallery {app['theme']}" aria-label="Screenshots of {app['short']}">
  <ul class="shots{' wide' if s.get('wide') else ''}" tabindex="0">{slides}
  </ul>
  <button class="gal-btn gal-prev" type="button" aria-label="Earlier screenshots" disabled>{CHEVRON.format("M15 5l-7 7 7 7")}</button>
  <button class="gal-btn gal-next" type="button" aria-label="More screenshots">{CHEVRON.format("M9 5l7 7-7 7")}</button>
</section>"""


def store_badge(app, lazy=True):
    """Apple's badge for the app's store, linked to its listing; or, for an app not out yet, a word."""
    if not app["store"]:
        return '<span class="btn" aria-disabled="true">Coming soon to the App Store</span>'
    return (f'<a class="store-badge" href="{app["store"]}" rel="noopener">'
            f'{store_badge_picture(app["badge"], lazy)}</a>')


def store_name(app):
    return "Mac App Store" if app["badge"] == "mac" else "App Store"


def show_card(app):
    """An app on the home page: what it is, beside three of its listing's slides. The whole card is one
    link to the app's page (the heading's), with the App Store's link above it."""
    s = app["shots"]
    art = "".join(shot(app, n, home=True) for n in s["pick"])
    new = '<span class="tag-new">New</span>' if app.get("new") else ""
    store = (f'\n            <a class="link-out" href="{app["store"]}" rel="noopener">{store_name(app)}</a>'
             if app["store"] else "")
    return f"""
      <article class="show {app['theme']} reveal">
        <div class="show-text">
          <img class="app-icon" src="{app['icon']}" alt="" width="76" height="76">
          <p class="show-meta">{app['platforms']}{new}</p>
          <h3><a href="/{app['slug']}">{app['name']}</a></h3>
          <p>{app['blurb']}</p>
          <div class="show-actions">
            <span class="btn btn-primary btn-sm" aria-hidden="true">Learn more</span>{store}
          </div>
        </div>
        <div class="show-art{' wide' if s.get('wide') else ''}" aria-hidden="true">{art}</div>
      </article>"""


def mini_card(app):
    return f"""
      <a class="card {app['theme']}" href="/{app['slug']}">
        <div class="card-top">
          <img class="icon" src="{app['icon']}" alt="" width="56" height="56" loading="lazy">
          <div>
            <h3>{app['short']}</h3>
            <p class="card-sub">{app['sub']}</p>
          </div>
        </div>
      </a>"""


def app_top(app, pills=()):
    """The top of an app's page: its icon, name and store badge, then its listing's slides."""
    pills = "".join(f"<li class=\"pill\">{p}</li>" for p in pills)
    return f"""
<section class="app-hero {app['theme']}">
  <div class="wrap">
    <div class="app-head">
      <img class="app-icon" src="{app['icon']}" alt="{app['short']} app icon" width="128" height="128">
      <div>
        <h1>{app['name']}</h1>
        <p class="tagline">{app['tagline']}</p>
        <ul class="pills">{pills}</ul>
      </div>
    </div>
    <div class="hero-actions">
      {store_badge(app, lazy=False)}
      <a class="btn btn-ghost" href="{app.get('support', '/support.html')}">Support</a>
    </div>
  </div>
</section>
{gallery(app)}"""


def app_bottom(app, line):
    """The foot of an app's page: the store badge once more, and the studio's other apps."""
    others = "".join(mini_card(o) for o in APPS if o is not app)
    return f"""
<section class="section-sm {app['theme']}" style="padding-top:0">
  <div class="wrap">
    <div class="cta-box">
      <img class="app-icon" src="{app['icon']}" alt="" width="84" height="84" loading="lazy">
      <div>
        <h2>Get {app['short']}</h2>
        <p>{line}</p>
      </div>
      {store_badge(app)}
    </div>
  </div>
</section>

<section class="section-sm">
  <div class="wrap">
    <h2>More from Owl Orchard</h2>
    <div class="appgrid more-apps">{others}
    </div>
  </div>
</section>
"""


def features(items, reveal=True):
    """A grid of short points: three across, or two where the count does not divide by three, so that
    no row is left with a single one."""
    lis = "".join(f"\n    <li>\n      <h3>{t}</h3>\n      <p>{d}</p>\n    </li>" for t, d in items)
    two = "" if len(items) % 3 == 0 else " two"
    return f'\n  <ul class="features{two}{" reveal" if reveal else ""}">{lis}\n  </ul>'


def deftable(rows):
    out = "".join(f"\n    <div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)
    return f'\n  <dl class="deftable">{out}\n  </dl>'


def app_jsonld(app):
    d = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": app["name"],
        "applicationCategory": app["category"],
        "operatingSystem": app["os"],
        "url": f"{SITE}/{app['slug']}",
        "image": f"{SITE}/assets/og/{app['key']}.jpg",
        "author": {"@type": "Organization", "name": "Owl Orchard LLC"},
        "publisher": {"@type": "Organization", "name": "Owl Orchard LLC"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    if app["store"]:
        d["installUrl"] = app["store"]
    return d


# ================================================================== home

def build_home():
    dock = "".join(
        f'\n      <li><a href="/{a["slug"]}"><img src="{a["icon"]}" alt="" width="80" height="80">'
        f'<span>{a["short"]}</span></a></li>' for a in APPS)
    cards = "".join(show_card(a) for a in APPS)
    body = f"""
<section class="hero-home">
  <div class="wrap">
    <span class="eyebrow">Independent app studio</span>
    <h1>Homegrown apps and games for iPhone, iPad and Mac.</h1>
    <p class="lede">Owl Orchard makes native software for Apple platforms: card games, hexagonal
    chess, a music visualizer for macOS, a congressional tracker, and poker.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="#apps">Explore the apps</a>
      <a class="btn btn-ghost" href="{DEVELOPER}" rel="noopener">On the App Store</a>
    </div>
    <ul class="dock" aria-label="The apps">{dock}
    </ul>
  </div>
</section>

<section class="section" id="apps" style="padding-top:clamp(24px,4vw,44px)">
  <div class="wrap">
    <div class="sec-head">
      <h2>The apps</h2>
      <p>All five are on the App Store now.</p>
    </div>
    <div class="showlist">{cards}
    </div>
  </div>
</section>

<section class="section-sm" style="padding-top:0">
  <div class="wrap">
    <div class="contact-box">
      <div>
        <h2>Questions, bugs, ideas?</h2>
        <p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>. Every message is read, and answered by
        the person who built the app.</p>
      </div>
      <div class="hero-actions">
        <a class="btn btn-primary" href="mailto:{EMAIL}">Email support</a>
        <a class="btn btn-ghost" href="/support.html">Support &amp; FAQ</a>
      </div>
    </div>
  </div>
</section>
"""
    ld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Owl Orchard LLC",
        "alternateName": "Owl Orchard",
        "url": SITE,
        "logo": f"{SITE}/assets/owl-192.png",
        "email": EMAIL,
        "address": {"@type": "PostalAddress", "addressRegion": "OR", "addressCountry": "US"},
        "sameAs": [GH, DEVELOPER],
    }
    page("index.html", "Owl Orchard — apps and games for iPhone, iPad and Mac",
         "Owl Orchard is an independent studio making native apps for Apple platforms: Card Games for "
         "iMessage, Hex Chess, Prism, Politica, and Pocket Poker.",
         body, current="/#apps", jsonld=ld)


# ================================================================== app pages

# Hex Chess's page describes 2.0, as its listing's slides, its support page and its privacy policy do.
def build_hexchess():
    a = BY["hexchess"]
    body = f"""{app_top(a, ["iPhone, iPad &amp; Mac", "Free", "Game Center"])}

<section class="section {a['theme']}" style="padding-top:clamp(20px,3vw,36px)">
  <div class="wrap">
    <div class="prose">
      <p class="lede">Hexagonal chess was invented in 1936 by the Polish engineer W&#322;adys&#322;aw
      Gli&#324;ski. It keeps every piece you already know and puts them on a board of 91 hexagons,
      where a bishop has three colours to work with, a rook moves in six directions, and none of
      your memorized openings survive contact.</p>

      <p>Hex Chess is as easy to learn as ordinary chess, and it levels the board between a
      grandmaster and a beginner: on ninety-one hexes nobody has twenty years of pattern
      recognition to fall back on.</p>
    </div>
{features([
  ("Play the computer",
   "Four difficulties, from Easy to Brutal, as White or as Black. Take a move back whenever you "
   "like, and step through the game afterwards."),
  ("Rated online games",
   "Find a random opponent or host a game of your own. Signed in to Game Center, your games count "
   "toward an Elo rating and a place on the global leaderboard."),
  ("A new puzzle every day",
   "One checkmate to find each day, in two moves or three, with hints when you want them and a "
   "streak to keep."),
  ("Friends, however they are near",
   "Send a game code or an invite link, play over Bluetooth with no internet, sit down together "
   "on a FaceTime call with SharePlay, or trade moves in iMessage at your own pace."),
  ("Learn in minutes",
   "Every piece explained on a board you can try it on, so the rook&rsquo;s six directions and the "
   "third bishop make sense before your first game."),
  ("Pass &amp; Play",
   "Hand one device back and forth for a game across a table: no account, no connection, no "
   "setup."),
])}

    <div class="prose">
      <h2>Details</h2>
{deftable([
  ("Platforms", "iPhone, iPad and Mac"),
  ("Price", "Free, with no ads and no purchases"),
  ("Category", "Board &middot; Strategy"),
  ("Languages", "35"),
  ("Accounts", "None to create. Sign in to Game Center for a rating, the leaderboard and "
               "achievements, or play as a guest"),
  ("Source", f'<a href="{GH}/Chexx" rel="noopener">github.com/SawyerChristensen/Chexx</a>'),
])}

      <h2>Privacy</h2>
      <p>Games against the CPU and pass-and-play stay on your device. For online play, Hex Chess
      keeps your name, photo, flag, rating, and games on Owl Orchard&rsquo;s own server, so opponents
      can see who they are playing. No ads, no analytics, nothing sold. Read the
      <a href="{a['privacy']}">full privacy policy</a>.</p>
    </div>
  </div>
</section>
{app_bottom(a, "Free on the App Store, for iPhone, iPad and Mac.")}"""
    page(a["slug"], f"Hex Chess — Owl Orchard", a["meta_desc"], body,
         theme=a["theme"], icon=a["icon"], jsonld=app_jsonld(a), image=f"/assets/og/{a['key']}.jpg")


# A Hex Chess game's invite link, https://owlorchard.com/hexchess/join/ABCDEF: what the app's Share Code
# sends (`GameLink` in the Chexx repository), as Pocket Poker's invites go out on pocketpoker.app/t/ABC234.
# Where Hex Chess is installed, iOS hands the link straight to the app, which joins the game: the app's
# Associated Domains entitlement, and APPLE_APP_SITE_ASSOCIATION below. Everywhere else _redirects serves
# this one page for every code, and a script reads the code out of the address to show it for typing in.
# Without the script the page still reads; the code is in the message the link came in, too.
# Nearly everyone arrives from Messages on an iPhone, so on a 375-point screen the code and the App Store
# badge both sit above the fold; a short pitch for the app follows below it.
HEXCHESS_INVITE_PATH = "/hexchess/join/"

# Apple's own App Store badges, served from its marketing toolbox as the toolbox's embed code loads them:
# never copied here or redrawn. Black on a light page, white on a dark one; 40 units tall, shown 56 px tall.
APPLE_BADGES = "https://toolbox.marketingtools.apple.com/api/v2/badges/"
STORE_BADGES = {
    # kind: (badge, its alt text, width at 56 px tall, query on the listing's address,
    #        the words before it in the row under the code, and that row's name for a screen reader)
    "ios": ("download-on-the-app-store", "Download on the App Store", 168, "",           # 119.66 x 40
            "Tap here to", "Download Hex Chess on the App Store"),
    "mac": ("download-on-the-mac-app-store", "Download on the Mac App Store", 219, "?platform=mac",  # 156.10 x 40
            "Click here to", "Download Hex Chess on the Mac App Store"),
}


def store_badge_picture(kind, lazy=True):
    badge, alt, width = STORE_BADGES[kind][:3]
    return (f'<picture><source srcset="{APPLE_BADGES}{badge}/white/en-us" media="(prefers-color-scheme: dark)">'
            f'<img src="{APPLE_BADGES}{badge}/black/en-us" alt="{alt}" width="{width}" height="56"'
            f'{' loading="lazy"' if lazy else ""}></picture>')


def store_badges(store):
    """Both badges, linked to the App Store listing; the page's CSS shows the one for this device."""
    return "".join(f'<a class="store-badge badge-{kind}" href="{store}{query}">{store_badge_picture(kind)}</a>'
                   for kind, (_, _, _, query, _, _) in STORE_BADGES.items())


def store_rows(store):
    """Both badges again, each in a row that is one link: "Tap here to" (or "Click here to" on a desktop)
    and the badge. The CSS shows the one for this device, as for store_badges."""
    return "".join(f'<a class="store-row badge-{kind}" href="{store}{query}" aria-label="{name}">'
                   f'<span class="store-row-words" aria-hidden="true">{words}</span>{store_badge_picture(kind)}</a>'
                   for kind, (_, _, _, query, words, name) in STORE_BADGES.items())

# The invite page's own styles, and the script that picks its badge, in its <head>: style.css and every
# other page stay as they are, and the badge is chosen before the page is drawn.
INVITE_HEAD = """
<style>
.invite.hero { padding: clamp(28px, 6vw, 72px) 0 clamp(36px, 6vw, 60px); }
.invite-app { display: flex; align-items: center; gap: 14px; margin-bottom: 20px; }
.invite-app img { width: clamp(56px, 8vw, 72px); height: clamp(56px, 8vw, 72px); flex: none; }
.invite-app .eyebrow { margin: 0 0 2px; }
.invite-app-sub { display: block; font-size: 0.92rem; color: var(--muted); }
.invite h1 { margin-bottom: 0.32em; }
.invite .lede { margin-bottom: 0; }
.invite-box { max-width: 440px; margin-top: 24px; }
.invite-code, .store-row {
  background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
  box-shadow: var(--shadow-sm);
}
.invite-code {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  margin-bottom: 12px; padding: 12px 14px 12px 18px;
}
.invite-code[hidden] { display: none; }
.invite-code-label {
  display: block; font-size: 0.72rem; font-weight: 640; letter-spacing: 0.09em;
  text-transform: uppercase; color: var(--muted);
}
.invite-code-value {
  display: block; font: 600 clamp(28px, 8.5vw, 40px)/1.15 var(--mono); letter-spacing: 0.16em;
  color: var(--accent); -webkit-user-select: all; user-select: all;
}
.invite-copy { flex: none; padding: 11px 14px; font-size: 0.9rem; }
.invite-copy svg { width: 1.2em; height: 1.2em; flex: none; }
.invite-copy .when-copied, .invite-copy.is-copied .when-idle { display: none; }
.invite-copy.is-copied .when-copied { display: block; }
.invite-help { margin-top: 16px; font-size: 0.95rem; color: var(--muted); text-wrap: pretty; }
.invite-help strong { color: var(--text-2); }
/* Apple's badge as it comes: no resizing beyond its proportions, no recolouring, no hover effect, and
   clear space of at least a quarter of its height (14 px) on every side. */
.store-badge { display: inline-block; flex: none; line-height: 0; border-radius: 9px; }
.store-badge picture, .store-row picture { display: block; flex: none; line-height: 0; }
.store-badge img, .store-row img { width: auto; height: 56px; }
/* Under the code, the badge sits in a row like the code's own card, with words before it. Where the two
   do not fit side by side (a phone narrower than about 360 px), the words go above the badge. */
.store-row {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
  padding: 14px 14px 14px 18px; color: var(--text); text-decoration: none;
  transition: border-color 0.15s ease;
}
.store-row:hover { color: var(--text); }
.store-row:focus-visible { border-radius: 14px; }
@media (hover: hover) { .store-row:hover { border-color: var(--border-strong); } }
.store-row-words {
  font-family: var(--font-head); font-weight: 500; font-size: 1.125rem; line-height: 1.2;
  letter-spacing: -0.01em; white-space: nowrap;
}
.badge-mac, .wants-mac-store .badge-ios { display: none; }
.wants-mac-store .store-badge.badge-mac { display: inline-block; }
.wants-mac-store .store-row.badge-mac { display: flex; }
.invite-page .hero-actions { gap: 16px; align-items: center; }
.invite-page .hero-actions .btn { flex: 0 0 auto; min-height: 56px; }
/* A narrow phone (a small one, or one with Display Zoom) keeps the code and the badge on its first screen. */
@media (max-width: 360px) {
  .invite-app { gap: 12px; margin-bottom: 16px; }
  .invite-app img { width: 48px; height: 48px; }
  .invite h1 { font-size: 1.75rem; }
  .invite-box { margin-top: 18px; }
}
</style>
<script>
// Which badge to show: the Mac App Store's on a desktop; the App Store's on a phone or a tablet, and
// without JavaScript. iPadOS Safari presents itself as a Mac, but only the iPad has a touch screen.
function hexChessStore(ua, touchPoints) {
  var handheld = /iPhone|iPad|iPod|Android|Mobi/.test(ua) || (/Macintosh/.test(ua) && touchPoints > 1);
  return handheld ? "ios" : "mac";
}
if (hexChessStore(navigator.userAgent, navigator.maxTouchPoints || 0) === "mac") {
  document.documentElement.className += " wants-mac-store";
}
</script>"""

ICON_COPY = ('<svg class="when-idle" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
             'stroke="currentColor" stroke-width="2" stroke-linejoin="round">'
             '<rect x="8.5" y="8.5" width="12" height="12" rx="2.5"/>'
             '<path d="M15.5 8.5V6a2.5 2.5 0 0 0-2.5-2.5H6A2.5 2.5 0 0 0 3.5 6v7A2.5 2.5 0 0 0 6 15.5h2.5"/></svg>')
ICON_CHECK = ('<svg class="when-copied" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
              'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
              '<path d="M5 12.5 10 17.5 19 7"/></svg>')

# Shows the code from the address, and copies it: the Clipboard API where there is one, else a selected
# textarea; if neither copies, the code is left selected for the person to copy themselves.
INVITE_JS = """
<script>
(function () {
  var found = /^[/]hexchess[/]join[/]([A-Za-z]{6})[/]?$/.exec(location.pathname);
  if (!found) return;
  var code = found[1].toUpperCase();
  var value = document.getElementById("invite-code-value");
  value.textContent = code;
  document.getElementById("invite-code").hidden = false;

  var copy = document.getElementById("invite-copy");
  var label = document.getElementById("invite-copy-label");
  var timer;
  function copied() {
    copy.classList.add("is-copied");
    label.textContent = "Copied!";
    clearTimeout(timer);
    timer = setTimeout(function () {
      copy.classList.remove("is-copied");
      label.textContent = "Copy";
    }, 2000);
  }
  function selectCode() {
    var range = document.createRange();
    range.selectNodeContents(value);
    var selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  }
  function copyBySelecting() {
    var area = document.createElement("textarea");
    area.value = code;
    area.setAttribute("readonly", "");
    area.style.cssText = "position:fixed;top:0;left:0;opacity:0;font-size:16px";
    document.body.appendChild(area);
    area.select();
    area.setSelectionRange(0, code.length);
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(area);
    return ok;
  }
  copy.addEventListener("click", function () {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(code).then(copied, function () {
        if (copyBySelecting()) copied(); else selectCode();
      });
    } else if (copyBySelecting()) {
      copied();
    } else {
      selectCode();
    }
  });
})();
</script>
"""


def build_hexchess_invite():
    a = BY["hexchess"]
    app_id = a["store"].rsplit("/id", 1)[1]
    # The link preview: one picture for every code, drawn by scripts/invite-card.swift in the app's
    # repository.
    extra = f"""
<meta property="og:image" content="{SITE}/assets/hexchess-invite-card.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Hex Chess: Join Game. Your move!">
<meta name="robots" content="noindex">
<meta name="apple-itunes-app" content="app-id={app_id}">{INVITE_HEAD}"""
    body = f"""
<section class="hero invite {a['theme']}">
  <div class="wrap">
    <div class="prose">
      <div class="invite-app">
        <img src="{a['icon']}" width="72" height="72" alt="">
        <div>
          <span class="eyebrow">{a['name']}</span>
          <span class="invite-app-sub">Free on the App Store</span>
        </div>
      </div>
      <h1>You&rsquo;re invited to a game!</h1>
      <p class="lede">A friend has made a game of Hex Chess, and they&rsquo;re waiting for you to join!</p>
      <div class="invite-box">
        <div class="invite-code" id="invite-code" hidden>
          <div>
            <span class="invite-code-label">Game code</span>
            <span class="invite-code-value" id="invite-code-value"></span>
          </div>
          <button type="button" class="btn btn-ghost invite-copy" id="invite-copy">{ICON_COPY}{ICON_CHECK}<span id="invite-copy-label" aria-live="polite">Copy</span></button>
        </div>
        {store_rows(a['store'])}
        <p class="invite-help">Once Hex Chess is installed, tap the invite again. Or open the app, press
        <strong>Online</strong>, then <strong>Join</strong>, and enter the code from the invite.</p>
      </div>
    </div>
  </div>
</section>

<section class="section-sm {a['theme']}">
  <div class="wrap">
    <div class="prose">
      <h2>New to Hex Chess?</h2>
    </div>
{features([
  ("Chess on 91 hexagons",
   "Gli&#324;ski&rsquo;s hexagonal chess, from 1936, keeps every piece you already know and puts "
   "them on a board of 91 hexagons, where a bishop has three colours to work with."),
  ("Easy to pick up",
   "As easy to learn as ordinary chess, and on ninety-one hexes nobody has years of memorized "
   "openings to fall back on, so a beginner and a grandmaster start nearly level!"),
  ("Friends, the computer, or one table",
   "Play friends online from a game code, with a rating and a global leaderboard. Or practise "
   "against the CPU, or pass one device back and forth across a table."),
], reveal=False)}
    <div class="hero-actions">
      {store_badges(a['store'])}
      <a class="btn btn-ghost" href="/{a['slug']}">More about Hex Chess</a>
    </div>
  </div>
</section>
{INVITE_JS}"""
    page("hexchess/invite.html", "Join my game of Hex Chess!",
         "A game of Hex Chess is waiting for you. Tap to join it in the app.", body,
         theme=a["theme"] + " invite-page", icon=a["icon"], extra_head=extra, has_address=False,
         card="summary_large_image", image=None)


# Hex Chess's support page, owlorchard.com/hexchess/support: its App Store Support URL from 2.0, in
# place of the GitHub page 1.x named. Its answers are 2.0's, as the Chexx repository's CLAUDE.md
# describes the app: change one when the app changes.
def build_hexchess_support():
    a = BY["hexchess"]
    body = f"""
<section class="hero {a['theme']}" style="padding-bottom:clamp(28px,4vw,40px)">
  <div class="wrap">
    <div class="prose">
      <span class="eyebrow">Support</span>
      <h1>{a['name']}</h1>
      <p class="lede">Found a bug, spotted a bad translation, or have a question? Write to
      <a href="mailto:{EMAIL}">{EMAIL}</a>. Every message is read, and answered by the person who
      built the app.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="mailto:{EMAIL}">Email support</a>
      </div>
      <p class="small hero-links"><a href="/{a['slug']}">Back to {a['short']}</a> &middot;
      <a href="{a['privacy']}">Privacy policy</a></p>
    </div>
  </div>
</section>

<section class="section {a['theme']}" style="padding-top:clamp(34px,5vw,50px)">
  <div class="wrap">
    <div class="prose">
      <h2>Reporting a bug</h2>
      <p>Say what you were doing right before it went wrong, whether you were playing the CPU,
      online, nearby, or in Messages, and on which iPhone, iPad, or Mac. A screenshot is worth
      several paragraphs. Bad translations count as bugs too: if something reads badly in your
      language, that is genuinely useful to hear, and it will get fixed.</p>

      <h2>Your account</h2>

      <h3>Do I need an account?</h3>
      <p>There is nothing to sign up for. If you are signed in to Game Center, Hex Chess uses that:
      your Game Center nickname is your name, and you get an Elo rating, a place on the
      leaderboard, and your achievements on every device. If you aren&rsquo;t, you play as a guest,
      and can do everything else &mdash; play the CPU, pass and play, the daily puzzle, and online
      games &mdash; without a rating.</p>

      <h3>How do I sign in to Game Center?</h3>
      <p>On an iPhone or iPad, open Settings, tap Game Center, and sign in with your Apple Account.
      On a Mac, open System Settings and click Game Center. Then open Hex Chess again.</p>

      <h3>I played Hex Chess before 2.0. Where is my account?</h3>
      <p>The first time 2.0 opens on a device that was signed in to the old version, it brings
      your account over by itself, with its rating and achievements. On another device, open your
      Profile, tap <strong>Signed in before 2.0?</strong>, and sign in with Apple or Google as you
      did before. If you signed in with an email address and password, or your old rating
      isn&rsquo;t there, email us with the name you played under and we&rsquo;ll sort it out.</p>

      <h3>I have a new iPhone. Where are my rating and achievements?</h3>
      <p>They belong to your Game Center account, not the device: sign in to Game Center with the
      same account and they are there. Games against the CPU are saved on the device they were
      played on.</p>

      <h3>How do I delete my account?</h3>
      <p>Email us with the Game Center nickname you play under, and it will be deleted. An account
      from before 2.0 that hasn&rsquo;t moved to Game Center can also be deleted in the app, from
      your Profile. The <a href="{a['privacy']}">privacy policy</a> says what is kept, and for how
      long.</p>

      <h2>Playing with friends</h2>

      <h3>How do I play a friend?</h3>
      <p>Everyone who plays needs Hex Chess installed. Then:</p>
      <ul>
        <li><strong>Online.</strong> Tap Online, then Host, and send your friend the game&rsquo;s
        code. Share Code sends a link that opens the game in Hex Chess, or they can type the code
        under Online &rsaquo; Join. Random Match finds you an opponent instead.</li>
        <li><strong>In Messages.</strong> Open Hex Chess from the apps in a conversation and start
        a game, or tap iMessage under Host. Each move is a message, played at your own pace.</li>
        <li><strong>Nearby.</strong> Both of you tap Online, then Join, then Bluetooth. No internet
        needed.</li>
        <li><strong>On a FaceTime call.</strong> While you are on the call, SharePlay is on the main
        menu. One of you taps it, and the other taps Join in FaceTime.</li>
        <li><strong>On one device.</strong> Pass &amp; Play, handing it back and forth.</li>
      </ul>

      <h3>My friend has an older version of Hex Chess.</h3>
      <p>Games in Messages work between every version. Online, Bluetooth, and SharePlay games need
      Hex Chess 2.0 on both devices, so ask your friend to update from the App Store.</p>

      <h3>Which games are rated?</h3>
      <p>Online games between two players signed in to Game Center. Everyone starts at 1000.
      Games against the CPU or a guest, and games passed and played, in Messages, over Bluetooth,
      or over SharePlay, are not rated.</p>

      <h3>How do I know when it&rsquo;s my move?</h3>
      <p>Hex Chess sends a notification when your opponent moves in an online game. Turn it on or
      off for each device with Online Turn Notification in the app&rsquo;s settings.</p>

      <h2>The game</h2>

      <h3>How is hexagonal chess different?</h3>
      <p>The board has 91 hexagonal tiles in three shades, so each side has three bishops, one for
      each shade, and a rook moves in six directions rather than four. The Learn tab goes through
      every piece, with a board to try it on. One rule surprises people: stalemate is not a draw.
      The player who stalemates scores three quarters of a point, and the other a quarter.</p>

      <h3>How does the daily puzzle work?</h3>
      <p>Everyone gets the same puzzle each day, a mate in two or three moves. Hint points to the
      piece to move, and Show next move makes one of your moves for you. The day counts toward
      your streak as long as you make the last move yourself.</p>

      <h3>Can I take a move back?</h3>
      <p>Against the CPU and in pass and play, yes: the arrow under the board takes back your last
      move. Online, a move is final.</p>

      <h3>Can I change how the board looks?</h3>
      <p>Open the settings (the gear at the top of the screen, or Hex Chess &rsaquo; Settings on a
      Mac). Theme has three colors for the board, and there you can also turn the legal-move dots,
      the coordinates round the board, and the sounds on or off. Low Motion calms the
      animations.</p>

      <h3>Does Hex Chess cost anything?</h3>
      <p>No. It is free, with no ads and no purchases.</p>

      <h2>Contact</h2>
      <p>
        Owl Orchard LLC<br>
        Oregon, United States<br>
        <a href="mailto:{EMAIL}">{EMAIL}</a>
      </p>
    </div>
  </div>
</section>
"""
    page(a["support"].lstrip("/"), "Support — Hex Chess — Owl Orchard",
         "Support and frequently asked questions for Hex Chess.", body,
         theme=a["theme"], icon=a["icon"])


def build_politica():
    a = BY["politica"]
    body = f"""{app_top(a, ["iPhone &amp; iPad", "Free", "No account"])}

<section class="section {a['theme']}" style="padding-top:clamp(20px,3vw,36px)">
  <div class="wrap">
    <div class="prose">
      <p class="lede">Congress publishes almost everything it does. The problem is that the record
      is scattered across half a dozen government systems, none of which were built to be read on
      a phone.</p>

      <p>Politica pulls those sources into one app: who represents you, whether they vote the way
      you would, what is headed to a vote next, who funds them, and where the bill you care about
      sits on its way to becoming law.</p>
    </div>
{features([
  ("Do your reps vote your way?",
   "Mark any bill Support or Oppose. Politica compares your positions with how each of your "
   "representatives voted on final passage and gives each one a score. See all of them on Your "
   "Scorecard, and share it. Your positions stay on your device unless you do."),
  ("Before the vote, not after",
   "See what is scheduled on the House floor this week, straight from the House Clerk, and get an "
   "alert when a bill you follow is on the list. Politica also shows when Congress is in recess, "
   "and when it is back."),
  ("Contact your reps",
   "Every bill comes with your representatives&rsquo; office numbers and a short script to read, "
   "written to match the position you marked."),
  ("Bills you can actually read",
   "Each bill has its official summary, a timeline, its sponsors and cosponsors by party, and links "
   "to the full text and the CBO cost estimate. On supported devices, Explain in Plain English "
   "restates the summary simply, generated on your device."),
  ("Follow your topics",
   "Pick from 32 policy areas, filter the feed to them, and get an alert when one of their bills "
   "passes a chamber or becomes law. Or search every recent bill, and save the ones to watch."),
  ("Know who represents you",
   "Your House member, both senators, and your state&rsquo;s governor &mdash; found from precise "
   "location, approximate location, or a ZIP code you type in. Your location is used only to "
   "find your state and district."),
  ("Roll calls, your reps first",
   "Full House and Senate tallies, with your own representatives&rsquo; votes at the top. Get an "
   "alert when one of them votes, and a weekly recap of what Congress did."),
  ("Find and compare members",
   "Search every member of Congress by name, state, or party. Put two of yours side by side to see "
   "how often they vote together, and where they split."),
  ("Follow the money",
   "The top PACs and individual donors behind each campaign, and the stock trades members are "
   "required to disclose, from the House and Senate&rsquo;s own filings."),
  ("An interactive district map",
   "Every U.S. congressional district, opening on yours. Tap any other to see who represents it, "
   "with its population, main industries, average income, and universities. Zoom out to see each "
   "state&rsquo;s governor, and the laws passed there this session."),
  ("Ready for the new Congress",
   "When it is sworn in on January 3, Politica switches to the new members and district lines on "
   "its own. Each new governor appears on their swearing-in day."),
  ("Widgets, and offline",
   "The top bill in Congress and a countdown to the next federal election, on your Home Screen and "
   "Lock Screen. What you have already opened is kept on your device, so it still reads with no "
   "signal."),
])}

    <div class="prose">
      <h2>Where the data comes from</h2>
      <p>All of it is public, and all of it is cited. Politica reads directly from
      government and open-data sources rather than an intermediary of its own:</p>
      <ul>
        <li><strong>Congress.gov</strong> &mdash; bills, member records, House roll calls</li>
        <li><strong>senate.gov roll-call XML</strong> &mdash; Senate votes, which Congress.gov does not carry</li>
        <li><strong>LegiScan</strong> &mdash; state legislative sessions behind the governors&rsquo; &ldquo;Laws Passed&rdquo;</li>
        <li><strong>OpenFEC</strong> &mdash; campaign finance and top funders</li>
        <li><strong>The House Clerk</strong> &mdash; what is scheduled on the House floor each week</li>
        <li><strong>House Clerk disclosures and the Senate eFD portal</strong> &mdash; trading activity</li>
        <li><strong>U.S. Census Bureau</strong> &mdash; district demographics, geocoding, and the cartographic
        boundary files the map is drawn from</li>
      </ul>

      <h2>Details</h2>
{deftable([
  ("Platforms", "iPhone and iPad, iOS 18.0 or later"),
  ("Price", "Free"),
  ("Category", "Reference &middot; News"),
  ("Languages", "English, Spanish, German, French, Canadian French, Brazilian Portuguese, Dutch, "
                "Swedish, and Norwegian"),
  ("Accounts", "None &mdash; there is nothing to sign in to"),
  ("Source", f'<a href="{GH}/EagleEye" rel="noopener">github.com/SawyerChristensen/EagleEye</a>'),
])}

      <h2>Privacy</h2>
      <p>Politica has no account and no analytics, and nothing about you is sent to Owl Orchard.
      Your location is used only to look up your state and district, and typing a ZIP code works
      without granting location access at all. Read the <a href="{a['privacy']}">full privacy policy</a>.</p>
    </div>
  </div>
</section>
{app_bottom(a, "Free on the App Store, for iPhone and iPad.")}"""
    page(a["slug"], "Politica: Congress Tracker — Owl Orchard", a["meta_desc"], body,
         theme=a["theme"], icon=a["icon"], jsonld=app_jsonld(a), image=f"/assets/og/{a['key']}.jpg")


def build_prism():
    a = BY["prism"]
    body = f"""{app_top(a, ["Mac", "Free", "Apple Silicon"])}

<section class="section {a['theme']}" style="padding-top:clamp(20px,3vw,36px)">
  <div class="wrap">
    <div class="prose">
      <p class="lede">Point Prism at any audio playing on your Mac &mdash; Spotify, Apple Music, a
      browser tab, anything &mdash; and it renders classic Milkdrop-style visuals in real time.
      Every colour, ripple, and kaleidoscoping shape reacts as the music happens.</p>

      <p>Prism runs genuine <code>.milk</code> preset files through a real, vendored build of the
      projectM engine: the same format that powered two decades of Winamp visuals, not a
      lookalike. Drop in your own preset packs, browse the curated built-in library of more
      than 7,500, or drag a single <code>.milk</code> file onto the window.</p>
    </div>
{features([
  ("Whatever is playing",
   "System audio is captured through Core Audio process taps, so Prism visualizes any app "
   "on the Mac rather than only the one music player it knows about."),
  ("7,500+ real presets",
   "A curated, frame-rate-benchmarked library ships in the app, and any folder of .milk "
   "files can be pointed at instead. NestDrop favourites lists are read if your pack has one."),
  ("Album art that moves",
   "When Spotify or Music is playing, Prism lifts the artwork&rsquo;s subject, pulls its colour "
   "palette, and composites it over the visuals with beat-synced parallax. Press &#8984;A to "
   "hide it and watch the preset alone."),
  ("Smart preset matching",
   "Prism reads a track&rsquo;s energy, mood, and tempo and picks a preset that suits it, instead "
   "of cycling at random."),
  ("Remembers where you were",
   "It reopens on the preset you left, keeps a session history you can step back through "
   "with the arrow keys, and keeps the previous session&rsquo;s log around too."),
  ("Two ways to run it",
   "Prism.app full screen or windowed, and a matching screen saver for when the Mac goes idle."),
])}

    <div class="prose">
      <h2>Built for the hardware</h2>
      <p>Prism is native to Apple Silicon. The projectM C++ engine is bridged into Metal
      through an ANGLE/EGL context, which keeps the original OpenGL preset semantics intact
      while rendering on Apple&rsquo;s modern graphics stack. On a modern (M1+) Mac it clears 800 frames
      per second.</p>

      <h2>Details</h2>
{deftable([
  ("Platform", "Mac, macOS 26.0 or later"),
  ("Price", "Free"),
  ("Category", "Music &middot; Graphics &amp; Design"),
  ("Languages", "22"),
  ("Ships as", "App and a screen saver"),
  ("Permissions", "System audio capture; optionally Apple Events, to read now-playing "
                  "metadata from Spotify or Music"),
  ("Source", f'<a href="{GH}/Prism" rel="noopener">github.com/SawyerChristensen/Prism</a>'),
])}

      <h2>Privacy</h2>
      <p>Prism keeps no listening history and records nothing it captures. While Spotify
      or Music is playing, details of the current track &mdash; such as its title, artist, and
      album &mdash; are sent to ReccoBeats and Apple&rsquo;s iTunes Search so Prism can match a preset
      and show album art, with no account, device, or personal identifier attached. Read the
      <a href="{a['privacy']}">full privacy policy</a>.</p>
    </div>
  </div>
</section>
{app_bottom(a, "Free on the Mac App Store, for Macs with Apple silicon.")}"""
    page(a["slug"], "Prism — Music Visualizer for macOS — Owl Orchard", a["meta_desc"], body,
         theme=a["theme"], icon=a["icon"], jsonld=app_jsonld(a), image=f"/assets/og/{a['key']}.jpg")


def build_cardgames():
    a = BY["cardgames"]
    body = f"""{app_top(a, ["iPhone &amp; iPad", "Free", "No account"])}

<section class="section {a['theme']}" style="padding-top:clamp(20px,3vw,36px)">
  <div class="wrap">
    <div class="prose">
      <p class="lede">Three classic card games that live inside your text threads. Start one in
      a one-on-one conversation or a group chat, and everyone plays whenever they get to it.</p>

      <p>Card Games for iMessage is a standalone iMessage app &mdash; there is no separate app to
      open, no account to create, and no lobby to sit in. A game is a turn in a conversation,
      played at whatever pace suits the people in it, across any number of time zones.</p>

      <h2>The games</h2>
    </div>
{features([
  ("Gin Rummy",
   "Standard straight Gin at seven cards and in group games, with full deadwood calculation "
   "in one-on-one ten-card hands. Build your runs and sets and knock when you are ready."),
  ("Crazy 8s",
   "Shed your hand first. 8s are wild, 2s make the next player draw two, Queens skip, and "
   "Aces reverse the direction of play. Or deal it as Mau-Mau, Irish Switch or Pesten."),
  ("Golf",
   "Six cards in a grid, and the lowest score wins. Flip, swap, and decide how long to keep "
   "looking before you commit."),
])}

    <div class="prose">
      <h2>What it costs</h2>
      <p>All three games are free and there is no advertising anywhere in the app. The only
      in-app purchases are card backs and full deck designs, bought once through Apple&rsquo;s
      own purchase system. A design bought here also unlocks in Pocket Poker, and the
      other way round.</p>

      <h2>Accessibility and languages</h2>
      <p>The app ships fully localized in 21 languages and follows your device language
      automatically. It is built to Apple&rsquo;s accessibility standards: VoiceOver and Voice Control
      reach individual cards and game elements, Dynamic Type is supported throughout, and
      animations are reduced when Reduce Motion is on.</p>

      <h2>Details</h2>
{deftable([
  ("Platforms", "iPhone and iPad, iOS 17.0 or later"),
  ("Type", "Standalone iMessage app &mdash; no separate app to open"),
  ("Price", "Free, with optional card backs and decks"),
  ("Languages", "21"),
  ("Source", f'<a href="{GH}/DeckedOut" rel="noopener">github.com/SawyerChristensen/DeckedOut</a>'),
])}

      <h2>Privacy</h2>
      <p>The app contains no analytics, no advertising frameworks, and no networking code.
      Nothing about you or your games is sent anywhere, because there is nowhere for it to go.
      Read the <a href="{a['privacy']}">full privacy policy</a>.</p>
    </div>
  </div>
</section>
{app_bottom(a, "Free on the App Store, for Messages on iPhone and iPad.")}"""
    page(a["slug"], "Card Games for iMessage — Owl Orchard", a["meta_desc"], body,
         theme=a["theme"], icon=a["icon"], jsonld=app_jsonld(a), image=f"/assets/og/{a['key']}.jpg")


def build_poker():
    a = BY["poker"]
    body = f"""{app_top(a, ["iPhone &amp; iPad", "Free", "No real money", "17+"])}

<section class="section {a['theme']}" style="padding-top:clamp(20px,3vw,36px)">
  <div class="wrap">
    <div class="prose">
      <p class="lede">Three poker games, played wherever your friends are: at fast online tables,
      at a private table of your own, or dealt into the conversations you are already having.</p>

      <p>Sit down in one tap and you are in the next hand; fold, and you can move straight to a
      new table. Ten leagues run from the low stakes of The Garage to the high-roller tables of
      The Space Hotel and beyond, each its own place: an animated scene, a felt, a dealer dressed
      for the room, and a soundtrack to match.</p>

      <h2>The games</h2>
    </div>
{features([
  ("Texas Hold&rsquo;em",
   "Two hole cards each and five community cards shared across the flop, turn, and river, "
   "with a betting round at every street."),
  ("Omaha",
   "Four hole cards each, and you must use exactly two of them plus three community cards "
   "to make your best five-card hand."),
  ("7 Card Stud",
   "No community cards at all. A mix of face-up and face-down cards across several betting "
   "rounds, with a bring-in and antes in place of blinds."),
])}

    <div class="prose">
      <h2>Ways to play</h2>
    </div>
{features([
  ("Quick Play",
   "One tap deals you into a fast online table of up to six. Fold, and you can move straight "
   "to a new table instead of waiting out the hand."),
  ("Host &amp; Join",
   "Open a private table for up to nine players and invite your friends with a six-character code or a "
   "link. Everyone sits down with a full stack on the house, so private games never touch your "
   "chips."),
  ("In Messages",
   "Deal a hand into a conversation and play it turn by turn, one on one or with the whole "
   "group. A game can take an afternoon or a week."),
  ("On a FaceTime call",
   "With SharePlay, everyone on the call sits down at one table."),
])}

    <div class="prose">
      <h2>Learn as you play</h2>
    </div>
{features([
  ("Rules",
   "Every game explained a page at a time, with the hand rankings."),
  ("Concepts",
   "Twenty-four short lessons on position, pot odds, outs, bet sizing, bluffing and more."),
  ("Puzzles",
   "Endless hands, each with one best play, and the dealer explains why."),
  ("Review",
   "The hands you misplayed, dealt back to you costliest first, so you can see the better play."),
])}

    <div class="prose">
      <h2>Stats and trophies</h2>
      <p>Track your VPIP, PFR, showdown wins and more, and find out whether you play like a Pro,
      a Maniac, a Rock or a Fish. There are 51 Game Center achievements to earn and a Chips Won
      leaderboard to climb.</p>

      <h2>Chips</h2>
      <p>Everyone starts with 10,000 chips, and a stack that runs low refills itself, back up
      to 10,000. For more, win them, collect your daily chips, watch a short ad, or pick up a chip
      pack. There is no rake: every chip in a pot goes to the players who win it.</p>

      <h2>No real money, ever</h2>
      <p>Pocket Poker is a simulated card game. Chips can be bought, but they are for play only:
      they have no cash value and cannot be cashed out, transferred, or exchanged for money,
      prizes, or anything else of value. There is no wagering of real money or real-world items
      anywhere in the app.</p>

      <h2>What it costs</h2>
      <p>Every game is free. Chip packs and deck designs are optional, bought once through
      Apple&rsquo;s own purchase system, and designs can be won by playing or bought with chips too.
      A design bought here also unlocks in Card Games for iMessage.</p>

      <h2>Details</h2>
{deftable([
  ("Platforms", "iPhone and iPad, iOS 26.0 or later"),
  ("Includes", "An iMessage app, for games inside your conversations"),
  ("Accounts", "None needed. Play as a guest from the first tap, or sign in to Game Center for "
               "your name and photo at the table, achievements, and the leaderboard"),
  ("Price", "Free, with optional chip packs and card backs"),
  ("Languages", "26"),
  ("Age rating", "17+"),
])}

      <h2>Privacy</h2>
      <p>Online play and the Chip Bank keep your chips on Owl Orchard&rsquo;s server, under your
      Game Center sign-in or a guest account. Ads come from Google AdMob and play only when you
      choose to watch one. They are personalized only if you allow it, which the app asks the
      first time you tap to watch one. Read the
      <a href="{a['privacy']}">full privacy policy</a>.</p>
    </div>
  </div>
</section>
{app_bottom(a, "Free on the App Store, for iPhone and iPad.")}"""
    page(a["slug"], "Pocket Poker — Owl Orchard", a["meta_desc"], body,
         theme=a["theme"], icon=a["icon"], jsonld=app_jsonld(a), image=f"/assets/og/{a['key']}.jpg")


def build_pocketpoker_support():
    a = BY["poker"]
    body = f"""
<section class="hero {a['theme']}" style="padding-bottom:clamp(28px,4vw,40px)">
  <div class="wrap">
    <div class="prose">
      <span class="eyebrow">Support</span>
      <h1>{a['name']}</h1>
      <p class="lede">Found a bug, spotted a bad translation, or have a question? Write to
      <a href="mailto:{EMAIL}">{EMAIL}</a>. Every message is read, and answered by the person who
      built the app.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="mailto:{EMAIL}">Email support</a>
      </div>
      <p class="small hero-links"><a href="/{a['slug']}">Back to {a['short']}</a> &middot;
      <a href="{a['privacy']}">Privacy policy</a></p>
    </div>
  </div>
</section>

<section class="section {a['theme']}" style="padding-top:clamp(34px,5vw,50px)">
  <div class="wrap">
    <div class="prose">
      <h2>Reporting a bug</h2>
      <p>Say what you were doing right before it went wrong, which game it was, and whether you
      were at an online table or playing in Messages. A screenshot is worth several paragraphs.
      Bad translations count as bugs too: if something reads badly in your language, that is
      genuinely useful to hear, and it will get fixed.</p>

      <h2>Chips</h2>

      <h3>Where do chips come from?</h3>
      <p>Everyone starts with 10,000. Below that, your stack refills by itself, a chip every six
      seconds, back up to 10,000 &mdash; the bell in the Chip Bank can tell you when it&rsquo;s full.
      Beyond that, chips come from winning, from watching an ad, or from a chip pack.</p>

      <h3>I watched an ad. Where are my chips?</h3>
      <p>Each ad watched to the end adds 1,000 chips, up to five a day; the day&rsquo;s five start
      over at midnight UTC. Google confirms the ad to our server first, which usually takes a few
      seconds and occasionally a few minutes. If the Chip Bank says the chips haven&rsquo;t been
      added yet, they will be as soon as Google confirms, with nothing for you to do.</p>

      <h3>I bought a chip pack, but the chips didn&rsquo;t appear.</h3>
      <p>The purchase is kept safe until the bank can add the chips, and the app keeps trying
      until it does: they land by themselves, and you are never charged twice. If they still
      haven&rsquo;t arrived after a day, email us with the date of the purchase.</p>

      <h3>I have a new iPhone. Where are my chips?</h3>
      <p>Your chips belong to your Game Center account, not the device. Sign in to Game Center
      with the same account and they are there. Card backs bought through the App Store come
      back with <strong>Restore Purchases</strong> in Themes.</p>

      <h3>Is there real money in Pocket Poker?</h3>
      <p>No. Chips can be bought, but they are for play only: they have no cash value and
      can&rsquo;t be cashed out, transferred, or exchanged for money or prizes.</p>

      <h2>Playing online</h2>

      <h3>Do I need an account?</h3>
      <p>No separate account. Online tables and the Chip Bank use your Game Center sign-in
      (Settings &rsaquo; Game Center). Games in Messages, Learn, and the AI trainer need
      nothing at all.</p>

      <h3>It says it couldn&rsquo;t reach the tables, or that Game Center couldn&rsquo;t confirm who I am.</h3>
      <p>Check your connection and that you are signed in to Game Center, then try again in a
      moment. If it keeps happening, email us with your iOS version.</p>

      <h3>What happens if I leave in the middle of a hand?</h3>
      <p>Your hand is played out for you &mdash; checking when it can, folding when it can&rsquo;t
      &mdash; and your chips go back to your stack. If you only switch apps for a moment, your seat
      waits a minute for you.</p>

      <h2>Playing in Messages</h2>

      <h3>Does my friend need the app?</h3>
      <p>Everyone who plays needs it installed. Anyone in the thread who doesn&rsquo;t have it is
      given a link to install it.</p>

      <h3>Does it work in a group chat?</h3>
      <p>Yes &mdash; one on one or with the whole group, turn by turn, at everyone&rsquo;s own
      pace.</p>

      <h2>Card backs</h2>

      <h3>I bought a card back in Card Games for iMessage. Why don&rsquo;t I see it here?</h3>
      <p>Card backs are shared between Pocket Poker and Card Games for iMessage. Open Pocket
      Poker once so it can load your designs, check that your devices use the same iCloud
      account, or use <strong>Restore Purchases</strong> in Themes. If it still hasn&rsquo;t
      appeared, email us the name of the design and which app you bought it in.</p>

      <h2>Refunds</h2>
      <p>Purchases are handled by Apple, so refunds are too: visit
      <a href="https://reportaproblem.apple.com" rel="noopener">reportaproblem.apple.com</a>,
      sign in with your Apple Account, and choose the purchase. When a chip pack is refunded,
      its chips are taken back from your stack, as far as they are still there.</p>

      <h2>Contact</h2>
      <p>
        Owl Orchard LLC<br>
        Oregon, United States<br>
        <a href="mailto:{EMAIL}">{EMAIL}</a>
      </p>
    </div>
  </div>
</section>
"""
    page(a["support"].lstrip("/"), "Support — Pocket Poker — Owl Orchard",
         "Support and frequently asked questions for Pocket Poker.", body,
         theme=a["theme"], icon=a["icon"])


# ================================================================== about
#
# Not built: the site is the apps and Support, and /about goes to the home page (REDIRECTS). To bring
# the page back, call build_about() in main again, and give it its place in NAV, the footer's list,
# the sitemap's urls and the README, taking its two lines out of REDIRECTS.

def build_about():
    apps = ", ".join(f'<a href="/{a["slug"]}">{a["short"]}</a>' for a in APPS[:-1])
    apps += f', and <a href="/{APPS[-1]["slug"]}">{APPS[-1]["short"]}</a>'
    body = f"""
<section class="hero">
  <div class="wrap">
    <div class="prose">
      <span class="eyebrow">About</span>
      <h1>Independent apps for iPhone, iPad and Mac.</h1>
      <p class="lede">Owl Orchard builds native apps and games for iPhone, iPad, and Mac, written
      in Swift and SwiftUI.</p>
    </div>
  </div>
</section>

<section class="section" style="padding-top:clamp(36px,5vw,52px)">
  <div class="wrap">
    <div class="prose">
      <h2>How it works here</h2>
      <p>Owl Orchard is independent, with no investors and no growth target to hit. The apps are
      free to download, none carries third-party analytics, and each one&rsquo;s privacy policy says,
      specifically, what leaves your device. Card Games for iMessage ships with no networking code
      whatsoever.</p>

      <h2>Who is behind it</h2>
      <p>Owl Orchard was founded by Sawyer Christensen, an independent iOS developer based in
      Berlin, who designs, builds, and supports every app here. Much of the code is public on
      <a href="{GH}" rel="noopener">GitHub</a>, and all of the apps are on the
      <a href="{DEVELOPER}" rel="noopener">App Store</a>.</p>

      <h2>Get in touch</h2>
      <p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a> about any of the apps. Every message is
      read, usually within a day or two.</p>

      <h2>The details</h2>
{deftable([
  ("Company", "Owl Orchard LLC, registered in Oregon, United States"),
  ("Platforms", "iOS, iPadOS, macOS"),
  ("Apps", apps),
  ("Contact", f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),
])}

      <div class="hero-actions" style="margin-top:34px">
        <a class="btn btn-primary" href="/#apps">See the apps</a>
        <a class="btn btn-ghost" href="/support.html">Support</a>
      </div>
    </div>
  </div>
</section>
"""
    page("about.html", "About — Owl Orchard",
         "Owl Orchard LLC is an independent software studio building native Swift "
         "apps for iPhone, iPad, and Mac.", body, current="/about.html")


# ================================================================== support

def build_support():
    body = f"""
<section class="hero">
  <div class="wrap">
    <div class="prose">
      <span class="eyebrow">Support</span>
      <h1>How can we help?</h1>
      <p class="lede">Write to <a href="mailto:{EMAIL}">{EMAIL}</a> if you encounter a bug.
      Every message is read and answered as quickly as possible.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="mailto:{EMAIL}">Email support</a>
      </div>
    </div>
  </div>
</section>

<section class="section" style="padding-top:clamp(36px,5vw,52px)">
  <div class="wrap">
    <div class="prose">
      <h2>Reporting a bug</h2>
      <p>It helps enormously to include which app you were using, your iOS or macOS version,
      and what you were doing right before it went wrong. A screenshot is worth several
      paragraphs. For the iMessage apps, say whether it was a one-on-one thread or a group
      chat &mdash; that distinction is behind a surprising number of bugs.</p>
      <p>Bad translations count as bugs. If something reads badly to a native speaker, that is
      genuinely useful to hear and it will get fixed.</p>

      <h2 id="hex-chess">Hex Chess</h2>
      <p>Hex Chess has its own support page, with answers about accounts, playing friends, and the
      daily puzzle: <a href="/hexchess/support.html">owlorchard.com/hexchess/support</a>.</p>

      <h2 id="politica">Politica</h2>

      <h3>Do I have to share my location?</h3>
      <p>No. Type any ZIP code &mdash; it does not have to be your own &mdash; and Politica loads that
      district&rsquo;s representatives. If you do grant location access, your location
      is used only to look up your state and district, and never sent to Owl Orchard. The
      <a href="/privacy-politica.html">privacy policy</a> says exactly where it goes.</p>

      <h3>Why is some data missing for a representative?</h3>
      <p>Politica reads from public government sources, and those sources have gaps and
      outages of their own. Campaign finance and trading disclosures in particular depend on
      what has actually been filed. When a section is empty it is usually because the upstream
      record is empty.</p>

      <h3>Can I follow a specific bill?</h3>
      <p>Bookmark it from its detail screen. You will get a local notification when its status
      changes &mdash; sent by your own device, not by a server.</p>

      <h2 id="prism">Prism</h2>

      <h3>Do I have to allow audio capture?</h3>
      <p>Yes &mdash; Prism cannot visualize what it cannot hear. Nothing captured is recorded, stored,
      or transmitted; the audio goes straight into the FFT and is gone.</p>

      <h3>Can I use my own presets?</h3>
      <p>Yes. Press <code>L</code> to point Prism at a folder of <code>.milk</code> files, or drag a
      single preset onto the window. It remembers the folder and reopens where you left off.</p>

      <h3>Prism isn&rsquo;t reacting to my music. What do I do?</h3>
      <p>Check that it has permission: open System Settings &gt; Privacy &amp; Security &gt;
      Screen &amp; System Audio Recording, and turn on Prism under &ldquo;System Audio Recording
      Only.&rdquo; If it still doesn&rsquo;t react, quit Prism and open it again.</p>

      <h3>How do I install the screen saver?</h3>
      <p>Open Prism &gt; Settings, choose Screen Saver, and click Install. Then enable it in
      System Settings &gt; Wallpaper &gt; Screen Saver&hellip; &gt; Other &gt; Prism. The screen
      saver can&rsquo;t react to system audio.</p>

      <h2 id="card-games">Card Games for iMessage</h2>

      <h3>I bought a card back in Pocket Poker. Why don&rsquo;t I see it here?</h3>
      <p>You should &mdash; card backs are shared between Card Games for iMessage and Pocket Poker. If a design has not appeared
      yet, try these in order:</p>
      <ul>
        <li>Open the other app and let it finish loading its card back list once. A purchase
        made on the same device usually appears immediately.</li>
        <li>Check that both devices are signed into the same iCloud account with iCloud Drive
        enabled. Syncing can take a minute or two after a purchase.</li>
        <li>In the themes menu, tap a price to reveal the <strong>Restore Purchases</strong>
        button, then tap it.</li>
      </ul>
      <p>If it still has not shown up, email the name of the card back and which app you bought
      it in, and it will get sorted out.</p>

      <h3>I have a new iPhone. Do I have to buy my card backs again?</h3>
      <p>No. Sign in with the same Apple Account, open the themes menu, and tap a price to
      reveal the <strong>Restore Purchases</strong> button. Purchases are tied to the account,
      not the device.</p>

      <h3>Does my friend need the app installed?</h3>
      <p>Both players do, to take turns. If someone in the thread does not have it, the
      message they receive includes a link to install it.</p>

      <h3>Does it work in a group chat?</h3>
      <p>Yes. It supports group games as well as one-on-one threads.</p>

      <h2 id="pocket-poker">Pocket Poker</h2>
      <p>Pocket Poker has its own support page, with answers about chips, online tables, and
      ads: <a href="/pocketpoker/support.html">owlorchard.com/pocketpoker/support</a>.</p>

      <h2 id="refunds">Refunds</h2>
      <p>In-app purchases are handled entirely by Apple, so refunds go through Apple rather
      than through Owl Orchard. Visit
      <a href="https://reportaproblem.apple.com" rel="noopener">reportaproblem.apple.com</a>,
      sign in with your Apple Account, and select the purchase.</p>

      <h2>Contact</h2>
      <p>
        Owl Orchard LLC<br>
        Oregon, United States<br>
        <a href="mailto:{EMAIL}">{EMAIL}</a>
      </p>
    </div>
  </div>
</section>
"""
    page("support.html", "Support — Owl Orchard",
         "Support and frequently asked questions for Hex Chess, Politica, Prism, Card Games "
         "for iMessage, and Pocket Poker.", body, current="/support.html")


# ================================================================== privacy

UPDATED = "December 23, 2026"

RIGHTS = f"""
      <h2>Your rights</h2>
      <p>Privacy laws including the GDPR and the CCPA give you the right to access, correct,
      delete, and port the personal information a company holds about you, and to opt out of
      its sale. There is nothing here to disclose, correct, delete, or port. Personal
      information has never been sold or shared, and it never will be.</p>

      <h2>Changes to this policy</h2>
      <p>If this policy changes, the updated version is posted on this page with a new date.
      Material changes are noted in the app&rsquo;s release notes.</p>

      <h2>Contact</h2>
      <p>
        Owl Orchard LLC<br>
        Oregon, United States<br>
        <a href="mailto:{EMAIL}">{EMAIL}</a>
      </p>"""


def privacy_page(app, lede, inner, title=None, rights=RIGHTS, updated=UPDATED):
    body = f"""
<section class="hero {app['theme']}" style="padding-bottom:clamp(28px,4vw,40px)">
  <div class="wrap">
    <div class="prose">
      <span class="eyebrow">Privacy policy</span>
      <h1>{app['name']}</h1>
      <p class="lede">{lede}</p>
      <p class="small">Last updated {updated} &middot;
      <a href="/{app['slug']}">Back to {app['short']}</a> &middot;
      <a href="/privacy.html">All policies</a></p>
    </div>
  </div>
</section>

<section class="section {app['theme']}" style="padding-top:clamp(34px,5vw,50px)">
  <div class="wrap">
    <div class="prose">
{inner}
{rights}
    </div>
  </div>
</section>
"""
    page(app["privacy"].lstrip("/"),
         title or f"Privacy Policy — {app['short']} — Owl Orchard",
         f"Privacy policy for {app['short']}.", body,
         theme=app["theme"], icon=app["icon"])


def imessage_privacy(app):
    other = "Pocket Poker"
    children = f"""
      <h2>Children</h2>
      <p>{app['name']} does not knowingly collect information from children, and in fact
      collects none from anyone. There is no advertising, no user-generated content beyond the
      card moves players exchange in their own conversations, and no external links other than
      to Apple&rsquo;s own purchase and support pages.</p>
"""
    inner = f"""      <p>{app['name']} is published by Owl Orchard LLC, an Oregon limited liability company.
      This policy explains what the app does and does not do with information. The short
      version: it collects nothing, and there is no Owl Orchard server for anything to be
      collected to.</p>

      <h2>Information collected</h2>
      <p><strong>None.</strong> {app['name']} contains no analytics frameworks, no advertising
      frameworks, no crash-reporting services, no third-party software development kits, and no
      networking code of any kind. It does not transmit information to Owl Orchard LLC or to any
      third party, because it has no capability to do so.</p>
      <p>Your name, email address, phone number, contacts, location, device identifiers,
      advertising identifiers, and usage analytics are not collected. You are not tracked across
      apps or websites, and the app never asks for permission to do so because it never
      attempts it.</p>

      <h2>Information stored on your device</h2>
      <p>A small amount of data is stored locally so the app can remember your settings and
      what you own:</p>
      <ul>
        <li><strong>Game state and preferences</strong> &mdash; the games in progress in your
        conversations, and settings such as your selected card back.</li>
        <li><strong>Your wins</strong> &mdash; how many times you have won each game, and which
        finished games have been counted.</li>
        <li><strong>Card back ownership</strong> &mdash; a list of product identifiers for the card
        backs you have purchased, for example <code>Theme.Koi</code>. This lives in a shared app
        group container so that {app['name']} and {other} both recognize a purchase made in
        either one.</li>
      </ul>
      <p>This data stays on your device, apart from the copy in your own iCloud account described
      below. Owl Orchard cannot read either one.</p>

      <h2>iCloud</h2>
      <p>So that your card backs and your wins follow you to your other devices, the app writes a
      small amount of data to Apple&rsquo;s iCloud key-value storage:</p>
      <ul>
        <li><strong>Card backs</strong> &mdash; the same list of purchased card back identifiers.</li>
        <li><strong>Wins</strong>, from version 3.9.0 &mdash; how many times you have won each game on
        each of your devices. So that no win is counted twice, this includes a random ID the app makes
        up for each device and a short code for each finished game it has counted.</li>
      </ul>
      <p>None of it includes your name, who you played with, the cards or moves in a game, or
      anything from your messages.</p>
      <p>That data lives in your own iCloud account, governed by
      <a href="https://www.apple.com/legal/privacy/" rel="noopener">Apple&rsquo;s privacy policy</a>.
      Owl Orchard LLC has no access to it. You can turn it off by disabling iCloud Drive for the
      app in your device settings; new wins are then counted only on the device where you won them.
      Card backs stay available on the device where you bought them, and Restore Purchases brings
      them back elsewhere.</p>

      <h2>Your conversations</h2>
      <p>{app['name']} is an iMessage app. Game moves travel as messages inside your own Messages
      conversation, handled entirely by Apple&rsquo;s Messages framework and subject to Apple&rsquo;s
      encryption and privacy practices. They go to the people in your conversation. They never
      pass through any Owl Orchard system, and there is no ability to read, store, or recover
      them.</p>
      <p>The app does not access your contacts or your message history. It can see only the
      conversation it was opened in, and only the game data within it.</p>

      <h2>Purchases</h2>
      <p>Card backs are optional one-time in-app purchases processed entirely by Apple through
      StoreKit. Your payment method, billing address, and Apple Account details are never seen or
      handled by Owl Orchard. Apple provides only aggregate, anonymized sales reporting &mdash; unit
      counts and totals by territory &mdash; which cannot identify any individual purchaser.</p>
      <p>Refunds are handled by Apple at
      <a href="https://reportaproblem.apple.com" rel="noopener">reportaproblem.apple.com</a>.</p>
{children}
      <h2>Removing your data</h2>
      <p>To remove everything the app has stored on your device, delete the app. The copy in your
      iCloud account stays there, so your wins and card backs come back if you install the app
      again.</p>"""
    privacy_page(app,
        "This app collects nothing. It contains no analytics, no advertising, and no "
        "networking code of any kind.", inner)


POCKET_RIGHTS = f"""
      <h2>Your rights</h2>
      <p>Privacy laws including the GDPR and the CCPA give you the right to access, correct,
      delete, and port the personal information a company holds about you, and to opt out of
      its sale. For what Owl Orchard&rsquo;s server holds &mdash; your player ID, name, photo, chip
      wallet, and friends list &mdash; email the address below. Owl Orchard does not sell personal information.
      Where a law treats personalized advertising as selling or sharing your information, you can
      opt out in the app, under Ad Privacy Choices in the Chip Bank.</p>

      <h2>Changes to this policy</h2>
      <p>If this policy changes, the updated version is posted on this page with a new date.
      Material changes are noted in the app&rsquo;s release notes.</p>

      <h2>Contact</h2>
      <p>
        Owl Orchard LLC<br>
        Oregon, United States<br>
        <a href="mailto:{EMAIL}">{EMAIL}</a>
      </p>"""


def build_pocketpoker_privacy():
    a = BY["poker"]
    inner = """      <p>Pocket Poker is published by Owl Orchard LLC, an Oregon limited liability company.
      This policy explains what the app collects and why. The short version: to play online,
      the app keeps your chips on Owl Orchard&rsquo;s server, under a guest account or your Game
      Center sign-in, and its optional ads come from Google AdMob, personalized only if you allow
      it. If you let it see your Game Center friends, it seats you with them and tells you when
      they play. Nothing is sold.</p>

      <h2>Online play and your chips</h2>
      <p>Quick Play, private tables, and the Chip Bank work with or without Game Center.</p>
      <p><strong>As a guest.</strong> If you are not signed in to Game Center, the app makes a
      random key the first time you play online and keeps it in your iCloud Keychain, so it
      follows you to your other devices and survives a reinstall. The server turns that key into
      a player ID and an assigned nickname. It never learns your name, and a guest account has no
      photo, email address, or other contact details attached to it.</p>
      <p><strong>With Game Center.</strong> If you are signed in, Apple confirms to Owl
      Orchard&rsquo;s server who you are. The first time, your Game Center sign-in is linked to the
      guest account you were playing as, so you keep your chips. The server keeps:</p>
      <ul>
        <li><strong>Your Game Center player ID and display name.</strong> The ID is one Apple
        creates for Owl Orchard&rsquo;s games, not your Apple Account.</li>
        <li><strong>Your Game Center photo</strong>, if you have one, as a small image.</li>
      </ul>
      <p>Either way, the server keeps <strong>your chip wallet</strong>: your balance and each
      change to it (the tables you bought into and cashed out of, chip packs bought and refunded,
      chips from ads, and card backs bought with chips), and a running total of the chips you
      have won at Quick Play.</p>
      <p>The other players at your table see your display name and photo (a guest shows only an
      initial), your bets, and any cards you show at a showdown. The record of a table you have
      left is removed after about a month. Your wallet is kept so your chips are there when you
      come back.</p>

      <h2>Private tables and invite links</h2>
      <p>When you host a private table, the server gives it a six-character code. Anyone with the
      code, or the invite link you share
      (<code>poker.owlorchard.com/t/&hellip;</code>), can join it. The table and its code are
      cleared about ten minutes after the last player leaves. When an invite link is shared in a
      message, the device showing it fetches a preview picture from the server; the picture shows
      only the table code.</p>

      <h2>The Chips Won leaderboard</h2>
      <p>If you are signed in to Game Center, the app posts your total chips won at Quick Play to
      the Chips Won leaderboard in Game Center. Other Game Center players can see your score
      there, as Game Center&rsquo;s own settings allow. Guests are not on the leaderboard.</p>

      <h2>Game Center friends</h2>
      <p>The first time you tap Quick Play, Host, or Join, iOS asks whether Pocket Poker may see
      your Game Center friends. If you allow it, the app uses your friends list to seat you with
      friends who are already playing, and to tell you when a friend sits down or wins more chips
      than you. If you don&rsquo;t allow it, or you play as a guest, your friends list is never sent,
      and you are seated like anyone else.</p>
      <ul>
        <li><strong>At the tables.</strong> When you play online, the app sends your friends&rsquo;
        Game Center player IDs to the server with your connection. The server compares them with
        the other players&rsquo; lists, so two people who have each added the other can be dealt in
        together. Each player is told only about their own friends at the table. This copy of your
        list is kept only while you are at the tables.</li>
        <li><strong>For notifications.</strong> The server keeps your friends&rsquo; player IDs, the
        names your own Game Center shows for them, your time zone, and, if you allow notifications,
        a notification token for each of up to five of your devices. It also keeps a list of the
        players who have you in their friends list, and when it last told you about each friend.
        With these it sends two notifications through Apple&rsquo;s Push Notification service: when a
        friend sits down at a Quick Play table you could join, and when a friend&rsquo;s chips won
        pass yours. You hear about a friend, and they about you, only if you have each added the
        other, and a notification names your friend the way your own Game Center does. The server
        keeps the newest copy of these for as long as it keeps your account, and drops a device
        once Apple says it no longer takes notifications.</li>
      </ul>
      <p>While you have a seat, the app also tells Game Center which table you are at, so your
      Game Center friends can see you playing in Apple&rsquo;s Games app and join you from there. Someone
      who joins a private table that way waits at the door until the host or one of their friends
      at the table lets them in; while they wait, those players see their name and photo.</p>
      <p>You can change your answer about your friends list, and about notifications, at any time
      in the Settings app.</p>

      <h2>Server logs</h2>
      <p>Like any website, the server sees your device&rsquo;s IP address when the app connects. It
      is not stored with your wallet. It is used to limit how fast one address can sign in, and it
      can appear in the server&rsquo;s logs, which record each request and are kept for 7 days to
      keep the server running and fix problems. The server runs on Cloudflare, which hosts it for
      Owl Orchard.</p>

      <h2>Purchases</h2>
      <p>Chip packs and card backs are optional in-app purchases, processed entirely by Apple.
      Your payment method, billing address, and Apple Account details are never seen or handled
      by Owl Orchard. When you buy a chip pack, the app sends Apple&rsquo;s signed record of the
      transaction &mdash; its ID, the product, and the date &mdash; to Owl Orchard&rsquo;s server, so the
      chips are added exactly once. Apple tells the server about refunds, so refunded chips can
      be taken back.</p>
      <p>Refunds are handled by Apple at
      <a href="https://reportaproblem.apple.com" rel="noopener">reportaproblem.apple.com</a>.</p>

      <h2>Advertising</h2>
      <p>On iPhone and iPad, Pocket Poker offers optional rewarded ads for chips through Google
      AdMob (the Mac version has no ads). An ad plays only when you choose to watch one. Google&rsquo;s
      software is part of the app, and it loads an ad in advance so one is ready if you want it. To show ads,
      measure them, and prevent fraud, Google collects information such as device identifiers,
      your IP address and approximate location, information about your device and the app, and
      how you interact with ads, under
      <a href="https://policies.google.com/privacy" rel="noopener">Google&rsquo;s privacy policy</a>
      (see also <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">how
      Google uses information from apps that use its services</a>).</p>
      <p><strong>Personalized ads.</strong> Ads can be personalized, but only if you allow it.
      Nothing is asked when you open the app. The first time you tap to watch an ad:</p>
      <ul>
        <li>In the European Economic Area, the United Kingdom, and Switzerland, Google&rsquo;s consent
        form asks whether Google and its advertising partners may use your data for personalized
        ads. If you do not consent, the ads you see are not personalized.</li>
        <li>Then, unless you just declined that form, iOS asks whether Pocket Poker may track you
        across other companies&rsquo; apps and websites. If you allow it, your device&rsquo;s advertising
        identifier is available to Google to personalize and measure ads. If you ask the app not to
        track, it does not, and you can change your answer at any time in Settings &rsaquo; Privacy
        &amp; Security &rsaquo; Tracking.</li>
      </ul>
      <p>Your answers never change the chips an ad pays or how many ads you can watch. Where the law
      gives you a choice about personalized advertising &mdash; the EEA, the UK, Switzerland, and the
      US states with privacy laws &mdash; the Chip Bank shows <strong>Ad Privacy Choices</strong>, where
      you can change your answer or opt out.</p>
      <p>When you finish an ad, Google tells Owl Orchard&rsquo;s server so the chips can be added. That
      message carries a sealed code Google cannot read, so Google is not told who you are in the
      game.</p>

      <h2>Playing in Messages</h2>
      <p>Games in Messages travel as messages inside your own conversation, handled entirely by
      Apple&rsquo;s Messages framework and subject to Apple&rsquo;s encryption and privacy practices.
      They go to the people in the conversation and never pass through any Owl Orchard system.
      The app does not access your contacts or your message history.</p>

      <h2>On your device and in iCloud</h2>
      <p>Your settings, your stats, and the last chip balance the server sent are stored on your
      device. So that your stats and the card backs you own follow you to your other devices,
      they are also written to Apple&rsquo;s iCloud key-value storage, in your own iCloud account and
      governed by <a href="https://www.apple.com/legal/privacy/" rel="noopener">Apple&rsquo;s privacy
      policy</a>. Owl Orchard has no access to it. Card backs are shared with Card Games for
      iMessage the same way.</p>
      <p>If you ask to be told when your stack is full, the app schedules that notification on
      your device. Notifications about your friends come from Owl Orchard&rsquo;s server instead, as
      described under Game Center friends above.</p>

      <h2>Game Center</h2>
      <p>Achievements and your Game Center profile belong to Apple&rsquo;s Game Center, governed by
      Apple&rsquo;s privacy policy.</p>

      <h2>No real-money gambling</h2>
      <p>Pocket Poker is a simulated card game. Chips can be bought, but they have no cash value
      and cannot be cashed out, transferred, or exchanged for anything of value. The app involves
      no wagering of real money or real-world items, and it collects none of the identity or
      financial information that real-money gaming would require.</p>

      <h2>Children</h2>
      <p>Pocket Poker is not directed to children, and because it depicts simulated gambling it
      carries a mature age rating on the App Store. No information is knowingly collected from
      children.</p>

      <h2>Removing your data</h2>
      <p>To remove what the app has stored on your device, delete the app. To have Owl
      Orchard&rsquo;s server delete your player ID, name, photo, chip wallet, and friends list, email the address
      below with the Game Center name you play under. If you play as a guest, your account has no
      name or contact details attached, so tell us your chip balance and roughly when you last
      played, and we will find it with you. Once it is deleted, your chips are gone for good.</p>"""
    privacy_page(a,
        "To play online, Pocket Poker keeps your chips on Owl Orchard&rsquo;s server under your Game "
        "Center sign-in. Its optional ads come from Google AdMob, personalized only if you allow it. "
        "Nothing is sold.",
        inner, rights=POCKET_RIGHTS, updated=a["updated"])


HEXCHESS_RIGHTS = f"""
      <h2>Your rights</h2>
      <p>Privacy laws including the GDPR and the CCPA give you the right to access, correct,
      delete, and port the personal information a company holds about you, and to opt out of
      its sale. For what Owl Orchard&rsquo;s server holds &mdash; your player ID, name, photo, flag,
      rating, achievements, and games &mdash; email the address below. Your flag can be changed
      in the app at any time. Owl Orchard does not sell personal information or share it for
      advertising.</p>

      <h2>Changes to this policy</h2>
      <p>If this policy changes, the updated version is posted on this page with a new date.
      Material changes are noted in the app&rsquo;s release notes.</p>

      <h2>Contact</h2>
      <p>
        Owl Orchard LLC<br>
        Oregon, United States<br>
        <a href="mailto:{EMAIL}">{EMAIL}</a>
      </p>"""


def build_privacy_hexchess():
    a = BY["hexchess"]
    inner = """      <p>Hex Chess is published by Owl Orchard LLC, an Oregon limited liability company. This
      policy covers Hex Chess 2.0 and later on iPhone, iPad, and Mac, and its iMessage app; how
      earlier versions kept accounts is explained under <a href="#before-2">Accounts from before
      2.0</a>. The short version: games against the CPU and pass-and-play stay on your device.
      For online play, the app keeps an account on Owl Orchard&rsquo;s own server, under your Game
      Center sign-in or as a guest: your name, photo, flag, rating, and online games. There are
      no ads and no analytics, and nothing is sold.</p>

      <h2>Your account on the server</h2>
      <p>Every copy of the app has an account on Owl Orchard&rsquo;s server, made when the app first
      opens, so that it is ready for online play.</p>
      <p><strong>As a guest.</strong> If you are not signed in to Game Center, the app makes a
      random key and keeps it in this device&rsquo;s keychain. The server turns that key into a player
      ID. A guest account has no name, photo, rating, or contact details attached to it. A guest
      account nobody has used for 180 days is deleted.</p>
      <p><strong>With Game Center.</strong> If you are signed in to Game Center on the device, Apple
      confirms to Owl Orchard&rsquo;s server who you are each time the app opens, and a guest account
      you were playing as becomes yours. The server keeps:</p>
      <ul>
        <li><strong>Your Game Center player ID and nickname.</strong> The ID is one Apple creates for
        Owl Orchard&rsquo;s games, not your Apple Account. Your Game Center nickname is your name in
        Hex Chess.</li>
        <li><strong>Your Game Center photo</strong>, if you have one, as a small image.</li>
        <li><strong>Your flag</strong>: a country, taken at first from your device&rsquo;s region
        setting, which you can change in your profile. It is not your location.</li>
        <li><strong>Your rating</strong>, which starts at 1000, and <strong>the achievements you have
        earned</strong>, with the few counts behind them, such as how many games you have won.</li>
      </ul>
      <p>Achievements are also reported to Apple&rsquo;s Game Center.</p>

      <h2>Online games</h2>
      <p>The server referees every online game: the app sends it each of your moves, and it tells
      your opponent, decides how the game ended, and works out both players&rsquo; new ratings.
      Resignations and draw offers go through it too. While a game is being played, and for 7 days
      after it ends, the server keeps the whole game: who is playing, every move, and how it ended.
      A game nobody joins is deleted after 7 days. After that the server keeps only a short record
      of each game &mdash; its two players&rsquo; IDs, the result, the ratings before and after, and the
      day &mdash; so that ratings stay fair.</p>
      <p>Your opponent sees your name, flag, and rating, and your photo except in a Random Match,
      where strangers&rsquo; photos are not shown. While you wait for a Random Match, the server holds
      your place in the queue with your rating.</p>
      <p>When you host a game, the server gives it a six-letter code. Anyone with the code, or the
      invite link you share (<code>owlorchard.com/hexchess/join/&hellip;</code>), can join it. The
      invite page shows only the code.</p>

      <h2>The leaderboard</h2>
      <p>Players signed in to Game Center have a rating, and the 100 highest-rated are on the
      leaderboard, which everyone playing Hex Chess can see, with their name, flag, rating, and
      photo. Guests are not on it. Anyone playing Hex Chess who has your player ID, for example from
      a shared game, can see the same four things. Photos are served from the server&rsquo;s own web
      address, which anyone who has it can open. Owl Orchard may keep an offensive name off the
      leaderboard.</p>

      <h2>Notifications and the Lock Screen</h2>
      <p>If you allow notifications, the app sends the server a notification token for this device,
      with your choice under Settings &rsaquo; Online Turn Notification. The server keeps one token
      for each of your devices and uses it to tell you, through Apple&rsquo;s Push Notification service,
      when an opponent moves, resigns, or offers or accepts a draw. The notification names your
      opponent.</p>
      <p>While an online game is on your Lock Screen as a Live Activity, the app gives the server a
      token for it, and the server sends the game&rsquo;s position to it after each of your
      opponent&rsquo;s moves. That token is deleted when the game ends.</p>
      <p>The daily puzzle&rsquo;s reminder is scheduled on your device and involves no server.</p>

      <h2>Server logs and where data is kept</h2>
      <p>Like any website, the server sees your device&rsquo;s IP address when the app connects. It is
      not stored with your account. It is used to limit how fast one address can sign in or make
      games, and it can appear in the server&rsquo;s logs, which record each request and are kept for
      7 days to keep the server running and fix problems. The server, its database, and the photos
      run on Cloudflare, which hosts them for Owl Orchard. Data is encrypted in transit and at
      rest, and only Owl Orchard can reach it.</p>

      <h2>Sharing a finished game</h2>
      <p>When a game ends you can share it as a link. The link itself holds the whole game: its
      moves, how it ended, the names shown for both players, and, where a player has one, their
      player ID on the Hex Chess server, so the app can show their current name and picture.
      Nothing is uploaded when you share. When the link is opened, or a messaging app draws its
      preview, owlorchard.com reads it to draw the final board and the page, and keeps nothing:
      no copy of the game and no log of the link. Anyone the link reaches can read what it
      holds.</p>

      <h2>Playing nearby and over FaceTime</h2>
      <p>A game nearby goes over Bluetooth, straight between the two devices. While you look for
      someone, your device announces your name and flag to the devices near you that are looking
      too. Once you are paired, the two devices send each other the moves and a small copy of each
      player&rsquo;s photo. None of it passes through Owl Orchard&rsquo;s server, and games nearby are
      not rated. A game over a FaceTime call works the same way through Apple&rsquo;s SharePlay.</p>

      <h2>Playing in Messages</h2>
      <p>Games in the iMessage app travel as messages inside your own conversation, handled by
      Apple&rsquo;s Messages framework and subject to Apple&rsquo;s encryption and privacy practices. A
      message holds the moves of the game and an identifier Messages gives each person in the
      conversation, so the app can tell the two players apart. The iMessage app never contacts
      Owl Orchard&rsquo;s server, and it does not access your contacts or your message history.</p>

      <h2>On your device</h2>
      <p>Your settings, saved games, puzzle streak, and a copy of your profile are kept on your
      device, so the app works without a connection. The iMessage app shares the settings with the
      app, on the device. Deleting the app removes them.</p>

      <h2>Game Center</h2>
      <p>Achievements and your Game Center profile belong to Apple&rsquo;s Game Center, governed by
      <a href="https://www.apple.com/legal/privacy/" rel="noopener">Apple&rsquo;s privacy policy</a>.</p>

      <h2 id="before-2">Accounts from before 2.0</h2>
      <p>Hex Chess 1.x kept accounts in Google&rsquo;s Firebase, signed in with Apple, Google, or an
      email address and password. Hex Chess 2.0 moves online play to Owl Orchard&rsquo;s own server:</p>
      <ul>
        <li>When 2.0 is released, every signed-in 1.x account is copied to the server: its player
        ID, name, flag, rating, achievements, and photo, and, for an email-and-password account, the
        email address, but never the password. Until six months after 2.0, players still on 1.x go
        on playing each other on Firebase, and the server copies their ratings once a night.</li>
        <li>The first time 2.0 opens on a device that was signed in to 1.x, it sends that sign-in
        to the server once, so the server can join you to your account.</li>
        <li>2.0 offers Sign in with Apple and Google only to bring a 1.x account over, and makes no
        new accounts with them, or with an email address. If you sign in with Google, the server keeps your Google
        account&rsquo;s ID and a link to its profile picture, which the app shows ahead of your Game
        Center photo. An email address is used only to find your account if you write to support,
        and is never shown to anyone.</li>
        <li>Twelve months after 2.0, 1.x&rsquo;s sign-ins and player records are deleted from
        Firebase.</li>
      </ul>

      <h2>What is never collected</h2>
      <p>Hex Chess contains no advertising and no third-party analytics or attribution software. It
      does not collect your location, your contacts, or advertising identifiers, and it does not
      track you across other companies&rsquo; apps or websites.</p>

      <h2>Children</h2>
      <p>Hex Chess is a game for a general audience and is not directed to children. No
      information is knowingly collected from children beyond what any player&rsquo;s Game Center
      sign-in provides. If you believe a child&rsquo;s information is on the server, email the address
      below and it will be deleted.</p>

      <h2>Deleting your account</h2>
      <p>A 1.x account that has not moved to Game Center can be deleted in the app, from your
      profile. For any other account, email the address below with the Game Center nickname you
      play under. Deleting an account removes its player ID, name, photo, flag, rating,
      achievements, sign-ins, and notification tokens from the server. The short records of games
      you played keep a bare player ID, with no name, so that your opponents&rsquo; ratings stay
      right. The server&rsquo;s backups roll over within 30 days. To remove what the app keeps on your
      device, delete the app.</p>"""
    privacy_page(a,
        "Games against the CPU and pass-and-play stay on your device. For online play, Hex Chess "
        "keeps your name, photo, flag, rating, and games on Owl Orchard&rsquo;s server. No ads, no "
        "analytics, nothing sold.", inner,
        rights=HEXCHESS_RIGHTS, updated=a["updated"])


def build_privacy_politica():
    a = BY["politica"]
    inner = """      <p>Politica is published by Owl Orchard. This policy explains what the app does and does
      not do with information.</p>

      <h2>Information collected</h2>
      <p><strong>None.</strong> Politica has no account system, no analytics framework, no
      advertising framework, and no third-party tracking SDKs. Nothing about you or your use of
      the app is transmitted to Owl Orchard, because there is no Owl Orchard server involved at
      any point.</p>

      <h2>Your location</h2>
      <p>Politica uses your location for one purpose: to work out which state and congressional
      district you are in, so it can show your representatives. It is never sent to Owl Orchard.
      The lookup works like this:</p>
      <ul>
        <li><strong>Apple</strong> receives the coordinates, to say which state they are in. If you
        type a ZIP code instead, Apple receives the ZIP code and returns its approximate
        coordinates, which are then used the same way.</li>
        <li><strong>Your device</strong> compares the coordinates with the district maps built into
        the app. For most places, that settles it.</li>
        <li><strong>The U.S. Census Bureau</strong> receives the coordinates only when the built-in
        maps can&rsquo;t say for certain, for example close to a district border. Versions before
        1.1 ask the Census Bureau every time.</li>
      </ul>
      <p>No name, account, or device identifier is sent with any of these lookups. The last
      coordinates used are saved on your device, so your representatives can be refreshed without
      asking for your location again.</p>
      <p>Granting location access is optional. Any ZIP code works, not necessarily your own, and
      the app never needs location permission for it. The map is Apple Maps, and shows where you
      are only if you have granted location access.</p>

      <h2>Public data the app requests</h2>
      <p>To show you bills, votes, representatives, funders, and district demographics, the app
      requests public records directly from government and open-data services: Congress.gov,
      senate.gov, LegiScan, OpenFEC, the House Clerk&rsquo;s disclosure index, the Senate&rsquo;s electronic
      financial disclosure portal, and the U.S. Census Bureau. Some details come from other public
      sources, including Yahoo Finance for stock prices, the Urban Institute for universities, and
      the open-source congress-legislators project for committees and contact links.</p>
      <p>These requests carry only what is needed to fetch the record &mdash; for example a bill
      number, a stock symbol, or a district identifier. No account, device identifier, advertising identifier, or
      name is attached to them. As with any internet connection, the service being contacted can
      see your IP address, and its own privacy practices apply.</p>

      <h2>Information stored on your device</h2>
      <p>Bills, bill details and roll calls, your representative delegation, and map boundaries
      and demographics are cached locally so the app still works offline. Your bookmarked bills, the
      positions you mark on bills, the topics you follow, your settings, and the last location
      looked up are also stored on device. None of it is sent to Owl Orchard, and deleting the app
      removes it.</p>

      <h2>Notifications</h2>
      <p>Every notification, such as one for a bookmarked bill that changes status, is created by
      your own device. There is no push server, and no notification is sent from outside your phone.</p>

      <h2>Children</h2>
      <p>Politica is a reference app about public legislative records and collects no information
      from anyone, children included.</p>"""
    privacy_page(a,
        "Politica has no account and no analytics, and sends nothing about you to Owl Orchard. Your "
        "location is used only to look up your state and district, and a ZIP code works without "
        "location access at all.", inner, updated=a["updated"])


def build_privacy_prism():
    a = BY["prism"]
    inner = """      <p>Prism is published by Owl Orchard. This policy explains what the app does and does not
      do with information.</p>

      <h2>Information collected</h2>
      <p><strong>None.</strong> Prism has no account system, no analytics framework, no advertising
      framework, and no third-party tracking SDKs. No listening history is collected, and nothing
      about you or your use of the app is transmitted to Owl Orchard.</p>

      <h2>The audio Prism captures</h2>
      <p>Prism captures your Mac&rsquo;s system audio in order to visualize it. That audio is analysed
      in memory, frame by frame, and discarded. It is never recorded to disk, never uploaded, and
      never retained after the frame it drew.</p>

      <h2>Now-playing metadata</h2>
      <p>If you grant the optional Apple Events permission, Prism reads details of the track
      currently playing in Spotify or Music &mdash; its title, artist, and album and, from Spotify,
      the track&rsquo;s ID and artwork address &mdash; so it can show album art and match a preset to
      the song. This is read locally from the app that is already playing it. Without that
      permission, Prism makes none of the requests below.</p>

      <h2>The network requests Prism makes</h2>
      <p><strong>Preset matching.</strong> The current track&rsquo;s title is sent to the free public
      ReccoBeats API, which returns the song&rsquo;s tempo, energy, and mood. For Spotify, the
      track&rsquo;s Spotify ID is sent first, and the title only if that finds nothing. Results are cached on your Mac so a replayed track usually needs no further
      request. If the service is unreachable, Prism simply picks a preset without it.</p>
      <p><strong>Album art and genre.</strong> The current track&rsquo;s artist and album are sent to
      Apple&rsquo;s iTunes Search API, which returns the genre and, for Music, the cover art, which
      Prism then downloads from Apple. For Spotify, the cover art is downloaded from the address
      Spotify provides.</p>
      <p>No account, device identifier, or advertising identifier is attached to any of these
      requests. As with any internet connection, the service being contacted can see your IP
      address. Prism makes no other network requests of its own.</p>

      <h2>Information stored on your Mac</h2>
      <p>Prism stores your preferences, your preset library location, per-preset ratings, session
      history, and the cached track lookups described above &mdash; all locally, in standard app
      storage. Deleting the app removes it.</p>

      <h2>Children</h2>
      <p>Prism is a music visualizer and collects no information from anyone, children
      included.</p>"""
    privacy_page(a,
        "Prism records nothing it hears and keeps no listening history. To match presets and show "
        "album art, it looks up the current track, with no account or device identifier attached.",
        inner, updated=a["updated"])


def build_privacy_index():
    rows = "".join(f"""
      <a class="card {a['theme']} reveal" href="{a['privacy']}">
        <div class="card-top">
          <img class="icon" src="{a['icon']}" alt="" width="64" height="64" loading="lazy">
          <div>
            <h3>{a['short']}</h3>
            <p class="card-sub">{a['sub']}</p>
          </div>
        </div>
        <p class="desc">{s}</p>
        <div class="card-foot">
          <span class="pill">Updated {a.get('updated', UPDATED)}</span>
          <span class="more" aria-hidden="true">Read &rarr;</span>
        </div>
      </a>""" for a, s in [
        (BY["cardgames"],"Nothing collected. The app contains no networking code at all."),
        (BY["hexchess"], "Games against the CPU stay on your device. Online play keeps your "
                         "name, photo, flag, rating, and games on our server."),
        (BY["prism"],    "Nothing collected, nothing recorded. The current track is looked up "
                         "for preset matching and album art."),
        (BY["politica"], "Nothing collected. Location is used only to look up your state "
                         "and district."),
        (BY["poker"],    "Online play keeps your chips on our server under your Game Center "
                         "sign-in. Optional ads from Google AdMob, personalized only if you allow it."),
    ])
    body = f"""
<section class="hero">
  <div class="wrap">
    <div class="prose">
      <span class="eyebrow">Legal</span>
      <h1>Privacy policies</h1>
      <p class="lede">One policy per app, because the apps genuinely differ. Card Games for
      iMessage contains no networking code whatsoever; the others are specific about the things
      that do leave your device.</p>
      <p>What is true across all five: no third-party analytics, no tracking across apps or
      websites without your permission, and nothing sold. The one advertising framework is Google
      AdMob, in Pocket Poker, for its optional rewarded ads, which are personalized only if you
      allow it.</p>
    </div>
  </div>
</section>

<section class="section" style="padding-top:clamp(36px,5vw,52px)">
  <div class="wrap">
    <div class="appgrid">{rows}
    </div>
  </div>
</section>
"""
    page("privacy.html", "Privacy policies — Owl Orchard",
         "Privacy policies for Card Games for iMessage, Hex Chess, Prism, Politica, and Pocket "
         "Poker. No third-party analytics, no tracking without permission, nothing sold.",
         body)


def build_404():
    body = f"""
<section class="hero">
  <div class="wrap">
    <div class="prose">
      <span class="eyebrow">404</span>
      <h1>That page isn&rsquo;t here.</h1>
      <p class="lede">The link may be out of date, or something may have moved.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="/">Go to the home page</a>
        <a class="btn btn-ghost" href="/support.html">Support</a>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="prose">
      <h2>Or head straight to an app</h2>
      <ul>
        {"".join(f'<li><a href="/{a["slug"]}">{a["name"]}</a></li>' for a in APPS)}
      </ul>
      <p>If you followed a link from inside one of the apps and landed here, please say so at
      <a href="mailto:{EMAIL}">{EMAIL}</a> &mdash; that is a bug worth fixing.</p>
    </div>
  </div>
</section>
"""
    page("404.html", "Page not found — Owl Orchard",
         "That page could not be found.", body)


# ================================================================== extras

LASTMOD = "2026-12-22"      # the sitemap's date: the day the pages last changed

# Standalone favicon: the bare mark, no tile. Transparent background, so the
# colour has to follow the tab bar — brand green on light, cream on dark, via a
# prefers-color-scheme block (custom properties do not resolve in a favicon
# context, so the two colours are literal). viewBox is the mark's own bounding
# box (0..1600 x, 0..850 y) padded to a centred square.
OWL_FILE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-200 -575 2000 2000">
  <style>
    svg { color: #0f8a5c; }
    @media (prefers-color-scheme: dark) { svg { color: #f5f5f7; } }
  </style>
  <g fill="currentColor">
    <rect width="425" height="100"/>
    <rect x="1175" width="425" height="100"/>
    <path d="M800 730 900 850 700 850Z"/>
  </g>
  <g fill="none" stroke="currentColor" stroke-width="100">
    <circle cx="425" cy="425" r="375"/>
    <circle cx="1175" cy="425" r="375"/>
  </g>
</svg>
"""

ROBOTS = f"""User-agent: *
Allow: /

Sitemap: {SITE}/sitemap.xml
"""

# The ad sellers allowed to sell ads in the studio's apps (IAB app-ads.txt): Google AdMob, for Poker's
# rewarded ads. AdMob reads it from the developer website on the app's App Store listing.
APP_ADS = """google.com, pub-8402492093831742, DIRECT, f08c47fec0942fa0
"""

# Old addresses, still linked from outside, sent on to the pages that replaced them. Pocket Poker's pages
# moved to /pocketpoker, /pocketpoker/support and /pocketpoker/privacy, the addresses on its App Store
# listing. Then Hex Chess: /hexchess, the address its invites are under, is its page; and every invite,
# whatever its code, is served the one invite page (a 200 rewrite: the address stays the invite's).
# /hexchess and /cardgamesforimessage are each their page's address without the dashes. /hexchess is the
# Marketing URL on Hex Chess 2.0's App Store listing: don't take it away. New versions of both apps use
# the pages' own addresses, /hex-chess and /card-games-for-imessage.
REDIRECTS = f"""/about.html / 301
/about / 301
/poker-for-imessage.html /pocketpoker 301
/poker-for-imessage /pocketpoker 301
/privacy-poker.html /pocketpoker/privacy 301
/privacy-poker /pocketpoker/privacy 301
/hexchess /hex-chess 301
/cardgamesforimessage /card-games-for-imessage 301
{HEXCHESS_INVITE_PATH}* /hexchess/invite 200
"""

# Which app opens which of this site's links, for Apple: fetched by Apple's servers for each device the
# app is installed on. Hex Chess (team 4X76DT8A23, bundle id SawyerChristensen.Chexx, the same on iPhone,
# iPad and Mac) opens its invites, and a finished game's link (`SharedGame` in the Chexx repository),
# /hexchess/game?g=…&m=…, whatever its query: a Worker of the Chexx repository's, `hexchess-share`, answers
# that address in front of this site for everyone else, with the game's board. Another app's links go in
# as another entry of `details`.
APPLE_APP_SITE_ASSOCIATION = json.dumps({
    "applinks": {
        "details": [{
            "appIDs": ["4X76DT8A23.SawyerChristensen.Chexx"],
            "components": [
                {"/": HEXCHESS_INVITE_PATH + "*", "comment": "A Hex Chess game's invite"},
                {"/": "/hexchess/game", "comment": "A finished Hex Chess game, to step through"},
            ],
        }],
    },
}, indent=2) + "\n"

# The association file has no extension, so it is named JSON here, as Apple asks.
HEADERS = """/.well-known/apple-app-site-association
  Content-Type: application/json
"""


def build_extras():
    (OUT / "assets" / "owl.svg").write_text(OWL_FILE, encoding="utf-8")
    (OUT / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    (OUT / "app-ads.txt").write_text(APP_ADS, encoding="utf-8")
    (OUT / "_redirects").write_text(REDIRECTS, encoding="utf-8")
    (OUT / "_headers").write_text(HEADERS, encoding="utf-8")
    (OUT / ".well-known").mkdir(exist_ok=True)
    (OUT / ".well-known" / "apple-app-site-association").write_text(APPLE_APP_SITE_ASSOCIATION, encoding="utf-8")

    urls = ["/", "/support.html", "/privacy.html"]
    urls += ["/" + a["slug"] for a in APPS]
    urls += [a["privacy"] for a in APPS]
    urls += [a["support"] for a in APPS if a.get("support")]
    entries = "".join(
        f"\n  <url><loc>{SITE}{u}</loc><lastmod>{LASTMOD}</lastmod>"
        f"<priority>{'1.0' if u == '/' else '0.8' if not u.startswith('/privacy') else '0.4'}</priority></url>"
        for u in urls
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + entries + "\n</urlset>\n", encoding="utf-8")
    print(f"  owl.svg, robots.txt, app-ads.txt, _redirects, _headers, apple-app-site-association, "
          f"sitemap.xml ({len(urls)} urls)")


# ================================================================== main

if __name__ == "__main__":
    print("Building owlorchard.com ->", OUT)
    build_home()
    build_hexchess()
    build_hexchess_invite()
    build_hexchess_support()
    build_politica()
    build_prism()
    build_cardgames()
    build_poker()
    build_pocketpoker_support()
    # build_about()      not built: see the note above build_about
    build_support()
    build_privacy_index()
    build_privacy_hexchess()
    build_privacy_politica()
    build_privacy_prism()
    imessage_privacy(BY["cardgames"])
    build_pocketpoker_privacy()
    build_404()
    build_extras()
    print("done.")
