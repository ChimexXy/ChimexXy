#!/usr/bin/env python3
"""Generate the profile README graphics in the style of chimex-portfolio01.

Every SVG embeds a subset of the portfolio fonts (Geist, Geist Mono,
Instrument Serif) so GitHub renders them exactly, with no external requests.

    pip install fonttools brotli
    python3 scripts/build_cards.py
"""
import base64
import io
import math
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
OUT = ROOT / "assets"

# ── palette (src/index.css of the portfolio) ─────────────────────────────
INK, INK2, INK3 = "#0a0b0d", "#111316", "#181b1f"
LINE, BONE, MUTE, DIM = "#23272d", "#ece9e2", "#8a8f98", "#5b6069"
VOLT, VOLT_DEEP, EMBER, SKY = "#d4ff4f", "#9fc22a", "#ff7a45", "#7cc7ff"

W = 1200
PAD = 56

# family key -> (css family, weight, style, file)
FACES = {
    "light": ("Geist", 300, "normal", "Geist-Light.woff2"),
    "sans": ("Geist", 400, "normal", "Geist-Regular.woff2"),
    "med": ("Geist", 500, "normal", "Geist-Medium.woff2"),
    "mono": ("Geist Mono", 400, "normal", "GeistMono-Regular.woff2"),
    "serif": ("Instrument Serif", 400, "italic", "InstrumentSerif-Italic.woff2"),
}
_tt = {k: TTFont(FONTS / v[3]) for k, v in FACES.items()}
_metrics = {}
for k, f in _tt.items():
    _metrics[k] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)


