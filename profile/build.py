"""Build the animated SVG cards for the GitHub profile README.

Run in GitHub Actions with GITHUB_TOKEN set; it reads public profile data
through the GraphQL API and writes SVGs to profile/assets/.
`python profile/build.py --mock` renders with sample data for a local preview
(never commit mock output).
"""
import hashlib, io, json, math, os, sys, urllib.request
from datetime import date, timedelta
from html import escape

LOGIN = "kimps005"
OUT = os.path.join(os.path.dirname(__file__), "assets")

# ---- theme -----------------------------------------------------------------
BG, PANEL = "#060a13", "#0a1120"
LINE, DIM = "#16233d", "#1e3a8a"
ACC, ACC2, LIGHT = "#3b82f6", "#2563eb", "#93c5fd"
TEXT, MUTE = "#dbe4f3", "#64748b"
HEAT = ["#0e1729", "#1e3a8a", "#1d4ed8", "#3b82f6", "#93c5fd"]
MONO = "'JetBrains Mono','SF Mono',SFMono-Regular,Menlo,Consolas,'D2Coding',monospace"
W = 900

BASE_CSS = f"""
text{{font-family:{MONO};}}
.t{{fill:{TEXT}}} .m{{fill:{MUTE}}} .a{{fill:{ACC}}} .l{{fill:{LIGHT}}}
.on{{opacity:0;animation:on .5s ease-out forwards}}
.up{{opacity:0;animation:up .6s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes on{{to{{opacity:1}}}}
@keyframes up{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes glow{{0%,100%{{opacity:1}}50%{{opacity:.78}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
"""


def svg(h, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
            f"<style>{BASE_CSS}{css}</style>"
            f'<rect width="{W}" height="{h}" rx="14" fill="{BG}"/>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="14" fill="none" stroke="{LINE}"/>'
            f"{body}</svg>")


def title(x, y, label, cmd=""):
    s = f'<rect x="{x}" y="{y-11}" width="11" height="11" rx="2" fill="{ACC}"/>'
    s += f'<text x="{x+20}" y="{y}" class="t" font-size="17" font-weight="700">{label}</text>'
    if cmd:
        s += f'<text x="{x+20+len(label)*10.6+14}" y="{y}" class="m" font-size="14">{escape(cmd)}</text>'
    return s


