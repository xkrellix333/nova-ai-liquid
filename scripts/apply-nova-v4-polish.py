from pathlib import Path
p=next(Path("source").rglob("animations.js"))
s=p.read_text(encoding="utf-8")
if "nova-glint-pointer" not in s:
    s += """
// Track the finger over glass so the specular highlight follows touch and pointer movement.
document.addEventListener('pointermove', e => {
  const panel = e.target.closest('.liquid-glass,.cbox,.settings-card,.settings-api');
  if (!panel || document.documentElement.classList.contains('reduce')) return;
  const rect = panel.getBoundingClientRect();
  panel.style.setProperty('--glint-x', ((e.clientX - rect.left) / Math.max(1, rect.width) * 100) + '%');
  panel.style.setProperty('--glint-y', ((e.clientY - rect.top) / Math.max(1, rect.height) * 100) + '%');
}, { passive: true });
"""
p.write_text(s,encoding="utf-8")
html=next(Path("source").rglob("index.html"))
page=html.read_text(encoding="utf-8")
needle=".liquid-glass:before{content:\"\";"
if needle in page and "nova-v4-specular-glint" not in page:
    css="""
<style id="nova-v4-specular-glint">
.liquid-glass:before{background:radial-gradient(circle at var(--glint-x,50%) var(--glint-y,0%),rgba(255,255,255,.22),transparent 54%),linear-gradient(135deg,rgba(255,255,255,.24),transparent 38%,transparent 72%,rgba(255,255,255,.045))}
.d-menu .d-item:nth-child(1){--i:0}.d-menu .d-item:nth-child(2){--i:1}.d-menu .d-item:nth-child(3){--i:2}.d-menu .d-item:nth-child(4){--i:3}.d-menu .d-item:nth-child(5){--i:4}.d-menu .d-item:nth-child(6){--i:5}.d-menu .d-item:nth-child(7){--i:6}.d-menu .d-item:nth-child(8){--i:7}
.d-menu .d-item{animation:novaMenuIn .42s cubic-bezier(.2,1.2,.35,1) both;animation-delay:calc(var(--i,0)*32ms)}
</style>
"""
    page=page.replace("</head>",css+"</head>")
html.write_text(page,encoding="utf-8")
print("Pointer-tracked specular glint and staggered sidebar entry added.")