def measure(text, face, size, ls=0.0):
    cmap, hmtx, upm = _metrics[face]
    w = 0
    for ch in text:
        g = cmap.get(ord(ch)) or cmap.get(ord("?"))
        w += hmtx[g][0]
    return w * size / upm + ls * len(text)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.parts = []
        self.defs = []
        self.used = {k: set() for k in FACES}

    def add(self, s):
        self.parts.append(s)

    # text -----------------------------------------------------------------
    def text(self, x, y, s, face="sans", size=18, fill=BONE, anchor="start", ls=0.0, opacity=None, extra=""):
        full = measure(s, face, size, ls)
        if anchor == "start" and s.startswith(" "):
            lead = len(s) - len(s.lstrip(" "))
            x += measure(" " * lead, face, size, ls)
            s = s.lstrip(" ")
        self.used[face].update(s)
        fam, wt, st, _ = FACES[face]
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        o = f' fill-opacity="{opacity}"' if opacity is not None else ""
        l = f' letter-spacing="{ls}"' if ls else ""
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-weight="{wt}" font-style="{st}" '
            f'font-size="{size}" fill="{fill}"{a}{o}{l}{extra}>{esc(s)}</text>'
        )
        return full

    def rich(self, x, y, segs, size, ls_em=0.0):
        """segs: list of (text, face, fill). Returns the advance width."""
        spans, total = [], 0
        for t, face, fill in segs:
            sz = size * (0.8 if face == "mono" else 1.0)
            ls = ls_em * sz if face not in ("serif", "mono") else 0
            self.used[face].update(t)
            fam, wt, st, _ = FACES[face]
            l = f' letter-spacing="{ls:.2f}"' if ls else ""
            spans.append(
                f'<tspan font-family="{fam}" font-weight="{wt}" font-style="{st}" font-size="{sz:.1f}" fill="{fill}"{l}>{esc(t)}</tspan>'
            )
            total += measure(t, face, sz, ls)
        self.add(f'<text x="{x:.1f}" y="{y:.1f}">{"".join(spans)}</text>')
        return total

    def para(self, x, y, s, maxw, face="sans", size=19, fill=MUTE, lh=1.55):
        lines = wrap(s, face, size, maxw)
        for i, ln in enumerate(lines):
            self.text(x, y + i * size * lh, ln, face, size, fill)
        return y + (len(lines) - 1) * size * lh

    def rich_para(self, x, y, segs, maxw, size, lh=1.55, ls_em=0.0):
        """Word-wrap styled segments. Returns y of the last baseline."""
        words, prev_space = [], False
        for t, face, fill in segs:
            for i, wd in enumerate(t.split(" ")):
                words.append((wd, face, fill, i > 0 or prev_space or t.startswith(" ")))
            prev_space = t.endswith(" ")
        lines, cur, curw = [], [], 0
        for wd, face, fill, sp in words:
            if not wd:
                continue
            sz = size * (0.8 if face == "mono" else 1.0)
            ls = ls_em * sz if face not in ("serif", "mono") else 0
            ww = measure(wd, face, sz, ls)
            spw = measure(" ", "sans", size) if cur and sp else 0
            if cur and curw + spw + ww > maxw:
                lines.append(cur)
                cur, curw, spw = [], 0, 0
            cur.append((wd, face, fill, spw > 0))
            curw += spw + ww
        if cur:
            lines.append(cur)
        for li, ln in enumerate(lines):
            seg = []
            for wd, face, fill, sp in ln:
                t = (" " if sp else "") + wd
                if seg and seg[-1][1] == face and seg[-1][2] == fill:
                    seg[-1] = (seg[-1][0] + t, face, fill)
                else:
                    seg.append((t, face, fill))
            self.rich(x, y + li * size * lh, seg, size, ls_em)
        return y + (len(lines) - 1) * size * lh

    # shapes ---------------------------------------------------------------
    def rect(self, x, y, w, h, fill="none", stroke=None, rx=0, sw=1, opacity=None, dash=None):
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{s}{o}{d}/>')

    def line(self, x1, y1, x2, y2, stroke=LINE, sw=1, opacity=None):
        o = f' stroke-opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{o}/>')

    def circle(self, cx, cy, r, fill, opacity=None, stroke=None, extra=""):
        o = f' opacity="{opacity}"' if opacity is not None else ""
        s = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"{o}{s}{extra}/>')

    def pill(self, x, y, s, face="mono", size=14, fill=MUTE, stroke=LINE, bg="none", h=32):
        w = measure(s, face, size) + 28
        self.rect(x, y, w, h, bg, stroke, rx=h / 2)
        self.text(x + 14, y + h / 2 + size * 0.36, s, face, size, fill)
        return w

    def pulse_dot(self, cx, cy, r=5):
        self.add(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{VOLT}" stroke-width="2">'
            f'<animate attributeName="r" values="{r};{r + 9}" dur="2.2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.6;0" dur="2.2s" repeatCount="indefinite"/></circle>'
        )
        self.circle(cx, cy, r, VOLT)

    def cursor(self, x, y, w, h, color=VOLT):
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" fill="{color}">'
            f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" calcMode="discrete" dur="1.05s" repeatCount="indefinite"/></rect>'
        )

    def background(self, grid=True, glow=None, mask_at=("30%", "20%")):
        self.defs.append(
            f'<pattern id="grid" width="56" height="56" patternUnits="userSpaceOnUse">'
            f'<path d="M56 0H0V56" fill="none" stroke="#fff" stroke-opacity="0.045" stroke-width="1"/></pattern>'
            f'<radialGradient id="fade" cx="{mask_at[0]}" cy="{mask_at[1]}" r="75%">'
            f'<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="gm"><rect width="100%" height="100%" fill="url(#fade)"/></mask>'
            f'<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="80"/></filter>'
            f'<clipPath id="frame"><rect width="{self.w}" height="{self.h}" rx="20"/></clipPath>'
        )
        self.add(f'<g clip-path="url(#frame)">')
        self.rect(0, 0, self.w, self.h, INK)
        if glow:
            self.circle(glow[0], glow[1], glow[2], VOLT, opacity=0.08, extra=' filter="url(#blur)"')
        if grid:
            self.add(f'<rect width="{self.w}" height="{self.h}" fill="url(#grid)" mask="url(#gm)"/>')
        self.add("</g>")
        self.rect(0.5, 0.5, self.w - 1, self.h - 1, "none", LINE, rx=20)

    # output ---------------------------------------------------------------
    def _fontcss(self):
        css = []
        for k, chars in self.used.items():
            if not chars:
                continue
            fam, wt, st, file = FACES[k]
            font = TTFont(FONTS / file)
            opts = Options()
            opts.flavor = "woff2"
            opts.layout_features = ["kern", "liga"]
            opts.name_IDs = []
            opts.notdef_outline = True
            opts.drop_tables += ["meta"]
            sub = Subsetter(opts)
            sub.populate(text="".join(sorted(chars)) + " ")
            sub.subset(font)
            buf = io.BytesIO()
            font.flavor = "woff2"
            font.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            css.append(
                f"@font-face{{font-family:'{fam}';font-weight:{wt};font-style:{st};"
                f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
            )
        return "".join(css)

    def save(self, name):
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.title)}">'
            f"<title>{esc(self.title)}</title>"
            f"<style>{self._fontcss()}</style>"
            f"<defs>{''.join(self.defs)}</defs>{''.join(self.parts)}</svg>"
        )
        (OUT / name).write_text(svg)
        print(f"  {name:28s} {len(svg) / 1024:6.1f} KB")


