from pathlib import Path
import re
root=Path("source")
boot=next(root.rglob("boot.js")); app=next(root.rglob("app.js")); html=next(root.rglob("index.html"))
b=boot.read_text()
auth_old="""  const r = await fetch(\`\${URL_}/auth/v1/\${path}\`, { method,
    headers: { apikey: KEY, 'Content-Type': 'application/json', ...(token && { Authorization: \`Bearer \${token}\` }) },
    body: body && JSON.stringify(body) });"""
auth_new="""  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 12000);
  let r;
  try {
    r = await fetch(\`\${URL_}/auth/v1/\${path}\`, { method,
      headers: { apikey: KEY, 'Content-Type': 'application/json', ...(token && { Authorization: \`Bearer \${token}\` }) },
      body: body && JSON.stringify(body), signal: controller.signal });
  } finally { clearTimeout(timeout); }"""
if auth_old not in b: raise SystemExit("Supabase auth fetch block not found")
b=b.replace(auth_old,auth_new,1)
# Preserve the original email/password form; Google is added by enhance-nova-account.py.
ss=b.find("function screen(html) {"); se=b.find("\nfunction login()",ss)
if ss<0 or se<0: raise SystemExit("screen() not found")
screen=r'''function screen(html) {
  const el=document.createElement('div'); el.className='nova-auth-overlay';
  el.innerHTML=\`<form class="nova-auth-card">\${html}<p role="status" class="nova-auth-status"></p></form>\`;
  document.body.append(el);
  return {el,f:el.querySelector('form'),say:t=>el.querySelector('[role=status]').textContent=t};
}'''
screen=screen.replace(r'\`','`').replace(r'\${html}','${html}')
b=b[:ss]+screen+b[se:]
legacy=b.find("\nconst out = document.createElement('button');")
if legacy>=0:
    shrink=b.find("\nasync function shrink(blob)",legacy)
    if shrink<0: raise SystemExit("logout legacy end missing")
    b=b[:legacy]+"\n"+b[shrink:]
boot.write_text(b)

a=app.read_text()
a=a.replace("    try { await window.NovaAccount?.syncOpenRouterKey?.(); } catch(e) { console.warn('Account key sync:',e); }",
            "    try { await Promise.race([Promise.resolve(window.NovaAccount?.syncOpenRouterKey?.()), new Promise(resolve => setTimeout(resolve, 3500))]); } catch(e) { console.warn('Account key sync:',e); }")
if "function showStartupFailure" not in a:
    marker="async function boot() {"
    helper=r'''function showStartupFailure(message) {
  const splash=$('#splash'); if(!splash)return;
  const msg=$('#splash-msg'); if(msg)msg.textContent=message;
  splash.classList.remove('hide');
  let retry=$('#nova-startup-retry');
  if(!retry){
    retry=document.createElement('button'); retry.id='nova-startup-retry';
    retry.textContent='Перезапустить NOVA';
    retry.style.cssText='margin-top:12px;padding:13px 20px;border-radius:16px;border:1px solid #ffffff35;background:rgba(255,255,255,.10);color:#fff;font:inherit';
    retry.onclick=()=>location.reload(); splash.append(retry);
  }
}
let novaStartupWatchdog=setTimeout(()=>showStartupFailure('Запуск занял слишком много времени. Проверьте соединение и нажмите «Перезапустить NOVA».'),15000);

'''
    if marker not in a: raise SystemExit("app boot marker missing")
    a=a.replace(marker,helper+marker,1)
    a=a.replace("    $('#splash').classList.add('hide');","    clearTimeout(novaStartupWatchdog);\n    $('#splash').classList.add('hide');",1)
    a=a.replace("    console.error(e);\n    $('#splash-msg').textContent = 'Не удалось открыть локальную базу: ' + (e.message || e) + '. Выйдите из режима инкогнито и обновите страницу.';","    clearTimeout(novaStartupWatchdog);\n    console.error(e);\n    showStartupFailure('Не удалось запустить NOVA: ' + (e.message || e) + '. Нажмите «Перезапустить NOVA».');",1)
