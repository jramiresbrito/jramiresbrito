#!/usr/bin/env python3
"""Offline tests: python3 scripts/test_city.py"""
import datetime as dt
import os
import pathlib
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import city as c

start = dt.date(2026, 1, 4)
ws = c.weeks({str(start + dt.timedelta(days=i)): (i % 9) * (i > 300) for i in range(370)})
assert len(ws) == 53
for w in (480, 240):
    c.shape(w)
    assert c.city(ws, ["octocat"]) == c.city(ws, ["octocat"]), "the same data gives the same city"
    assert c.city(ws, ["octocat"]) != c.city(ws), "a guest lights a window"
    c.city(ws, ["u%d" % i for i in range(500)])
    for name, a, b, *_ in c.pieces():
        assert (a * w).is_integer() or abs(a * w - round(a * w)) < 1e-9, "%s starts on a whole pixel" % name
c.shape(480)
banner = c.banner()
assert abs(sum(float(x) for x in re.findall(r'width="([\d.]+)%"', banner)) - 500) < 0.01, "each of the five rows fills the width"
assert " " not in re.sub(r"<[^>]*>", "", banner), "no space between two pieces"
assert all(len(c.ICONS[n]) == 6 and {len(r) for r in c.ICONS[n]} == {7} for n, *_ in c.SHOPS)
with tempfile.TemporaryDirectory() as d:
    c.ROOT = pathlib.Path(d)
    c.draw(ws, [], ["A title: with 'signs' & accents, João?"])
    made = {f.name for f in (c.ROOT / "city").glob("*.svg")}
    asked = {x + ".svg" for x in re.findall(r'city/([\w-]+)\.svg', banner)}
    assert made == asked, made ^ asked
for bad in ("", "a b", "x;rm", "<b>", "-a", "a--b", "$(id)", "a" * 40, "a\n"):
    r = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "guest.py")], env={**os.environ, "GUEST": bad}, capture_output=True)
    assert r.returncode, "refused: %r" % bad
print("all pass")
