"""Builds the profile images in assets/ from live GitHub data. Standard library only.

Copyright (c) 2026 4KBZQ (https://github.com/akb4rezqy)
Licensed under CC BY 4.0. If you reuse or adapt this, credit is required: see NOTICE.md.
"""
import json, os, random, sys, textwrap, urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape

USER = "akb4rezqy"
REPOS = ["unidrive", "voidfs", "supabase-keep-alive", "github-account-manager"]  # edit to change the cards
CREDIT = "Design by 4KBZQ (https://github.com/akb4rezqy), CC BY 4.0. Credit required."
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
THEMES = {
    # bg: gradient from top left to bottom right; glow: soft light in the top right corner
    "dark": dict(bg=("#4a2c1d", "#69412a", "#7c5222"), glow="#ffd98a", line="#b88a5c", text="#ffffff", mute="#f3dfc6", link="#ffdf94",
                 fire="#ffb84d", empty="#ffffff26", cells=["", "#b89478", "#dba868", "#f5c660", "#fff0b0"]),
    "light": dict(bg=("#d6e8fd", "#eef2ee", "#fdefc0"), glow="#ffdf9a", line="#b9cbd2", text="#12304c", mute="#46606f", link="#0a5fa8",
                  fire="#c05000", empty="#00000012", cells=["", "#93c2f5", "#45b0dc", "#e0a020", "#8a4f16"]),
}
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
REPO_ICON = "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"
STAR_ICON = "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"
FORK_ICON = "M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"
FLAME = "M0-15C3-8 11-4 11 5A11 11 0 0 1-11 5C-11 0-8-3-6-6C-5-2-3-1-1-1C-3-6-2-11 0-15Z"
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def gql(query):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    data = json.load(urllib.request.urlopen(req, timeout=60))
    if data.get("errors"):
        sys.exit("GitHub API error: " + json.dumps(data["errors"]))
    return data["data"]["user"]


