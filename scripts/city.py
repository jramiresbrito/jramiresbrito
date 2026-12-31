#!/usr/bin/env python3
"""The banner of my GitHub profile: a pixel city of Belo Horizonte built from public data.

Each building is one week of my last year on GitHub. More contributions make a taller
building, and each lit floor at the top is a day with work on it. The guest tower has one
window per visitor who asked for one, and the light board shows my newest articles.

A README runs no code, so the picture is cut into pieces, and each piece is a link. Every
piece exists three times: wide by night, wide by day, and a phone shape that holds both.
(GitHub rewrites each rule that names the color scheme, so a rule cannot ask for a small
screen and a dark theme at once.) A piece takes the same share of the width in both
shapes, so the rows always close.

    python3 scripts/city.py            read the data, draw, and update README.md
    python3 scripts/city.py --offline  draw from the data saved by the last run
"""
import datetime as dt
import html
import json
import math
import pathlib
import random
import re
import sys
import unicodedata
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
USER = "jramiresbrito"
SKY, STREET = 98, 41  # the height of the sky row and of one street row
GROUND = SKY + 34  # where the upper street's houses stand
LOWER = SKY + STREET + 34  # and those of the lower street
ROAD = SKY + 2 * STREET
H = ROAD + 17
W = 480  # 240 on a phone; both divide by 3 (the shops) and by 8 (the guest tower)

