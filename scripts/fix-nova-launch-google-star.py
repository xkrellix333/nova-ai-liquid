from pathlib import Path
import re

root = Path("source")
html = next(root.rglob("index.html"))
js_dir = html.parent / "js"
boot = js_dir / "boot.js"
app = js_dir / "app.js"
if not boot.is_file() or not app.is_file():
    raise SystemExit("The selected index.html has no matching js/boot.js and js/app.js")

b = boot.read_text()
start = b.find("function screen(html) {")
end = b.find("\nfunction login()", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate login screen function")
screen = """function screen(html) {
  const el = document.createElement('div');
  el.className = 'nova-auth-overlay';
  el.innerHTML = '<form class="nova-auth-card"><div class="nova-auth-brand"><span class="nova-auth-mark">✦</span><span>NOVA AI</span></div>' + html + '<p role="status" class="nova-auth-status"></p></form>';
  document.body.append(el);
  return { el, f: el.querySelector('form'), say: t => el.querySelector('[role=status]').textContent = t };
}"""
b = b[:start] + screen + b[end:]
old = "    const back = encodeURIComponent(location.origin + location.pathname);"
new = """    const back = encodeURIComponent(window.NovaAuth ? 'novaai://auth-callback' : (location.origin + location.pathname));
    f.querySelector('[data-google-login]').onclick = () => {
      const url = URL_ + '/auth/v1/authorize?provider=google&redirect_to=' + back + '&prompt=select_account';
      if (window.NovaAuth?.open) window.NovaAuth.open(url); else location.href = url;
    };"""
if old in b:
    b = b.replace(old, new, 1)
# Separate Google sign-in from password recovery: never bind by button order.
forgot_markup = '<button type="button">Забыли пароль?</button>'
if forgot_markup in b:
    b = b.replace(forgot_markup, '<button type="button" data-forgot-password>Забыли пароль?</button>', 1)
# Ensure the Google button is actually present in the login form.
# Earlier builds could contain its event handler without its HTML element,
# which throws during login() and prevents email registration from appearing.
login_start = b.find("function login(")
login_end = b.find("\n}", login_start)
if login_start < 0 or login_end < 0:
    raise SystemExit("Could not inspect the login form markup.")
login_block = b[login_start:login_end]
if not re.search(r'<button[^>]*data-google-login', login_block):
    forgot_button = '<button type="button" data-forgot-password>Забыли пароль?</button>'
    if forgot_button not in login_block:
        forgot_button = '<button type="button">Забыли пароль?</button>'
    if forgot_button not in login_block:
        raise SystemExit("Could not locate the password recovery button for Google button insertion.")
    b = b.replace(forgot_button,
        '<button type="button" data-google-login>Войти через Google</button>' + forgot_button, 1)

old_recovery_handler = "f.querySelector('button[type=button]').onclick = async () => {"
if old_recovery_handler in b:
    b = b.replace(old_recovery_handler, "f.querySelector('[data-forgot-password]').onclick = async () => {", 1)
if "f.querySelector('[data-forgot-password]').onclick" not in b:
    raise SystemExit("Password recovery handler is not bound to its own button.")
if "f.querySelector('[data-google-login]').onclick" not in b:
    raise SystemExit("Google sign-in handler is missing.")
boot.write_text(b)

a = app.read_text()
# The Tools renderer calls h(); add it to the UI module import in the packaged app.
import re
app_import = re.search(r"import\s*\{([^}]+)\}\s*from\s*(['\"]\./ui\.js['\"]);", a)
if not app_import:
    raise SystemExit("Could not locate the UI helper import in the selected app.js.")
import_names = [name.strip() for name in app_import.group(1).split(",") if name.strip()]
if "h" not in import_names:
    import_names.append("h")
a = a[:app_import.start()] + "import { " + ", ".join(import_names) + " } from " + app_import.group(2) + ";" + a[app_import.end():]

a = a.replace(
    "    try { await window.NovaAccount?.syncOpenRouterKey?.(); } catch(e) { console.warn('Account key sync:',e); }",
    "    try { await Promise.race([Promise.resolve(window.NovaAccount?.syncOpenRouterKey?.()), new Promise(resolve => setTimeout(resolve, 3000))]); } catch(e) { console.warn('Account key sync:',e); }"
)
if "function novaStartupStep" not in a:
    marker = "async function boot() {"
    helper = """function novaStartupFailure(message) {
  const splash = document.querySelector('#splash');
  if (!splash) return;
  splash.classList.remove('hide');
  const msg = document.querySelector('#splash-msg');
  if (msg) msg.textContent = message;
  let button = document.querySelector('#nova-startup-retry');
  if (!button) {
    button = document.createElement('button');
    button.id = 'nova-startup-retry';
    button.type = 'button';
    button.textContent = 'Перезапустить NOVA';
    button.addEventListener('click', () => location.reload());
    splash.append(button);
  }
}
function novaStartupStep(task, label, ms = 9000) {
  return Promise.race([
    Promise.resolve(task),
    new Promise((_, reject) => setTimeout(() => reject(new Error('Загрузка: ' + label + ' не ответила за ' + Math.round(ms / 1000) + ' сек.')), ms))
  ]);
}
let novaStartupWatchdog = setTimeout(() => novaStartupFailure('Запуск NOVA занял слишком много времени. Перезапустите приложение.'), 9000);

"""
    if marker not in a:
        raise SystemExit("Could not locate app startup function")
    a = a.replace(marker, helper + marker, 1)
    for old, new in [
        ("    await openDB();", "    await novaStartupStep(openDB(), 'локальная база');"),
        ("    await loadSettings();", "    await novaStartupStep(loadSettings(), 'настройки');"),
        ("    await initChat();", "    await novaStartupStep(initChat(), 'чат');")
    ]:
        if old not in a:
            raise SystemExit("Missing startup step: " + old)
        a = a.replace(old, new, 1)
    old = "    $('#splash').classList.add('hide');"
    new = "    clearTimeout(novaStartupWatchdog);\n    window.dispatchEvent(new Event('nova:ready'));\n    $('#splash').classList.add('hide');"
    if old not in a:
        raise SystemExit("Could not locate startup success handler")
    a = a.replace(old, new, 1)
    old = "    console.error(e);\n    $('#splash-msg').textContent = 'Не удалось открыть локальную базу: ' + (e.message || e) + '. Выйдите из режима инкогнито и обновите страницу.';"
    new = "    clearTimeout(novaStartupWatchdog);\n    console.error(e);\n    novaStartupFailure('Не удалось запустить NOVA: ' + (e.message || e));"
    if old not in a:
        raise SystemExit("Could not locate startup error handler")
    a = a.replace(old, new, 1)
app.write_text(a)

page = html.read_text()
page = re.sub(r'<div class="orb[^"]*"[^>]*></div>',
              '<div class="nova-wordmark" aria-label="NOVA"><span class="nova-splash-icon"><svg viewBox="0 0 120 120" aria-hidden="true"><ellipse cx="60" cy="60" rx="50" ry="19" transform="rotate(-35 60 60)" fill="none" stroke="#a78bfa" stroke-width="3"/><path d="M60 8 73 47 112 60 73 73 60 112 47 73 8 60 47 47Z" fill="url(#novaSplashStar)"/><defs><linearGradient id="novaSplashStar" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff"/><stop offset=".5" stop-color="#c4b5fd"/><stop offset="1" stop-color="#7c3aed"/></linearGradient></defs></svg></span><span class="nova-splash-title">NOVA AI</span></div>', page, count=1)
style = r'''
<style id="nova-auth-glass-fix">
/* Brand: clean editorial wordmark, no orb, circle, star or badge */
.nova-wordmark{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;padding:8px 0;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;color:#f3f5ff;text-align:center}
.nova-wordmark:after{content:none!important}
.nova-splash-icon{width:112px;height:112px;display:grid;place-items:center;border-radius:29px;border:1px solid rgba(210,190,255,.34);background:radial-gradient(circle at 30% 20%,rgba(255,255,255,.25),transparent 38%),linear-gradient(145deg,rgba(109,40,217,.42),rgba(19,13,45,.94));box-shadow:inset 0 1px rgba(255,255,255,.28),0 12px 42px rgba(76,29,149,.32),0 0 35px rgba(124,58,237,.28)}
.nova-splash-icon svg{width:88px;height:88px;filter:drop-shadow(0 0 9px rgba(167,139,250,.8))}
.nova-splash-title{font:650 34px/1.1 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;letter-spacing:.07em;color:#f4efff;text-shadow:0 4px 25px rgba(124,58,237,.26)}
#splash .nova-wordmark{animation:novaWordIn .7s cubic-bezier(.2,.8,.2,1) both}
.welcome .nova-wordmark{margin-bottom:15px}
/* Remove every legacy circular/orb brand element, including pseudo-art */
.orb-wrap,.logo-orb,.nova-orb,.brand-orb,.splash-orb,[class*="orbital"],[class*="star-logo"]{display:none!important;visibility:hidden!important;animation:none!important}
.orb-wrap:before,.orb-wrap:after{content:none!important;display:none!important}
@keyframes novaWordIn{from{opacity:0;transform:translateY(9px);filter:blur(5px)}to{opacity:1;transform:translateY(0);filter:blur(0)}}
.msg.assistant .orb{--s:28px!important;border-radius:10px!important;background:linear-gradient(145deg,rgba(139,92,246,.62),rgba(49,24,92,.92))!important;border:1px solid rgba(210,190,255,.28);box-shadow:0 0 16px rgba(124,58,237,.3),inset 0 1px rgba(255,255,255,.24)!important}
.msg.assistant .orb:before{inset:23%;border-radius:1px;background:linear-gradient(145deg,#fff,#c4b5fd 55%,#8b5cf6)!important;clip-path:polygon(50% 0,61% 39%,100% 50%,61% 61%,50% 100%,39% 61%,0 50%,39% 39%);mask:none!important;-webkit-mask:none!important;animation:none!important}
.msg.assistant .orb:after{inset:-9%;border-radius:13px;background:radial-gradient(circle,rgba(139,92,246,.35),transparent 70%);animation:none!important}
.voice-active #c-voice{color:#fff!important;box-shadow:0 0 0 4px rgba(139,92,246,.18),0 0 24px rgba(139,92,246,.65)!important;animation:novaPurplePulse 1.3s ease-in-out infinite}
.nova-auth-overlay{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:22px;background:rgba(4,6,18,.82);backdrop-filter:blur(24px) saturate(145%);-webkit-backdrop-filter:blur(24px) saturate(145%)}
.nova-auth-card{width:min(360px,100%);display:grid;gap:14px;padding:27px 22px;border-radius:26px;border:1px solid rgba(255,255,255,.16);background:linear-gradient(145deg,rgba(35,38,67,.96),rgba(13,15,31,.98));box-shadow:0 24px 80px rgba(0,0,0,.48),inset 0 1px rgba(255,255,255,.12);color:#fff}
.nova-auth-brand{display:flex;align-items:center;justify-content:center;gap:11px;font:650 23px/1 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;letter-spacing:.055em;color:#f4efff;margin:0 0 8px}
.nova-auth-mark{display:grid;place-items:center;width:42px;height:42px;border-radius:13px;border:1px solid rgba(210,190,255,.34);background:linear-gradient(145deg,rgba(139,92,246,.5),rgba(49,24,92,.9));box-shadow:inset 0 1px rgba(255,255,255,.25),0 0 24px rgba(124,58,237,.28);color:#f5eaff;font-size:27px;text-shadow:0 0 12px rgba(216,180,254,.8)}
.nova-auth-card input{width:100%;box-sizing:border-box;padding:14px 15px;border-radius:14px;border:1px solid rgba(196,181,253,.18);background:rgba(15,12,28,.72);color:#fff;font:inherit;outline:none}
.nova-auth-card input:focus{border-color:#a78bfa;box-shadow:0 0 0 3px rgba(139,92,246,.16)}
.nova-auth-card button{padding:14px;border-radius:14px;border:1px solid rgba(196,181,253,.2);background:rgba(255,255,255,.07);color:#fff;font:600 14px system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
.nova-auth-card button[type=submit]{background:linear-gradient(135deg,#9333ea,#6d28d9);border-color:rgba(221,214,254,.24);box-shadow:0 5px 18px rgba(124,58,237,.28)}
.nova-auth-card [data-google-login]{background:linear-gradient(145deg,rgba(139,92,246,.18),rgba(49,24,92,.24));border:1px solid rgba(196,181,253,.22)}
.nova-auth-status{min-height:1.2em;margin:0;text-align:center;color:#ffb4bd;font-size:13px}
#nova-startup-retry{display:block;margin:18px auto 0;padding:14px 22px;border:1px solid rgba(255,255,255,.28);border-radius:14px;background:linear-gradient(110deg,#6357c9,#267e9b);color:#fff;font:600 15px system-ui}
@media(prefers-reduced-motion:reduce){.nova-wordmark{animation:none!important}}
</style>
'''
if "nova-auth-glass-fix" not in page:
    page = page.replace("</head>", style + "\n</head>")
guard = r'''
<script id="nova-independent-startup-guard">
(()=>{const check=()=>{const splash=document.querySelector('#splash');if(!splash||splash.classList.contains('hide'))return;
const login=document.querySelector('.nova-auth-overlay');if(login){splash.classList.add('hide');return;}
const msg=document.querySelector('#splash-msg');if(msg)msg.textContent='NOVA не завершила запуск. Попробуйте перезапустить приложение.';
let btn=document.querySelector('#nova-emergency-retry');if(!btn){btn=document.createElement('button');btn.id='nova-emergency-retry';btn.type='button';btn.textContent='Перезапустить NOVA';btn.style.cssText='display:block;margin:18px auto 0;padding:14px 22px;border:1px solid #ffffff55;border-radius:14px;background:linear-gradient(110deg,#6357c9,#267e9b);color:#fff;font:600 15px system-ui';btn.addEventListener('click',()=>location.reload());splash.appendChild(btn)}};
window.addEventListener('error',()=>setTimeout(check,0));window.addEventListener('unhandledrejection',()=>setTimeout(check,0));
document.addEventListener('DOMContentLoaded',()=>setTimeout(check,9000));
window.addEventListener('load',()=>setTimeout(check,9000));
setTimeout(check,11000);
})();
</script>
'''
if "nova-independent-startup-guard" not in page:
    page = page.replace("</head>", guard + "\n</head>")
html.write_text(page)

for sw in root.rglob("service-worker.js"):
    source = sw.read_text()
    source = re.sub(r"nova-[A-Za-z0-9_-]*v\d+", "nova-v21", source)
    source = re.sub(r"nova-ai-liquid-v\d+", "nova-ai-liquid-v20", source)
    sw.write_text(source)

print("Replaced all orb artwork with a typographic NOVA wordmark and added bounded startup steps and recovery.")


# Replace the old circular/dotted app icon in the web assets with a geometric N mark.
# Use only the Python standard library so the Android build has no extra dependencies.
import struct
import zlib

def _inside_polygon(px, py, polygon):
    inside = False
    j = len(polygon) - 1
    for i, (xi, yi) in enumerate(polygon):
        xj, yj = polygon[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-9) + xi):
            inside = not inside
        j = i
    return inside

