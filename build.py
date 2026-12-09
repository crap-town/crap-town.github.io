import re, html, sys, pathlib, unicodedata, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://anchor.fm/s/6a3be8bc/podcast/rss"
IT = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
OUT = pathlib.Path("public")

def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode() if t.isascii() else t.replace("–", "-").replace("—", "-")
    t = re.sub(r"['’.]", "", t.lower())
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def page(path, title, body):
    nav = '<header><a class="logo" href="/">Dewey Pod-Monster</a><nav><a href="/episodes/">All episodes</a><a href="/about/">About</a><a href="https://patreon.com/deweypodmonster">Patreon</a><a href="/themes/">Themes</a></nav></header>'
    foot = '<footer><a href="https://www.youtube.com/@deweypodmonster">YouTube</a> <a href="https://www.instagram.com/deweypodmonster/">Instagram</a> <a href="https://www.facebook.com/deweypodmonster">Facebook</a> <a href="mailto:deweypodmonster@gmail.com">Suggest a movie</a><p>Proud members of the <a href="https://yourunpodcast.com">YouRun Podcast Network</a></p></footer>'
    f = OUT / path / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Bungee&display=swap"><link rel="stylesheet" href="/style.css">{nav}<main>{body}</main>{foot}', encoding="utf-8")

def player(e, tag):
    return f'<article class="hero"><img src="{e["img"]}" alt="" width="300" height="300"><div><{tag}><a href="/{e["slug"]}/">{e["title"]}</a></{tag}><p>{e["date"]}, {e["length"]}</p><audio controls preload="none" src="{e["audio"]}"></audio></div></article>'

def card(e):
    return f'<li data-t="{e["title"].lower()}"><a href="/{e["slug"]}/"><img src="{e["img"]}" alt="" loading="lazy" width="300" height="300">{e["title"]}</a></li>'

src = sys.argv[1] if len(sys.argv) > 1 else FEED
data = pathlib.Path(src).read_bytes() if len(sys.argv) > 1 else urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "dpm-site"}), timeout=60).read()
ch = ET.fromstring(data).find("channel")
eps = []
for i in ch.findall("item"):
    title = i.findtext("title").strip()
    img = i.find(IT + "image")
    if img is None: img = ch.find(IT + "image")
    notes = i.findtext("description") or ""
    notes = re.sub(r"<p><strong>In this episode, we discuss(We Also Talked About)?</strong></p>\s*$", "", notes.strip())
    eps.append(dict(title=html.escape(title), slug=slug(title), notes=notes,
        img=html.escape(img.get("href")), audio=html.escape(i.find("enclosure").get("url")),
        length=i.findtext(IT + "duration") or "",
        date=parsedate_to_datetime(i.findtext("pubDate")).strftime("%B %-d, %Y")))
if not eps: sys.exit("No episodes found; keeping the old site")

for e in eps:
    page(e["slug"], html.unescape(e["title"]), player(e, "h1") + f'<section class="notes">{e["notes"]}</section>')
page("", "Dewey Pod-Monster", player(eps[0], "h1") + '<h2>Recent episodes</h2><ul class="grid">' + "".join(map(card, eps[1:13])) + '</ul><p><a href="/episodes/">See every episode</a></p>')
page("episodes", "All episodes", '<h1>All episodes</h1><input type="search" placeholder="Search by movie" aria-label="Search episodes"><ul class="grid">' + "".join(map(card, eps)) + '</ul><script>document.querySelector("input").oninput=e=>document.querySelectorAll("li[data-t]").forEach(l=>l.hidden=!l.dataset.t.includes(e.target.value.toLowerCase()))</script>')
page("about", "About", f'<h1>About the show</h1><p class="notes">{html.escape(ch.findtext("description"))}</p>')
(OUT / "style.css").write_text(pathlib.Path("style.css").read_text())
(OUT / "CNAME").write_text("crap.town\n")
print(len(eps), "episodes built")
# A-Z archive
def key(e):
    return re.sub(r"^(the|a|an) ", "", html.unescape(e["title"]).lower())

groups = {}
for e in sorted(eps, key=key):
    c = key(e)[0].upper()
    groups.setdefault(c if c.isalpha() else "#", []).append(e)

buttons = "".join(f"""<button onclick="document.getElementById('L-{c}').scrollIntoView()">{c}</button>""" for c in groups)
sections = "".join(f'<section id="L-{c}"><h2 style="color:#f4ff3a">{c}</h2><ul class="grid">' + "".join(map(card, es)) + '</ul></section>' for c, es in groups.items())
css = "<style>.az{display:flex;flex-wrap:wrap;gap:.4rem;margin:1rem 0}.az button{font:700 1.1rem monospace;min-width:2.4rem;padding:.3rem;background:#f4ff3a;border:2px solid #12001f;cursor:pointer}section:not(:has(li:not([hidden]))){display:none}</style>"
page("episodes", "All episodes", css + '<h1>All episodes</h1><input type="search" placeholder="Search by movie" aria-label="Search episodes"><div class="az">' + buttons + '</div>' + sections)
# theme months
from datetime import datetime
MONTHS = """Christmas 2026|2026-12
Blockbuster Month|2026-11
Horrorween 2026|2026-10
April in the 3|2026-04
Crummy Movie March 2026|2026-03
Charly Bronson Month|2026-02
Christmas 2025|2025-12
Horrorween 2025|2025-10
Wrestler Month 2025|2025-05
Gary Busey Month|2025-04
Crummy Movie March 2025|2025-03
New Years Resolutions 2025|2025-01
Christmas 2024|2024-12
Horrorween 2024|2024-10
Crummy Movie March 2024|2024-03
New Years Resolutions 2024|2024-01
Christmas 2023|2023-12
Ninja November|2023-11
Horrorween 2023|2023-10
Crummy Movie March 2023|2023-03
Christmas 2022|2022-12
Horrorween 2022|2022-10"""

