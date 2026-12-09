"""Build the static portfolio and package each assignment for download."""
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

SITE = Path(__file__).resolve().parent
ASSIGNMENTS = SITE.parent / "assignments"
ARCHIVE_PREFIX = "ling-jin-cpai"
TOKEN = re.compile(r'\[([^\]\n]+)\]\((https?://[^\s)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`')

@dataclass
class Project:
    slug: str
    folder: str
    category: str
    title: str
    description: str
    cover: str = ""
    alt: str = ""
    primary: tuple = ()
    extras: tuple = ()

PROJECTS = [
    Project("essay", "01-essay", "A01: Text", "The Singularity as a Slope",
            "Vernor Vinge, generative AI, and the problem of keeping judgment.",
            "cover.jpg", "Title slide: The Singularity as a Slope, Ling Jin, 2026.",
            extras=(("Essay TXT", "essay.txt"),)),
    Project("code", "02-code", "A02: Code", "WindowMoew",
            "A GitHub project built with coding agents, with desktop and iOS versions.",
            "cover.jpg", "A crescent moon in a dark, starry night sky from the WindowMoew video.",
            ("Watch the WindowMoew video", "https://drive.google.com/file/d/1PRr8_-ZwhJJvXbBAT8QlJO7sTCk1hHDH/view?usp=sharing"),
            (("Source on GitHub", "https://github.com/happyemilyjin/WindowMoew"),
             ("Desktop source", "https://github.com/happyemilyjin/WindowMoew-desktop"),
             ("iOS source", "https://github.com/happyemilyjin/WindowMoew-iOS"),
             ("iPhone recording", "https://drive.google.com/file/d/1FWpGtfSxTRjORcfqQyVa1OxHW9CD_-pF/view?usp=sharing"))),
    Project("image", "03-image", "A03: Image", "The Instrument",
            "Can AI make art? Yes, but not as an artist. AI makes images. People give this project its purpose.",
            "the-instrument.jpg", "Title slide: Can AI make art? Yes, but not as an artist.",
            extras=(("Title slide JPG", "the-instrument.jpg"),)),
    Project("video", "04-video", "A04: Video", "One Bowl, Two Kittens",
            "An animated short. 1:26, 17 shots, English subtitles.",
            "cover.jpg", "Title slide: One Bowl, Two Kittens, with two orange kittens asleep in a cardboard shelter.",
            extras=(("Film still", "finished-film.jpg"),)),
    Project("world", "05-world", "A05: World", "Nine O’Clock Lie",
            "A web project. Its published link is not working yet."),
]

def inline(text):
    result = []
    offset = 0
    for token in TOKEN.finditer(text):
        result.append(escape(text[offset:token.start()]))
        label, href, bold, code = token.groups()
        if href:
            result.append(f'<a href="{escape(href, quote=True)}">{escape(label)}</a>')
        elif bold:
            result.append(f'<strong>{escape(bold)}</strong>')
        else:
            result.append(f'<code>{escape(code)}</code>')
        offset = token.end()
    result.append(escape(text[offset:]))
    return "".join(result)

