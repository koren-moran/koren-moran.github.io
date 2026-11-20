#!/usr/bin/env python3
"""Regenerate the open-world-styled pages in this folder from the regular site.

Run after any change to ../index.html, ../cv.html, ../students.html or
../publications.html:   python3 gta/build.py
Each generated page keeps the full content and scripts of its regular
equivalent, swaps the stylesheet for gta.css, and links back to the regular
page from a bar at the top.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGES = ["index.html", "cv.html", "students.html", "publications.html"]
SITE = "https://koren-moran.github.io/"
CITATIONS = "241"  # Google Scholar total shown in the home-page corner display

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@500;600;700'
         '&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">')

HERO = '''  <div id="loader" role="presentation"><b>Loading the Negev</b><div class="bar"><i></i></div><small>Click to skip</small></div>
  <header class="gta-hero" id="home">
    <div class="sun" aria-hidden="true"></div>
    <svg class="scene" viewBox="0 0 1440 400" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 250 Q240 150 520 235 T1000 215 T1440 240 V400 H0Z" fill="#6b1d7a" opacity=".75"/>
      <path d="M0 300 Q300 215 640 290 T1160 270 T1440 300 V400 H0Z" fill="#3a0f55"/>
      <path d="M0 350 Q360 290 760 345 T1440 335 V400 H0Z" fill="#12061f"/>
    </svg>
    <img class="palm" src="img/palm-b.webp" alt="" width="418" height="640" style="left:1%;width:min(24vw,300px)" />
    <img class="palm" src="img/palm-c.webp" alt="" width="341" height="520" style="left:19%;width:min(13vw,160px);bottom:9%" />
    <img class="palm" src="img/palm-a.webp" alt="" width="413" height="640" style="right:0;width:min(22vw,280px);bottom:8%" />
    <img class="boss" src="img/boss.webp" alt="Caricature of Moran Koren as an open-world game character" width="636" height="900" />
    <div class="hud" aria-label="Lab status">
      <div class="clock"><span id="clock">--:--</span><small>Be'er Sheva</small></div>
      <div class="cash"><img src="img/cash.webp" alt="" width="163" height="160" />{citations}<small>Citations</small></div>
      <div class="stars" aria-hidden="true">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
    </div>
    <div class="inner">
      <h1 class="lockup"><span class="l1">Game Theory</span><span class="l2">&amp; Agents</span><span class="l3">Design Lab</span></h1>
      <p class="pitch">Welcome to Be'er Sheva, where every player is strategic. We design the rules of the game for hiring, organ allocation, online platforms and AI agents.</p>
      <p class="who">{name} &middot; {subtitle}<small>{meta}</small></p>
      {links}
    </div>
  </header>
'''

EXTRAS = '''  <p class="gta-note">An unofficial homage to open-world games. Not affiliated with or endorsed by Rockstar Games or Take-Two Interactive. The research is real: <a href="../{page}">regular version of this page</a>.</p>
  <div id="cheat" role="status" aria-live="polite"></div>
  <script>
    (function () {
      var loader = document.getElementById('loader');
      if (loader) { var hide = function () { loader.classList.add('gone'); }; loader.addEventListener('click', hide); setTimeout(hide, 1500); }
      var clock = document.getElementById('clock');
      if (clock) {
        var tick = function () { try { clock.textContent = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Jerusalem' }).format(new Date()); } catch (e) {} };
        tick(); setInterval(tick, 30000);
      }
      var typed = '', cheat = document.getElementById('cheat');
      document.addEventListener('keydown', function (ev) {
        if (!ev.key || ev.key.length !== 1) return;
        typed = (typed + ev.key.toLowerCase()).slice(-4);
        if (typed === 'nash') { cheat.textContent = 'Cheat activated: equilibrium found'; cheat.classList.add('on'); setTimeout(function () { cheat.classList.remove('on'); }, 2600); }
      });
    })();
  </script>
'''


def relink(m):
    attr, url = m.group(1), m.group(2)
    if re.match(r'^(#|/|[a-z][a-z0-9+.-]*:)', url, re.I):
        return m.group(0)                      # anchors, absolute and external links
    base = url.split('#')[0].split('?')[0]
    if base in PAGES:
        return m.group(0)                      # stays inside the styled copy
    return f'{attr}="../{url}"'


def one(block, pattern, flags=re.S):
    m = re.search(pattern, block, flags)
    return m.group(1).strip() if m else ""


def build(page):
    s = (ROOT / page).read_text(encoding="utf-8")

    # head: fonts, stylesheet, share URL, title
    s = re.sub(r'\s*<link href="https://fonts\.googleapis\.com/css2\?family=Lora[^>]*>', "", s)
    n_css = len(re.findall(r'<link rel="stylesheet" href="style\.css[^"]*"\s*/?>', s))
    assert n_css == 1, (page, "stylesheet link", n_css)
    s = re.sub(r'<link rel="stylesheet" href="style\.css[^"]*"\s*/?>',
               FONTS + '\n  <link rel="stylesheet" href="gta.css?v=1" />', s)
    s = re.sub(r'(<meta property="og:url" content=")' + re.escape(SITE), r'\1' + SITE + 'gta/', s)
    s = re.sub(r'<title>(.*?)</title>', r'<title>\1 (open-world edition)</title>', s, count=1)

    # links: everything that is not one of the four pages lives one level up
    s = re.sub(r'\b(href|src)="([^"]+)"', relink, s)
    s = s.replace('href="../gta.css', 'href="gta.css')

    # bar at the top with a link to the regular equivalent
    bar = (f'\n  <div class="gta-switch"><span>Open-world edition</span>'
           f'<a href="../{page}">Regular version of this page &rarr;</a></div>')
    s, n = re.subn(r'(<body[^>]*>)', r'\1' + bar, s, count=1)
    assert n == 1, (page, "body")

    # home page: swap the regular hero for the sunset hero, full width
    if page == "index.html":
        m = re.search(r'\s*<!-- ===== Hero ===== -->\s*<header class="hero" id="home">(.*?)</header>', s, re.S)
        assert m, "home hero not found"
        old = m.group(1)
        hero = HERO.format(
            citations=CITATIONS,
            name=re.sub(r'<br\s*/?>', ' ', one(old, r'<h1[^>]*>(.*?)</h1>')),
            subtitle=one(old, r'<div class="subtitle">(.*?)</div>'),
            meta=one(old, r'<p class="masthead-meta">(.*?)</p>'),
            links=one(old, r'(<p class="hero-links">.*?</p>)'))
        s = s[:m.start()] + s[m.end():]
        s, n = re.subn(r'(\n\s*<div class="editorial-card">)', lambda k: "\n" + hero + k.group(1), s, count=1)
        assert n == 1, "editorial-card not found"

    # inner pages: the caricature replaces the portrait photo in the masthead
    s = re.sub(r'<img class="portrait" src="\.\./portrait\.jpg"[^>]*>',
               '<img class="portrait" src="img/boss.webp" width="636" height="900" alt="Caricature of Moran Koren" />', s)

    # footer note, cheat banner and small script
    s, n = re.subn(r'\n</body>', lambda k: "\n" + EXTRAS.replace("{page}", page) + "</body>", s, count=1)
    assert n == 1, (page, "</body>")

    (HERE / page).write_text(s, encoding="utf-8")
    print("built gta/" + page, len(s))


if __name__ == "__main__":
    for p in PAGES:
        build(p)
