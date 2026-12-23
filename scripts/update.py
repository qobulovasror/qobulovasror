"""Rebuilds the live SVGs and the recent-work list. Needs GITHUB_TOKEN; SEASON=winter|spring|summer|autumn overrides the date."""
import json, os, random, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER = "qobulovasror"
SKIP = {f"{USER}/{USER}", f"{USER}/cv"}
NIGHT, LAPIS, BLUE, TURQ, GLAZE, GOLD = "#0E1B3D", "#2C5BD4", "#5B83EA", "#1FB8B4", "#DDF3EE", "#E3B04B"
FONT = "text{font-family:'Avenir Next','Segoe UI',Ubuntu,'Helvetica Neue',sans-serif}"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
CENTER = "transform-box:fill-box;transform-origin:center;"
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "L": "10000 10000 10000 10000 10000 10000 11111", "O": "01110 10001 10001 10001 10001 10001 01110",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
}
# shape, colors, direction (1 falls, -1 rises)
SEASONS = {
    "winter": ('<path d="M0-9V9M-7.8-4.5L7.8 4.5M-7.8 4.5L7.8-4.5" stroke="{c}" stroke-width="2" stroke-linecap="round"/>', ["#FFFFFF", "#BFD4FF"], 1),
    "spring": ('<path d="M0-9C7-6 7 4 0 9C-7 4-7-6 0-9Z" fill="{c}"/>', ["#F9C9D6", "#FFE6EC"], 1),
    "summer": ('<circle r="8" fill="{c}" opacity=".25"/><circle r="3.5" fill="{c}"/>', ["#FFD978", "#FFF0BF"], -1),
    "autumn": ('<path d="M0 11V5C-9 6-10-1-6-3C-7-8-2-8 0-12C2-8 7-8 6-3C10-1 9 6 0 5" fill="{c}" stroke="{c}" stroke-width="1.5"/>', ["#E08A3C", "#C9553A", GOLD], 1),
}


def season(month):
    return ("winter", "spring", "summer", "autumn")[month % 12 // 3]


def post(url, query, headers):
    req = urllib.request.Request(url, json.dumps({"query": query}).encode(), {"Content-Type": "application/json", "User-Agent": "profile-readme", **headers})
    return json.load(urllib.request.urlopen(req, timeout=30))["data"]


def save(name, h, title, css, body):
    (ROOT / "assets" / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}" role="img" aria-label="{title}"><title>{title}</title>'
        f'<style>{FONT}{css}{STILL}</style><rect width="1200" height="{h}" rx="18" fill="{NIGHT}"/>{body}</svg>\n', encoding="utf-8")


def star(x, y, r):
    sq = f'<rect x="{x - r:.1f}" y="{y - r}" width="{2 * r}" height="{2 * r}"'
    return f'{sq}/>{sq} transform="rotate(45 {x:.1f} {y})"/>'