def markdown(text):
    parts = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = block.splitlines()
        if all(line.startswith("- ") for line in lines):
            parts.append("<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines) + "</ul>")
        elif len(lines) == 1 and re.match(r"^#{1,3} ", lines[0]):
            label = re.sub(r"^#{1,3} ", "", lines[0])
            parts.append(f"<h3>{inline(label)}</h3>")
        else:
            parts.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(parts)

def shell(title, content, project=None):
    if project:
        masthead_class = "masthead masthead--project"
        nav = '<a class="home" href="index.html" aria-label="Portfolio home" title="Portfolio home">▦</a>\n' + thumbnails(project)
    else:
        masthead_class = "masthead"
        nav = '<div class="intro"><h1>Ling Jin</h1><span aria-hidden="true">•</span><p>Creative Practice with AI</p></div>'
    copy_script = '<script src="copy.js" defer></script>' if project else ""
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<script src="theme.js"></script>
{copy_script}
<link rel="stylesheet" href="styles.css">
<header class="{masthead_class}">
{nav}
<div class="tools"><button type="button" id="about" title="About this portfolio" aria-label="About this portfolio" aria-haspopup="dialog" aria-controls="guide">ⓘ</button><button type="button" id="theme" aria-label="Switch to dark mode" title="Switch to dark mode">☾</button></div>
</header>
<main>{content}</main>
<dialog id="guide" aria-labelledby="guide-title">
<header class="guide-header">
<h2 id="guide-title">About this portfolio</h2>
<form method="dialog"><button autofocus aria-label="Close" title="Close">×</button></form>
</header>
<div class="guide-body">
<p>Semester work by Ling Jin for DDA500 Creative Practice with AI: an essay, a coded project, an image, an animated short and a web project. Each page shows the work, how AI was used, and the assignment brief.</p>
<p>Built from the <a href="https://github.com/languel/portfolio-cpai">portfolio-cpai template</a>.</p>
</div>
</dialog>
</html>
"""

def media(project, name):
    if name.startswith("https://"):
        return name
    return f"../{ASSIGNMENTS.name}/{project.folder}/{name}"

def thumbnails(current):
    links = []
    for project in PROJECTS:
        label = escape(project.category, quote=True)
        selected = ' aria-current="page"' if project.slug == current.slug else ""
        cover = (f'<img src="{media(project, project.cover)}" alt="">' if project.cover
                 else f'<span class="project-thumb-text" aria-hidden="true">{escape(project.category.split(":")[0])}</span>')
        links.append(f'<a class="project-thumb" href="{project.slug}.html" aria-label="{label}" title="{label}"{selected}>{cover}</a>')
    return '<nav class="project-nav" aria-label="Projects">' + "".join(links) + "</nav>"

def art(project):
    if project.slug == "essay":
        paragraphs = (ASSIGNMENTS / project.folder / "essay.txt").read_text().strip().split("\n\n")[1:]
        return '<article class="prose" aria-label="Essay">' + "".join(f"<p>{escape(p)}</p>" for p in paragraphs) + "</article>"
    if not project.cover:
        return f'<figure class="art"><div class="cover-type" aria-hidden="true">{escape(project.title)}</div></figure>'
    return f'<figure class="art"><img src="{media(project, project.cover)}" alt="{escape(project.alt, quote=True)}"></figure>'

def card(project):
    cover = f'<img src="{media(project, project.cover)}" alt="" loading="lazy">' if project.cover else f'<div class="cover-type" aria-hidden="true">{escape(project.title)}</div>'
    return f'<a class="card card--{project.slug}" href="{project.slug}.html">{cover}<div class="card-body"><h2>{project.category}</h2></div></a>'

def package(name, projects):
    archive = SITE / "deliverables" / f"{ARCHIVE_PREFIX}-{name}.zip"
    archive.parent.mkdir(exist_ok=True)
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=5) as bundle:
        for project in projects:
            folder = ASSIGNMENTS / project.folder
            for source in sorted(folder.rglob("*")):
                relative = source.relative_to(folder)
                if source.is_file() and not any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
                    bundle.write(source, source.relative_to(ASSIGNMENTS))
    return archive.relative_to(SITE).as_posix()

def copy_heading(title, source):
    return f"""<div class="copy-heading">
<h2>{title}</h2>
<button class="copy-button" type="button" aria-label="Copy {title.lower()} as Markdown" title="Copy {title.lower()} as Markdown" hidden>⧉</button>
<textarea class="copy-source" readonly hidden>{escape(source)}</textarea>
<span class="copy-status" role="status"></span>
</div>"""

def detail(project, archive):
    folder = ASSIGNMENTS / project.folder
    brief = (folder / "BRIEF.md").read_text()
    brief_body = brief.split("\n\n", 1)[1]
    process = (folder / "PROCESS.md").read_text()
    launch = ""
    if project.primary:
        label, target = project.primary
        launch = f'<a class="launch" href="{media(project, target)}">{label}<span aria-hidden="true">↗</span></a>'
    downloads = [("Deliverables ZIP", archive)] + [(label, media(project, target)) for label, target in project.extras]
    download_items = "".join(f'<li><a class="download" href="{target}"{"" if target.startswith("https://") else " download"}>{label}</a></li>' for label, target in downloads)
    return f"""
<section class="hero"><div class="kicker">{project.category}</div><h1>{project.title}</h1><p class="summary">{project.description}</p></section>
<div class="detail">
<div>{art(project)}{launch}
<section class="downloads" aria-labelledby="downloads-title"><h2 id="downloads-title">Downloads</h2><ul>{download_items}</ul></section>
<section class="process">{copy_heading("Process", process)}{markdown(process)}</section></div>
<aside class="brief" aria-label="Assignment brief">{copy_heading("Assignment brief", brief)}{markdown(brief_body)}</aside>
</div>
"""

archive = package("deliverables", PROJECTS)
cards = "\n".join(card(project) for project in PROJECTS)
landing = f"""
<section id="works" class="grid" aria-label="Assignments and final project">{cards}</section>
<footer class="gallery-footer"><a class="download" href="{archive}" download>Download deliverables archive</a></footer>
"""
(SITE / "index.html").write_text(shell("Ling Jin — Creative Practice with AI", landing), encoding="utf-8")
for item in PROJECTS:
    assignment = "final" if item.slug == "final" else "a" + item.folder.split("-", 1)[0]
    archive = package(assignment, [item])
    (SITE / f"{item.slug}.html").write_text(shell(f"{item.title} — Creative Practice with AI", detail(item, archive), item), encoding="utf-8")
