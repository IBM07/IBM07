"""data/profile.yaml + GitHub contribution calendar -> assets/*.svg + README.md (deterministic)."""
import json
import os
import urllib.request
from pathlib import Path

import yaml

from theme import MONO, THEMES, W, box, poly, rect, svg, text

ROOT = Path(__file__).resolve().parent.parent
P = yaml.safe_load((ROOT / "data/profile.yaml").read_text(encoding="utf-8"))
CAL = ROOT / "data/calendar.json"


def refresh_calendar():
    """Keep the last good file if the API is unavailable or no token is set."""
    token = os.environ.get("GH_TOKEN")
    if not token:
        return
    query = ('query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions '
             'weeks{contributionDays{contributionCount date}}}}}}')
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": query, "variables": {"l": P["login"]}}).encode(),
                                 {"Authorization": f"bearer {token}", "User-Agent": "profile-build"})
    try:
        data = json.load(urllib.request.urlopen(req, timeout=30))
        user = data["data"]["user"]
        assert user["contributionsCollection"]["contributionCalendar"]["weeks"]
        CAL.write_text(json.dumps({"data": {"viewer": user}}, separators=(",", ":")), encoding="utf-8")
    except Exception as error:  # noqa: BLE001 - any failure keeps the previous data
        print("calendar not refreshed:", type(error).__name__)


