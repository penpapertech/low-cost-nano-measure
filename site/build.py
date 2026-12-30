# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py==3.0.0"]
# ///
"""Makes the website in docs/ (GitHub Pages) from README.md, case/README.md, this folder and the files of the ordered board: uv run site/build.py
Everything in docs/ is made here. Change the sources, not docs/."""
import pathlib, re, shutil
from markdown_it import MarkdownIt

here = pathlib.Path(__file__).resolve().parent
root, docs, board = here.parent, here.parent / "docs", here.parent / "hardware/out/scope_amp"
SITE = "https://penpapertech.github.io/low-cost-nano-measure/"
REPO = "https://github.com/penpapertech/low-cost-nano-measure"
NAV = [("tutorial", "Tutorial"), ("worksheets", "Worksheets"), ("build", "Build"), ("assembly", "Assembly"), ("checking", "Checking"), ("case", "Case")]
COPY = {board / "scope_amp-gerber.zip": "files/scope_amp-gerber.zip", board / "bom.csv": "files/bom.csv", root / "case/out/base.stl": "files/case-base.stl",
        root / "case/out/lid.stl": "files/case-lid.stl", root / "hardware/images/board.png": "images/board.png", root / "hardware/images/schematic.png": "images/schematic.png",
        root / "case/images/case.png": "images/case.png", root / "case/images/case_top.png": "images/case_top.png", root / "case/images/case_parts.png": "images/case_parts.png",
        here / "style.css": "style.css"}
PAGES = {"#safety-for-the-teacher": "index.html#safety", "../README.md#safety-for-the-teacher": "index.html#safety", "#1--or-01--resistors": "#resistors", "#why-is-c5-empty": "#c5", "#worksheets": "worksheets.html", "case/README.md": "case.html"}
md = MarkdownIt("commonmark", {"html": True}).enable("table")
readme = (root / "README.md").read_text()


def section(title, text=readme):
    """The text below one heading, up to the next heading of the same or a higher level."""
    m = re.search(rf"^(#+) {re.escape(title)}\n(.*?)(?=^#{{1,2}} |\Z)", text, re.M | re.S)
    assert m, f"no section '{title}'"
    return m[2]


