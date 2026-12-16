from pathlib import Path
p=next(Path("source").rglob("boot.js"))
s=p.read_text(encoding="utf-8")
s=s.replace("model: path === 'vision' ? 'nvidia/nemotron-3.5-super-vl:free' : 'openrouter/free'","model: 'openrouter/free'")
p.write_text(s,encoding="utf-8")
print("Vision requests now use OpenRouter's modality-aware free router instead of a single provider.")
