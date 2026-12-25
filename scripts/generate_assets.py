"""Self-contained SVG panels with visible-by-default artwork and CSS motion."""

from html import escape
from io import BytesIO
import math, random, textwrap
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree
from PIL import Image, ImageOps
from fetch_data import USER

R = "#ff3047"
W = "#fff1ef"
M = "#bdaeb2"
D = "#42101a"
P = "#ff7984"
BASE = "https://github.com/" + USER
STYLE = """text{font-family:'DejaVu Sans Mono',Consolas,monospace}
@media (prefers-reduced-motion:no-preference){
.in{animation:enter .36s steps(4) backwards;animation-delay:var(--d)}
.breathe{animation:light 4s ease-in-out infinite}
.cursor{animation:blink 1.1s steps(1) infinite}
.shift{animation:glitch 9s steps(1) infinite}
.run{animation:load 7s steps(1) infinite backwards;animation-delay:var(--d)}
.count{animation:roll 1ms steps(1) backwards;animation-delay:var(--d)}
}
@keyframes enter{0%{opacity:0}45%{opacity:.45}100%{opacity:1}}
@keyframes light{50%{opacity:.72}}
@keyframes blink{55%{opacity:0}}
@keyframes glitch{91%{transform:translateX(3px)}92%{transform:translateX(-2px)}93%{transform:none}}
@keyframes load{0%{opacity:.15}3%,70%{opacity:1}71%,100%{opacity:.15}}
@keyframes roll{0%{opacity:0}100%{opacity:1}}"""


def anim(t, cls="in"):
    return f'class="{cls}" style="--d:{int(t)}ms"'