def when(e):
    return datetime.strptime(e["date"], "%B %d, %Y")

def name_of(e):
    return html.unescape(e["title"]).lower()

themes = [
    ("Friday the 13th", lambda e: when(e).day == 13 and when(e).weekday() == 4),
    ("Halloween Movies", lambda e: re.match(r"halloween\b[^(]*\((19|20)\d\d\)", name_of(e))),
    ("Guest Hosts", lambda e: re.search(r"\bwsg\b", name_of(e)) or (re.search(r"\bwith\b", name_of(e)) and re.search(r"\bfrom\b", name_of(e)))),
]
special = [match for _, match in themes]
for line in MONTHS.splitlines():
    name, month = line.split("|")
    themes.append((name, lambda e, m=month: when(e).strftime("%Y-%m") == m and not any(s(e) for s in special)))
    
links = ""
for name, match in themes:
    es = [e for e in eps if match(e)]
    if not es:
        continue
    path = "themes/" + slug(name)
    movies = ", ".join(html.unescape(e["title"]).split(" (")[0] for e in es)
    intro = html.escape(f"{name} on the Dewey Pod-Monster podcast: {movies}.")
    page(path, name + " | Dewey Pod-Monster", f'<h1>{name}</h1><p class="notes">{intro}</p><ul class="grid">' + "".join(map(card, es)) + '</ul>')
    f = OUT / path / "index.html"
    f.write_text(f.read_text(encoding="utf-8").replace("</title>", f'</title><meta name="description" content="{intro}">'), encoding="utf-8")
    links += f'<p><a href="/{path}/">{name}</a></p>'
    for e in es:
        f = OUT / e["slug"] / "index.html"
        f.write_text(f.read_text(encoding="utf-8").replace("</main>", f'<p><a href="/{path}/">More from {name}</a></p></main>'), encoding="utf-8")
page("themes", "Theme months", "<h1>Theme months</h1>" + links)
# sticky player
JS = r'''
const bar = document.createElement("div");
bar.hidden = true;
bar.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:9;background:#12001f;color:#f4ff3a;padding:.5rem 1rem;border-top:3px solid #f4ff3a";
const label = document.createElement("div");
const au = document.createElement("audio");
au.controls = true;
au.style.width = "100%";
bar.append(label, au);
document.body.append(bar);
const speed = document.createElement("select");
speed.setAttribute("aria-label", "Playback speed");
speed.style.cssText = "float:right;font:inherit;margin-bottom:.25rem";
[1, 1.25, 1.5, 2].forEach(n => speed.add(new Option(n + "x", n)));
speed.onchange = () => au.defaultPlaybackRate = au.playbackRate = Number(speed.value);
bar.prepend(speed);

document.addEventListener("play", e => {
  if (e.target === au) return;
  e.target.pause();
  label.textContent = e.target.closest("article").querySelector("h1").textContent;
  au.src = e.target.src;
  bar.hidden = false;
  document.body.style.paddingBottom = "7rem";
  au.play();
}, true);

async function show(url) {
  try {
    const res = await fetch(url);
    if (!res.ok) throw 0;
    const doc = new DOMParser().parseFromString(await res.text(), "text/html");
    document.querySelector("main").innerHTML = doc.querySelector("main").innerHTML;
    document.title = doc.title;
    scrollTo(0, 0);
  } catch (err) { location.href = url; }
}

document.addEventListener("click", e => {
  const a = e.target.closest("a");
  if (!a || !au.src || e.ctrlKey || e.metaKey || e.shiftKey) return;
  if (a.protocol === "mailto:") return;
  if (a.origin !== location.origin) { a.target = "_blank"; return; }
  if (a.hash) return;
  e.preventDefault();
  history.pushState(null, "", a.href);
  show(a.href);
});
addEventListener("popstate", () => show(location.href));

document.addEventListener("input", e => {
  if (e.target.type !== "search") return;
  const q = e.target.value.toLowerCase();
  document.querySelectorAll("li[data-t]").forEach(l => l.hidden = !l.dataset.t.includes(q));
});
'''
(OUT / "player.js").write_text(JS, encoding="utf-8")
for f in OUT.rglob("index.html"):
    f.write_text(f.read_text(encoding="utf-8") + '<script src="/player.js"></script>', encoding="utf-8")
