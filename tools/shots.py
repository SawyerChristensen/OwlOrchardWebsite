#!/usr/bin/env python3
"""Make the site's pictures from each app's App Store listing.

    python3 tools/shots.py            every app
    python3 tools/shots.py poker      one app

Reads the listing slides where each app's collection keeps them (SLIDES below), and writes, into
public/assets/:

    shots/<app>/<language>/<n>-<width>.webp   one file per slide and width: never a joined panorama
    <app>-icon.png                            the app's icon, 384 px, all five framed alike
    og/<app>.jpg, og/owlorchard.jpg           link previews, 1200 x 630

Run it when a listing's slides change, then tools/build.py: SHOTS in build.py names how many slides
each app has, which languages, and their alt text. A new language is a new entry here and its code in
that app's `langs` there; the page's script shows it to a browser set to that language.

Needs Pillow (python3 -m pip install pillow). The site itself still has no build step."""

import pathlib, sys
from PIL import Image, ImageDraw

HOME = pathlib.Path.home()
HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "public" / "assets"
SRC = HERE / "shots-src"      # the two pictures that exist nowhere but the App Store (see below)


def numbered(folder, name, numbers):
    return [HOME / folder / name.format(n) for n in numbers]


POKER = "PocketPokerCollection/ASC Listing/Main iPhone Localized"
CARDS = "DeckedOutCollection/ASC Listing/iPhone Localized"
HEX = "HexChessCollection/Updated Listing 2.0"
PRISM = HOME / "PrismCollection/ASCListing"

# Each app's slides, in the store's order, per language. English is the page's own; another language
# is shown to a browser set to it. A language may hold fewer slides than English: the rest stay English.
SLIDES = {
    "cardgames": {
        "en": numbered(f"{CARDS}/English", "English_iPhone_{:02d}.jpg", range(1, 7)),
        "de": numbered(f"{CARDS}/German", "German_iPhone_{:02d}.jpg", range(1, 7)),
    },
    "hexchess": {   # 2.0's listing
        "en": numbered(f"{HEX}/English/iPhone", "iPhone_{}.jpg", range(1, 6)),
        "de": numbered(f"{HEX}/German/iPhone", "iPhone_{}.jpg", range(1, 6)),
    },
    "prism": {
        # The store's order: the title slide, then 04, 03, 02. The English title slide as it is on the
        # store (with the stars) was only ever exported localized, so it is the store's own copy.
        "en": [SRC / "prism-en-1.jpg", PRISM / "prismASCListing_04.jpg",
               PRISM / "prismASCListing_03.jpg", PRISM / "prismASCListing_02.png"],
        "de": [PRISM / "localized/prismASCListing_01_de-DE.png"],   # the one slide with words
    },
    "politica": {   # English only: the app speaks English and Spanish
        "en": numbered("PolityCollection/iPhone Listing", "PoliticaListing_{:02d}.jpg", range(1, 12, 2)),
    },
    "poker": {
        "en": numbered(f"{POKER}/English", "English_iPhone_{:02d}.jpg", range(1, 9)),
        "de": numbered(f"{POKER}/German", "German_iPhone_{:02d}.jpg", range(1, 9)),
    },
}

# Two widths of each slide; the page's srcset lets the browser take the one it needs.
WIDTHS = {"tall": (400, 720), "wide": (800, 1600)}

# Icons: each app's Liquid Glass render, 1024 px, filling its canvas with clear corners. Card Games'
# render is paler than the icon on the store, so its icon is the store's artwork, cut to that shape.
ICONS = {
    "cardgames": SRC / "cardgames-artwork-1024.png",
    "hexchess": HOME / "HexChessCollection/HexChessLGAppIcon.png",
    "prism": HOME / "PrismCollection/PrismLGAppIcon.png",
    "politica": HOME / "PolityCollection/App Icon/PolityLGAppIcon.png",
    # Pocket Poker's newest icon, the one the GitHub profile README shows (its assets/pocket-poker-icon.png
    # is this picture at 512 px): the chip larger and flat, on black.
    "poker": HOME / "PocketPokerCollection/newiOS26PPLook.png",
}
ICON_SHAPE = ICONS["hexchess"]     # whose corners Card Games' artwork is cut to
ICON_SIZE = 384

# The backdrop behind each app's link preview: the app's own colour, dark.
OG_BACK = {
    "cardgames": ((14, 62, 44), (8, 36, 26)),
    "hexchess": ((92, 56, 20), (48, 28, 10)),
    "prism": ((0, 0, 0), (0, 0, 0)),
    "politica": ((10, 48, 100), (6, 26, 58)),
    "poker": ((60, 14, 16), (22, 8, 10)),
}


