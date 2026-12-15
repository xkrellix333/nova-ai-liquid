from pathlib import Path
import re
root=Path("source")
boot=next(root.rglob("boot.js")); app=next(root.rglob("app.js")); html=next(root.rglob("index.html"))
b=boot.read_text()
start=b.find("function login() {"); end=b.find("\n// Переход по ссылке",start)
if start<0 or end<0: raise SystemExit("login() not found")
login=r'''function login() {
  return new Promise(done => {
    const { el, f, say } = screen(\`
      <div class="nova-auth-star" aria-hidden="true">✦</div>
      <h2 style="text-align:center;margin:0">Добро пожаловать в NOVA</h2>
      <p style="text-align:center;margin:0;color:#aeb3ce;font-size:13px">Войдите или зарегистрируйтесь через Google</p>
      <button type="button" data-google-login class="nova-google-button">
        <span class="nova-google-g">G</span><span>Продолжить с Google</span>
      </button>
      <small style="text-align:center;color:#858ba8;line-height:1.5">Выберите свой Google-аккаунт в открывшемся окне.</small>\`);
    const redirect='novaai://auth-callback';
    const query=encodeURIComponent('prompt=select_account');
    const url=URL_+'/auth/v1/authorize?provider=google&redirect_to='+encodeURIComponent(redirect)+'&query_params='+query;
    const button=f.querySelector('[data-google-login]');
    button.onclick=()=>{
      button.disabled=true;
      button.querySelector('span:last-child').textContent='Открываем Google…';
      if(window.NovaAuth?.open) window.NovaAuth.open(url); else location.href=url;
      setTimeout(()=>{if(document.body.contains(button)){button.disabled=false;button.querySelector('span:last-child').textContent='Продолжить с Google';}},8000);
    };
    f.addEventListener('submit',e=>e.preventDefault());
  });
}'''
login=login.replace(r'\`','`')
b=b[:start]+login+b[end:]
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
<style id="nova-star-auth-fix">
.nova-auth-overlay{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:22px;background:rgba(4,6,18,.78);backdrop-filter:blur(22px) saturate(145%);-webkit-backdrop-filter:blur(22px) saturate(145%)}
.nova-auth-card{width:min(360px,100%);display:grid;gap:15px;padding:28px 22px;border-radius:28px;border:1px solid rgba(255,255,255,.16);background:linear-gradient(145deg,rgba(35,38,67,.94),rgba(13,15,31,.96));box-shadow:0 24px 80px rgba(0,0,0,.48),inset 0 1px rgba(255,255,255,.12);color:#fff}
.nova-auth-status{min-height:1.2em;margin:0;text-align:center;color:#ffb4bd;font-size:13px}
.nova-auth-star{font-size:56px;line-height:1;text-align:center;color:#dffcff;text-shadow:0 0 12px #9eeeff,0 0 34px #8b5cf6;animation:novaAuthStar 3.4s ease-in-out infinite}
.nova-google-button{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;padding:15px;border-radius:17px;border:1px solid rgba(255,255,255,.2);background:linear-gradient(120deg,rgba(139,92,246,.34),rgba(34,211,238,.16));color:#fff;font-family:inherit;font-size:15px;font-weight:600;box-shadow:inset 0 1px rgba(255,255,255,.2),0 8px 24px rgba(0,0,0,.2)}
.nova-google-button:disabled{opacity:.65}
.nova-google-g{display:grid;place-items:center;width:25px;height:25px;border-radius:50%;background:#fff;color:#4285f4;font:bold 17px Arial,sans-serif}
@keyframes novaAuthStar{0%,100%{transform:scale(.94) rotate(-5deg)}50%{transform:scale(1.06) rotate(5deg)}}
.orb{position:relative!important;isolation:isolate;overflow:visible!important;border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important}
.orb::before{content:"";position:absolute;inset:10%;border-radius:0!important;background:linear-gradient(145deg,#fff 0%,#c9fbff 35%,#a78bfa 78%,#7c3aed 100%);clip-path:polygon(50% 0%,59% 40%,100% 50%,59% 60%,50% 100%,41% 60%,0 50%,41% 40%);filter:drop-shadow(0 0 7px rgba(165,243,252,.9)) drop-shadow(0 0 20px rgba(139,92,246,.65));animation:novaStarFloat 4.8s ease-in-out infinite}
.orb::after{content:"";position:absolute;inset:-25%;border:1px solid rgba(165,243,252,.25);border-radius:50%;background:radial-gradient(circle,rgba(139,92,246,.13),transparent 68%);pointer-events:none}
.orb.busy::before{animation:novaStarFloat 1.8s ease-in-out infinite}
@keyframes novaStarFloat{0%,100%{transform:scale(.93) rotate(-4deg)}50%{transform:scale(1.07) rotate(4deg)}}
@media(prefers-reduced-motion:reduce){.orb::before,.nova-auth-star{animation:none!important}}
</style>
'''
if "nova-star-auth-fix" not in page: page=page.replace("</head>",style+"\n</head>")
html.write_text(page)
for sw in root.rglob("service-worker.js"):
    sw.write_text(re.sub(r"const\s+V\s*=\s*['\"][^'\"]+['\"]","const V = 'nova-v17'",sw.read_text(),count=1))
print("NOVA startup guard, Google account chooser, star identity and auth dialog patched.")