def header(name):
    rnd = random.Random(7)
    shape, colors, way = SEASONS[name]
    out = []
    for n in range(24):
        x, y, t = 25 + n * 50 + rnd.randint(-18, 18), rnd.randint(10, 320), rnd.uniform(11, 19)
        out.append(f'<g transform="translate({x} 0) scale({rnd.uniform(.55, 1.15):.2f})"><g class="p" style="--y:{y}px;animation-duration:{t:.1f}s;animation-delay:-{rnd.uniform(0, t):.1f}s">{shape.format(c=rnd.choice(colors))}</g></g>')
    for i, ch in enumerate("ASROR QOBULOV"):
        for r, row in enumerate(GLYPHS.get(ch, "").split()):
            for c, on in enumerate(row):
                if on == "1":
                    col = i * 6 + c
                    f = rnd.choices([TURQ, "#2FCBC2", "#1A9FA8", LAPIS, GOLD], [46, 26, 18, 7, 3])[0]
                    out.append(f'<rect class="t" x="{61 + col * 14}" y="{66 + r * 14}" width="12.4" height="12.4" rx="1.5" fill="{f}" style="--c:{f};animation-delay:{col * .018 + rnd.random() * .35:.2f}s,{2.6 + col * .022 + r * .035:.2f}s"/>')
    out.append(f'<text x="61" y="222" font-size="35" font-weight="600" fill="{GLAZE}">Full-stack engineer: Python, Odoo, React and Vue</text><path d="M0 280H1200" stroke="{LAPIS}" stroke-width="2" opacity=".6"/>')
    for k in range(20):
        x, c = 61 + k * 56.8, TURQ if k % 2 else BLUE
        out.append(f'<g fill="{NIGHT}" stroke="{c}" stroke-width="2.5">{star(x, 280, 17)}</g><g class="k" style="animation-delay:{2.7 + k * .086:.2f}s" fill="{GOLD if k % 5 == 2 else c}">{star(x, 280, 6)}</g>')
    a, b = (-30, 640) if way > 0 else (640, -30)
    save("header.svg", 330, "Asror Qobulov, full-stack engineer: Python, Odoo, React and Vue",
         f".t{{{CENTER}animation:t .5s cubic-bezier(.2,.9,.3,1) backwards,g 8s ease-out infinite}}@keyframes t{{from{{opacity:.3;transform:rotate(45deg) scale(.6)}}}}"
         "@keyframes g{2.5%{fill:#F4FFFC}10%,100%{fill:var(--c)}}"
         f".k{{{CENTER}opacity:.8;animation:k 8s ease-in-out infinite}}@keyframes k{{0%{{transform:none}}4%{{opacity:1;transform:rotate(45deg) scale(1.7)}}12%,100%{{transform:rotate(90deg)}}}}"
         f".p{{opacity:.6;transform:translateY(var(--y));animation:p linear infinite}}@keyframes p{{0%{{transform:translate(0,{a}px)}}50%{{transform:translate(26px,{(a + b) // 2}px) rotate(160deg)}}100%{{transform:translate(0,{b}px) rotate(320deg)}}}}",
         "".join(out))