def fetch():
    u = gql('{user(login:"%s"){createdAt pullRequests{totalCount} issues{totalCount}'
            ' repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{'
            'name description stargazerCount forkCount primaryLanguage{name color}'
            ' languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}' % USER)
    cal = "contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}"
    year = gql('{user(login:"%s"){contributionsCollection{totalCommitContributions %s}}}' % (USER, cal))["contributionsCollection"]
    now, days = datetime.now(timezone.utc), {}
    for y in range(int(u["createdAt"][:4]), now.year + 1):  # the API returns at most one year per call
        end = min(datetime(y, 12, 31, 23, 59, 59, tzinfo=timezone.utc), now).strftime("%Y-%m-%dT%H:%M:%SZ")
        c = gql('{user(login:"%s"){contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%s"){%s}}}' % (USER, y, end, cal))
        for w in c["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                if d["date"][:4] == str(y):
                    days[d["date"]] = d["contributionCount"]
    return dict(user=u, commits=year["totalCommitContributions"], cal=year["contributionCalendar"], days=days)


def sample():
    r, today = random.Random(3), date.today()
    start = today - timedelta(days=364 + (today.weekday() + 1) % 7)
    weeks, days, d = [], {}, start
    while d <= today:
        if (d.weekday() + 1) % 7 == 0:
            weeks.append({"contributionDays": []})
        lv = r.choice([0, 0, 0, 1, 1, 2, 3, 4])
        weeks[-1]["contributionDays"].append(dict(date=str(d), contributionLevel=list(LEVEL)[lv], contributionCount=lv * 2))
        days[str(d)] = lv * 2
        d += timedelta(days=1)
    lang = lambda n, c: dict(name=n, color=c)
    ts, go, sh, js = lang("TypeScript", "#3178c6"), lang("Go", "#00ADD8"), lang("Shell", "#89e051"), lang("JavaScript", "#f1e05a")
    node = lambda n, d, s, f, l, z: dict(name=n, description=d, stargazerCount=s, forkCount=f, primaryLanguage=l, languages=dict(edges=[dict(size=z, node=l)]))
    nodes = [node("unidrive", "Pool several Google Drive accounts and S3 buckets into one self-hosted file manager", 0, 0, ts, 900),
             node("voidfs", "Browser-based VPS file manager with PAM login and a built-in code editor.", 19, 17, go, 200),
             node("supabase-keep-alive", "Keep your Supabase free tier project from getting paused due to inactivity.", 1, 1, sh, 20),
             node("github-account-manager", "Stock Manager - native HTML/CSS/JS frontend with plain Node.js backend (MongoDB)", 0, 0, js, 300)]
    return dict(user=dict(pullRequests=dict(totalCount=12), issues=dict(totalCount=3), repositories=dict(totalCount=6, nodes=nodes)),
                commits=1234, cal=dict(totalContributions=sum(days.values()), weeks=weeks), days=days)


def streaks(days):
    """Return (length, first day, last day) for the current and the longest streak."""
    best = cur = (0, None, None)
    keys = sorted(days)
    for k in keys:
        if days[k]:
            cur = (cur[0] + 1, cur[1] or k, k)
            best = max(best, cur, key=lambda s: s[0])
        elif k != keys[-1]:  # today may simply not have a contribution yet
            cur = (0, None, None)
    return cur, best


def pretty(k):
    return datetime.strptime(k, "%Y-%m-%d").strftime("%b %-d, %Y")


def span(s):
    return "No active streak" if not s[0] else pretty(s[1]) if s[1] == s[2] else pretty(s[1])[:-6] + " - " + pretty(s[2])


def svg(w, h, t, label, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}"><!-- {CREDIT} -->'
            f'<style>text{{font-family:{FONT}}}{css}{STILL}</style>'
            f'<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="{t["bg"][0]}"/><stop offset=".55" stop-color="{t["bg"][1]}"/><stop offset="1" stop-color="{t["bg"][2]}"/></linearGradient>'
            f'<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{w}" cy="0" r="{w*.45:.0f}"><stop stop-color="{t["glow"]}" stop-opacity=".45"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient></defs>'
            + "".join(f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="url(#{g})" stroke="{t["line"]}"/>' for g in ("bg", "glow")) + body + "</svg>")


def txt(x, y, s, size, fill, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{escape(str(s))}</text>'


def shade(c, k):
    return "#" + "".join(f"{int(int(c[i:i+2], 16) * k):02x}" for i in (1, 3, 5))


def city(d, t):
    """One building per day: weeks run left to right, days run back to front, height follows the count."""
    weeks, sec, px, py, w, dx, dy = d["cal"]["weeks"], 14, 13.1, 8.6, 10, 5, 6.2
    top = max((c["contributionCount"] for k in weeks for c in k["contributionDays"]), default=0) or 1
    phases = ((0, 0), (7, 1.12), (9, 1), (44, 1), (48, 1.3), (52, .85), (55, 1), (88, 1), (95, 0), (100, 0))
    grow = "".join(f"{a}%{{transform:scaleY({v})}}" for a, v in phases)
    lift = "".join(f"{a}%{{transform:translateY(calc(var(--h)*{1-v:.2f}))}}" for a, v in phases)
    css = (f"@keyframes u{{{grow}}}@keyframes l{{{lift}}}.u,.l{{animation:u {sec}s ease-in-out infinite both;animation-delay:var(--d)}}.l{{animation-name:l}}"
           + "".join(f".a{n}{{fill:{c}}}.b{n}{{fill:{shade(c, .72)}}}.c{n}{{fill:{shade(c, .5)}}}" for n, c in enumerate(t["cells"]) if c))
    out = [txt(20, 36, f'{d["cal"]["totalContributions"]:,} contributions in the last year', 20, t["text"], 600)]
    lid = f"l{dx}-{dy}h{w}l-{dx} {dy}z"
    cells = []
    for i, k in enumerate(weeks):
        for c in k["contributionDays"]:
            cells.append(((datetime.strptime(c["date"], "%Y-%m-%d").weekday() + 1) % 7, i, c["contributionCount"], LEVEL[c["contributionLevel"]]))
    cells.sort()  # back row first, then left to right, so nearer buildings cover farther ones
    ground = "".join(f"M{37+i*px+(6-j)*dx*1.4:.1f} {130+j*py:.1f}{lid}" for j, i, _, _ in cells)
    out.append(f'<path d="{ground}" fill="{t["empty"]}"/>')
    for j, i, n, lv in cells:
        if lv:
            h = round(5 + 55 * (n / top) ** .5, 1)
            out.append(f'<g transform="translate({37+i*px+(6-j)*dx*1.4:.1f} {130+j*py:.1f})" style="--h:{h}px;--d:{i*.045+j*.03:.2f}s">'
                       f'<rect class="u b{lv}" y="-{h}" width="{w}" height="{h}" style="transform-origin:0 0"/>'
                       f'<g transform="translate({w} 0) skewY(-51.12)"><rect class="u c{lv}" y="-{h}" width="{dx}" height="{h}" style="transform-origin:0 0"/></g>'
                       f'<path class="l a{lv}" d="M0-{h}{lid}"/></g>')
    return svg(812, 200, t, f'{d["cal"]["totalContributions"]} contributions in the last year, drawn as an animated 3D city', "".join(out), css)


def streak(d, t):
    cur, best = streaks(d["days"])
    total = sum(d["days"].values())
    first = min((k for k, v in d["days"].items() if v), default=None)
    mid = 'text-anchor="middle"'
    ring = 2 * 3.14159 * 42 * 306 / 360  # open at the top, where the flame sits
    css = (f"@keyframes ring{{from{{stroke-dashoffset:{ring:.0f}}}to{{stroke-dashoffset:0}}}}.r{{stroke-dasharray:{ring:.0f} 400;animation:ring 1.6s ease-out}}"
           "@keyframes f{0%,100%{transform:scale(1)}50%{transform:scale(1.12,1.2)}}.f{transform-origin:0 14px;animation:f 1.1s ease-in-out infinite}")
    b = [f'<path d="M271 34v132M541 34v132" stroke="{t["line"]}"/>']
    for x, num, lab, sub in ((135, total, "Total contributions", f"Since {pretty(first)}" if first else ""), (677, best[0], "Longest streak", span(best))):
        b += [txt(x, 92, f"{num:,}", 40, t["text"], 700, mid), txt(x, 130, lab, 18, t["text"], 600, mid), txt(x, 156, sub, 15, t["mute"], 400, mid)]
    b += [f'<circle class="r" cx="406" cy="76" r="42" fill="none" stroke="{t["fire"]}" stroke-width="5" transform="rotate(-63 406 76)"/>',
          f'<g transform="translate(406 32)"><path class="f" d="{FLAME}" fill="{t["fire"]}"/></g>',
          txt(406, 90, f"{cur[0]:,}", 36, t["text"], 700, mid), txt(406, 146, "Current streak", 18, t["fire"], 600, mid), txt(406, 170, span(cur), 15, t["mute"], 400, mid)]
    return svg(812, 190, t, f"{total} total contributions, current streak {cur[0]} days, longest streak {best[0]} days", "".join(b), css)


def stats(d, t):
    u = d["user"]
    nodes = u["repositories"]["nodes"]
    rows = [("Public commits, last year", d["commits"]), ("Stars earned", sum(r["stargazerCount"] for r in nodes)), ("Forks", sum(r["forkCount"] for r in nodes)),
            ("Pull requests", u["pullRequests"]["totalCount"]), ("Issues", u["issues"]["totalCount"]), ("Public projects", u["repositories"]["totalCount"])]
    b = [txt(20, 34, "Account stats", 17, t["text"], 600)]
    for i, (k, v) in enumerate(rows):
        b += [txt(20, 64 + i * 24, k, 15, t["mute"]), txt(380, 64 + i * 24, f"{v:,}", 15, t["text"], 600, 'text-anchor="end"')]
    return svg(400, 204, t, "Account stats: " + ", ".join(f"{k} {v}" for k, v in rows), "".join(b))


def languages(d, t):
    size, color = {}, {}
    for r in d["user"]["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            size[n], color[n] = size.get(n, 0) + e["size"], e["node"]["color"] or t["mute"]
    top, total, x = sorted(size, key=size.get, reverse=True)[:5], sum(size.values()) or 1, 20
    b = [txt(20, 34, "Languages", 17, t["text"], 600), f'<clipPath id="b"><rect x="20" y="50" width="360" height="10" rx="5"/></clipPath><g clip-path="url(#b)"><rect x="20" y="50" width="360" height="10" fill="{t["line"]}"/><g class="g">']
    for n in top:
        w = 360 * size[n] / total
        b.append(f'<rect x="{x:.1f}" y="50" width="{w:.1f}" height="10" fill="{color[n]}"/>')
        x += w
    b.append("</g></g>")
    for i, n in enumerate(top):
        y = 88 + i * 24
        b += [f'<circle cx="26" cy="{y-5}" r="6" fill="{color[n]}" stroke="{t["line"]}"/>', txt(42, y, n, 15, t["text"]), txt(380, y, f"{100*size[n]/total:.1f}%", 15, t["mute"], 400, 'text-anchor="end"')]
    return svg(400, 204, t, "Languages: " + ", ".join(top), "".join(b), "@keyframes g{from{transform:scaleX(0)}}.g{transform-origin:20px 0;animation:g 1.2s ease-out}")


def repo(r, t):
    lines = textwrap.wrap(r["description"] or "", 50)
    if len(lines) > 2:
        lines = [lines[0], lines[1][:47].rstrip() + "..."]
    icon = lambda p, x, y: f'<path transform="translate({x} {y})" fill="{t["mute"]}" d="{p}"/>'
    b = [icon(REPO_ICON, 17, 19), txt(41, 33, r["name"], 16, t["link"], 600),
         f'<rect x="324.5" y="16.5" width="59" height="23" rx="11.5" fill="none" stroke="{t["line"]}"/>', txt(354, 32.5, "Public", 13, t["mute"], 500, 'text-anchor="middle"')]
    b += [txt(17, 63 + i * 20, l, 14, t["mute"]) for i, l in enumerate(lines)]
    x, lang = 17, r["primaryLanguage"]
    if lang:
        b += [f'<circle cx="23" cy="111" r="6" fill="{lang["color"] or t["mute"]}"/>', txt(35, 116, lang["name"], 14, t["mute"])]
        x = 35 + len(lang["name"]) * 7.6 + 18
    for n, p in ((r["stargazerCount"], STAR_ICON), (r["forkCount"], FORK_ICON)):
        if n:
            b += [icon(p, round(x), 103), txt(round(x) + 21, 116, f"{n:,}", 14, t["mute"])]
            x += 21 + len(str(n)) * 8 + 16
    return svg(400, 134, t, f'{r["name"]}: {r["description"] or ""}', "".join(b))


def main():
    d = sample() if "--sample" in sys.argv else fetch()
    by_name = {r["name"]: r for r in d["user"]["repositories"]["nodes"]}
    os.makedirs(OUT, exist_ok=True)
    for name, t in THEMES.items():
        files = {"contributions": city(d, t), "streak": streak(d, t), "stats": stats(d, t), "languages": languages(d, t)}
        files.update({"repo-" + r: repo(by_name[r], t) for r in REPOS})
        for f, s in files.items():
            with open(os.path.join(OUT, f"{f}-{name}.svg"), "w", encoding="utf-8") as h:
                h.write(s)


main()