def hero(t):
    road = lambda x: 540 - (x - 40) * .17
    b = (f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["bg"]}"/>'
         f'<stop offset="1" stop-color="{t["sky"]}"/></linearGradient></defs>{rect(0, 0, W, 608, "url(#s)", 20)}')
    for i, h in enumerate([50, 80, 42, 96, 66, 120, 58, 100, 74, 132, 88, 60]):
        x = 30 + i * 100
        b += rect(x, road(x) - 60 - h, 62, h + 60, t["line"], extra='opacity=".35"')
    b += poly([(0, road(0) - 14), (W, road(W) - 14), (W, road(W) + 30), (0, road(0) + 30)], t["road"])
    for i, p in enumerate(P["projects"]):
        x, col, h = 240 + i * 265, t[p["color"]], p["height"]
        y = road(x) - 6
        b += poly([(x, y + 9), (x - 80, y - 37), (x, y - 83), (x + 80, y - 37)], t["line"])
        b += box(x, y, 72, h, t)
        for row in range((h - 14) // 24):
            for k in range(3):
                for side, sx, sy in ((-1, -16 - k * 16, -10 - k * 9.2), (1, 10 + k * 16, -12 - k * 9.2)):
                    b += rect(f"{x + sx:.0f}", f"{y + sy - 23 - row * 24:.0f}", 6, 10, t["win"],
                              extra=f'class="w" style="animation-delay:-{(i * 7 + row * 3 + k * 5 + side) % 11}s"')
        b += poly([(x, y - h - 72), (x + 62, y - h - 36), (x, y - h), (x - 62, y - h - 36)], "none",
                  f'stroke="{col}" stroke-width="3"')
        b += f'<circle cx="{x}" cy="{road(x) + 8}" r="9" fill="{t["bg"]}" stroke="{col}" stroke-width="4"/>'
        b += text(x, road(x) + 56, p["name"], 30, t["ink"], 600, "middle")
    path = f"M40 {road(40) + 8:.0f} L1165 {road(1165) + 8:.0f}"
    b += f'<path d="{path}" stroke="{t["a"]}" stroke-width="4" stroke-dasharray="14 14" fill="none" class="dash"/>'
    b += (f'<g class="move"><circle r="17" fill="{t["a"]}" opacity=".3"/><circle r="9" fill="{t["a"]}"/>'
          f'<animateMotion dur="9s" repeatCount="indefinite" path="{path}"/></g>')
    b += text(30, 500, "DEMO", 26, t["sub"], 700, font=MONO) + text(1166, 586, "PRODUCTION", 26, t["b"], 700, "end", MONO)
    b += text(56, 82, P["name"], 46, t["ink"], 700)
    b += text(56, 150, f'{P["title"]} · {P["place"]}', 58, t["a"], 700)
    b += text(56, 198, P["tagline"], 29, t["sub"])
    b += text(56, 238, P["looking_for"], 27, t["b"], 600)
    css = (".w{animation:w 5s infinite}@keyframes w{0%,70%{opacity:1}80%,90%{opacity:.2}}"
           ".dash{animation:d 1s linear infinite}@keyframes d{to{stroke-dashoffset:-28}}")
    return svg(t, 608, b, f'{P["name"]}, {P["title"]} in {P["place"]}. {P["tagline"]}', css)


def card(t, p):
    col, steps = t[p["color"]], p["steps"]
    n, gap, bw = len(steps), 36, 195
    cycle = n * 1.2
    b = rect(2, 2, W - 4, 356, "none", 19, f'stroke="{t["line"]}" stroke-width="3"')
    b += text(40, 66, p["name"], 46, t["ink"], 700) + text(40, 112, p["summary"], 28, t["sub"])
    badge = len(p["status"]) * 14.4 + 36
    b += rect(f"{W - 40 - badge:.0f}", 30, f"{badge:.0f}", 46, "none", 23, f'stroke="{col}" stroke-width="3"')
    b += text(f"{W - 40 - badge / 2:.0f}", 62, p["status"], 26, col, 700, "middle", MONO)
    x = lambda i: 40 + i * (bw + gap)
    for i, (head, sub) in enumerate(steps):
        if i:
            b += f'<path d="M{x(i) - gap + 4} 208h{gap - 14}l-8 -8m8 8l-8 8" stroke="{t["sub"]}" stroke-width="3" fill="none"/>'
        b += rect(x(i), 158, bw, 100, t["panel"], 14, f'stroke="{t["line"]}" stroke-width="2"')
        b += rect(x(i), 158, bw, 100, "none", 14,
                  f'stroke="{col}" stroke-width="5" class="on" style="animation-delay:{i * 1.2:.1f}s"')
        b += text(x(i) + bw / 2, 201, head, 30, t["ink"], 700, "middle")
        b += text(x(i) + bw / 2, 239, sub, 26, t["sub"], 400, "middle")
    if "skip" in p:
        k = p["skip"]
        b += (f'<path d="M{x(k - 1) + bw / 2} 158C{x(k - 1) + bw / 2} 118 {x(k + 1) + bw / 2} 118 {x(k + 1) + bw / 2} 154" '
              f'fill="none" stroke="{t["sub"]}" stroke-width="3" stroke-dasharray="8 8"/>')
    b += text(40, 320, p["stack"], 26, col, 600)
    css = (f".on{{opacity:0;animation:on {cycle:.1f}s infinite}}"
           f"@keyframes on{{0%,{100 / n:.0f}%{{opacity:1}}{100 / n + 6:.0f}%,100%{{opacity:0}}}}")
    flow = ", then ".join(f"{h} ({s})" for h, s in steps)
    return svg(t, 360, b, f'{p["name"]}: {p["summary"]} {flow}.', css)


def climb(t):
    cal = json.loads(CAL.read_text(encoding="utf-8"))["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    cell = lambda w, d: (72 + w * 18.2 + d * 13.5, 442 - w * 4.3 + d * 10.5)
    levels = [t["line"], t["c"], t["b"], t["a"]]
    b = ""
    order = sorted(((w, d) for w in range(len(weeks)) for d in range(len(weeks[w]["contributionDays"]))),
                   key=lambda q: cell(*q)[::-1])
    for w, d in order:
        n = weeks[w]["contributionDays"][d]["contributionCount"]
        x, y = cell(w, d)
        col = levels[0 if n == 0 else 1 if n < 3 else 2 if n < 8 else 3]
        h = 4 + min(n, 30) * 5
        quad = [(x, y), (x + 17, y - 4), (x + 29.5, y + 5.8), (x + 12.5, y + 9.8)]
        up = [(px, py - h) for px, py in quad]
        g = (poly([quad[0], quad[3], up[3], up[0]], col, 'opacity=".55"')
             + poly([quad[3], quad[2], up[2], up[3]], col, 'opacity=".75"') + poly(up, col))
        if n:
            g = f'<g class="glow" style="animation-delay:{w * .08:.2f}s">{g}</g>'
        b += g
    (sx, sy), (ex, ey) = cell(0, 7.6), cell(len(weeks), 7.6)
    path = f"M{sx:.0f} {sy + 8:.0f} L{ex:.0f} {ey + 8:.0f}"
    b += f'<path d="{path}" stroke="{t["a"]}" stroke-width="5" stroke-dasharray="14 12" fill="none"/>'
    b += (f'<g class="move"><circle r="18" fill="{t["a"]}" opacity=".3"/><circle r="10" fill="{t["a"]}"/>'
          f'<animateMotion dur="10s" repeatCount="indefinite" path="{path}"/></g>')
    ey += 8
    b += f'<path d="M{ex:.0f} {ey:.0f}v-92" stroke="{t["ink"]}" stroke-width="4"/>'
    b += poly([(ex, ey - 92), (ex - 62, ey - 76), (ex, ey - 58)], t["b"])
    b += text(40, 76, "The climb", 46, t["ink"], 700) + text(40, 118, "Every block is one day of work.", 28, t["sub"])
    total = cal["totalContributions"]
    b += text(1160, 82, total, 66, t["b"], 700, "end", MONO)
    b += text(1160, 122, "contributions, last 12 months", 27, t["sub"], 400, "end")
    css = ".glow{animation:u 6s ease-in-out infinite}@keyframes u{0%,12%,100%{transform:translateY(0)}6%{transform:translateY(-14px)}}"
    return svg(t, 570, b, f"{total} contributions in the last 12 months, drawn as 3D terrain.", css)


def toolbox(t):
    projects, rows = P["projects"], P["stack_matrix"]
    height = 176 + len(rows) * 52
    cx = lambda i: 440 + i * 215
    b = text(40, 66, "Toolbox", 46, t["ink"], 700) + text(40, 108, "A dot means the project's code shows it.", 28, t["sub"])
    for i, p in enumerate(projects):
        b += text(cx(i), 162, p["name"], 27, t[p["color"]], 700, "middle")
    for r, (tech, used) in enumerate(rows):
        y = 214 + r * 52
        if r % 2 == 0:
            b += rect(24, y - 34, W - 48, 52, t["panel"], 10)
        b += text(48, y + 2, tech, 30, t["ink"], 600)
        for i, on in enumerate(used):
            col = t[projects[i]["color"]]
            if on:
                b += f'<circle cx="{cx(i)}" cy="{y - 8}" r="13" fill="{col}" class="dot" style="animation-delay:{(r + i) * .15:.2f}s"/>'
            else:
                b += f'<circle cx="{cx(i)}" cy="{y - 8}" r="4" fill="{t["line"]}"/>'
    css = ".dot{animation:p 4s ease-in-out infinite}@keyframes p{0%,20%,100%{opacity:1}10%{opacity:.45}}"
    return svg(t, height, b, "Technologies used in each project: " + "; ".join(
        f'{p["name"]}: ' + ", ".join(r[0] for r in rows if r[1][i]) for i, p in enumerate(projects)), css)


ICONS = {   # 24x24 line icons
    "portfolio": '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.2" ry="9.5"/><path d="M2.5 12h19"/>',
    "linkedin": '<rect x="2.5" y="2.5" width="19" height="19" rx="4"/><path d="M7.5 11v6M11.5 17v-6M11.5 13.5c0-3.4 5-3.4 5 0V17M7.5 7.4v.2"/>',
    "email": '<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M3.5 7l8.5 6.5L20.5 7"/>',
}


def button(t, link, i):
    col = t[link["color"]]
    body = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity=".2"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity=".02"/></linearGradient></defs>')
    body += rect(0, 0, 400, 230, t["bg"], 28) + rect(3, 3, 394, 224, "url(#g)", 26, f'stroke="{col}" stroke-width="3"')
    body += f'<circle cx="200" cy="72" r="46" fill="{col}" class="ring" style="animation-delay:{i}s"/>'
    body += f'<circle cx="200" cy="72" r="40" fill="{col}"/>'
    body += (f'<g transform="translate(176 48) scale(2)" fill="none" stroke="{t["bg"]}" stroke-width="1.8" '
             f'stroke-linecap="round" stroke-linejoin="round">{ICONS[link["id"]]}</g>')
    body += text(200, 164, link["label"], 40, t["ink"], 700, "middle")
    body += text(200, 202, link["note"], 26, t["sub"], 400, "middle")
    css = (".ring{opacity:.25;transform-origin:200px 72px;animation:r 3s ease-out infinite backwards}"
           "@keyframes r{0%{transform:scale(.85);opacity:.6}70%,100%{transform:scale(1.35);opacity:0}}"
           "@media (prefers-reduced-motion:reduce){.ring{animation:none!important}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 230" width="400" height="230" role="img" '
            f'aria-label="{link["label"]}: {link["note"]}"><style>{css}</style>{body}</svg>\n')


def picture(name, alt, width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{alt}" width="{width}"></picture>')


def readme():
    links = {l["id"]: l for l in P["links"]}
    out = ["<!-- Generated by scripts/build.py from data/profile.yaml. Edit those, not this file. -->", ""]
    out += [f'<a href="{links["portfolio"]["url"]}">{picture("hero", P["name"] + ", " + P["title"] + " in " + P["place"])}</a>', "",
            f'**{P["name"]}**, {P["title"]} in {P["place"]}. {P["looking_for"]}.', ""]
    out += ["## Projects", ""]
    for p in reversed(P["projects"]):
        alt = f'{p["name"]}: {p["summary"]}'
        out += [f'<a href="{p["url"]}">{picture(p["id"], alt)}</a>', "", f'[{p["name"]}]({p["url"]}): {p["summary"]}', ""]
    out += [picture("climb", "A year of GitHub contributions drawn as 3D terrain"), "",
            "My last 12 months of GitHub activity, rebuilt daily.", "",
            picture("toolbox", "Technologies and the projects that use each one"), "",
            "Python and TypeScript, with LangGraph and Groq for the AI parts.", "",
            ]
    out += ["## Get in touch", "", "Have a role or a project in mind? Let's talk.", "",
            '<p align="center">' + " ".join(
                f'<a href="{l["url"]}">{picture("link-" + l["id"], l["label"], "32%")}</a>' for l in P["links"]) + "</p>", ""]
    return "\n".join(out)


def main():
    refresh_calendar()
    files = {}
    for mode, t in THEMES.items():
        files[f"hero-{mode}"] = hero(t)
        for p in P["projects"]:
            files[f'{p["id"]}-{mode}'] = card(t, p)
        files[f"climb-{mode}"] = climb(t)
        files[f"toolbox-{mode}"] = toolbox(t)
        for i, link in enumerate(P["links"]):
            files[f'link-{link["id"]}-{mode}'] = button(t, link, i)
    for name, content in files.items():
        (ROOT / f"assets/{name}.svg").write_text(content, encoding="utf-8", newline="\n")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8", newline="\n")
    print(len(files), "assets written")


if __name__ == "__main__":
    main()