def shape(im):
    return "wide" if im.width > im.height else "tall"


def make_slides(app):
    for lang, files in SLIDES[app].items():
        out = ASSETS / "shots" / app / lang
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.webp"):
            old.unlink()
        total = 0
        for n, path in enumerate(files, 1):
            im = Image.open(path).convert("RGB")
            for width in WIDTHS[shape(im)]:
                small = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
                file = out / f"{n}-{width}.webp"
                small.save(file, "WEBP", quality=80, method=6)
                total += file.stat().st_size
        first = Image.open(files[0])
        print(f"  {app}/{lang}: {len(files)} slides, {first.width} x {first.height}, {total // 1024} KB")


def make_icon(app):
    im = Image.open(ICONS[app]).convert("RGBA")
    if app == "cardgames":
        im.putalpha(Image.open(ICON_SHAPE).convert("RGBA").resize(im.size, Image.LANCZOS).getchannel("A"))
    im.resize((ICON_SIZE, ICON_SIZE), Image.LANCZOS).save(ASSETS / f"{app}-icon.png", optimize=True)


def gradient(size, top, bottom):
    w, h = size
    column = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        column.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return column.resize(size)


def rounded(im, radius):
    """`im` with rounded corners, drawn four times the size and brought down, so they are smooth."""
    mask = Image.new("L", (im.width * 4, im.height * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), radius * 4, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask.resize(im.size, Image.LANCZOS))
    return out


def make_og(app):
    W, H = 1200, 630
    files = SLIDES[app]["en"]
    first = Image.open(files[0]).convert("RGB")
    if shape(first) == "wide":      # a Mac app: its title slide, filling the card
        scale = max(W / first.width, H / first.height)
        im = first.resize((round(first.width * scale), round(first.height * scale)), Image.LANCZOS)
        card = im.crop(((im.width - W) // 2, 0, (im.width - W) // 2 + W, H))
    else:                           # the first four slides, side by side
        card = gradient((W, H), *OG_BACK[app]).convert("RGBA")
        height, gap = 540, 26
        slides = []
        for path in files[:4]:
            im = Image.open(path).convert("RGB")
            slides.append(rounded(im.resize((round(im.width * height / im.height), height), Image.LANCZOS), 22))
        x = (W - sum(s.width for s in slides) - gap * (len(slides) - 1)) // 2
        for s in slides:
            card.alpha_composite(s, (x, (H - height) // 2))
            x += s.width + gap
        card = card.convert("RGB")
    (ASSETS / "og").mkdir(exist_ok=True)
    card.save(ASSETS / "og" / f"{app}.jpg", quality=86, optimize=True)


def owl(width, colour=(255, 255, 255)):
    """The mark, as build.py's OWL draws it: 1600 x 850 units."""
    s = width * 4 / 1600
    im = Image.new("RGBA", (round(1600 * s), round(850 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 425 * s, 100 * s), fill=colour)
    d.rectangle((1175 * s, 0, 1600 * s, 100 * s), fill=colour)
    d.polygon([(800 * s, 730 * s), (900 * s, 850 * s), (700 * s, 850 * s)], fill=colour)
    for cx in (425, 1175):      # a ring: centre line at r = 375, stroke 100
        d.ellipse(((cx - 425) * s, 0, (cx + 425) * s, 850 * s), outline=colour, width=round(100 * s))
    return im.resize((width, round(width * 850 / 1600)), Image.LANCZOS)


def make_site_og():
    """The studio's own link preview: the mark on its green, over the five icons."""
    W, H = 1200, 630
    card = gradient((W, H), (38, 178, 124), (14, 122, 80)).convert("RGBA")
    mark = owl(300)
    card.alpha_composite(mark, ((W - mark.width) // 2, 122))
    size, gap = 116, 30
    x = (W - 5 * size - 4 * gap) // 2
    for app in SLIDES:
        icon = Image.open(ASSETS / f"{app}-icon.png").convert("RGBA").resize((size, size), Image.LANCZOS)
        card.alpha_composite(icon, (x, 388))
        x += size + gap
    (ASSETS / "og").mkdir(exist_ok=True)
    card.convert("RGB").save(ASSETS / "og" / "owlorchard.jpg", quality=88, optimize=True)


if __name__ == "__main__":
    apps = sys.argv[1:] or list(SLIDES)
    for app in apps:
        make_slides(app)
        make_icon(app)
        make_og(app)
    make_site_og()
    print("done: now run tools/build.py")