NIGHT = {
    "s0": "#0a0e24", "s1": "#11163a", "s2": "#1e1b4e", "s3": "#3a2461", "s4": "#6a3168", "s5": "#a8475f", "s6": "#de7a55",
    "sun": "#f6efd2", "sunb": "#d9cfae", "star": "#cfd6ff", "cloud": "#2a2658",
    "h0": "#2b1f4f", "h1": "#1c1840", "h2": "#141333",
    "b0": "#232650", "b1": "#2d2454", "b2": "#1c2d50", "b3": "#38264f", "b4": "#20224a",
    "e": "#3d3f73", "w": "#12132f", "l0": "#ffd27a", "l1": "#ffb04f", "l2": "#fff0c0", "roof": "#454878", "tank": "#3f6fb0", "ant": "#6b6ea0", "red": "#ff5a4d",
    "road": "#171731", "walk": "#2c2c50", "line": "#c9a95a", "curb": "#40406a",
    "g0": "#1d4a45", "g1": "#2b6654", "y0": "#c98a1c", "y1": "#f2bd3d", "p0": "#8d3f7c", "p1": "#cf6aa6", "trunk": "#3a2a3a",
    "white": "#cdd3ee", "blue": "#4f79c4", "shade": "#8d94bd", "shop": "#2a2147", "shopd": "#1b1532", "sign": "#120f26", "lamp": "#ffe2a0", "glow": "#ffd27a", "ink": "#ffe9b8",
    "a0": "#e2574c", "a1": "#3aa6a0", "a2": "#e9a23b", "a3": "#7d6be0", "a4": "#e8743b", "phone": "#f07a24", "bb": "#2f8fd0", "busd": "#1d5f94", "glass": "#ffe2a0",
    "n0": "#5ff0ff", "n1": "#ff5fa8", "n2": "#ffd27a", "pan": "#0d0b22", "panb": "#4a4c80", "led": "#ff9d3b", "ledo": "#2a1c1c", "t0": "#3b3470", "t1": "#5a4fa0", "st": "#26244a", "st2": "#312f5c", "st3": "#1d1b3a",
}
DAY = {
    "s0": "#57aee6", "s1": "#6cbcec", "s2": "#84caf0", "s3": "#9fd8f3", "s4": "#bde5f4", "s5": "#d9f0f1", "s6": "#f2f3e2",
    "sun": "#fff2b0", "sunb": "#fff2b0", "star": "#ffffff00", "cloud": "#ffffff",
    "h0": "#9cc7b4", "h1": "#74ad8f", "h2": "#4f8f72",
    "b0": "#ecd9b6", "b1": "#d99e7e", "b2": "#c3d3d6", "b3": "#f1e8d8", "b4": "#b7c6a4",
    "e": "#ffffff", "w": "#7d98a6", "l0": "#3f6f8c", "l1": "#4f86a5", "l2": "#2f5a75", "roof": "#8a7f78", "tank": "#3f8fe0", "ant": "#6b6b72", "red": "#e2574c",
    "road": "#6d7280", "walk": "#d8d3c6", "line": "#f7e3a1", "curb": "#b5afa2",
    "g0": "#3f8a4f", "g1": "#66b060", "y0": "#e0a21e", "y1": "#ffd23f", "p0": "#c25a98", "p1": "#f08fc0", "trunk": "#7a5a44",
    "white": "#ffffff", "blue": "#3f78d0", "shade": "#c9d2dc", "shop": "#fbf3e2", "shopd": "#7a6a5c", "sign": "#2a2434", "lamp": "#8f8f99", "glow": "#ffffff00", "ink": "#fff6dc",
    "a0": "#e2574c", "a1": "#2f9d96", "a2": "#f0a830", "a3": "#7463d8", "a4": "#e8743b", "phone": "#f07a24", "bb": "#2f8fd0", "busd": "#1d5f94", "glass": "#dff1fa",
    "n0": "#1f7fb8", "n1": "#d8433f", "n2": "#6a5a4c", "pan": "#fffaf0", "panb": "#8a7f78", "led": "#ff9d3b", "ledo": "#33262a", "t0": "#7463d8", "t1": "#9a8cf0", "st": "#b9ab95", "st2": "#cbbfa9", "st3": "#9d8f7a",
}
FONT = {  # 3 x 5
    "A": "757 55", "B": "656 56", "C": "744 47", "D": "655 56", "E": "746 47", "F": "746 44", "G": "745 57", "H": "557 55", "I": "722 27", "J": "111 57",
    "K": "556 55", "L": "444 47", "M": "577 55", "N": "655 55", "O": "755 57", "P": "757 44", "R": "656 55", "S": "747 17", "T": "722 22", "U": "555 57",
    "V": "555 52", "X": "552 55", "Y": "552 22", "Z": "712 47", ".": "000 02", " ": "000 00", "'": "220 00", "W": "555 77", "Q": "755 71",
    "0": "755 57", "1": "262 27", "2": "717 47", "3": "717 17", "4": "557 11", "5": "747 17", "6": "747 57", "7": "711 11", "8": "757 57", "9": "757 17",
    ",": "000 24", ":": "020 20", "-": "007 00", "?": "712 02", "!": "222 02", "+": "027 20", "*": "052 50", "&": "252 56", "/": "112 44",
}
BIG = {  # 5 x 7, for the signs
    "A": "14.17.17.31.17.17.17", "B": "30.17.17.30.17.17.30", "C": "14.17.16.16.16.17.14", "D": "30.17.17.17.17.17.30", "E": "31.16.16.30.16.16.31",
    "F": "31.16.16.30.16.16.16", "G": "14.17.16.23.17.17.14", "H": "17.17.17.31.17.17.17", "I": "14.4.4.4.4.4.14", "J": "1.1.1.1.1.17.14",
    "K": "17.18.20.24.20.18.17", "L": "16.16.16.16.16.16.31", "M": "17.27.21.21.17.17.17", "N": "17.25.21.19.17.17.17", "O": "14.17.17.17.17.17.14",
    "P": "30.17.17.30.16.16.16", "R": "30.17.17.30.20.18.17", "S": "15.16.16.14.1.1.30", "T": "31.4.4.4.4.4.4", "U": "17.17.17.17.17.17.14",
    "W": "17.17.17.21.21.27.17", "Y": "17.17.10.4.4.4.4",
}
ICONS = {  # what each shop shows in its window; one letter is one colour
    "ABOUT ME": ("..kkk..", ".kfffk.", ".fdfdf.", ".fffff.", "..kkk..", ".aaaaa."),
    "MY WORK": ("kkkkkkk", "kg....k", "k.g...k", "kg.gg.k", "kkkkkkk", "..kkk.."),
    "MY ROOM": ("...aa..", "..aaaa.", ".aaaaaa", "...k...", "...k...", "..kkk.."),
    "BLACK MAGE": ("...bb..", "..bbb..", ".bbbbb.", "yyyyyyy", ".kykyk.", ".bbbbb."),
    "MODS": (".rrrrr.", ".rwwwr.", ".rwgwr.", ".rwwwr.", ".rrrrr.", "..rrr.."),
    "ARTICLES": (".......", "www.www", "wkw.wkw", "www.www", "wkw.wkw", "wwwwwww"),
}
INKS = {"k": "sign", "f": "a2", "d": "sign", "a": "a4", "g": "g1", "b": "a3", "y": "y1", "r": "a0", "w": "white"}
CLIP = [0, 0, W, H]  # only what is inside is drawn, so a slice of the city stays small
SHOPS = [  # sign, awning colour, address, what it is; three on each street
    ("ABOUT ME", "a4", "https://joaoramires.xyz/about/", "About me: my career and my CV"),
    ("MY WORK", "a1", "https://joaoramires.xyz/projects/", "My work: AI agents, accounting systems and more"),
    ("MY ROOM", "a2", "https://joaoramires.xyz/", "My 3D room: walk in and look around"),
    ("BLACK MAGE", "a3", "https://joaoramires.xyz/projects/black-mage/", "Black Mage: a game I co-author"),
    ("MODS", "a0", "https://mods.joaoramires.xyz/", "New Bark Town: my Pokémon Gold mods"),
    ("ARTICLES", "a1", "https://joaoramires.xyz/writing/", "My articles on applied AI engineering"),
]