def box(x, y, w, h, c=R, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>'


def txt(x, y, s, size=18, c=W, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" {extra}>{escape(str(s))}</text>'


def path(d, c=R, w=2):
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'


def svg(h, title, body, width=1000):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img">
<title>{escape(title)}</title><style>{STYLE}</style>
<defs><pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0H4" stroke="#ff3047" opacity=".09"/></pattern>
<radialGradient id="halo"><stop stop-color="#b50019" stop-opacity=".49"/><stop offset="1" stop-color="#480009" stop-opacity="0"/></radialGradient></defs>
<rect width="100%" height="100%" fill="#000"/>{body}
<rect width="100%" height="100%" fill="url(#crt)"/></svg>"""


def head(name, cmd, i):
    return (
        box(34, 30, 13, 13)
        + txt(61, 44, name, 24, W, 'font-weight="bold"')
        + txt(77 + len(name) * 15, 43, "— " + cmd, 18, M)
        + txt(911, 42, f"/ 0{i}", 16, P)
        + box(34, 62, 932, 1, D)
    )


def panel(n, cmd, i, h, b):
    return svg(h, n + " — " + cmd, head(n, cmd, i) + b)


FONT = {
    "Y": [387, 387, 198, 108, 56, 56, 56, 56, 56],
    "U": [387] * 7 + [455, 254],
    "G": [254, 455, 384, 384, 415, 387, 387, 455, 254],
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 6, 8, 16, 31],
    "3": [30, 1, 1, 14, 1, 1, 30],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 16, 30, 1, 1, 30],
    "6": [14, 16, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 1, 14],
}


def pixels(s, x, y, k, hero=False):
    b = ""
    for j, ch in enumerate(str(s)):
        width = 9 if hero else 5
        for row, mask in enumerate(FONT[ch]):
            for col in range(width):
                if mask & (1 << (width - 1 - col)):
                    i = j * (width + 1) + col
                    c = (
                        [
                            "#ff6471",
                            "#ff4656",
                            "#ff3045",
                            "#ff203b",
                            "#ff1432",
                            "#f70929",
                            "#df0524",
                            "#cb001e",
                            "#ae001b",
                        ][row]
                        if hero
                        else R
                    )
                    b += box(
                        x + k * i,
                        y + k * row,
                        k - (2 if hero else 0.6),
                        k - (2 if hero else 0.6),
                        c,
                        anim(i * 29 + (row * 71 + i * 41) % 320) if hero else "",
                    )
    return b


INTRO = (
    "Computer Science Student | Open Source Contributor | Building, Learning & Shipping"
)


def hero(raw):
    # Keep the user-supplied portrait when GitHub serves a default identicon.
    img = ImageOps.fit(Image.open(BytesIO(raw)).convert("L"), (50, 50))
    if (
        sum(abs(a - b) for a, b in zip(img.tobytes(), ImageOps.mirror(img).tobytes()))
        < 2500
        or len(set(img.tobytes())) < 36
    ):
        grid = Path(__file__).with_name("portrait.txt").read_text().split()
    else:
        img = ImageOps.autocontrast(img, cutoff=2)
        grid = [
            ["%x" % round(img.getpixel((x, y)) / 17) for x in range(50)]
            for y in range(50)
        ]
    rng = random.Random(23)
    b = box(0, 0, 1000, 407, "url(#halo)", 'class="breathe"')
    b += txt(36, 38, "●  RANJAN KUMAR SAHU", 16, P) + txt(
        745, 38, "BENGALURU, INDIA  / IST", 15, M
    )
    for x, y, dx, dy in [
        (38, 67, 1, 1),
        (305, 67, -1, 1),
        (38, 334, 1, -1),
        (305, 334, -1, -1),
    ]:
        b += path(f"M{x+dx*18} {y}H{x}v{dy*18}", R)
    palette = "#16050a #28060c #420610 #620617 #88051d #a90921 #c40928 #e60b2b #ff1937 #ff3347 #ff4d5a #ff6370 #ff8285 #ff9a96 #ffb1ac #ffd2be".split()
    groups = {}
    for j, row in enumerate(grid):
        for i, value in enumerate(row):
            if (i - 24.5) ** 2 + (j - 24.5) ** 2 > 605:
                continue
            delay = (i + j + rng.randrange(20)) // 2
            color = palette[int(value, 16)]
            groups.setdefault((delay, color), []).append(
                f"M{47+5*i} {76+5*j}h4.5v4.5h-4.5Z"
            )
    for (delay, color), cells in groups.items():
        b += f'<path fill="{color}" d="{"".join(cells)}" {anim(22*delay)}/>'
    for i in range(24):
        for j in range(3):
            b += box(
                668 + i * 12,
                70 + j * 10,
                7,
                7,
                (
                    rng.choice([D, "#220509", "#760819", R])
                    if rng.random() < i / 25
                    else "#20050a"
                ),
                anim(i * 36 + j * 60),
            )
    b += txt(358, 97, "~/profile  $  whoami", 19, M)
    b += (
        '<g class="shift">'
        + pixels("YUG", 359, 122, 19, True)
        + "</g>"
        + box(923, 272, 36, 18, R, 'class="cursor"')
    )
    b += txt(359, 328, "NOW   Java DSA  /  React  /  GSoC preparation", 19, P)
    b += box(36, 352, 928, 1, D) + txt(36, 384, INTRO, 18)
    return svg(407, "YUG • Ranjan Kumar Sahu • " + INTRO, b)


def node(x, y):
    return box(x - 8, y - 8, 16, 16, R) + box(x - 4, y - 4, 8, 8, "#000")


def about():
    rows = [
        ("HEAD", "goal", "Preparing for Google Summer of Code"),
        ("e2bb54b", "oss", "Added author credit to a GitHub profile README"),
        ("9a0f114", "java", "Practising DSA through doubly linked lists"),
        ("7c0748c", "web", "Building responsive layouts and learning React"),
        ("8d29caf", "agents", "Building a voice assistant and exploring AI agents"),
        ("root", "study", "Studying CS (AI & ML) at Bosscoder School of Technology"),
    ]
    b = path("M47 102V322 M47 102Q47 124 69 124V300Q69 322 47 322", "#af1028", 3)
    for j, (sha, label, line) in enumerate(rows):
        y = 102 + 44 * j
        b += (
            node(69 if 0 < j < 5 else 47, y)
            + txt(96, y + 6, sha, 17, P)
            + box(192, y - 15, 78, 29, "#310710")
            + txt(231, y + 5, label, 16, R, 'text-anchor="middle"')
            + txt(287, y + 6, line, 19)
        )
    return panel("about", "git log --graph", 1, 358, b)


def icon(name, x, y):
    shapes = {
        "Java": "M4 15Q4 24 13 24T22 15H4M22 16Q31 16 22 21M3 27H24M10 12C3 5 18 7 14 1M16 12Q13 9 20 5",
        "Python": "M4 18Q0 18 1 12Q1 8 6 8H14M7 8V4Q7 1 14 1T21 5V11Q21 14 17 14H11Q7 14 7 18V23Q7 27 14 27T21 23V20M14 20H23Q27 20 27 14T24 10M11 5h1M16 23h1",
        "Git": "M14 1L27 14L14 27L1 14ZM8 7L20 19M14 13V22M13 13h2M19 19h2M13 22h2",
        "GitHub": "M8 24C-1 20 0 8 5 7L5 2L11 5H17L23 2V7C28 9 29 20 19 23V27M9 27V23Q4 25 2 21M8 23L10 21M19 23L18 21",
        "VS Code": "M1 8L5 5L20 16V2L27 5V23L20 26V12L5 23L1 20L20 2M1 8L20 26",
        "Terminal": "M1 4H27V24H1ZM6 10L11 14L6 18M15 18H21",
        "Agentic AI":"M14 1Q14 14 1 14Q14 14 14 27Q14 14 27 14Q14 14 14 1ZM23 1V7M20 4H26",
        "Ollama":"M4 18V3L10 10Q14 8 18 10L24 3V18Q23 26 14 26T4 18M9 16v1M19 16v1M12 21h4",
        "Express":"M2 14H12C12 5 2 6 2 14S10 22 12 19M15 8L26 21M15 21L26 8",
        "REST APIs": "M8 3Q4 3 5 10L2 14L5 18Q4 25 8 25M20 3Q24 3 23 10L26 14L23 18Q24 25 20 25M11 20L17 8",
    }
    if name == "React":
        draw = "".join(
            f'<ellipse cx="14" cy="14" rx="14" ry="5" transform="rotate({a} 14 14)" stroke="{P}" stroke-width="1.7" fill="none"/>'
            for a in (0, 60, 120)
        ) + box(12, 12, 4, 4, P)
    elif name in ("HTML", "CSS"):
        draw = path("M2 2H26L23 23L14 27L5 23Z", P) + txt(
            9, 20, "5" if name == "HTML" else "3", 17, P
        )
    elif name == "Node.js":
        draw = path("M14 1L26 8V21L14 27L2 21V8Z", P) + txt(6, 19, "JS", 13, P)
    elif name == "JavaScript":
        draw = box(1, 1, 26, 26, P) + txt(6, 22, "JS", 16, "#000", 'font-weight="bold"')
    else:
        draw = path(shapes[name], P)
    return f'<g transform="translate({x} {y})">{draw}</g>'


def stack():
    b = (
        box(650, 32, 10, 10, R)
        + txt(669, 42, "IN USE", 15, M)
        + box(757, 32, 10, 10, "none", f'stroke="{P}"')
        + txt(776, 42, "LEARNING", 15, M)
    )
    for i, (label, items) in enumerate(
        [
            ("Programming", "Java Python JavaScript"),
            ("Web development", "HTML CSS React Node.js"),
            ("Developer tools", "Git GitHub VS_Code Terminal"),
            ("AI & APIs", "Agentic_AI REST_APIs Ollama Express"),
        ]
    ):
        y = 83 + 64 * i
        b += txt(34, y + 31, label, 18, M)
        for j, name in enumerate(items.split()):
            name = name.replace("_", " ")
            x = 222 + 188 * j
            learning = name in ("React", "Agentic AI")
            b += (
                box(x, y, 178, 47, "#100407", f'stroke="{D}"')
                + icon(name, x + 10, y + 9)
                + txt(x + 48, y + 30, name, 17)
                + box(
                    x + 162,
                    y + 7,
                    8,
                    8,
                    "none" if learning else R,
                    f'stroke="{P}" class="breathe"',
                )
            )
    return panel("stack", "ls ~/stack", 2, 350, b)


def streak(days):
    run = best = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(run, best)
    return [run, best, sum(n for _, n in days)]


def stats(nums):
    b = ""
    for i, (name, n) in enumerate(
        zip(
            [
                "Commits",
                "Pull requests",
                "Merged PRs",
                "Issues",
                "Stars received",
                "Public repos",
                "Current streak",
                "Longest streak",
                "Contributions",
            ],
            nums,
        )
    ):
        x = 34 + i % 3 * 316
        y = 84 + i // 3 * 103
        b += (
            box(x, y, 300, 92, "#0e0306")
            + box(x, y, 3, 92, D)
            + txt(x + 16, y + 29, name, 19, M)
        )
        k = min(6, 41 / len(str(n)))
        for j in range(6):
            v = n * j // 6
            b += (
                f'<g opacity="0" style="animation-delay:{j*110}ms" class="tick">'
                + pixels(v, x + 17, y + 39, k)
                + "</g>"
                if n and j
                else ""
            )
        b += (
            "<g "
            + anim(660 if n else 0, "count")
            + ">"
            + pixels(n, x + 17, y + 39, k)
            + "</g>"
        )
        if i >= 6:
            b += txt(
                x + 278,
                y + 73,
                "365 DAYS" if i == 8 else "DAYS",
                15,
                P,
                'text-anchor="end"',
            )
    return panel("stats", "git status", 3, 405, b).replace(
        "</style>",
        ".tick{opacity:0}@media (prefers-reduced-motion:no-preference){.tick{animation:tick 110ms steps(1)}}@keyframes tick{0%{opacity:1}100%{opacity:0}}</style>",
    )


def languages(langs):
    total = sum(langs.values())
    b = txt(34, 37, "Languages", 21) + txt(
        965, 36, "SOURCE BYTES  /  OWNED, NON-FORK", 15, M, 'text-anchor="end"'
    )
    for i, (name, n) in enumerate(langs.most_common(8)):
        y = 61 + i * 33
        b += txt(34, y + 14, name, 17) + txt(
            965, y + 14, f"{100*n/total:.1f}%", 17, P, 'text-anchor="end"'
        )
        for j in range(43):
            x = 181 + j * 16
            b += box(x, y, 13, 15, "#27090e")
            fraction = min(1, max(0, n / total * 43 - j))
            if fraction:
                b += box(x, y, max(1, round(13 * fraction)), 15, R, anim(j * 34))
    return svg(80 + 33 * min(8, len(langs)), "Language distribution", b)


def contributions(days):
    vals = streak(days)
    b = ""
    offset = (days[0][0].weekday() + 1) % 7
    for i, (date, n) in enumerate(days):
        col, row = divmod(i + offset, 7)
        x = 94 + 16 * col
        y = 117 + 16 * row
        if date.day == 1 and col <= 51:
            b += txt(x, 102, date.strftime("%b"), 15, M)
        c = ["#1e1014", "#800b22", "#bd0a28", "#fa1537", "#ff6571"][min(4, n)]
        if n:
            b += box(x - 6, y - 6, 26, 26, "url(#halo)", 'class="breathe"')
        b += box(x, y, 13, 13, c, anim(22 * col + row * 14))
    for r, s in enumerate(["Mon", "Wed", "Fri"]):
        b += txt(35, 145 + 32 * r, s, 15, M)
    for i, (n, label) in enumerate(
        zip(vals, ["current streak", "longest streak", "contributions"])
    ):
        b += txt(36 + i * 315, 269, str(n) + ("d" if i < 2 else ""), 24, R) + txt(
            132 + i * 315, 268, label, 17, W
        )
    b += txt(
        36, 303, f"{days[0][0]:%d %b %Y}  —  {days[-1][0]:%d %b %Y}  /  UTC", 15, M
    )
    for i, c in enumerate(["#1e1014", "#800b22", "#bd0a28", "#fa1537", "#ff6571"]):
        b += box(823 + i * 18, 290, 14, 14, c)
    b += txt(777, 303, "less", 14, M) + txt(922, 303, "more", 14, M)
    from scenes import trail
    b+=trail(528,296,19)
    return panel("streak", "git log --since=1.year", 4, 332, b)


def short(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"


def card(r):
    name = r["name"]
    summary = r["description"] or {
        "CP_HUD": "Competitive programming profile sync and analytics with a REST API and web dashboard.",
        "Bank-Acc-System-java": "Bank account management in Java.",
    }.get(name, "")
    tech = list(r.get("bytes", {}))[:3]
    tech = {
        "CP_HUD": ["Fastify", "TypeScript", "Prisma"],
        "touchgrass-ai": ["Node.js", "Express", "Ollama"],
    }.get(name, tech)
    b = (
        box(1, 1, 488, 226, "#090204", f'stroke="{D}"')
        + box(1, 1, 43, 3)
        + txt(22, 41, "> " + short(name, 30), 22, R, 'font-weight="bold"')
    )
    lines = textwrap.wrap(" ".join(summary.split()), 43)
    for i, line in enumerate(lines[:4]):
        b += txt(
            22, 76 + i * 22, short(line, 41) if i == 3 and len(lines) > 4 else line, 17
        )
    b += (
        txt(22, 173, short(" / ".join(tech), 43), 16, M)
        + box(22, 194, 11, 11, R)
        + txt(44, 206, r["language"] or "Other", 16)
        + txt(
            463,
            206,
            f"{r['stargazers_count']} stars   {r['forks_count']} forks",
            16,
            P,
            'text-anchor="end"',
        )
    )
    from scenes import cover
    return svg(336, name + " • " + summary, cover(name) + '<g transform="translate(0 108)">'+b+'</g>', 490)


def activity(items):
    b = ""
    if len(items) > 1:
        b = path(f"M46 101V{101+68*(len(items)-1)}", R)
    for i, item in enumerate(items):
        y = 101 + i * 68
        pr = item.get("pull_request")
        status = "MERGED" if pr and pr.get("merged_at") else item["state"].upper()
        repo = item["repository_url"].split("repos/")[-1]
        b += (
            node(46, y)
            + txt(73, y + 6, ("PR" if pr else "ISSUE") + f" #{item['number']}", 17, P)
            + txt(207, y + 6, status, 16, R)
            + txt(310, y + 6, short(repo, 46), 19)
            + txt(964, y + 6, item["updated_at"][:10], 16, M, 'text-anchor="end"')
            + txt(310, y + 31, short(item["title"], 61), 17, M)
        )
    b += txt(
        36,
        100 + 68 * len(items),
        "GOAL   Prepare for GSoC through open-source contributions",
        18,
        P,
    )
    return panel("open_source", "git log --all", 6, 130 + 68 * len(items), b)


def footer():
    b = (
        txt(35, 43, "$ git push origin main", 21)
        + txt(35, 82, "Enumerating objects...", 17, M)
        + txt(35, 109, "Writing objects: 100%", 17, M)
    )
    # Distant skyline with lit windows and an antenna.
    rng = random.Random(23)
    b += box(510, 156, 478, 122, "url(#halo)")
    for i in range(24):
        x = 540 + i * 18
        h = rng.randrange(2, 8) + (5 if i == 15 else 0)
        y = 262 - h * 8
        b += box(x, y, 16, h * 8, "#37050e")
        if i == 15:
            b += path(f"M{x+8} {y}v-13", R) + box(
                x + 6, y - 16, 4, 4, P, 'class="cursor"'
            )
        for j in range(h - 1):
            for k in (3, 9):
                if rng.random() < 0.36:
                    b += box(
                        x + k,
                        y + j * 8 + 4,
                        4,
                        4,
                        rng.choice([R, "#99051a", "#670716"]),
                        'class="breathe"',
                    )
    for i in range(55):
        b += box(36 + 15 * i, 132, 12, 18, R, anim(i * 32, "run"))
    b += (
        txt(900, 148, "100%", 20, P)
        + txt(35, 189, "Everything up-to-date.", 17, M)
        + txt(35, 243, "> Keep building. Keep shipping.", 23, R)
        + box(477, 240, 15, 4, R, 'class="cursor"')
    )
    from scenes import orbit
    b+=orbit()
    return svg(278, "Push animation • Keep building. Keep shipping.", b)


def build(root, avatar, days, selected, langs, items, nums):
    assets = {
        "hero": hero(avatar),
        "about": about(),
        "stack": stack(),
        "stats": stats(nums + streak(days)),
        "languages": languages(langs),
        "contributions": contributions(days),
        "projects": panel("projects", "gh repo list --pinned", 5, 78, ""),
        "activity": activity(items),
        "footer": footer(),
    }

    def banner(key, alt):
        return f'<img src="./assets/{key}.svg" width="100%" alt="{escape(alt)}">'

    md = [
        banner("hero", "YUG • Ranjan Kumar Sahu • Bengaluru, India • " + INTRO),
        banner(
            "about",
            "GSoC preparation • Open source • Java DSA • React • AI agents • Bosscoder School of Technology",
        ),
        banner(
            "stack",
            "Java, Python, JavaScript, HTML, CSS, Node.js, Git, GitHub, VS Code, Terminal, REST APIs, Express and Ollama. Learning React and Agentic AI.",
        ),
        banner(
            "stats",
            "Public GitHub statistics • "
            + ", ".join(
                f"{n} {k if n!=1 else k.removesuffix('s')}"
                for n, k in zip(
                    nums,
                    ["commits", "PRs", "merged PRs", "issues", "stars", "repositories"],
                )
            ),
        ),
        banner(
            "languages",
            ", ".join(
                f"{k} {v/sum(langs.values()):.1%}" for k, v in langs.most_common()
            ),
        ),
        banner(
            "contributions",
            "Current streak, best streak and annual contributions: "
            + str(streak(days)),
        ),
        banner("projects", "Selected repositories"),
    ]
    demos = []
    for i, r in enumerate(selected):
        key = f"project-{i+1}"
        assets[key] = card(r)
        link = f'<a href="{escape(r["html_url"])}"><img width="49%" src="./assets/{key}.svg" alt="{escape(r["name"]+" • "+(r["description"] or r["language"] or ""))}"></a>'
        if i % 2:
            md[-1] += " " + link
        else:
            md.append(link)
        url = r["homepage"] or ""
        if (
            url.startswith("https://")
            and urlsplit(url).hostname
            and not urlsplit(url).username
        ):
            demos.append(f'<a href="{escape(url)}">{escape(r["name"])} ↗</a>')
    if demos:
        md.append("**Live demo**　" + " · ".join(demos))
    md.append(banner("activity", "Recent public pull requests and issues"))
    md.append(
        " · ".join(
            f'[{i["repository_url"].split("/")[-1]} #{i["number"]}]({i["html_url"]})'
            for i in items
        )
    )
    md.append(
        "**`$ connect`**　[GitHub]("
        + BASE
        + ") · [LinkedIn](https://www.linkedin.com/in/ranjanx08) · [CodeChef](https://www.codechef.com/users/iyug) · [Codeforces](https://codeforces.com/profile/iyug) · [Portfolio source]("
        + BASE
        + "/My_portfolio)"
    )
    md.append(banner("footer", "Keep building. Keep shipping."))
    md.append("""<details><summary>Data &amp; commit references</summary>

Public GitHub search counts indexed authored commits, PRs and issues. Merged PRs are included in the PR count. Stars and repository counts cover public owned repositories. Language percentages use source bytes from owned repositories excluding forks and this profile. The chart shows up to eight languages.

The calendar counts GitHub contributions over 365 UTC dates, including today. Both streaks use this window. Current streak ends today. Projects prefer owned pins, then selected repositories. Activity shows recent authored PRs and issues, with links above.

[Profile contribution](https://github.com/dhruvsingla24/dhruvsingla24/commit/e2bb54b) · [Linked lists](https://github.com/Ranjanx23/JAVA_LAB_QUESTIONS/commit/9a0f114) · [Web layouts](https://github.com/Ranjanx23/web_dev_assignment/commit/7c0748c) · [Voice assistant](https://github.com/Ranjanx23/AI-model/commit/8d29caf)

</details>""")
    for s in assets.values():
        ElementTree.fromstring(s)
    folder = root / "assets"
    folder.mkdir(exist_ok=True)
    for key, s in assets.items():
        (folder / (key + ".svg")).write_text(s + "\n")
    for old in folder.glob("project-[1-4].svg"):
        if old.stem not in assets:
            old.unlink()
    (root / "README.md").write_text("\n\n".join(md) + "\n")
    from arcade import assemble
    assemble(root)