app.write_text(a)

page=html.read_text()
style=r'''
<style id="nova-auth-glass-fix">
.nova-auth-overlay{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:22px;background:rgba(4,6,18,.78);backdrop-filter:blur(22px) saturate(145%);-webkit-backdrop-filter:blur(22px) saturate(145%)}
.nova-auth-card{width:min(360px,100%);display:grid;gap:15px;padding:28px 22px;border-radius:28px;border:1px solid rgba(255,255,255,.16);background:linear-gradient(145deg,rgba(35,38,67,.94),rgba(13,15,31,.96));box-shadow:0 24px 80px rgba(0,0,0,.48),inset 0 1px rgba(255,255,255,.12);color:#fff}
.nova-auth-status{min-height:1.2em;margin:0;text-align:center;color:#ffb4bd;font-size:13px}
.nova-google-button{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;padding:14px;border-radius:16px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.08);color:#fff;font-family:inherit;font-size:15px;font-weight:600;box-shadow:inset 0 1px rgba(255,255,255,.12)}
.nova-google-button:disabled{opacity:.65}
.nova-google-g{display:grid;place-items:center;width:25px;height:25px;border-radius:50%;background:#fff;color:#4285f4;font:bold 17px Arial,sans-serif}
.orb{width:76px!important;height:76px!important;aspect-ratio:1!important;border-radius:0!important;clip-path:polygon(0 0,28% 0,72% 68%,72% 0,100% 0,100% 100%,72% 100%,28% 32%,28% 100%,0 100%)!important;background:linear-gradient(135deg,#e0fbff 0%,#8b5cf6 48%,#38bdf8 100%)!important;border:0!important;box-shadow:none!important;filter:drop-shadow(0 8px 20px rgba(139,92,246,.42));animation:novaMarkFloat 4.5s ease-in-out infinite}
@keyframes novaMarkFloat{0%,100%{transform:translateY(0) skewY(0)}50%{transform:translateY(-4px) skewY(-1deg)}}
.orb:before,.orb:after{content:none!important;display:none!important}
@media(prefers-reduced-motion:reduce){.orb{animation:none!important}}
</style>
'''
if "nova-auth-glass-fix" not in page: page=page.replace("</head>",style+"\n</head>")
if "nova-independent-startup-guard" not in page: page=page.replace("</head>","\n<script id=\"nova-independent-startup-guard\">\n(()=>{let resolved=false;const ready=()=>{resolved=true};window.addEventListener('nova:ready',ready);document.addEventListener('DOMContentLoaded',()=>{setTimeout(()=>{if(resolved)return;const splash=document.querySelector('#splash');if(!splash||splash.classList.contains('hide'))return;const msg=document.querySelector('#splash-msg');if(msg)msg.textContent='NOVA не завершила запуск. Проверьте интернет и попробуйте перезапустить приложение.';let btn=document.querySelector('#nova-emergency-retry');if(!btn){btn=document.createElement('button');btn.id='nova-emergency-retry';btn.type='button';btn.textContent='Перезапустить NOVA';btn.style.cssText='display:block;margin:18px auto 0;padding:14px 22px;border:1px solid #ffffff55;border-radius:14px;background:linear-gradient(120deg,#6754d9,#2387a8);color:#fff;font:600 15px system-ui';btn.addEventListener('click',()=>location.reload());splash.appendChild(btn)}splash.classList.remove('hide')},12000)})})();\n</script>\n"+"\n</head>")
html.write_text(page)
for sw in root.rglob("service-worker.js"):
    source=sw.read_text()
    source=re.sub(r"const\s+V\s*=\s*['\"][^'\"]+['\"]", "const V = 'nova-v19'", source, count=1)
    sw.write_text(source)
print("NOVA angular N branding, independent startup recovery, bounded account sync and preserved password/Google login patched.")