# ---- data ------------------------------------------------------------------
QUERY = """query($login:String!){user(login:$login){
 avatarUrl(size:128)
 pullRequests{totalCount} issues{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount nodes{stargazerCount
   languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection{totalCommitContributions restrictedContributionsCount
   contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": LOGIN})
    u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    cc = u["contributionsCollection"]
    langs = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    days = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    avatar = urllib.request.urlopen(u["avatarUrl"], timeout=30).read()
    return dict(
        commits=cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        prs=u["pullRequests"]["totalCount"], issues=u["issues"]["totalCount"],
        stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        repos=u["repositories"]["totalCount"], langs=langs, days=days,
        total=cc["contributionCalendar"]["totalContributions"], avatar=avatar)


def mock():
    import random
    random.seed(7)
    end = date(2026, 12, 16)
    start = end - timedelta(days=end.weekday() + 1 + 52 * 7)
    days = []
    for i in range((end - start).days + 1):
        d = start + timedelta(days=i)
        days.append((d.isoformat(), 0 if random.random() < .45 else random.choice([1, 1, 2, 3, 5, 8, 12])))
    return dict(commits=812, prs=14, issues=9, stars=6, repos=11, days=days, total=sum(c for _, c in days),
                langs={"Python": 640, "TypeScript": 210, "Kotlin": 90, "JavaScript": 60, "Dart": 40}, avatar=None)


# ---- header ----------------------------------------------------------------
FONT = {  # 5x7
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
}


def avatar_grid(raw, n=30):
    from PIL import Image, ImageOps
    if raw:
        im = Image.open(io.BytesIO(raw)).convert("L")
    else:  # mock: soft radial blob
        im = Image.new("L", (n, n))
        for y in range(n):
            for x in range(n):
                d = math.hypot(x - n / 2, y - n * .42) / (n * .45)
                im.putpixel((x, y), int(max(0, 1 - d) ** .7 * 255))
    im = ImageOps.autocontrast(ImageOps.fit(im, (n, n)))
    border = [im.getpixel((x, y)) for x in range(n) for y in (0, n - 1)] + [im.getpixel((x, y)) for y in range(n) for x in (0, n - 1)]
    if sum(border) / len(border) > 128:  # light background: invert so the subject lights up
        im = ImageOps.invert(im)
    return [[im.getpixel((x, y)) / 255 for x in range(n)] for y in range(n)]


def header(data):
    h = 300
    b, css = "", ""
    # avatar as LED squares
    g = avatar_grid(data["avatar"])
    n, cell, ox, oy = len(g), 8, 36, 30
    b += f'<rect x="{ox-10}" y="{oy-10}" width="{n*cell+20}" height="{n*cell+20}" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
    for y, row in enumerate(g):
        for x, v in enumerate(row):
            if v < .08:
                continue
            op = round(.18 + .82 * v ** 1.2, 2)
            col = LIGHT if v > .8 else ACC if v > .45 else ACC2
            b += (f'<rect class="on r{y}" x="{ox+x*cell+1}" y="{oy+y*cell+1}" width="{cell-2}" height="{cell-2}" '
                  f'rx="1.5" fill="{col}" fill-opacity="{op}"/>')
    css += "".join(f".r{y}{{animation-delay:{y*.035:.3f}s}}" for y in range(n))
    # pixel name
    cs, gx, gy = 15, 340, 46
    for i, ch in enumerate("MINSU"):
        for ry, bits in enumerate(FONT[ch]):
            for rx, bit in enumerate(bits):
                col = i * 6 + rx
                if bit == "1":
                    b += (f'<rect class="on c{col}" x="{gx+col*cs}" y="{gy+ry*cs}" width="{cs-3}" height="{cs-3}" '
                          f'rx="2" fill="{ACC}"/>')
                else:
                    b += f'<rect x="{gx+col*cs}" y="{gy+ry*cs}" width="{cs-3}" height="{cs-3}" rx="2" fill="{LINE}" fill-opacity=".3"/>'
    css += "".join(f".c{c}{{animation:on .25s ease-out {0.9+c*.05:.2f}s forwards,glow 4s ease-in-out {3+c*.05:.2f}s infinite}}" for c in range(30))
    # subtitle
    b += f'<text class="up" style="animation-delay:2.4s" x="{gx}" y="{gy+7*cs+44}" font-size="19" font-weight="700" fill="{TEXT}">AI engineer · from model training to serving</text>'
    b += f'<rect class="up" style="animation-delay:2.7s" x="{gx}" y="{gy+7*cs+64}" width="10" height="10" rx="2" fill="{ACC}"/>'
    b += f'<text class="up" style="animation-delay:2.7s" x="{gx+18}" y="{gy+7*cs+74}" font-size="14" fill="{MUTE}">Computer Engineering @ Hyupsung Univ. · graduating Feb 2027</text>'
    b += f'<rect x="{gx+tw("AI engineer · from model training to serving",19)*1.0+10}" y="{gy+7*cs+28}" width="10" height="20" fill="{ACC}" style="animation:blink 1s steps(1) infinite"/>'
    return svg(h, b, css)


# ---- about (git log --graph) ----------------------------------------------
ABOUT = [
    ("HEAD", "shipping FinGuard AI, a LangGraph RAG agent", "Nov 2026"),
    ("", "won the grand prize at a campus hackathon with Pictory", "Nov 2026"),
    ("", "built MOAGIL, an in-car drop-off route app, solo", "Oct 2026"),
    ("", "quantized a KLUE BERT classifier to INT8 (-58% size)", "Sep 2026"),
    ("", "fine-tuned X-VLA on Unity teleop data (LET'S HIM COOK!)", "Aug 2026"),
    ("", "init: computer engineering, Hyupsung Univ.", "2021"),
]


def about():
    top, step = 78, 50
    h = top + step * len(ABOUT)
    b = title(36, 46, "about", "git log --graph")
    x = 52
    length = step * (len(ABOUT) - 1)
    b += (f'<line x1="{x}" y1="{top}" x2="{x}" y2="{top+length}" stroke="{ACC}" stroke-width="3" '
          f'stroke-dasharray="{length}" stroke-dashoffset="{length}" style="animation:draw 1.6s ease-out .2s forwards"/>')
    css = "@keyframes draw{to{stroke-dashoffset:0}}"
    for i, (ref, msg, when) in enumerate(ABOUT):
        y = top + i * step
        d = f"animation-delay:{.25+i*.22:.2f}s"
        sha = hashlib.sha1(msg.encode()).hexdigest()[:7]
        b += f'<g class="up" style="{d}">'
        b += f'<rect x="{x-9}" y="{y-9}" width="18" height="18" rx="4" fill="{ACC}"/>'
        if i == 0:
            b += f'<rect x="{x-5}" y="{y-5}" width="10" height="10" rx="2" fill="{BG}"/>'
        b += f'<text x="{x+30}" y="{y+5}" font-size="15" class="m">{sha}</text>'
        tx = x + 30 + 7 * 9.2 + 14
        if ref:
            b += f'<text x="{tx}" y="{y+5}" font-size="15" class="l">(HEAD → main)</text>'
            tx += 13 * 9.2 + 14
        b += f'<text x="{tx}" y="{y+5}" font-size="15" class="t">{escape(msg)}</text>'
        b += f'<text x="{W-36}" y="{y+5}" font-size="12" class="m" text-anchor="end">{when}</text></g>'
    return svg(h, b, css)


# ---- stats + languages -----------------------------------------------------
def stats(data):
    h = 340
    b = title(36, 46, "stats") + title(520, 46, "languages")
    css = ""
    items = [("commits", data["commits"]), ("PRs", data["prs"]), ("issues", data["issues"]),
             ("stars", data["stars"]), ("repos", data["repos"])]
    mx = max(v for _, v in items) or 1
    base, segh, gap, bw = 280, 12, 4, 62
    k = 0
    for i, (lab, v) in enumerate(items):
        x = 40 + i * 90
        segs = max(1, round(9 * math.sqrt(v / mx))) if v else 0
        for s in range(segs):
            y = base - (s + 1) * (segh + gap)
            fill = LIGHT if s == segs - 1 else ACC if s > segs * .4 else ACC2
            b += (f'<rect class="on" style="animation-delay:{.2+i*.12+s*.05:.2f}s" x="{x}" y="{y}" width="{bw}" '
                  f'height="{segh}" rx="3" fill="{fill}"/>')
        ty = base - segs * (segh + gap) - 12
        b += f'<text class="up" style="animation-delay:{.4+i*.12+segs*.05:.2f}s" x="{x+bw/2}" y="{ty}" font-size="18" font-weight="700" fill="{TEXT}" text-anchor="middle">{v:,}</text>'
        b += f'<text x="{x+bw/2}" y="{base+26}" font-size="14" class="m" text-anchor="middle">{lab}</text>'
    b += f'<text x="40" y="{h-12}" font-size="11" class="m">commits: last 12 months · PRs / issues: all time · stars / repos: public, non-fork</text>'
    # waffle
    total = sum(data["langs"].values()) or 1
    top = sorted(data["langs"].items(), key=lambda kv: -kv[1])[:5]
    shares, acc = [], 0
    for name, v in top:
        p = round(100 * v / total)
        shares.append([name, p]); acc += p
    if shares:
        shares[0][1] += 100 - acc
    shades = [ACC, LIGHT, ACC2, "#60a5fa", DIM]
    cells = [i for i, (_, p) in enumerate(shares) for _ in range(p)]
    cs, wx, wy = 17, 520, 74
    for n, li in enumerate(cells[:100]):
        r, c = divmod(n, 10)
        b += (f'<rect class="on" style="animation-delay:{.3+n*.012:.3f}s" x="{wx+c*cs}" y="{wy+r*cs}" width="{cs-3}" '
              f'height="{cs-3}" rx="2.5" fill="{shades[li]}"/>')
    for i, (name, p) in enumerate(shares):
        y = wy + 8 + i * 30
        b += f'<rect x="{wx+190}" y="{y}" width="11" height="11" rx="2" fill="{shades[i]}"/>'
        b += f'<text x="{wx+209}" y="{y+10}" font-size="14" class="t">{escape(name)}</text>'
        b += f'<text x="{W-36}" y="{y+10}" font-size="13" class="m" text-anchor="end">{p}%</text>'
    return svg(h, b, css)


# ---- streak heatmap --------------------------------------------------------
def streaks(days, today):
    days = [(date.fromisoformat(d), c) for d, c in days if date.fromisoformat(d) <= today]
    best = run = 0; bs = be = rs = None
    for d, c in days:
        if c:
            if run == 0: rs = d
            run += 1
            if run > best: best, bs, be = run, rs, d
        else:
            run = 0
    cur, i = 0, len(days) - 1
    if i >= 0 and days[i][1] == 0: i -= 1  # today not counted yet
    ce = days[i][0] if i >= 0 else None
    while i >= 0 and days[i][1]: cur += 1; i -= 1
    cs = days[i + 1][0] if cur else None
    return cur, cs, ce, best, bs, be


def fmt(d):
    return d.strftime("%b %-d") if d else "-"


def streak(data):
    h = 250
    b = title(36, 46, "streak", "contributions, last 12 months")
    days = data["days"]
    today = date.fromisoformat(days[-1][0])
    counts = sorted(c for _, c in days if c)
    q = [counts[int(len(counts) * f)] if counts else 1 for f in (.25, .5, .75)]
    lvl = lambda c: 0 if c == 0 else 1 if c <= q[0] else 2 if c <= q[1] else 3 if c <= q[2] else 4
    cs, ox, oy = 11, 76, 92
    first = date.fromisoformat(days[0][0])
    first_sun = first - timedelta(days=(first.weekday() + 1) % 7)
    css, last_m = "", None
    for d_s, c in days:
        d = date.fromisoformat(d_s)
        wk, wd = (d - first_sun).days // 7, (d.weekday() + 1) % 7
        x, y = ox + wk * cs, oy + wd * cs
        b += f'<rect class="on w{wk}" x="{x}" y="{y}" width="{cs-3}" height="{cs-3}" rx="2" fill="{HEAT[lvl(c)]}"/>'
        if d.day <= 7 and wd == 0 and d.month != last_m:
            last_m = d.month
            b += f'<text x="{x}" y="{oy-10}" font-size="11" class="m">{d.strftime("%b")}</text>'
    nweeks = (today - first_sun).days // 7 + 1
    css += "".join(f".w{w}{{animation-delay:{.2+w*.025:.3f}s}}" for w in range(nweeks))
    for wd, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b += f'<text x="36" y="{oy+wd*cs+9}" font-size="11" class="m">{lab}</text>'
    cur, cs_, ce, best, bs, be = streaks(days, today)
    sx = ox + 53 * cs + 34
    rows = [(f"{data['total']:,}", "contributions", "last 12 months"),
            (f"{cur} days", "current streak", f"{fmt(cs_)} – {fmt(ce)}" if cur else "-"),
            (f"{best} days", "longest streak", f"{fmt(bs)} – {fmt(be)}" if best else "-")]
    for i, (big, lab, sub) in enumerate(rows):
        y = oy + 4 + i * 52
        b += f'<g class="up" style="animation-delay:{1.4+i*.2:.1f}s">'
        b += f'<text x="{sx}" y="{y}" font-size="19" font-weight="700" class="{"a" if i == 0 else "t"}">{big}</text>'
        b += f'<text x="{sx}" y="{y+17}" font-size="11" class="m">{lab}</text>'
        b += f'<text x="{sx}" y="{y+31}" font-size="11" class="m">{sub}</text></g>'
    # legend
    lx = ox
    b += f'<text x="{lx}" y="{h-22}" font-size="11" class="m">less</text>'
    for i, col in enumerate(HEAT):
        b += f'<rect x="{lx+34+i*14}" y="{h-32}" width="11" height="11" rx="2" fill="{col}"/>'
    b += f'<text x="{lx+34+5*14+6}" y="{h-22}" font-size="11" class="m">more</text>'
    return svg(h, b, css)


# ---- project cards ---------------------------------------------------------
PROJECTS = [
    ("catchsmishing", "CatchSmishing", "NLP", "Python",
     "문자·이미지·QR 스미싱 탐지 AI. KLUE BERT를 INT8로 양자화해 모델 크기 −58%, 추론 지연 −47%.",
     ["PyTorch", "KLUE BERT", "PaddleOCR"]),
    ("finguard-ai", "FinGuard AI", "RAG", "Python",
     "공시 근거를 인용해 주식 계좌를 진단하는 LangGraph 에이전트. 수치 오차율 0% (0/80).",
     ["LangGraph", "pgvector", "FastAPI"]),
    ("pictory", "Pictory", "GenAI", "TypeScript",
     "아이 그림이 주인공이 되는 AI 동화. 이야기·삽화·낭독 생성, 교내 해커톤 대상.",
     ["Gemini", "FLUX.2", "Azure TTS"]),
    ("lets-him-cook", "LET'S HIM COOK!", "VLA", "Python",
     "Unity 시뮬레이션 데이터로 학습한 서빙·수거 VLA 에이전트. 실패 원인 계측 후 X-VLA 재학습.",
     ["X-VLA", "PyTorch", "Unity"]),
    ("moagil", "MOAGIL", "Mobility", "Kotlin",
     "동승자 하차 순서를 최적화해 차량 내비로 안내하는 1인 개발 앱. 경로 API 호출 24 → 5회.",
     ["Kakao Mobility", "Pleos SDK", "Supabase"]),
    ("eggg", "EGGG", "GenAI", "Python",
     "AI가 함께 그리는 실시간 드로잉 퀴즈. SD-Turbo 이미지 생성 서버 담당.",
     ["SD-Turbo", "FastAPI", "Next.js"]),
]


def tw(s, size):
    return sum(size * (1.0 if ord(ch) > 0x2E80 else .6) for ch in s)


def wrap(s, size, width):
    lines, cur = [], ""
    for word in s.split(" "):
        t = (cur + " " + word).strip()
        if tw(t, size) > width and cur:
            lines.append(cur); cur = word
        else:
            cur = t
    return lines + [cur]


def card(i, p):
    _, name, badge, lang, desc, tags = p
    w, h = 440, 168
    css = f"text{{font-family:{MONO};}}" + BASE_CSS.split("\n", 2)[2]
    d = f"animation-delay:{.1+i*.15:.2f}s"
    b = f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="none" stroke="{LINE}"/>'
    b += f'<g class="up" style="{d}">'
    b += f'<rect x="22" y="24" width="14" height="17" rx="2" fill="none" stroke="{MUTE}" stroke-width="1.6"/><line x1="25" y1="36" x2="33" y2="36" stroke="{MUTE}" stroke-width="1.6"/>'
    b += f'<text x="46" y="39" font-size="19" font-weight="700" class="a">{escape(name)}</text>'
    bx = 46 + tw(name, 19) * 1.02 + 12
    bwid = tw(badge, 11) + 16
    b += f'<rect x="{bx}" y="24" width="{bwid}" height="19" rx="9.5" fill="none" stroke="{LINE}"/><text x="{bx+bwid/2}" y="37.5" font-size="11" class="m" text-anchor="middle">{badge}</text>'
    for k, line in enumerate(wrap(desc, 13.5, w - 48)[:3]):
        b += f'<text x="22" y="{72+k*21}" font-size="13.5" class="t" fill-opacity=".85">{escape(line)}</text>'
    y = h - 26
    b += f'<circle cx="28" cy="{y-4}" r="5.5" fill="{ACC}"/><text x="40" y="{y+1}" font-size="13" class="t">{lang}</text>'
    tx = 40 + tw(lang, 13) + 16
    for t in tags:
        tw_ = tw(t, 11) + 16
        b += f'<rect x="{tx}" y="{y-14}" width="{tw_}" height="21" rx="4" fill="{PANEL}" stroke="{LINE}"/><text x="{tx+tw_/2}" y="{y+1}" font-size="11" class="l" text-anchor="middle">{escape(t)}</text>'
        tx += tw_ + 7
    for k in range(3):
        b += f'<rect x="{w-60+k*13}" y="26" width="9" height="9" rx="1.5" fill="{ACC}" style="opacity:.25;animation:pulse 2.4s ease-in-out {k*.3:.1f}s infinite"/>'
    b += "</g>"
    css += "@keyframes pulse{0%,100%{opacity:.25}50%{opacity:1}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"<style>{css}</style>{b}</svg>")


def projects_title():
    return svg(64, title(36, 40, "projects", "gh repo list --pinned"))


def main():
    data = mock() if "--mock" in sys.argv else fetch()
    os.makedirs(OUT, exist_ok=True)
    files = {"header.svg": header(data), "about.svg": about(), "stats.svg": stats(data),
             "streak.svg": streak(data), "projects.svg": projects_title()}
    for i, p in enumerate(PROJECTS):
        files[f"project-{p[0]}.svg"] = card(i, p)
    for n, s in files.items():
        with open(os.path.join(OUT, n), "w", encoding="utf-8") as f:
            f.write(s)
    print("wrote", len(files), "files")


if __name__ == "__main__":
    main()
