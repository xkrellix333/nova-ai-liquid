from pathlib import Path
import re

root = Path("source")
html = next(root.rglob("index.html"))
page = html.read_text(encoding="utf-8")

# Rename any visible More tab/control to Memory and route it to the existing memory screen.
# NOVA's v8 redesign may already have replaced the original bottom bar, so do not
# assume a <nav> element still exists at this stage of the build.
changed = 0
for old in ("Ещё", "Еще", "ЕЩЁ", "ЕЩЕ"):
    if old in page:
        page = page.replace(old, "Память")
        changed += 1

page = re.sub(r'data-go=["\']more["\']', 'data-go="memory"', page, flags=re.I)
page = re.sub(r'data-go=["\']tools["\'](?=[^>]*>\s*(?:<svg[^>]*>.*?</svg>\s*)?(?:Ещё|Еще|Инструменты))',
              'data-go="memory"', page, flags=re.I | re.S)

# If a More-labelled navigation item remains, normalize its brain icon and label.
page = re.sub(r'(<button\b[^>]*data-go="memory"[^>]*>)(.*?)(</button>)',
              lambda m: m.group(1) + re.sub(r'<span>.*?</span>', '<span>Память</span>', m.group(2), flags=re.S) + m.group(3)
              if re.search(r'Ещё|Еще|Инструменты', m.group(2), re.I) else m.group(0),
              page, flags=re.S)

html.write_text(page, encoding="utf-8")
print("More navigation labels are normalized to Memory where present; existing Memory tab is preserved.")
