"""Build the header image for the GitHub profile README.

Edit the text under "content" and run
    pip install fonttools brotli
    python profile/build.py
The header is written twice (…-light.svg / …-dark.svg) and the README picks one
with <picture>, so it follows the viewer's GitHub theme. Backgrounds are
transparent so it sits on the page like text.
Pretendard (OFL, profile/fonts) is subset and embedded as WOFF2,
so the type looks the same on every machine.
"""
import base64, io, os
from html import escape
from fontTools.ttLib import TTFont
from fontTools import subset

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets")
FONTS = {400: "Pretendard-Regular.otf", 700: "Pretendard-Bold.otf"}


# ---- theme -----------------------------------------------------------------
# GitHub's own light/dark text colours, so the header reads as part of the page.
THEMES = {
    "light": dict(ink="#1F2328", mute="#59636E", faint="#8C959F", rule="#D1D9E0"),
    "dark":  dict(ink="#F0F6FC", mute="#9198A1", faint="#656C76", rule="#3D444D"),
}

# ---- content ---------------------------------------------------------------
NAME_KO, NAME = "최민수", "Minsu Choi"
LINE = "모델을 학습시키고, 작게 줄이고, 서비스로 내보내는 일을 합니다."
META = "AI 엔지니어 신입. 협성대학교 컴퓨터공학과, 2027년 2월 졸업 예정"

# ---- font helpers ----------------------------------------------------------
_fonts = {w: TTFont(os.path.join(ROOT, "fonts", f)) for w, f in FONTS.items()}


def width(s, size, w=400):
    f = _fonts[w]
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in s) * size / upm


def wrap(s, size, maxw, w=400):
    lines, cur = [], ""
    for word in s.split(" "):
        t = f"{cur} {word}".strip()
        if cur and width(t, size, w) > maxw:
            lines.append(cur); cur = word
        else:
            cur = t
    return lines + [cur]


def font_css(used):
    """used: {weight: set(chars)} -> @font-face rules with embedded subsets."""
    css = ""
    for w, chars in used.items():
        opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "tnum"]
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(chars) + " ")
        font = TTFont(os.path.join(ROOT, "fonts", FONTS[w]))
        sub.subset(font)
        buf = io.BytesIO(); font.flavor = "woff2"; font.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css += f"@font-face{{font-family:P;font-weight:{w};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
    return css


class Doc:
    def __init__(self, w, h):
        self.w, self.h, self.body, self.used, self.css = w, h, [], {}, ""

    def text(self, x, y, s, size, w=400, fill="ink", anchor="start", cls="", track=0):
        self.used.setdefault(w, set()).update(s)
        ls = f' letter-spacing="{track}"' if track else ""
        c = f' class="{cls}"' if cls else ""
        self.body.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" '
                         f'fill="var(--{fill})" text-anchor="{anchor}"{ls}{c}>{escape(s)}</text>')

    def raw(self, s):
        self.body.append(s)

    def render(self, theme):
        t = THEMES[theme]
        vars_ = ";".join(f"--{k}:{v}" for k, v in t.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}"><style>{font_css(self.used)}'
                f'svg{{{vars_}}}text{{font-family:P,"Pretendard","Apple SD Gothic Neo","Malgun Gothic",sans-serif;'
                f'font-feature-settings:"tnum"}}{self.css}'
                f'</style>{"".join(self.body)}</svg>')


# ---- header ----------------------------------------------------------------
def header():
    d = Doc(880, 148)
    d.text(0, 58, NAME_KO, 54, 700, track=-2)
    d.text(width(NAME_KO, 54, 700) - 2 * len(NAME_KO) + 14, 58, NAME, 20, 400, "mute")
    d.text(0, 104, LINE, 21, 400)
    d.text(0, 136, META, 15, 400, "mute")
    return d


def main():
    os.makedirs(OUT, exist_ok=True)
    docs = {"header": header()}
    for name, d in docs.items():
        for theme in THEMES:
            with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w", encoding="utf-8") as f:
                f.write(d.render(theme))
    print("wrote", 2 * len(docs), "files")


if __name__ == "__main__":
    main()