def leetcode():
    try:
        data = post("https://leetcode.com/graphql", f'{{matchedUser(username:"{USER}"){{submitStatsGlobal{{acSubmissionNum{{difficulty count}}}}}}}}', {"Referer": "https://leetcode.com"})
        n = {d["difficulty"]: d["count"] for d in data["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]}
        return n["Easy"], n["Medium"], n["Hard"]
    except Exception as e:  # LeetCode may block CI: keep the numbers we already show
        print("LeetCode skipped:", e)
        old = (ROOT / "assets/stats.svg").read_text(encoding="utf-8")
        return tuple(map(int, re.search(r"(\d+) easy, (\d+) medium, (\d+) hard", old).groups()))


def stats(easy, medium, hard, stars, followers):
    total = easy + medium + hard
    cols = max(30, -(-total // 5))  # always five rows
    step = 645 / cols
    out = [f'<text x="61" y="96" font-size="64" font-weight="700" fill="{GLAZE}">{total}</text><text x="206" y="94" font-size="30" fill="{GLAZE}">LeetCode problems solved</text>']
    for k, c in enumerate([TURQ] * easy + [BLUE] * medium + [GOLD] * hard):
        out.append(f'<rect class="t" style="animation-delay:{k * .012:.2f}s" x="{61 + k % cols * step:.1f}" y="{126 + k // cols * step:.1f}" width="{step * .86:.1f}" height="{step * .86:.1f}" rx="2" fill="{c}"/>')
    for x, c, t in ((61, TURQ, f"Easy {easy}"), (231, BLUE, f"Medium {medium}"), (431, GOLD, f"Hard {hard}")):
        out.append(f'<rect x="{x}" y="260" width="18.5" height="18.5" rx="2" fill="{c}"/><text x="{x + 30}" y="279" font-size="27" fill="{GLAZE}">{t}</text>')
    out.append('<path d="M758 60V278" stroke="#2A3F78" stroke-width="2"/>')
    for y, n, c, t in ((118, stars, GOLD, "stars on my repositories"), (238, followers, TURQ, "GitHub followers")):
        out.append(f'<text x="800" y="{y}" font-size="56" font-weight="700" fill="{c}">{n}</text><text x="800" y="{y + 34}" font-size="25" fill="{GLAZE}">{t}</text>')
    save("stats.svg", 330, f"{total} LeetCode problems solved: {easy} easy, {medium} medium, {hard} hard. {stars} stars and {followers} followers on GitHub",
         ".t{animation:t .4s backwards}@keyframes t{from{opacity:.25}}", "".join(out))


def contributions(cal):
    shades = {"NONE": "#1A2A55", "FIRST_QUARTILE": "#1C5F80", "SECOND_QUARTILE": "#1C8F9C", "THIRD_QUARTILE": "#2FCBC2", "FOURTH_QUARTILE": GOLD}
    total, active, out, month = cal["totalContributions"], [], [], None
    for w, week in enumerate(cal["weeks"]):
        x = 61 + w * 20.4
        first = datetime.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != month and w < 51:
            if month or first.day <= 7:
                out.append(f'<text x="{x:.1f}" y="112" font-size="19" fill="#A9BDE3">{first:%b}</text>')
            month = first.month
        for d in week["contributionDays"]:
            c, y, lit = shades[d["contributionLevel"]], 126 + d["weekday"] * 20.4, ""
            if d["contributionCount"]:
                lit = len(active)
                active.append((x + 8.7, y + 8.7))
            out.append((x, y, c, lit))
    loop = max(12, len(active) * .16)
    tiles = [o if isinstance(o, str) else f'<rect x="{o[0]:.1f}" y="{o[1]:.1f}" width="17.4" height="17.4" rx="2.5" fill="{o[2]}"' + ("/>" if o[3] == "" else f' class="d" style="--c:{o[2]};animation-delay:{o[3] / len(active) * .9 * loop:.2f}s"/>') for o in out]
    path = "".join(f"{i / len(active) * 90:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}" for i, (x, y) in enumerate(active))
    walker = f'<g class="w" fill="#fff" stroke="{NIGHT}" stroke-width="2">{star(0, 0, 10)}<circle r="4" fill="{LAPIS}" stroke="none"/></g>' if active else ""
    end = f"90%,100%{{transform:translate({active[-1][0]:.1f}px,{active[-1][1]:.1f}px)}}" if active else ""
    save("contributions.svg", 300, f"{total} GitHub contributions in the last year",
         f".d{{animation:d {loop:.1f}s infinite}}@keyframes d{{0%{{fill:#fff}}9%,100%{{fill:var(--c)}}}}.w{{{end[8:].strip('{}') if active else ''};animation:w {loop:.1f}s linear infinite}}@keyframes w{{{path}{end}}}",
         f'<text x="61" y="72" font-size="40" font-weight="700" fill="{GLAZE}">{total:,}<tspan dx="14" font-size="27" font-weight="400">contributions in the last year</tspan></text>' + "".join(tiles) + walker)


def recent(repos):
    rows = []
    for r in repos:
        repo, last = r["repository"], r["contributions"]["nodes"][0]["occurredAt"]
        if not repo["isPrivate"] and repo["nameWithOwner"] not in SKIP:  # never list private names
            rows.append((last, repo))
    rows.sort(key=lambda r: r[0], reverse=True)
    lines = []
    for last, repo in rows[:5]:
        name = repo["nameWithOwner"].removeprefix(f"{USER}/")
        about = re.sub(r"[\[\]<>`*_|\\]", "", repo["description"] or "").strip()[:100]
        lines.append(f"- **[{name}]({repo['url']})**{': ' + about if about else ''} ({datetime.fromisoformat(last.replace('Z', '+00:00')):%b %-d})")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    new, n = re.subn(r"(<!-- recent:start -->\n).*?(<!-- recent:end -->)", lambda m: m[1] + "\n".join(lines) + "\n" + m[2], text, flags=re.S)
    assert n == 1, "recent markers missing in README.md"
    readme.write_text(new, encoding="utf-8")


def main():
    assert [season(m) for m in (12, 2, 3, 6, 9, 11)] == ["winter", "winter", "spring", "summer", "autumn", "autumn"]
    header(os.environ.get("SEASON") or season(datetime.now(timezone.utc).month))
    u = post("https://api.github.com/graphql", f'''{{user(login:"{USER}"){{followers{{totalCount}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{{field:STARGAZERS,direction:DESC}}){{nodes{{stargazerCount}}}}
      contributionsCollection{{contributionCalendar{{totalContributions weeks{{contributionDays{{date weekday contributionCount contributionLevel}}}}}}
      commitContributionsByRepository(maxRepositories:100){{repository{{nameWithOwner url isPrivate description}} contributions(first:1,orderBy:{{field:OCCURRED_AT,direction:DESC}}){{nodes{{occurredAt}}}}}}}}}}}}''',
             {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})["user"]
    stats(*leetcode(), sum(r["stargazerCount"] for r in u["repositories"]["nodes"]), u["followers"]["totalCount"])
    contributions(u["contributionsCollection"]["contributionCalendar"])
    recent(u["contributionsCollection"]["commitContributionsByRepository"])


if __name__ == "__main__":
    main()