def mix(a, b, t):
    """Blend hex colour a over b with weight t."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(ca, cb))


def wrap(s, face, size, maxw):
    lines, cur = [], ""
    for wd in s.split(" "):
        t = (cur + " " + wd).strip()
        if cur and measure(t, face, size) > maxw:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


# ── content (mirrors src/data.ts of the portfolio + the CV) ─────────────
GH = "https://github.com/ChimexXy"

FEATURED = [
    dict(
        id="webserv", repo="WEB_SRV_42", title="Webserv", cat="Networking", year="2025",
        tagline="An HTTP/1.1 server, written from scratch in C++98.",
        summary="A non-blocking web server modelled on NGINX. It serves static sites, runs CGI scripts, and handles many concurrent clients on a single event loop, with no external libraries.",
        role="I built the request parser and response pipeline: chunked transfer, status codes, headers, and RFC 7230 compliance.",
        highlights=["GET / POST / DELETE with chunked bodies", "Multiplexed I/O over one poll() loop", "CGI execution and virtual hosts", "NGINX-style config file parsing"],
        stack=["C++98", "Sockets", "HTTP/1.1", "CGI"], team="team of 3",
    ),
    dict(
        id="minishell", repo="MINI_SHELL_42", title="Minishell", cat="Systems", year="2025",
        tagline="A bash-like shell, from lexer to waitpid().",
        summary="A POSIX-flavoured shell with a hand-written lexer and parser. It forks and execs pipelines, wires file descriptors for redirections, and behaves like bash under Ctrl-C, Ctrl-D and Ctrl-\\.",
        highlights=["Pipes, redirections and heredoc", "Environment and $? expansion", "Signal handling that matches bash", "Builtins: cd, echo, export, unset, env, exit"],
        stack=["C", "fork / execve", "File descriptors"],
    ),
    dict(
        id="inception", repo="INCEPTION_42", title="Inception", cat="DevOps", year="2026",
        tagline="A small production stack, containerised by hand.",
        summary="NGINX with TLS, WordPress on PHP-FPM and MariaDB, each running in its own container built from a custom Dockerfile. Orchestrated with Docker Compose on persistent volumes and an isolated network.",
        highlights=["Custom Dockerfiles, no prebuilt images", "TLS 1.2/1.3 termination at NGINX", "Persistent volumes and a private network", "Restart policies and secret handling"],
        stack=["Docker", "NGINX", "MariaDB", "Shell"],
    ),
    dict(
        id="cub3d", repo="CUB_3D_42", title="cub3D", cat="Graphics", year="2025",
        tagline="A Wolfenstein-style raycaster, then ported to the browser.",
        summary="One ray per screen column, stepped through the grid with DDA until it hits a wall, then a perspective-corrected, textured wall slice. Written in C on miniLibX, later rewritten for the canvas on my portfolio.",
        highlights=["DDA grid traversal per column", "Fish-eye corrected projection", "Textured walls, floor and ceiling", ".cub map parsing and validation"],
        stack=["C", "miniLibX", "Raycasting"],
    ),
    dict(
        id="philo", repo="PHILOSOPHERS_42", title="Philosophers", cat="Concurrency", year="2025",
        tagline="Dining philosophers, with no deadlock and no data race.",
        summary="Each philosopher is a thread that needs two forks (mutexes) to eat and starves after time_to_die ms. Asymmetric fork ordering prevents deadlock; a monitor reports a death within 10 ms.",
        highlights=["One POSIX thread per philosopher", "Mutex-protected forks and logs", "Asymmetric ordering, deadlock-free", "Death detection under 10 ms"],
        stack=["C", "pthreads", "Mutexes"],
    ),
]

ARCHIVE = [
    ("2025", "C++ Modules", "OOP, polymorphism, templates, STL containers, exceptions", "C++98", "CPP_MODULES_42", True),
    ("2025", "Minitalk", "Client/server messaging over SIGUSR1/SIGUSR2, bit by bit", "C", "MINI_TALK_42", False),
    ("2025", "NetPractice", "TCP/IP addressing, subnetting and routing exercises", "Networking", "NET_PRACTICE_42", False),
    ("2025", "Push_swap", "Sorting with two stacks in a minimal number of operations", "C", "PUSH_SWAP_42", False),
    ("2025", "So_long", "2D game with map validation and flood-fill pathfinding", "C · miniLibX", "SO_LONG_42", False),
    ("2025", "Zone01 Pool", "Go challenges and algorithm drills", "Go", "ZONE_01_POOL", False),
    ("2024", "Born2beRoot", "Hardened Debian VM: LVM, UFW, SSH, sudo policy, cron", "Linux", "BORN_2_BE_ROOT", False),
    ("2024", "Get_next_line", "Buffered line reader over any file descriptor", "C", "GET_NEXT_LINE_42", False),
    ("2024", "ft_printf", "Variadic printf re-implementation", "C", "PRINTF_42", False),
    ("2024", "Libft", "My own C standard library, used in every later project", "C", "LIBFT_42", False),
]

WEB_WORK = [
    ("Twins Fragrance", "Perfume brand landing page", "JavaScript"),
    ("Choco Diamand", "Chocolatier storefront", "JavaScript"),
    ("Pellmaro", "Brand website", "JavaScript"),
    ("Digital Product Store", "Digital goods shop", "HTML · CSS"),
    ("Store Website", "E-commerce front end", "HTML · CSS"),
    ("Shopify theme work", "Theme customisation", "Liquid · HTML"),
]

STACK = [
    ("Systems", ["C", "C++98", "POSIX", "Threads & mutexes", "Make", "GDB / Valgrind"]),
    ("Backend", ["Go", "Python", "HTTP/1.1", "Sockets · poll()", "CGI", "Bash"]),
    ("Infra", ["Docker", "Docker Compose", "NGINX · TLS", "Linux (Debian)", "MariaDB", "Git"]),
    ("Web", ["TypeScript", "JavaScript", "HTML", "CSS", "Shopify (Liquid)"]),
]

JOURNEY = [
    ("Oct 2024", "Joined 1337", "Passed the Piscine and started the common core. First project: Libft."),
    ("Nov 2024", "Core C", "ft_printf, get_next_line, Born2beRoot. Learned memory ownership the hard way."),
    ("Feb 2025", "Algorithms & signals", "Push_swap, Minitalk, So_long, plus the Zone01 Go pool."),
    ("Apr 2025", "Concurrency & processes", "Philosophers and Minishell: threads, mutexes, fork, pipes, signals."),
    ("Oct 2025", "Graphics & C++", "cub3D raycaster, then the C++ modules: OOP, templates and the STL."),
    ("Dec 2025", "Networking", "Webserv with a team of three, and NetPractice."),
    ("2026", "Infra & freelance", "Inception on Docker, and websites for 6 real clients."),
]


# ── header ───────────────────────────────────────────────────────────────
def build_header():
    s = Svg(W, 640, "Mouad Zahnoun — I build software from the syscall up.")
    s.background(glow=(1050, 40, 260))

    s.pulse_dot(PAD + 5, 72)
    x = PAD + 24
    x += s.text(x, 78, "Mouad Zahnoun", "mono", 16, MUTE)
    x += s.text(x + 14, 78, "/", "mono", 16, DIM) + 28
    s.text(x, 78, "Tetouan, Morocco · @ChimexXy", "mono", 16, MUTE)

    label = "open to internships"
    pw = measure(label, "mono", 14) + 46
    s.rect(W - PAD - pw, 54, pw, 34, VOLT, rx=17, opacity=0.08)
    s.rect(W - PAD - pw, 54, pw, 34, "none", VOLT, rx=17, opacity=0.45)
    s.circle(W - PAD - pw + 18, 71, 4, VOLT)
    s.text(W - PAD - pw + 30, 76, label, "mono", 14, VOLT)

    size, ls = 104, -0.045 * 104
    s.text(PAD - 4, 210, "I build software", "med", size, BONE, ls=ls)
    x = PAD - 4
    x += s.text(x, 316, "from the ", "med", size, BONE, ls=ls)
    x += s.text(x + 4, 316, "syscall", "serif", size + 6, VOLT) + 16
    x += s.text(x, 316, "up.", "med", size, BONE, ls=ls)
    s.cursor(x + 14, 240, 14, 80)

    s.rich_para(
        PAD, 392,
        [("Software engineering student at ", "sans", MUTE), ("1337, part of the 42 Network.", "sans", BONE),
         (" I write HTTP servers, shells and 3D engines in C and C++, run infrastructure in Docker, and build websites for real clients.", "sans", MUTE)],
        600, 21, lh=1.6,
    )

    # stats
    s.line(PAD, 530, PAD + 560, 530)
    for i, (n, l) in enumerate([("37", "repositories"), ("16", "peer-reviewed projects"), ("6", "client websites")]):
        x = PAD + i * 190
        if i:
            s.line(x - 20, 548, x - 20, 600)
        s.text(x, 580, n, "med", 40, BONE, ls=-1.2)
        s.text(x, 606, l, "sans", 15, MUTE)

    # terminal
    tx, ty, tw, th = 712, 372, W - PAD - 712, 236
    s.rect(tx, ty, tw, th, INK2, LINE, rx=14)
    for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        s.circle(tx + 22 + i * 18, ty + 22, 5.5, c, opacity=0.85)
    s.text(tx + tw - 18, ty + 27, "mozahnou@1337 — zsh", "mono", 12, DIM, anchor="end")
    s.line(tx, ty + 44, tx + tw, ty + 44)
    rows = [
        [("$ ", VOLT), ("whoami", BONE)],
        [("swe student · backend · systems · devops", MUTE)],
        [("$ ", VOLT), ("ls ~/projects | wc -l", BONE)],
        [("16", MUTE)],
        [("$ ", VOLT), ("sudo hire mouad", BONE)],
    ]
    for i, row in enumerate(rows):
        cx = tx + 22
        for t, c in row:
            cx += s.text(cx, ty + 76 + i * 32, t, "mono", 15, c)
    s.cursor(cx + 4, ty + 76 + 4 * 32 - 14, 9, 18)
    s.save("header.svg")


# ── section heads ────────────────────────────────────────────────────────
def build_section(name, index, label, segs, sub=None):
    tmp = Svg(W, 10, "")
    tsize = 50
    end = tmp.rich_para(300, 0, segs, W - PAD - 300, tsize, lh=1.08, ls_em=-0.035)
    h = 92 + end
    if sub:
        h += 26 + len(wrap(sub, "sans", 19, W - PAD - 300)) * 30
    h += 36
    s = Svg(W, int(h), f"{index} / {label}")
    s.rect(0, 0, W, h, INK, rx=20)
    s.rect(0.5, 0.5, W - 1, h - 1, "none", LINE, rx=20)
    s.rich(PAD, 74, [(index, "mono", VOLT), (f" / {label}", "mono", MUTE)], 15 / 0.8)
    y = s.rich_para(300, 88, segs, W - PAD - 300, tsize, lh=1.08, ls_em=-0.035)
    if sub:
        s.para(300, y + 48, sub, W - PAD - 300, "sans", 19, MUTE)
    s.save(name)


# ── project cards ────────────────────────────────────────────────────────
def visual(s, p, x, y, w):
    """Draw the right-hand panel. Returns its height."""
    pid = p["id"]
    top = y + 58
    if pid == "webserv":
        rows = [
            [("$ curl -X POST localhost:8080/upload -T cv.pdf", DIM)], [],
            [("POST", SKY), (" /upload HTTP/1.1", BONE)], [("Host: localhost:8080", BONE)],
            [("Transfer-Encoding: chunked", BONE)], [],
            [("HTTP/1.1 201 Created", VOLT)], [("Server: webserv/1.0", BONE)],
            [("Location: /uploads/cv.pdf", BONE)], [("Connection: keep-alive", BONE)],
        ]
        for i, row in enumerate(rows):
            cx = x + 24
            for t, c in row:
                cx += s.text(cx, top + 18 + i * 27, t, "mono", 14.5, c, opacity=0.85 if c == BONE else None)
        return 58 + 18 + 9 * 27 + 32
    if pid == "minishell":
        rows = [
            [("minishell$ ", VOLT), ("< in.txt grep 1337 | sort -u >> out.txt", BONE)], [],
            [("# parsed into", DIM)], [("PIPE", SKY)],
            [("├─ ", BONE), ("CMD", VOLT), (" grep 1337", BONE)], [("│  └─ ", BONE), ("REDIR_IN", DIM), (" in.txt", BONE)],
            [("└─ ", BONE), ("CMD", VOLT), (" sort -u", BONE)], [("   └─ ", BONE), ("REDIR_APPEND", DIM), (" out.txt", BONE)], [],
            [("fork() x2 · pipe() x1 · dup2() x3 · waitpid()", DIM)],
        ]
        for i, row in enumerate(rows):
            cx = x + 24
            for t, c in row:
                cx += s.text(cx, top + 18 + i * 27, t, "mono", 13.5, c, opacity=0.85 if c == BONE else None)
        return 58 + 18 + 9 * 27 + 32
    if pid == "inception":
        cy = top + 10
        cx = x + 24
        s.rect(cx, cy + 14, 58, 32, "none", LINE, rx=6)
        s.text(cx + 29, cy + 35, ":443", "mono", 13, DIM, anchor="middle")
        cx += 58
        boxes = [("nginx", "TLS 1.3"), ("wordpress", "php-fpm :9000"), ("mariadb", ":3306")]
        bw = (w - 48 - 58 - 3 * 30) / 3
        for n, d in boxes:
            s.text(cx + 15, cy + 35, "→", "mono", 14, DIM, anchor="middle")
            cx += 30
            s.rect(cx, cy, bw, 60, VOLT, rx=8, opacity=0.06)
            s.rect(cx, cy, bw, 60, "none", VOLT, rx=8, opacity=0.35)
            s.text(cx + 12, cy + 26, n, "mono", 14, VOLT)
            s.text(cx + 12, cy + 46, d, "mono", 11.5, DIM)
            cx += bw
        gy = cy + 84
        half = (w - 48 - 12) / 2
        for i, (k, v) in enumerate([("volume ", "wp_data"), ("volume ", "db_data")]):
            bx = x + 24 + i * (half + 12)
            s.rect(bx, gy, half, 42, "none", LINE, rx=6, dash="4 4")
            q = s.text(bx + 14, gy + 26, k, "mono", 13, MUTE)
            s.text(bx + 14 + q, gy + 26, v, "mono", 13, BONE)
        s.rect(x + 24, gy + 54, w - 48, 42, "none", LINE, rx=6, dash="4 4")
        q = s.text(x + 38, gy + 80, "network ", "mono", 13, MUTE)
        q += s.text(x + 38 + q, gy + 80, "inception", "mono", 13, BONE)
        s.text(x + 38 + q, gy + 80, " · bridge · restart: on-failure", "mono", 13, MUTE)
        s.text(x + 24, gy + 136, "$ docker compose up -d --build", "mono", 14, DIM)
        q = s.text(x + 24, gy + 164, "✔ ", "mono", 14, VOLT)
        s.text(x + 24 + q, gy + 164, "3 containers healthy", "mono", 14, DIM)
        return gy + 164 - y + 32
    if pid == "cub3d":
        # a real DDA raycast over a tiny map
        M = ["11111111", "10000001", "10011001", "10000001", "11000111", "10000001", "10000001", "11111111"]
        px, py, ang, fov = 1.5, 6.4, -0.95, math.radians(66)
        vw, vh = w - 48, 190
        vx, vy = x + 24, top
        s.rect(vx, vy, vw, vh / 2, INK3, rx=0)
        s.rect(vx, vy + vh / 2, vw, vh / 2, "#0e1012", rx=0)
        cols = 96
        cw = vw / cols
        hits = []
        for c in range(cols):
            ra = ang - fov / 2 + fov * c / (cols - 1)
            dx, dy = math.cos(ra), math.sin(ra)
            mx, my = int(px), int(py)
            ddx = abs(1 / dx) if dx else 1e9
            ddy = abs(1 / dy) if dy else 1e9
            sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
            tx = ((mx + 1 - px) if dx > 0 else (px - mx)) * ddx
            ty = ((my + 1 - py) if dy > 0 else (py - my)) * ddy
            side = 0
            while M[my][mx] == "0":
                if tx < ty:
                    tx += ddx; mx += sx; side = 0
                else:
                    ty += ddy; my += sy; side = 1
            dist = (tx - ddx) if side == 0 else (ty - ddy)
            dist *= math.cos(ra - ang)
            hits.append((px + dx * ((tx - ddx) if side == 0 else (ty - ddy)), py + dy * ((tx - ddx) if side == 0 else (ty - ddy))))
            hh = min(vh, vh * 0.9 / max(dist, 0.05))
            shade = max(0.18, min(1, 1.25 / (dist + 0.4)))
            col = VOLT if side == 0 else VOLT_DEEP
            s.rect(vx + c * cw, vy + (vh - hh) / 2, cw + 0.5, hh, mix(col, INK2, shade * (1 if side == 0 else 0.75)))
        s.rect(vx, vy, vw, vh, "none", LINE, rx=6)
        # minimap
        cs = 13
        mx0, my0 = vx, vy + vh + 22
        for j, row in enumerate(M):
            for i, ch in enumerate(row):
                s.rect(mx0 + i * cs, my0 + j * cs, cs - 1, cs - 1, BONE if ch == "1" else INK3, opacity=0.25 if ch == "1" else 1)
        for k in range(0, cols, 8):
            hx, hy = hits[k]
            s.line(mx0 + px * cs, my0 + py * cs, mx0 + hx * cs, my0 + hy * cs, VOLT, 1, opacity=0.5)
        s.circle(mx0 + px * cs, my0 + py * cs, 3.5, VOLT)
        lx = mx0 + 8 * cs + 26
        for i, t in enumerate(["96 rays · DDA · fov 66°", "dist *= cos(ray - dir)", "h = H / perp_dist", "rendered by this script,", "same algorithm as the C"]):
            s.text(lx, my0 + 16 + i * 21, t, "mono", 13, DIM if i < 3 else MUTE)
        return (my0 + 8 * cs) - y + 30
    if pid == "philo":
        cx, cy, R = x + w / 2, top + 128, 80
        states = [("eating", VOLT), ("sleeping", DIM), ("thinking", EMBER), ("eating", VOLT), ("sleeping", DIM)]
        s.circle(cx, cy, 34, INK3, stroke=LINE)
        s.text(cx, cy + 5, "table", "mono", 12, DIM, anchor="middle")
        for i, (st, col) in enumerate(states):
            a = -math.pi / 2 + i * 2 * math.pi / 5
            fa = a + math.pi / 5
            fx, fy = cx + 52 * math.cos(fa), cy + 52 * math.sin(fa)
            held = (st == "eating")
            s.line(fx - 5 * math.cos(fa), fy - 5 * math.sin(fa), fx + 9 * math.cos(fa), fy + 9 * math.sin(fa), MUTE, 2)
            hx, hy = cx + R * math.cos(a), cy + R * math.sin(a)
            s.circle(hx, hy, 19, col, opacity=0.14)
            s.circle(hx, hy, 19, "none", stroke=col)
            s.text(hx, hy + 5, str(i + 1), "mono", 14, col, anchor="middle")
            lx = cx + (R + 34) * math.cos(a)
            ly = cy + (R + 34) * math.sin(a) + 4
            s.text(lx, ly, st, "mono", 11.5, col, anchor="middle" if abs(math.cos(a)) < 0.3 else ("start" if math.cos(a) > 0 else "end"))
        log = [("200", "1 has taken a fork"), ("200", "1 is eating"), ("200", "4 is eating"), ("400", "1 is sleeping"), ("400", "3 is eating")]
        ly = cy + R + 74
        s.text(x + 24, ly, "$ ./philo 5 800 200 200", "mono", 13.5, DIM)
        for i, (t, m) in enumerate(log):
            q = s.text(x + 24, ly + 26 + i * 22, f"{t:>4} ", "mono", 13, VOLT)
            s.text(x + 24 + q, ly + 26 + i * 22, m, "mono", 13, BONE, opacity=0.8)
        return ly + 26 + 4 * 22 - y + 30
    return 200


def build_card(p, i):
    lx, lw = PAD, 560
    px_, pw = 664, W - PAD - 664
    s = Svg(W, 10, f"{p['title']} — {p['tagline']}")

    s.text(lx - 4, 104, f"0{i + 1}", "light", 72, BONE, ls=-3, opacity=0.2)
    meta = f"{p['cat'].upper()} · {p['year']}" + (f" · {p['team'].upper()}" if p.get("team") else "")
    s.text(lx + 100, 98, meta, "mono", 13, MUTE, ls=1.2)

    s.text(lx, 170, p["title"], "med", 46, BONE, ls=-1.4)
    y = s.para(lx, 212, p["tagline"], lw, "serif", 25, BONE, lh=1.3)
    y = s.para(lx, y + 46, p["summary"], lw, "sans", 18, MUTE, lh=1.6)
    if p.get("role"):
        y += 30
        start = y
        s.text(lx + 20, y + 14, "MY PART", "mono", 12, VOLT, ls=1.4)
        y = s.para(lx + 20, y + 42, p["role"], lw - 20, "sans", 17, BONE, lh=1.55)
        s.rect(lx, start, 2.5, y - start + 8, VOLT)
    y += 30
    for k, h in enumerate(p["highlights"]):
        s.circle(lx + 3, y + 14 + k * 30 - 5, 2.5, VOLT)
        s.text(lx + 18, y + 14 + k * 30, h, "sans", 16.5, BONE, opacity=0.88)
    y += 14 + 3 * 30 + 30
    cx = lx
    for t in p["stack"]:
        cx += s.pill(cx, y, t, size=13, h=30) + 8
    s.text(lx + lw, y + 20, "Source ↗", "sans", 16, BONE, anchor="end")
    left_end = y + 30

    # panel
    py = 64
    ph = visual(s, p, px_, py, pw)
    panel_end = py + ph
    H = int(max(left_end, panel_end) + 56)

    # assemble: background, panel frame, then content
    content = list(s.parts)
    s.parts = []
    s.h = H
    s.background(glow=(px_ + pw, 0, 200) if i % 2 == 0 else None)
    s.rect(px_, py, pw, ph, INK2, LINE, rx=14)
    s.text(px_ + 22, py + 32, p["repo"], "mono", 11.5, DIM, ls=1.6)
    s.text(px_ + pw - 22, py + 32, p["stack"][0].upper(), "mono", 11.5, DIM, ls=1.6, anchor="end")
    s.line(px_, py + 46, px_ + pw, py + 46)
    s.parts += content
    s.save(f"project-{p['id']}.svg")


# ── archive table ────────────────────────────────────────────────────────
def build_archive():
    rh, hh = 58, 50
    H = 40 + hh + rh * len(ARCHIVE) + 40
    s = Svg(W, H, "Archive: every other 1337 project")
    s.background(grid=False)
    tx, tw = 32, W - 64
    cols = [tx + 24, tx + 110, tx + 330, tx + 860, tx + tw - 24]
    y0 = 40
    s.rect(tx, y0, tw, H - 80, "none", LINE, rx=14)
    s.add(f'<path d="M{tx} {y0 + 14}a14 14 0 0 1 14-14H{tx + tw - 14}a14 14 0 0 1 14 14V{y0 + hh}H{tx}Z" fill="{INK2}"/>')
    for c, t in zip(cols, ["YEAR", "PROJECT", "WHAT IT DOES", "STACK", "REPO"]):
        s.text(c, y0 + 31, t, "mono", 11.5, DIM, ls=1.6, anchor="end" if t == "REPO" else "start")
    s.line(tx, y0 + hh, tx + tw, y0 + hh)
    for i, (yr, title, note, stk, repo, pub) in enumerate(ARCHIVE):
        y = y0 + hh + i * rh
        if i:
            s.line(tx, y, tx + tw, y)
        b = y + rh / 2 + 6
        s.text(cols[0], b, yr, "mono", 14, DIM)
        s.text(cols[1], b, title, "med", 18, VOLT if pub else BONE)
        s.text(cols[2], b, note, "sans", 16, MUTE)
        s.text(cols[3], b, stk, "mono", 13.5, MUTE)
        s.text(cols[4], b, "public ↗" if pub else "private", "mono", 13, VOLT if pub else DIM, anchor="end")
    s.save("archive.svg")


# ── stack ────────────────────────────────────────────────────────────────
def build_stack():
    H = 330
    s = Svg(W, H, "Tech stack")
    s.background(grid=False)
    gw = (W - 2 * 32 - 3 * 16) / 4
    for i, (g, items) in enumerate(STACK):
        x = 32 + i * (gw + 16)
        s.rect(x, 32, gw, H - 64, INK2, LINE, rx=14)
        s.text(x + 24, 72, f"0{i + 1}", "mono", 13, VOLT)
        s.text(x + 50, 72, g.upper(), "mono", 13, MUTE, ls=1.6)
        s.line(x, 92, x + gw, 92)
        for k, it in enumerate(items):
            s.circle(x + 28, 126 + k * 30 - 5, 2.5, VOLT)
            s.text(x + 42, 126 + k * 30, it, "sans", 17, BONE, opacity=0.9)
    s.save("stack.svg")


# ── freelance ────────────────────────────────────────────────────────────
def build_freelance():
    H = 430
    s = Svg(W, H, "Freelance web work")
    s.background(grid=False, glow=(0, H, 220))
    s.rich(PAD, 84, [("+", "mono", VOLT), (" / Freelance · 2026", "mono", MUTE)], 15 / 0.8)
    y = s.rich_para(PAD, 146, [("I also build websites ", "med", BONE), ("for clients.", "serif", VOLT)], 380, 38, lh=1.12, ls_em=-0.03)
    s.para(PAD, y + 50, "Landing pages and storefronts for 6 local brands, from brief to launch. Shopify (Liquid) themes and responsive JavaScript, HTML and CSS. The code is private; happy to walk you through it.", 380, "sans", 17, MUTE, lh=1.6)
    gx, gy = 500, 40
    gw, gh = W - 40 - gx, H - 80
    cw, ch = gw / 2, gh / 3
    s.rect(gx, gy, gw, gh, INK, LINE, rx=14)
    s.line(gx + cw, gy, gx + cw, gy + gh)
    for r in (1, 2):
        s.line(gx, gy + r * ch, gx + gw, gy + r * ch)
    for i, (n, k, st) in enumerate(WEB_WORK):
        x = gx + (i % 2) * cw + 24
        y = gy + (i // 2) * ch
        s.text(x, y + 36, n, "med", 20, BONE, ls=-0.4)
        s.text(x, y + 60, k, "sans", 15, MUTE)
        s.text(x, y + 86, st, "mono", 12, DIM)
    s.save("freelance.svg")


# ── journey ──────────────────────────────────────────────────────────────
def build_journey():
    rh = 76
    H = 56 + rh * len(JOURNEY) + 20
    s = Svg(W, H, "Journey from Libft to a web server")
    s.background(grid=False)
    lx = 220
    s.line(lx, 60, lx, H - 60, LINE, 2)
    for i, (d, t, b) in enumerate(JOURNEY):
        y = 56 + i * rh
        last = i == len(JOURNEY) - 1
        s.text(lx - 32, y + 26, d, "mono", 14, VOLT if last else MUTE, anchor="end")
        if last:
            s.pulse_dot(lx, y + 21, 6)
        else:
            s.circle(lx, y + 21, 6, INK, stroke=VOLT)
        s.text(lx + 34, y + 28, t, "med", 21, BONE, ls=-0.4)
        s.text(lx + 34, y + 54, b, "sans", 16.5, MUTE)
    s.save("journey.svg")


# ── contact ──────────────────────────────────────────────────────────────
def build_contact():
    H = 500
    s = Svg(W, H, "Contact")
    s.background(mask_at=("50%", "100%"), glow=(W / 2, H + 60, 260))
    s.rich(PAD, 80, [("→", "mono", VOLT), (" / Contact", "mono", MUTE)], 15 / 0.8)
    y = s.rich_para(
        PAD, 158,
        [("Hiring an intern or junior who ", "med", BONE), ("frees", "serif", VOLT), (" what he mallocs?", "med", BONE)],
        W - 2 * PAD, 62, lh=1.04, ls_em=-0.04,
    )
    y = s.para(PAD, y + 56, "Looking for an end-of-studies internship in backend development, systems programming, DevOps & infrastructure or network engineering.", 760, "sans", 19, MUTE)
    y += 40
    label = "moadzahnoun37@gmail.com  ↗"
    bw = measure(label, "med", 18) + 56
    s.rect(PAD, y, bw, 54, VOLT, rx=27)
    s.text(PAD + 28, y + 34, label, "med", 18, INK)
    x2 = PAD + bw + 12
    for t in ["linkedin/zahnoun-mouad", "chimex-portfolio01.vercel.app"]:
        x2 += s.pill(x2, y, t, "mono", 14, BONE, LINE, h=54) + 12
    s.line(0, H - 56, W, H - 56)
    s.text(PAD, H - 22, "© 2026 Mouad Zahnoun · mozahnou@1337", "mono", 13, DIM)
    s.text(W - PAD, H - 22, "0 bytes leaked.", "mono", 13, DIM, anchor="end")
    s.save("contact.svg")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    build_header()
    build_section("section-work.svg", "01", "Selected work",
                  [("Projects that show ", "med", BONE), ("how I think.", "serif", VOLT)],
                  "At 1337 there are no teachers and no lectures. You get a spec, a deadline and peers who will try to break your code during evaluation.")
    build_section("section-stack.svg", "02", "Stack",
                  [("Tools I reach for, ", "med", BONE), ("down to the metal.", "serif", VOLT)])
    build_section("section-all.svg", "00", "Projects",
                  [("Everything I've built, ", "med", BONE), ("in one place.", "serif", VOLT)],
                  "Five deep dives, the full 1337 archive, client work and the timeline that connects them. Every project is peer-reviewed: no leaks, no crashes, no forbidden functions.")
    build_section("section-archive.svg", "02", "Archive",
                  [("ls -l", "mono", MUTE), (" everything else.", "med", BONE)],
                  "Most 1337 repositories are private to respect the school's rules on sharing solutions. Happy to walk through any of them.")
    build_section("section-journey.svg", "03", "Journey",
                  [("From ", "med", BONE), ("libft", "mono", BONE), (" to a web server in ", "med", BONE), ("fourteen months.", "serif", VOLT)])
    for i, p in enumerate(FEATURED):
        build_card(p, i)
    build_archive()
    build_stack()
    build_freelance()
    build_journey()
    build_contact()