def html(text, base=root):
    """Markdown to HTML; links to files in the repository become links inside the site, or to GitHub if the site does not have them."""
    def link(m):
        to = m[2]
        if to in PAGES:
            to = PAGES[to]
        elif to.startswith(SITE):
            to = to[len(SITE):] or "./"
        elif not re.match(r"https?:|#", to):
            f = (base / to).resolve()
            if f == here / "tutorial.html":
                to = "tutorial.html"
            elif f in COPY:
                to = COPY[f]
            else:
                assert f.exists(), f"dead link {to}"
                to = f"{REPO}/blob/main/{f.relative_to(root)}"
        return f'{m[1]}="{to}"'
    out = re.sub(r'(href|src)="([^"]*)"', link, md.render(text))
    return out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def page(name, title, about, body):
    nav = f'<nav aria-label="Site"><div class="in"><a href="./">Low-Cost Nano Measure</a>' + "".join(
        f'<a href="{n}.html"{" aria-current=page" if n == name else ""}>{t}</a>' for n, t in NAV) + "</div></nav>"
    (docs / f"{name}.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{about}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{about}"><meta property="og:image" content="{SITE}images/board.png">
<link rel="stylesheet" href="style.css"></head><body>
{nav}
{body}
<footer><div class="in">Free to use, change and build under the MIT licence. <a href="{REPO}">Source files and questions on GitHub</a>. Batteries only, never mains.</div></footer>
</body></html>
''')


def head(title, text):
    return f'<header><div class="in"><h1>{title}</h1><p>{text}</p></div></header>\n'


shutil.rmtree(docs, ignore_errors=True)
for a, b in COPY.items():
    (docs / b).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(a, docs / b)
(docs / ".nojekyll").touch()
shutil.copyfile(here / "tutorial.html", docs / "tutorial.html")
for n in ("assembly", "checking"):          # the guides of the board tool, unchanged except for a way back
    s = (board / f"{n}.html").read_text()
    assert s.count("<header>") == 1
    (docs / f"{n}.html").write_text(s.replace("<header>", '<header><a href="./" style="color:inherit">&larr; Site</a>'))

home = (here / "home.html").read_text()
for key, title, name in (("use", "Using it", "use"), ("safety", "Safety, for the teacher", "safety"), ("can", "What it can do", "limits")):
    home = home.replace("{{" + key + "}}", f'<h2 id="{name}">{title}</h2>\n{html(section(title))}')
page("index", "Low-Cost Nano Measure", "A $1 board that lets a classroom oscilloscope show currents from nanoamps to hundreds of milliamps. Tutorial, worksheets and building guide.", home)

# ------------------------------------------------------------ worksheets: on paper each one gets its own page with room to write
intro, *sheets = re.split(r"^### ", (here / "worksheets.md").read_text(), flags=re.M)
names = [s.split("\n", 1)[0] for s in sheets]
body = head("Worksheets", "Nine short experiments, easiest first. Guess, measure, compare.")
body += f'<main><div class="in"><div class="screen">{html(intro.split(chr(10), 1)[1], here)}<ol class="jump">' + "".join(
    f'<li><a href="#w{k}">{n.split(". ", 1)[1]}</a></li>' for k, n in enumerate(names, 1)) + "</ol></div>"
body += '<div class="tools"><button data-print="">Print all, for students</button><button data-print="answers">Print all with answers, for the teacher</button></div>\n'
for k, s in enumerate(sheets, 1):
    title, text = s.split("\n", 1)
    text, answers = text.split("<details>", 1)
    room = ('<div class="paper"><p><b>My guess:</b></p><div class="lines"></div><table><tr><th>What I measured</th><th>Reading</th><th>Zero</th><th>Result</th></tr>'
            + "<tr><td></td><td></td><td></td><td></td></tr>" * 5 + '</table><p><b>What I think now:</b></p><div class="lines"></div></div>')
    body += (f'<article id="w{k}"><div class="paper names"><span>Name</span><span>Date</span></div><h3>{title}</h3>\n<p class="paper rules">Batteries only. Never connect anything to a wall socket. Note the zero first and subtract it.</p>{html(text, here)}{room}{html("<details>" + answers, here)}'
             f'<div class="tools"><button data-print="one">Print this one</button></div></article>\n')
body += '''</div></main><script>
const B=document.body;let opened=[];
addEventListener('beforeprint',()=>{if(B.classList.contains('answers'))opened=[...document.querySelectorAll('details:not([open])')].map(d=>(d.open=true,d))});
addEventListener('afterprint',()=>{opened.forEach(d=>d.open=false);opened=[];B.classList.remove('one','answers');document.querySelector('.chosen')?.classList.remove('chosen')});
document.querySelectorAll('[data-print]').forEach(b=>b.onclick=()=>{const m=b.dataset.print;if(m)B.classList.add(m);if(m=='one')b.closest('article').classList.add('chosen');print()});
</script>'''
page("worksheets", "Worksheets: nine experiments with tiny currents", "Nine classroom experiments with very small currents, with expected results and a print version.", body)

# ------------------------------------------------------------ build and case
text = html(section("Building it")).replace("<h3>1 % or 0.1 % resistors?</h3>", '<h2 id="resistors">1 % or 0.1 % resistors?</h2>').replace("<h3>Why is C5 empty?</h3>", '<h2 id="c5">Why is C5 empty?</h2>')
assert 'id="resistors"' in text and 'id="c5"' in text
page("build", "Build a Low-Cost Nano Measure", "Board files, parts list and guides for building the board.", head("Build one", "Everything needed to order, solder and check a board.") +
     '<main><div class="in"><p><a class="go" href="files/scope_amp-gerber.zip">Board files (Gerber)</a><a class="go b" href="files/bom.csv">Parts list</a><a class="go b" href="assembly.html">Assembly guide</a>'
     f'<a class="go b" href="checking.html">Checking guide</a></p>\n{text}<h2>How it works</h2>{html(section("How it works"))}</div></main>')
case = (root / "case/README.md").read_text().split("\n", 1)[1]
page("case", "3D-printed case", "A two-part printed case that puts the coin cell behind a screwed lid.", head("Case", "Two printed parts and two screws. Optional.") + f'<main><div class="in"><p><a class="go" href="files/case-base.stl">Base (STL)</a><a class="go b" href="files/case-lid.stl">Lid (STL)</a></p>{html(case, root / "case")}</div></main>')

for f in sorted(docs.glob("*.html")):       # every link inside the site must lead somewhere
    s = f.read_text()
    for to in re.findall(r'(?:href|src)="([^"$]*)"', s) if f.stem not in ("assembly", "checking") else []:
        if re.match(r"https?:|data:", to):
            continue
        name, _, mark = to.partition("#")
        t = f if not name else docs / ("index.html" if name == "./" else name)
        assert t.is_file(), f"{f.name}: no {to}"
        assert not mark or re.search(rf'id="?{re.escape(mark)}["\s>]', t.read_text()), f"{f.name}: no place {to}"
print("docs/:", ", ".join(f"{p.name}" for p in sorted(docs.glob("*.html"))), f"| {sum(p.stat().st_size for p in docs.rglob('*') if p.is_file()) / 1e6:.1f} MB, all inner links lead somewhere")
