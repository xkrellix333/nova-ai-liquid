from pathlib import Path
import re

root = Path("source")
html = next(root.rglob("index.html"))
page = html.read_text(encoding="utf-8")

# Replace the former "More / Tools" bottom-nav destination with Memory,
# removing the previous duplicate Memory button. Keep Tools available in drawer.
nav = re.search(r'<nav class="bottom-nav"[^>]*>(.*?)</nav>', page, re.S)
if not nav:
    raise SystemExit("Bottom navigation not found")
items = re.findall(r'<button class="nav-item"[^>]*>.*?</button>', nav.group(1), re.S)
memory = next((x for x in items if 'data-go="memory"' in x), None)
tools = next((x for x in items if 'data-go="tools"' in x), None)
if tools:
    replacement = re.sub(r'data-go="tools"', 'data-go="memory"', tools, count=1)
    replacement = re.sub(r'<use href="#i-tools"/>', '<use href="#i-brain"/>', replacement, count=1)
    replacement = re.sub(r'<span>.*?</span>', '<span>Память</span>', replacement, count=1, flags=re.S)
    kept = [x for x in items if 'data-go="memory"' not in x and 'data-go="tools"' not in x]
    kept.append(replacement)
    # Preserve existing order, placing Memory in the former final tab position.
    new_nav = '<nav class="bottom-nav" aria-label="Основная навигация">\n  ' + '\n  '.join(kept) + '\n</nav>'
    page = page[:nav.start()] + new_nav + page[nav.end():]
else:
    raise SystemExit("Could not find the former More/Tools bottom-nav item")

html.write_text(page, encoding="utf-8")

css = next(root.rglob("main.css"))
styles = css.read_text(encoding="utf-8")
styles2, count = re.subn(r'(\.bottom-nav\s*\{[^}]*grid-template-columns:)\s*repeat\(5,\s*1fr\)', r'\1 repeat(4,1fr)', styles, count=1)
if count:
    css.write_text(styles2, encoding="utf-8")
print("Bottom navigation now has Chat, History, Projects, Memory.")