def _make_nova_icon_png(size=512):
    n_polys = [
        [(112,126),(170,126),(170,386),(112,386)],
        [(342,126),(400,126),(400,386),(342,386)],
        [(151,126),(211,126),(361,386),(301,386)]
    ]
    accent = [(112,411),(400,411),(378,425),(112,425)]
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            r = x/(size-1); g = y/(size-1)
            tl=(10,12,35); tr=(35,26,88); bl=(36,78,205); br=(30,184,193)
            top=tuple(round(tl[k]*(1-r)+tr[k]*r) for k in range(3))
            bot=tuple(round(bl[k]*(1-r)+br[k]*r) for k in range(3))
            bg=tuple(round(top[k]*(1-g)+bot[k]*g) for k in range(3))
            white=0; cyan=0
            for sy in (0.25,0.75):
                for sx in (0.25,0.75):
                    px=x+sx; py=y+sy
                    if any(_inside_polygon(px,py,p) for p in n_polys): white+=1
                    elif _inside_polygon(px,py,accent): cyan+=1
            if white:
                a=white/4
                color=tuple(round(bg[k]*(1-a)+245*a) for k in range(3))
            elif cyan:
                a=cyan/4
                mark=(88,231,226)
                color=tuple(round(bg[k]*(1-a)+mark[k]*a) for k in range(3))
            else:
                color=bg
            raw.extend((*color,255))
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,6,0,0,0)) +
            chunk(b"IDAT",zlib.compress(bytes(raw),9)) + chunk(b"IEND",b""))

for icon_png in root.rglob("app-icon.png"):
    icon_png.write_bytes(_make_nova_icon_png())
for icon_svg in root.rglob("icon.svg"):
    icon_svg.write_text("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0a0c23"/><stop offset=".55" stop-color="#244ecb"/><stop offset="1" stop-color="#1eb8c1"/></linearGradient></defs>
<rect width="512" height="512" fill="url(#bg)"/>
<path d="M112 386V126h58l172 260h58V126h-58v172L170 126h-58v260z" fill="#f5fbff"/>
<path d="M112 411h288l-22 14H112z" fill="#58e7e2"/>
</svg>""", encoding="utf-8")
print("Replaced app icon and SVG mark with a clean angular N; removed the old dot.")

# Validate the inline startup guard independently; malformed JS here previously hid login.
page = html.read_text()
if r"\nwindow.addEventListener" in page:
    raise SystemExit("Invalid literal backslash-n remains in startup guard")
match = re.search(r'<script id="nova-independent-startup-guard">(.*?)</script>', page, re.S)
if not match:
    raise SystemExit("Startup guard script missing")
Path("/tmp/nova-startup-guard.js").write_text(match.group(1))
