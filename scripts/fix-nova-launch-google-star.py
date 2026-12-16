from pathlib import Path
import re

root = Path("source")
boot = next(root.rglob("boot.js"))
app = next(root.rglob("app.js"))
html = next(root.rglob("index.html"))

b = boot.read_text()
start = b.find("function screen(html) {")
end = b.find("\nfunction login()", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate login screen function")
screen = """function screen(html) {
  const el = document.createElement('div');
  el.className = 'nova-auth-overlay';
  el.innerHTML = '<form class="nova-auth-card"><div class="nova-auth-brand">NOVA</div>' + html + '<p role="status" class="nova-auth-status"></p></form>';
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
boot.write_text(b)

a = app.read_text()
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
              '<div class="nova-wordmark" aria-label="NOVA">NOVA</div>', page)
style = r'''
<style id="nova-auth-glass-fix">
/* Brand: clean editorial wordmark, no orb, circle, star or badge */
.nova-wordmark{position:relative;display:inline-flex;align-items:center;justify-content:center;padding:8px 0 13px;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;font:900 30px/.95 system-ui,sans-serif;letter-spacing:.19em;text-indent:.19em;color:#f3f5ff;text-shadow:0 5px 28px rgba(104,132,255,.22)}
.nova-wordmark:after{content:"";position:absolute;left:3%;right:3%;bottom:0;height:3px;border-radius:0;background:linear-gradient(90deg,#8a78ff 0%,#55d7dc 55%,transparent 100%);transform:skewX(-28deg);transform-origin:left}
#splash .nova-wordmark{font-size:38px;padding:10px 0 17px;animation:novaWordIn .7s cubic-bezier(.2,.8,.2,1) both}
.welcome .nova-wordmark{font-size:32px;margin-bottom:15px}
/* Remove every legacy circular/orb brand element, including pseudo-art */
.orb,.orb-wrap,.logo-orb,.nova-orb,.brand-orb,.splash-orb,[class*="orbital"],[class*="star-logo"]{display:none!important;visibility:hidden!important;animation:none!important}
.orb:before,.orb:after,.orb-wrap:before,.orb-wrap:after{content:none!important;display:none!important}
@keyframes novaWordIn{from{opacity:0;transform:translateY(9px);filter:blur(5px)}to{opacity:1;transform:translateY(0);filter:blur(0)}}
.orb{display:none!important}
.nova-auth-overlay{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:22px;background:rgba(4,6,18,.82);backdrop-filter:blur(24px) saturate(145%);-webkit-backdrop-filter:blur(24px) saturate(145%)}
.nova-auth-card{width:min(360px,100%);display:grid;gap:14px;padding:27px 22px;border-radius:26px;border:1px solid rgba(255,255,255,.16);background:linear-gradient(145deg,rgba(35,38,67,.96),rgba(13,15,31,.98));box-shadow:0 24px 80px rgba(0,0,0,.48),inset 0 1px rgba(255,255,255,.12);color:#fff}
.nova-auth-brand{text-align:center;font:850 27px/1 system-ui;letter-spacing:.25em;text-indent:.25em;color:#dffaff;margin:0 0 7px}
.nova-auth-card input{width:100%;box-sizing:border-box;padding:14px 15px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.07);color:#fff;font:inherit;outline:none}
.nova-auth-card input:focus{border-color:#83dce8;box-shadow:0 0 0 3px rgba(83,205,220,.12)}
.nova-auth-card button{padding:14px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.08);color:#fff;font:600 14px system-ui}
.nova-auth-card button[type=submit]{background:linear-gradient(110deg,#6357c9,#267e9b);border-color:transparent}
.nova-auth-card [data-google-login]{background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.2)}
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
document.addEventListener('DOMContentLoaded',()=>setTimeout(check,9000));\nwindow.addEventListener('load',()=>setTimeout(check,9000));\nsetTimeout(check,11000);
})();
</script>
'''
if "nova-independent-startup-guard" not in page:
    page = page.replace("</head>", guard + "\n</head>")
html.write_text(page)

for sw in root.rglob("service-worker.js"):
    source = sw.read_text()
    source = re.sub(r"nova-[A-Za-z0-9_-]*v\d+", "nova-v20", source)
    source = re.sub(r"nova-ai-liquid-v\d+", "nova-ai-liquid-v20", source)
    sw.write_text(source)

print("Replaced all orb artwork with a typographic NOVA wordmark and added bounded startup steps and recovery.")