GUEST_URL = "https://github.com/jramiresbrito/jramiresbrito/issues/new?template=window.md&title=Light+my+window"
FEED = "https://joaoramires.xyz/rss.xml"


def read_titles():
    req = urllib.request.Request(FEED, headers={"User-Agent": "city"})
    feed = urllib.request.urlopen(req, timeout=30).read().decode()
    found = re.findall(r"<item>.*?<title>(.*?)</title>", feed, re.S)[:4]
    return [html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", x)).strip() for x in found]


def read_days():
    """The calendar that every visitor of the profile sees: no token, so nothing private."""
    req = urllib.request.Request("https://github.com/users/%s/contributions" % USER, headers={"User-Agent": "city"})
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    ids = dict(re.findall(r'data-date="(\d{4}-\d\d-\d\d)"[^>]*?\bid="([^"]+)"', page))
    tips = {i: t for i, t in re.findall(r'<tool-tip[^>]*?\bfor="([^"]+)"[^>]*>([^<]*)<', page)}
    days = {}
    for date, i in ids.items():
        n = re.match(r"\s*([\d,]+) contribution", tips.get(i, ""))
        days[date] = int(n.group(1).replace(",", "")) if n else 0
    if len(days) < 300 or not any(days.values()):
        raise ValueError("GitHub's calendar could not be read (%d days): nothing written" % len(days))
    return dict(sorted(days.items()))


def weeks(days):
    out = {}
    for d, n in days.items():
        day = dt.date.fromisoformat(d)
        first = day - dt.timedelta(days=(day.weekday() + 1) % 7)
        out.setdefault(first, [0] * 7)[(day - first).days] = n
    return sorted(out.items())[-53:]


class Layer:
    """Rectangles, gathered by colour so that each colour is one path."""

    def __init__(self):
        self.by = {}

    def r(self, x, y, w, h, c):
        x1, y1 = min(x + w, CLIP[2]), min(y + h, CLIP[3])
        x, y = max(x, CLIP[0]), max(y, CLIP[1])
        w, h = x1 - x, y1 - y
        if w > 0 and h > 0:
            self.by.setdefault(c, []).append("M%d %dh%dv%dh-%dz" % (x, y, w, h, w))

    def text(self, x, y, s, c):
        for ch in s:
            rows = FONT[ch].replace(" ", "")
            for j, v in enumerate(rows):
                for i in range(3):
                    if int(v) & (4 >> i):
                        self.r(x + i, y + j, 1, 1, c)
            x += 4

    def big(self, x, y, s, c, k=1):
        for ch in s:
            for j, v in enumerate(BIG[ch].split(".") if ch in BIG else ()):
                for i in range(5):
                    if int(v) & (16 >> i):
                        self.r(x + i * k, y + j * k, k, k, c)
            x += 6 * k

    def svg(self):
        return "".join('<path class="%s" d="%s"/>' % (c, "".join(d)) for c, d in self.by.items())


def hills(L, base, amp, seed, c):
    rnd = random.Random(seed)
    ph = [rnd.random() * 6.3 for _ in range(4)]
    for x in range(0, W, 2):
        y = base - amp * (0.5 + 0.28 * math.sin(x / 61 + ph[0]) + 0.16 * math.sin(x / 23 + ph[1]) + 0.08 * math.sin(x / 9 + ph[2]))
        L.r(x, round(y), 2, GROUND - round(y), c)


def tree(L, x, kind, rnd, GROUND=GROUND):
    if kind == "palm":
        L.r(x + 3, GROUND - 25, 1, 25, "trunk")
        for dx, dy, w in ((0, 3, 2), (1, 1, 2), (2, 0, 3), (4, 1, 2), (5, 3, 2), (1, 2, 1), (5, 2, 1)):
            L.r(x + dx, GROUND - 29 + dy, w, 1, "g1")
        L.r(x + 2, GROUND - 28, 3, 2, "g0")
        return
    a, b = {"ipe": ("y0", "y1"), "pink": ("p0", "p1"), "green": ("g0", "g1")}[kind]
    L.r(x + 5, GROUND - 7, 2, 7, "trunk")
    for dx, dy, w, h in ((1, 6, 10, 5), (2, 3, 8, 3), (4, 1, 5, 2)):
        L.r(x + dx, GROUND - 18 + dy, w, h, a)
    for _ in range(16):
        L.r(x + 1 + rnd.randrange(10), GROUND - 16 + rnd.randrange(8), 1, 1, b)
    L.r(x + 3, GROUND - 16, 4, 2, b)


def church(L, x):
    """Sao Francisco de Assis, in Pampulha: Niemeyer's row of curved vaults."""
    def vault(x0, w, h):
        for i in range(w):
            t = (i + 0.5) / w * 2 - 1
            y = round(h * (1 - t * t) ** 0.62)
            L.r(x0 + i, GROUND - y, 1, y, "white")
            L.r(x0 + i, GROUND - y, 1, 1, "shade")
            if 2 <= i < w - 2 and y > 5:
                L.r(x0 + i, GROUND - y + 3, 1, y - 3, "blue")
                if (i * 7 + w) % 5 < 2:
                    L.r(x0 + i, GROUND - max(3, y // 2), 1, 2, "white")
    vault(x + 9, 9, 9)
    vault(x + 17, 20, 17)
    vault(x + 36, 9, 9)
    vault(x + 44, 7, 7)
    for i in range(26):  # the bell tower gets narrower toward the street
        L.r(x + 2 + (i > 13), GROUND - 26 + i, 4 - (i > 13) * 1, 1, "white" if i % 3 else "shade")


def obelisk(L, x):
    """The Pirulito of Praca Sete."""
    L.r(x, GROUND - 3, 9, 3, "shade")
    L.r(x + 1, GROUND - 6, 7, 3, "white")
    L.r(x + 3, GROUND - 30, 3, 24, "white")
    L.r(x + 5, GROUND - 30, 1, 24, "shade")
    L.r(x + 4, GROUND - 33, 1, 3, "white")


def lamp(L, glow, x, g):
    L.r(x + 1, g - 19, 1, 24, "ant")
    L.r(x + 1, g - 19, 4, 1, "ant")
    L.r(x + 4, g - 18, 2, 1, "lamp")
    glow.r(x, g + 5, 10, 1, "glow")
    glow.r(x + 2, g + 4, 6, 1, "glow")


def phone(L, x, g):
    """The orelhao, the big ear."""
    L.r(x + 4, g - 12, 1, 12, "ant")
    for dy, a, b in ((0, 2, 5), (1, 1, 7), (2, 0, 9), (3, 0, 9), (4, 0, 9), (5, 0, 8), (6, 1, 6)):
        L.r(x + a, g - 16 + dy, b, 1, "phone")
    L.r(x + 3, g - 13, 4, 4, "shopd")


def shop_width(name):
    return max(len(name) * 6 + 7, 46)


def shop(x, g, name, awn):
    L, show = Layer(), Layer()
    w = shop_width(name)
    top = g - 31
    L.r(x, top, w, 31, "shop")
    L.r(x - 1, top - 1, w + 2, 1, "shopd")
    L.r(x + 1, top + 1, w - 2, 11, "sign")
    L.big(x + (w - len(name) * 6 + 1) // 2, top + 3, name, "ink")
    for i in range(0, w + 2, 3):
        a = i // 3 % 2
        L.r(x - 1 + i, top + 13, min(3, w + 2 - i), 5 - a, awn if a else "white")
    L.r(x + w - 13, g - 12, 9, 12, "shopd")
    L.r(x + w - 12, g - 11, 7, 11, awn)
    L.r(x + w - 11, g - 10, 5, 4, "glass")
    L.r(x + w - 7, g - 5, 1, 1, "ink")
    L.r(x + 3, g - 12, w - 19, 9, "shopd")
    L.r(x + 4, g - 11, w - 21, 7, "glass")
    ix = x + 4 + (w - 21 - 7) // 2
    for j, row in enumerate(ICONS[name]):
        for i, c in enumerate(row):
            if c != ".":
                show.r(ix + i, g - 10 + j, 1, 1, INKS[c])
    return L.svg() + show.svg()


def tower(x, bw, n, days, top, seed):
    """One week: the lit floors at the top are its days with work on them."""
    rnd = random.Random(seed)
    base, L = "b%d" % rnd.randrange(5), Layer()
    h = GROUND - top
    L.r(x, top, bw, h, base)
    L.r(x, top, 1, h, "e")
    L.r(x, top, bw, 1, "roof")
    kind = rnd.randrange(5)
    if n and kind == 0:
        L.r(x + bw // 2, top - 7, 1, 7, "ant")
    elif n and kind == 1:
        L.r(x + bw // 2 - 1, top - 3, 3, 3, "tank")
        L.r(x + bw // 2 - 1, top - 3, 3, 1, "e")
    elif n and kind == 2:
        L.r(x + 1, top - 2, bw - 2, 2, "roof")
    lit = []
    for f in range((h - 4) // 4):
        y = top + 3 + f * 4
        on = f < 7 and days[f] > 0
        for i, wx in enumerate((x + 2, x + 5) if bw > 4 else (x + 2,)):
            c = "l%d" % rnd.randrange(3) if on or rnd.random() < 0.22 else "w"
            if c != "w" and rnd.random() < 0.12:
                lit.append((wx, y, c))
                c = "w"
            L.r(wx, y, 1, 2, c)
    blink = [Layer(), Layer(), Layer()]
    for wx, y, c in lit:
        blink[(wx + y) % 3].r(wx, y, 1, 2, c)
    if n and kind == 0:
        blink[1].r(x + bw // 2, top - 8, 1, 1, "red")
    return L.svg() + "".join('<g class="k%d">%s</g>' % (k, b.svg()) for k, b in enumerate(blink) if b.by)


def neon(x, y, k):
    """The sign on the roofs: posts behind the buildings, the board in front of them."""
    L, lit, flick, posts = Layer(), Layer(), Layer(), Layer()
    w = 71 * k + 12 if k > 2 else 166
    top = 10 + 7 * k
    h = top + 15
    for px in range(x + 8, x + w, 30):
        posts.r(px, y + h, 2, GROUND - y - h, "ant")
        for i in range(0, 30 if px + 30 < x + w else 0, 2):
            posts.r(px + i, y + h + i // 3, 2, 1, "ant")
    L.r(x, y, w, h, "panb")
    L.r(x + 1, y + 1, w - 2, h - 2, "pan")
    cx = x + (w - 70 * k) // 2
    lit.big(cx, y + 9, "JOAO", "n0", k)
    lit.big(cx + 28 * k, y + 9, "RAMI  S", "n1", k)
    lit.big(cx + 58 * k, y + 9, "E", "n1", k)
    flick.big(cx + 52 * k, y + 9, "R", "n1", k)
    for i, dy in ((0, 1), (1, 0), (2, 1), (3, 0)):  # the tilde
        lit.r(cx + 12 * k + 1 + i * k, y + 3 + dy * 2, k, 2, "n0")
    title = "SENIOR APPLIED AI ENGINEER"
    lit.big(x + (w - len(title) * 6 + 1) // 2, y + top + 4, title, "n2")
    return posts.svg(), L.svg() + lit.svg() + '<g class="k2">%s</g>' % flick.svg()


def guest_tower(guests):
    """One window per visitor, the newest at the top."""
    L, on, cols = Layer(), [], 5 if W > 300 else 4
    tw = cols * 5 + 3
    x, top = W - tw - 2, 6
    L.r(x, top, tw, GROUND - top, "t0")
    L.r(x, top, 1, GROUND - top, "t1")
    L.r(x - 1, top - 1, tw + 2, 1, "t1")
    L.r(x + 1, top + 2, tw - 2, 7, "sign")
    word = "GUESTS" if cols > 4 else "GUEST"
    L.text(x + (tw - len(word) * 4 + 1) // 2, top + 3, word, "ink")
    for i in range((GROUND - top - 34) // 4 * cols):
        wx, wy = x + 2 + (i % cols) * 5, top + 12 + (i // cols) * 4
        lit = i < len(guests)
        (on.append((wx, wy, sum(map(ord, guests[i])) % 5)) if lit else L.r(wx, wy, 3, 2, "w"))
    for wx, wy, c in on:
        L.r(wx, wy, 3, 2, ("n0", "n1", "l0", "l1", "l2")[c])
    L.r(x + tw // 2 - 5, GROUND - 10, 11, 10, "shopd")
    L.r(x + tw // 2 - 4, GROUND - 9, 9, 9, "glass")
    L.r(x + tw // 2, GROUND - 9, 1, 9, "shopd")
    return L.svg()


def ticker(titles):
    """A light board with the newest article titles, on a loop."""
    text = "  *  ".join(titles) + "  *  "
    text = "".join(c for c in unicodedata.normalize("NFD", text.upper().replace("\u2019", "'")) if c in FONT)
    L, back = Layer(), Layer()
    keep, CLIP[:] = CLIP[:], [0, 0, 10 ** 6, H]
    w = len(text) * 4
    for k in range(1 + -(-W // w)):  # enough copies to fill the board while it loops
        L.text(k * w, 3, text, "led")
    CLIP[:] = keep
    back.r(0, 0, W, 11, "ledo")
    return w, back.svg() + '<g class="tick">%s</g>' % L.svg()


def wall(L, y, rnd):
    """The city is all hills: the lower street leans on a stone wall."""
    L.r(0, y, W, 34, "st")
    for j in range(0, 34, 5):
        L.r(0, y + j, W, 1, "st3")
        for x in range(-(j // 5 % 2) * 6, W, 12):
            L.r(x, y + j, 1, 5, "st3")
            if rnd.random() < 0.3:
                L.r(x + 1, y + j + 1, 11, 4, "st2")
    for x in range(0, W, 3):  # plants that hang over the wall
        d = rnd.randrange(7)
        if d < 5:
            L.r(x, y, 3, d, "g0")
            L.r(x + rnd.randrange(3), y + max(0, d - 2), 1, 2, "g1")


def pavement(L, g):
    L.r(0, g, W, 6, "walk")
    for x in range(0, W, 6):  # the wave of the Portuguese pavement
        L.r(x, g + 2 + (x // 6) % 2, 3, 1, "curb")
    L.r(0, g + 6, W, 1, "curb")


def city(ws, guests=()):
    rnd = random.Random(7)
    out, phone_shape = [], W < 300
    sky = Layer()
    bands = [0, 34, 56, 74, 90, 103, 113, GROUND]
    for i in range(7):
        sky.r(0, bands[i], W, bands[i + 1] - bands[i], "s%d" % i)
        if i:  # a dithered edge between two bands
            for x in range(0, W, 2):
                sky.r(x, bands[i] - 1, 1, 1, "s%d" % i)
                if x % 4 == 0:
                    sky.r(x + 1, bands[i] - 3, 1, 1, "s%d" % i)
    mx, my = (186, 6) if phone_shape else (384, 12)
    for dx, dy, w, h in ((3, 0, 8, 14), (0, 3, 14, 8), (1, 1, 12, 12)):
        sky.r(mx + dx, my + dy, w, h, "sun")
    for dx, dy, w, h in ((4, 4, 2, 2), (8, 7, 3, 2), (5, 9, 1, 1)):
        sky.r(mx + dx, my + dy, w, h, "sunb")
    out.append(sky.svg())
    for k in range(3):
        s = Layer()
        for _ in range(W // 18):
            s.r(rnd.randrange(W), rnd.randrange(70), 1, 1, "star")
        out.append('<g class="k%d">%s</g>' % (k, s.svg()))
    for k, (cx, cy) in enumerate(((20, 62), (W * 5 // 9, 14), (W * 2 // 3, 36))):
        c = Layer()
        for dx, dy, w, h in ((4, 0, 12, 3), (0, 3, 26, 3), (10, -2, 7, 2), (16, 1, 7, 2)):
            c.r(cx + dx, cy + dy, w, h, "cloud")
        out.append('<g class="c%d">%s</g>' % (k, c.svg()))
    hl = Layer()
    hills(hl, 116, 44, 3, "h0")
    hills(hl, 124, 34, 11, "h1")
    hills(hl, 130, 22, 5, "h2")
    out.append(hl.svg())

    posts, board = neon(4, 4, 2) if phone_shape else neon(22, 10, 3)
    out.append(posts)
    most = max(sum(d) for _, d in ws) or 1
    step, x0, high = (4, 1, 52) if phone_shape else (8, 14, 72)
    for i, (first, days) in enumerate(ws):
        n = sum(days)
        h = 36 + round(high * math.sqrt(n / most)) if n else 22
        if x0 + (i + 1) * step < W - (22 if phone_shape else 28):
            out.append(tower(x0 + i * step, step - 1, n, days, GROUND - h, first.isoformat()))
    out.append(board)
    out.append(guest_tower(list(guests)))

    st, front, lamps, glow = Layer(), Layer(), Layer(), Layer()
    pavement(st, GROUND)
    wall(st, SKY + STREET, rnd)
    pavement(st, LOWER)
    st.r(0, ROAD, W, H - ROAD, "road")
    for x in range(4, W, 16):
        st.r(x, ROAD + 10, 8, 1, "line")
    third = W // 3
    if phone_shape:
        things = [(1, "palm", 0), (69, "ipe", 0), (82, "pink", 0), (147, "lamp", 0), (161, "palm", 0), (81, "phone", 1), (146, "ipe", 1), (228, "palm", 1)]
        places = [(third - shop_width(n[0])) // 2 + third * (i % 3) for i, n in enumerate(SHOPS)]
        places[0], places[2] = 11, 161 + 9
    else:
        church(front, 2)
        things = [(121, "palm", 0), (132, "ipe", 0), (149, "lamp", 0), (166, "phone", 0), (234, "pink", 0), (251, "obelisk", 0), (268, "palm", 0), (282, "ipe", 0), (302, "lamp", 0),
                  (324, "green", 0), (404, "palm", 0), (418, "pink", 0), (434, "lamp", 0),
                  (6, "ipe", 1), (24, "palm", 1), (112, "green", 1), (130, "lamp", 1), (146, "pink", 1), (166, "palm", 1), (180, "ipe", 1), (256, "phone", 1), (272, "palm", 1),
                  (290, "lamp", 1), (306, "green", 1), (326, "pink", 1), (412, "ipe", 1), (430, "palm", 1), (446, "lamp", 1), (460, "green", 1)]
        places = [59, 179, 344, 38, 204, 348]
    for x, what, low in things:
        g = LOWER if low else GROUND
        if what == "lamp":
            lamp(lamps, glow, x, g)
        elif what == "phone":
            phone(front, x, g)
        elif what == "obelisk":
            obelisk(front, x)
        else:
            tree(front, x, what, rnd, g)
    shops = [shop(x, LOWER if i > 2 else GROUND, SHOPS[i][0], SHOPS[i][1]) for i, x in enumerate(places)]
    out += [st.svg(), front.svg(), *shops, lamps.svg(), '<g opacity=".45">%s</g>' % glow.svg()]
    bus = Layer()
    by = ROAD + 1
    keep, CLIP[2] = CLIP[2], 10 ** 6
    bus.r(0, by, 34, 11, "bb")
    bus.r(0, by + 8, 34, 1, "white")
    bus.r(1, by - 1, 31, 1, "busd")
    for i in range(6):
        bus.r(2 + i * 5, by + 2, 4, 4, "glass")
    bus.r(32, by + 2, 2, 4, "glass")
    bus.r(33, by + 7, 1, 1, "lamp")
    for wx in (5, 25):
        bus.r(wx, by + 9, 4, 4, "sign")
        bus.r(wx + 1, by + 10, 2, 2, "shade")
    CLIP[2] = keep
    out.append('<g class="bus">%s</g>' % bus.svg() if bus.by else "")
    return "".join(out)


MOTION = (
    ".k0{animation:k 5s steps(1) infinite}.k1{animation:k 7s steps(1) -2s infinite}.k2{animation:k 11s steps(1) -5s infinite}@keyframes k{0%,86%{opacity:1}87%,99%{opacity:.15}}"
    ".c0{animation:c 90s linear infinite alternate}.c1{animation:c 120s linear infinite alternate-reverse}.c2{animation:c 70s linear infinite alternate}@keyframes c{to{transform:translateX(60px)}}"
    ".bus{animation:bus 26s linear -9s infinite}@keyframes bus{0%{transform:translateX(-40px)}70%,to{transform:translateX(500px)}}"
)
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
ALT = "João Ramires, senior applied AI engineer. A pixel-art skyline of Belo Horizonte, where each building is one week of my last year on GitHub: taller when I did more."


def fills(p):
    return "".join(".%s{fill:%s}" % kv for kv in p.items())


def palette(p, used):
    pick = lambda q: fills({k: v for k, v in q.items() if k in used})
    return pick(p) if p else pick(DAY) + "@media(prefers-color-scheme:dark){%s}" % pick(NIGHT)


def standalone(body, p, box=(0, 0, W, H), extra="", label=ALT):
    x, y, w, h = box
    body = re.sub(r' data-t="[^"]*"', "", body)
    used = set(re.findall(r'class="(\w+)', body))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="%d" height="%d" shape-rendering="crispEdges" role="img" aria-label="%s"><style>%s%s%s</style>%s</svg>\n'
            % (x, y, w, h, w * 2, h * 2, html.escape(label), palette(p, used), MOTION + extra, STILL, body))


def shape(w):
    """Draw for this width from now on."""
    global W
    W = w
    CLIP[:] = [0, 0, W, H]


def slice_of(ws, guests, box):
    CLIP[:] = [box[0], box[1], box[0] + box[2], box[1] + box[3]]
    body = city(ws, guests)
    CLIP[:] = [0, 0, W, H]
    return body


def pieces():
    """Name, box, link, words. A box is a share of the width, so it fits both shapes."""
    home = "https://joaoramires.xyz/"
    out = [("sky", 0, 7 / 8, 0, SKY, home, ALT), ("guests", 7 / 8, 1, 0, SKY, GUEST_URL, "The guest tower: ask for a window with your name")]
    for i, (name, _, url, what) in enumerate(SHOPS):
        top = SKY + STREET * (i // 3)
        out.append((name.lower().replace(" ", "-"), i % 3 / 3, (i % 3 + 1) / 3, top, top + STREET, url, what))
    return out + [("road", 0, 1, ROAD, H, home, "A bus on its way across the city")]


def draw(ws, guests, titles):
    out = ROOT / "city"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.svg"):
        old.unlink()
    wide, both = (("-night", NIGHT), ("-day", DAY)), (("", None),)
    for form, w, news, looks in (("wide", 480, 480, wide), ("phone", 240, 170, both)):
        shape(w)
        for name, a, b, y0, y1, _, what in pieces():
            x0, x1 = round(a * W), round(b * W)
            body = slice_of(ws, guests, (x0, y0, x1 - x0, y1 - y0))
            for mode, p in looks:
                (out / ("%s-%s%s.svg" % (name, form, mode))).write_text(standalone(body, p, (x0, y0, x1 - x0, y1 - y0), label=what))
        shape(news)
        long, board = ticker(titles)
        run = ".tick{animation:tick %ds linear infinite}@keyframes tick{to{transform:translateX(-%dpx)}}" % (long // 20, long)
        for mode, p in looks:
            (out / ("news-%s%s.svg" % (form, mode))).write_text(standalone(board, p, (0, 0, news, 11), run, "My newest articles: " + "; ".join(titles)))
    shape(480)


def banner():
    """The same words every time, so README.md changes only when the street does."""
    rows, line = [], ""
    for name, a, b, _, _, url, what in pieces() + [("news", 0, 1, 0, 11, "https://joaoramires.xyz/writing/", "My newest articles, on a light board")]:
        f = "city/%s-" % name
        line += (
            '<a href="%s"><picture><source media="(max-width: 600px)" srcset="%sphone.svg">'
            '<source media="(prefers-color-scheme: dark)" srcset="%swide-night.svg"><img align="top" width="%s%%" src="%swide-day.svg" alt="%s"></picture></a>'
            % (html.escape(url), f, f, ("%.4f" % ((b - a) * 100)).rstrip("0").rstrip("."), f, html.escape(what)))
        if b == 1:
            rows.append(line)
            line = ""
    return "<p>%s</p>" % "".join(rows)


def keep(name, read):
    """Fresh data when it can be read; what the last run saved when it cannot."""
    f = ROOT / "data" / name
    if "--offline" not in sys.argv or not f.exists():
        try:
            new = read()
            if new:
                f.parent.mkdir(exist_ok=True)
                f.write_text(json.dumps(new, indent=0, ensure_ascii=False) + "\n")
        except Exception as e:
            print("%s: kept the saved copy (%s)" % (name, e))
    return json.loads(f.read_text())


def main():
    days, titles = keep("days.json", read_days), keep("titles.json", read_titles)
    guests_file = ROOT / "data" / "guests.json"
    guests = json.loads(guests_file.read_text())[::-1] if guests_file.exists() else []
    ws = weeks(days)
    draw(ws, guests, titles)
    page = ROOT / "README.md"
    t = page.read_text()
    a, b = "<!-- the city, drawn by scripts/city.py -->\n", "\n<!-- end of the city -->"
    i = t.index(a) + len(a)
    page.write_text(t[:i] + banner() + t[t.index(b):])
    print("%d weeks, %d guests, newest article: %s" % (len(ws), len(guests), titles[0]))


if __name__ == "__main__":
    main()
