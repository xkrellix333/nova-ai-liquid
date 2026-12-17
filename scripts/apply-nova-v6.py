from pathlib import Path
import re
root=Path("source")
html=next(root.rglob("index.html")); page=html.read_text(encoding="utf-8")
boot=next(root.rglob("boot.js")); b=boot.read_text(encoding="utf-8")
b=re.sub(r'<button[^>]*data-google-login[^>]*>.*?</button>\\s*','',b,flags=re.S)
b=re.sub(r"\\s*f\\.querySelector\\('\\[data-google-login\\]'\\)\\.onclick\\s*=\\s*\\(\\)\\s*=>\\s*\\{.*?\\n\\s*\\};",'',b,flags=re.S)
boot.write_text(b,encoding="utf-8")
css=r"""
<style id="nova-v6-complete-redesign">
:root{color-scheme:dark;--nv-line:rgba(205,179,255,.17);--nv-muted:#aaa0bd}
html,body{background:#090612!important;color:#f8f4ff!important}
body{background-image:radial-gradient(ellipse 85% 34% at 50% -8%,rgba(107,49,190,.35),transparent 72%),radial-gradient(ellipse 70% 38% at 100% 70%,rgba(85,40,150,.2),transparent 75%),linear-gradient(155deg,#0d0818,#080611 65%,#10091c)!important;background-attachment:fixed!important}
body:before{content:"";position:fixed;z-index:-1;inset:0;pointer-events:none;opacity:.45;background:radial-gradient(ellipse 62% 17% at 8% 28%,transparent 55%,rgba(160,105,255,.14) 57%,transparent 60%),radial-gradient(ellipse 65% 18% at 96% 73%,transparent 55%,rgba(119,75,220,.13) 57%,transparent 60%);filter:blur(12px)}
.nova-topbar,.topbar,header{background:rgba(12,8,22,.82)!important;border-color:var(--nv-line)!important;backdrop-filter:blur(20px)!important}
.nova-topbar .connect-pill,.nova-topbar #new-btn,#new-btn,.connect-pill,[data-google-login]{display:none!important}
.nova-topbar{display:flex!important;align-items:center!important;gap:10px!important}.nova-brand{margin-right:auto!important}
.nova-brand-icon{border-radius:50%!important;background:radial-gradient(circle at 35% 25%,#fff,#c7a7ff 24%,#7137d8 68%,#29104f)!important;box-shadow:0 0 18px #9b64ff99!important}
.card,.settings-card,.settings-api,.settings-group,.bubble,.cbox,.search,.modal,.drawer-panel,.liquid-glass{background:linear-gradient(145deg,rgba(55,39,82,.65),rgba(20,15,34,.78))!important;border:1px solid var(--nv-line)!important;box-shadow:inset 0 1px #ffffff1b,0 12px 32px #0004!important;backdrop-filter:blur(20px) saturate(140%)!important}
.msg.assistant .bubble{border-radius:20px!important;background:linear-gradient(145deg,rgba(46,34,70,.88),rgba(24,18,38,.88))!important}
.msg.user .bubble{border-radius:20px!important;background:linear-gradient(135deg,rgba(111,65,184,.48),rgba(58,36,91,.72))!important}
#c-input{border:0!important;outline:0!important;box-shadow:none!important;background:transparent!important;border-radius:0!important}
#c-input-wrap,#composer,.composer,.input-wrap,.chat-input-wrap,.cbox{border:1px solid var(--nv-line)!important;border-radius:22px!important;background:linear-gradient(145deg,rgba(39,29,60,.88),rgba(17,13,29,.94))!important}
#c-input-wrap input,#c-input-wrap textarea,#composer input,#composer textarea,.composer input,.composer textarea{border:0!important;box-shadow:none!important;background:transparent!important}
#drawer,.drawer,.sidebar{background:linear-gradient(160deg,rgba(31,21,51,.97),rgba(9,7,17,.99))!important}
#drawer input,#drawer .search input,#drawer .search-field{border:0!important;box-shadow:none!important;background:transparent!important}
#drawer svg.i,#drawer .i{width:20px!important;height:20px!important;min-width:20px!important;stroke-width:1.8!important}
.nova-bottom-nav{padding:6px!important;min-height:62px!important;margin:7px 12px calc(9px + env(safe-area-inset-bottom))!important}
.nova-bottom-nav [data-go]{background:transparent!important;border-color:transparent!important;box-shadow:none!important}
.nova-bottom-nav [data-go].active{background:transparent!important;color:#d8c0ff!important;box-shadow:none!important}
.nova-bottom-nav [data-go].active .i{filter:drop-shadow(0 0 7px #a66cff)}
.msg{animation:none!important;filter:none!important;will-change:auto!important}
button,.btn,.icon-btn,.nav-item,.nova-bottom-nav [data-go]{transition:background-color .16s ease,color .16s ease,border-color .16s ease,opacity .16s ease!important}
*{scroll-behavior:auto!important}
.nova-welcome{max-width:560px;margin:clamp(30px,10vh,100px) auto 22px;padding:25px 22px;text-align:center;border:1px solid var(--nv-line);border-radius:26px;background:linear-gradient(145deg,rgba(57,39,86,.7),rgba(20,14,34,.78));box-shadow:inset 0 1px #ffffff1b,0 16px 42px #0004}
.nova-welcome-mark{width:58px;height:58px;margin:0 auto 14px;display:grid;place-items:center;border-radius:20px;background:radial-gradient(circle at 35% 25%,#fff,#c7a7ff 25%,#743bd8 72%);box-shadow:0 0 26px #9259e877;font-size:29px}
.nova-welcome h2{margin:0;font-size:21px}.nova-welcome p{margin:7px 0 0;color:var(--nv-muted);font-size:13px}
.nova-feature-chips{display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin:0 auto 12px}
.nova-feature-chips button{padding:9px 13px;border-radius:999px;border:1px solid var(--nv-line);background:rgba(48,34,72,.62);color:#e9ddff;font-size:12px}
.nova-assistant-actions{display:flex;gap:8px;margin:10px 0 0 42px}
.nova-assistant-actions button{width:34px;height:32px;border-radius:11px;border:1px solid var(--nv-line);background:rgba(255,255,255,.045);color:#d6c7ed}
.nova-assistant-star{width:30px;height:30px;flex:none;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 35% 25%,#fff,#c8a8ff 25%,#733bd8 72%);box-shadow:0 0 15px #9560e866;color:#fff}
.nova-voice-overlay{position:fixed;inset:0;z-index:9999;display:none;flex-direction:column;align-items:center;justify-content:center;gap:20px;background:radial-gradient(ellipse at 50% 42%,rgba(100,52,166,.55),rgba(8,6,17,.97) 65%);backdrop-filter:blur(22px)}
body.voice-active .nova-voice-overlay{display:flex}.nova-voice-overlay .nv-mic{width:112px;height:112px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 35% 25%,#fff,#c9a8ff 20%,#783bd7 70%);box-shadow:0 0 28px #a36bff99,0 0 85px #783bd755;font-size:39px}
.nova-voice-overlay .nv-wave{display:flex;align-items:center;gap:5px;height:42px}.nova-voice-overlay .nv-wave i{display:block;width:4px;border-radius:8px;background:#c6a6ff;height:12px}
.nova-voice-overlay .nv-close{position:absolute;top:calc(20px + env(safe-area-inset-top));right:20px;width:40px;height:40px;border-radius:50%;font-size:22px}
</style>
"""
if 'id="nova-v6-complete-redesign"' not in page: page=page.replace("</head>",css+"\n</head>")
js=r"""
<script id="nova-v6-enhancements">
(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],txt=e=>(e?.textContent||'').trim().toLowerCase();
function run(){
const drawer=$('#drawer');
if(drawer) $$('a,button,[role="button"],.drawer-item,.menu-item',drawer).forEach(e=>{const t=txt(e);if(/удал[её]нно|плагины|скоро/.test(t)||/^\s*(\+ чат|p|~)\s*$/i.test(e.textContent||''))e.remove();});
$('[data-google-login],.nova-topbar .connect-pill').forEach(e=>e.remove()); // Keep #new-btn in the DOM: bindNav() attaches its listener even when CSS hides it.
const sc=$('#c-scroll')||$('.chat-messages')||$('#messages');
if(sc&&!sc.querySelector('.msg')&&!sc.querySelector('.nova-welcome')){const w=document.createElement('section');w.className='nova-welcome';w.innerHTML='<div class="nova-welcome-mark">✦</div><h2>👋 Привет! Чем могу помочь сегодня?</h2><p>Я NOVA AI — твой умный помощник</p>';sc.append(w);}
const comp=$('#c-input-wrap')||$('#composer')||$('.composer')||$('.cbox');
if(comp&&!document.querySelector('.nova-feature-chips')){const ch=document.createElement('div');ch.className='nova-feature-chips';ch.innerHTML='<button type="button" data-nova-search>⌕ Поиск в интернете</button><button type="button" data-nova-image>✧ Генерация фото</button>';comp.parentNode.insertBefore(ch,comp);ch.querySelector('[data-nova-search]').onclick=()=>($('[data-search],#search-toggle,.search-toggle')||{}).click?.();ch.querySelector('[data-nova-image]').onclick=()=>($('[data-image],#image-toggle,.image-toggle')||{}).click?.();}
const inp=$('#c-input')||$('textarea[placeholder*="Спросить"]');if(inp)inp.placeholder='Написать сообщение...';
$$('.msg.assistant').forEach(m=>{const bubble=$('.bubble',m)||m;if(!m.querySelector('.nova-assistant-star')){const a=document.createElement('span');a.className='nova-assistant-star';a.textContent='✦';m.insertBefore(a,m.firstChild);}if(!m.querySelector('.nova-assistant-actions')){const a=document.createElement('div');a.className='nova-assistant-actions';a.innerHTML='<button aria-label="Копировать">▢</button><button aria-label="Нравится">👍</button><button aria-label="Не нравится">👎</button>';a.children[0].onclick=()=>navigator.clipboard?.writeText(bubble.innerText);a.children[1].onclick=()=>a.children[1].classList.toggle('selected');a.children[2].onclick=()=>a.children[2].classList.toggle('selected');m.append(a);}});
if(!$('.nova-voice-overlay')){const v=document.createElement('div');v.className='nova-voice-overlay';v.innerHTML='<button class="nv-close" aria-label="Закрыть">×</button><div class="nv-mic">🎙</div><h2>Слушаю...</h2><p>Говорите, я преобразую ваш голос в текст</p><div class="nv-wave">'+Array.from({length:25},(_,i)=>'<i style="height:'+(8+(i*17%28))+'px"></i>').join('')+'</div>';v.querySelector('.nv-close').onclick=()=>{window.NovaVoice?.stop?.();document.body.classList.remove('voice-active');};document.body.append(v);}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',run,{once:true});else run();
const mo=new MutationObserver(run);mo.observe(document.documentElement,{subtree:true,childList:true});setTimeout(()=>mo.disconnect(),10000);
})();
</script>
"""
if 'id="nova-v6-enhancements"' not in page: page=page.replace("</body>",js+"\n</body>")
html.write_text(page,encoding="utf-8")
for sw in root.rglob("service-worker.js"):
 s=sw.read_text(encoding="utf-8"); sw.write_text(re.sub(r"v\\d+","v18",s),encoding="utf-8")
print("NOVA v6 interface patch applied")



# NOVA v7 refinements: full-screen native wrapper, restrained rounded geometry,
# low-cost motion, real OpenRouter reasoning/search modes, and local auto-memory.
css7 = r"""
<style id="nova-v7-refined-fullscreen">
html,body{width:100%;height:100%;min-height:100%;margin:0!important;padding:0!important;overflow:hidden!important;background:#090711!important}
body{background:radial-gradient(ellipse 70% 40% at 50% -12%,rgba(111,61,191,.27),transparent 72%),linear-gradient(155deg,#0d0918,#080611 70%,#10091a)!important}
body:before,body:after{display:none!important}
#app{width:100%!important;height:100dvh!important;min-height:100dvh!important;margin:0!important;padding:0!important;max-width:none!important}
.nova-bottom-nav,#nova-reference-bottom-navigation,.bottom-nav{display:none!important}
.nova-topbar,.topbar,header{padding-left:max(14px,env(safe-area-inset-left))!important;padding-right:max(14px,env(safe-area-inset-right))!important;margin-left:0!important;border-left:0!important}
#app,.screen,main{border-left:0!important;outline:0!important}
#drawer{border-left:0!important;border-radius:0 18px 18px 0!important}
.card,.settings-card,.settings-api,.settings-group,.bubble,.cbox,.search,.modal,.drawer-panel,.liquid-glass{border-radius:14px!important;border:1px solid rgba(205,185,255,.16)!important;background:linear-gradient(145deg,rgba(49,39,70,.68),rgba(20,16,31,.82))!important;box-shadow:inset 0 1px rgba(255,255,255,.10),0 8px 24px rgba(0,0,0,.24)!important;backdrop-filter:blur(12px) saturate(125%)!important}
button,.btn,.icon-btn,.nav-item{border-radius:12px!important;transition:transform .38s cubic-bezier(.22,1,.36,1),background-color .32s ease,border-color .32s ease,box-shadow .32s ease!important}
button:active,.btn:active,.icon-btn:active{transform:scale(.965)!important}
#c-attach,#c-image{display:none!important}
#c-send,.send{width:42px!important;height:42px!important;min-width:42px!important;border-radius:12px!important;display:grid!important;place-items:center!important;background:linear-gradient(145deg,#b78aff,#773be0)!important;box-shadow:0 4px 16px rgba(128,75,224,.28),inset 0 1px rgba(255,255,255,.35)!important;align-self:center!important}
#c-input{border:0!important;outline:0!important;box-shadow:none!important;background:transparent!important}
.nova-feature-chips{justify-content:flex-start!important;gap:8px!important;padding:0 2px 9px!important}
.nova-feature-chips button{border-radius:11px!important;padding:8px 11px!important;background:rgba(47,36,68,.76)!important;border:1px solid rgba(205,185,255,.16)!important;color:#e7dcff!important}
.nova-feature-chips button[aria-pressed="true"]{background:rgba(126,79,198,.34)!important;border-color:rgba(190,155,255,.5)!important}
#drawer{transition:transform .46s cubic-bezier(.22,1,.36,1),opacity .36s ease!important;will-change:transform}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>
"""
if 'id="nova-v7-refined-fullscreen"' not in page:
    page = page.replace("</head>", css7 + "\n</head>")

js7 = r"""
<script id="nova-v7-modes-memory">
(()=>{
 const $=s=>document.querySelector(s);
 const read=()=>{try{return JSON.parse(localStorage.getItem('nova_auto_memory_v1')||'[]')}catch{return []}};
 const write=v=>{try{localStorage.setItem('nova_auto_memory_v1',JSON.stringify(v.slice(-15)))}catch{}};
 window.NOVA_MODES=window.NOVA_MODES||{search:false,reasoning:false};
 function setup(){
  const c=$('#c-input-wrap')||$('#composer')||$('.composer')||$('.cbox');
  if(c&&!$('.nova-v7-modes')){
   const row=document.createElement('div');row.className='nova-feature-chips nova-v7-modes';
   row.innerHTML='<button type="button" data-nova-mode="reasoning" aria-pressed="false">✧ Рассуждение</button><button type="button" data-nova-mode="search" aria-pressed="false">⌕ Поиск</button>';
   c.parentNode.insertBefore(row,c);
   row.addEventListener('click',e=>{const b=e.target.closest('[data-nova-mode]');if(!b)return;const k=b.dataset.novaMode;window.NOVA_MODES[k]=!window.NOVA_MODES[k];b.setAttribute('aria-pressed',String(window.NOVA_MODES[k]));});
  }
  const list=$('#c-list')||$('#c-scroll')||$('.chat-messages');
  if(list&&!list.dataset.novaMemoryObserver){
   list.dataset.novaMemoryObserver='1';
   const scan=()=>list.querySelectorAll('.msg.user .bubble').forEach(n=>{
    const t=(n.innerText||'').trim().replace(/\s+/g,' ');
    if(t.length<12||t.length>350||/(?:парол|api[- ]?ключ|токен|адрес|телефон|болею|диагноз|лекарств|мне \d+ лет|мой возраст)/i.test(t))return;
    const m=t.match(/(?:я предпочитаю|мне нравится|мне не нравится|я люблю|я не люблю|моя цель|мой проект|я учусь|я изучаю|для меня важно|запомни,?\s*что)\s+[^.!?\n]{3,150}/i);
    if(m){const a=read(),f=m[0].trim();if(!a.some(x=>x.toLowerCase()===f.toLowerCase())){a.push(f);write(a);}}
   });
   new MutationObserver(scan).observe(list,{childList:true,subtree:true});scan();
  }
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',setup,{once:true});else setup();
 new MutationObserver(setup).observe(document.documentElement,{childList:true,subtree:true});
})();
</script>
"""
if 'id="nova-v7-modes-memory"' not in page:
    page = page.replace("</body>", js7 + "\n</body>")
html.write_text(page, encoding="utf-8")

# Add local preference memories to the model's system prompt.
if "const novaAutoMemory" not in b:
    mem = """const novaAutoMemory = (() => { try { const items = JSON.parse(localStorage.getItem('nova_auto_memory_v1') || '[]'); return items.length ? ' Учитывай локально сохранённые предпочтения: ' + items.slice(-15).join('; ') : ''; } catch { return ''; } })();\n            """
    b = b.replace("const styleGuide = assistantStyle === 'concise'", mem + "const styleGuide = assistantStyle === 'concise'", 1)
    token = chr(36) + "{styleGuide}"
    b = b.replace(token + chr(96) + " },", token + chr(36) + "{novaAutoMemory}" + chr(96) + " },", 1)

old = "body: JSON.stringify({ model: 'openrouter/free', messages:"
new = "body: JSON.stringify({ model: 'openrouter/free', ...(window.NOVA_MODES?.reasoning ? { reasoning: { effort: 'high' } } : {}), ...(window.NOVA_MODES?.search ? { plugins: [{ id: 'web' }] } : {}), messages:"
if old not in b:
    raise SystemExit("OpenRouter request body not found")
b = b.replace(old, new, 1)
boot.write_text(b, encoding="utf-8")

# Hide Android's status/navigation bars for a true edge-to-edge app view.
native = Path("web-wrapper/app/src/main/java/com/xkrellix/nova/MainActivity.java")
if native.exists():
    n = native.read_text(encoding="utf-8")
    if "SYSTEM_UI_FLAG_IMMERSIVE_STICKY" not in n:
        n = n.replace("import android.os.Bundle;", "import android.os.Bundle;\nimport android.view.View;")
        marker = "  @Override public void onCreate(Bundle state) {"
        hook = """  private void enterImmersiveMode() {\n    getWindow().setStatusBarColor(android.graphics.Color.TRANSPARENT);\n    getWindow().setNavigationBarColor(android.graphics.Color.TRANSPARENT);\n    int flags = View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION;\n    getWindow().getDecorView().setSystemUiVisibility(flags);\n  }\n\n"""
        if marker not in n:
            raise SystemExit("MainActivity onCreate not found")
        n = n.replace(marker, hook + marker, 1)
        n = n.replace("    super.onCreate(state);", "    super.onCreate(state);\n    enterImmersiveMode();", 1)
        n = n.replace("  @Override public void onBackPressed() {", "  @Override public void onWindowFocusChanged(boolean hasFocus) { super.onWindowFocusChanged(hasFocus); if (hasFocus) enterImmersiveMode(); }\n\n  @Override public void onBackPressed() {", 1)
        native.write_text(n, encoding="utf-8")


# NOVA v8: true black canvas, compact navigation, restored attachments,
# relocated modes, a clearer star mark and a more useful settings presentation.
css8 = r"""
<style id="nova-v8-black-clean">
:root{color-scheme:dark;--nv-line:rgba(255,255,255,.10);--nv-muted:#92929b}
html,body,#app,main,.screen,#screen-chat,#c-scroll{background:#000!important}
body{background:#000!important;background-image:none!important}
body:before,body:after{display:none!important}
#menu-btn{display:none!important}
.topbar{background:#000!important;border:0!important;box-shadow:none!important}
.topbar .ttl{margin-left:14px!important}
.nova-bottom-nav,.bottom-nav{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;background:#080808!important;border-top:1px solid #242424!important;backdrop-filter:blur(18px)!important}
.bottom-nav [data-go="chat"],.bottom-nav [data-go="tools"]{display:none!important}
.bottom-nav [data-go="settings"]{display:flex!important}
.bottom-nav .nav-item{border-radius:12px!important;background:transparent!important;box-shadow:none!important}
.bottom-nav .nav-item.active{background:#191919!important;color:#fff!important}
#c-attach{display:grid!important;visibility:visible!important;opacity:1!important;pointer-events:auto!important}
#c-image{display:none!important}
#c-attach svg{width:21px!important;height:21px!important;stroke-width:1.8!important}
.composer .cbox,#c-input-wrap,#composer{background:#101010!important;border:1px solid #292929!important;border-radius:18px!important;box-shadow:none!important}
#c-input{background:transparent!important;color:#fff!important}
#c-send,.send:not(.stop){width:42px!important;height:42px!important;min-width:42px!important;border-radius:13px!important;background:#f4f4f5!important;color:#080808!important;box-shadow:none!important;display:grid!important;place-items:center!important}
#c-send svg{width:21px!important;height:21px!important;stroke:#080808!important;fill:none!important;stroke-width:2.2!important}
#c-send svg path{stroke:#080808!important}
.nova-v7-modes{order:-1!important;display:flex!important;justify-content:flex-start!important;gap:8px!important;padding:9px 14px 7px!important;margin:0!important;background:#000!important;border-bottom:1px solid #171717!important}
.nova-v7-modes button{background:#111!important;border:1px solid #292929!important;color:#cfcfcf!important;border-radius:10px!important;padding:7px 12px!important;font-size:12px!important}
.nova-v7-modes button[aria-pressed="true"]{background:#252525!important;border-color:#777!important;color:#fff!important}
#screen-chat{display:flex!important;flex-direction:column!important;min-height:0!important}
#screen-chat .c-scroll{flex:1 1 auto!important;min-height:0!important}
#screen-chat .composer{flex:none!important}
.orb,.d-head .orb,.welcome .orb{border-radius:13px!important;overflow:visible!important;background:linear-gradient(145deg,#333,#090909 68%)!important;border:1px solid #555!important;box-shadow:0 0 18px #ffffff12,inset 0 1px #ffffff33!important;position:relative!important}
.orb:before{content:""!important;position:absolute!important;inset:22%!important;background:#fff!important;clip-path:polygon(50% 0,61% 38%,100% 50%,61% 62%,50% 100%,39% 62%,0 50%,39% 38%)!important;filter:drop-shadow(0 0 5px #fff)!important;opacity:1!important;z-index:3!important}
.orb:after{display:none!important}
.d-head .orb{width:44px!important;height:44px!important}
.settings-card,.settings-group,#s-body>.card,#s-body>.row-card{background:#0d0d0d!important;border:1px solid #292929!important;border-radius:14px!important;box-shadow:none!important;padding:16px!important}
#s-body{gap:11px!important}
#s-body .sec{color:#a1a1aa!important;font-size:12px!important;letter-spacing:.08em!important;text-transform:uppercase!important;padding:12px 4px 2px!important}
#s-body .btn{border-radius:10px!important}
#s-body .in{background:#151515!important;border:1px solid #303030!important;border-radius:10px!important;color:#fff!important;padding:12px!important}
#s-body .sw{accent-color:#fff!important;width:42px!important;height:22px!important}
#s-body small{color:#999!important;line-height:1.45!important}
@media(prefers-reduced-motion:no-preference){
 .bottom-nav .nav-item,.nova-v7-modes button,#c-send,.composer .cbox{transition:transform .34s cubic-bezier(.2,.8,.2,1),background .28s ease,border-color .28s ease!important}
 .bottom-nav .nav-item:active,#c-send:active{transform:scale(.96)!important}
}
</style>
"""
if 'id="nova-v8-black-clean"' not in page:
    page = page.replace("</head>", css8 + "\n</head>")

# Replace bottom navigation markup while preserving delegated data-go routing.
nav8 = '''<nav class="bottom-nav nova-bottom-nav" aria-label="Основная навигация">
  <button class="nav-item" data-go="history"><svg class="i"><use href="#i-history"/></svg><span>История</span></button>
  <button class="nav-item" data-go="projects"><svg class="i"><use href="#i-folder"/></svg><span>Проекты</span></button>
  <button class="nav-item" data-go="memory"><svg class="i"><use href="#i-brain"/></svg><span>Память</span></button>
  <button class="nav-item" data-go="settings"><svg class="i"><use href="#i-settings"/></svg><span>Настройки</span></button>
</nav>'''
nav_start = page.find('<nav class="nova-bottom-nav"')
if nav_start < 0:
    nav_start = page.find('<nav class="bottom-nav"')
nav_end = page.find('</nav>', nav_start) + len('</nav>') if nav_start >= 0 else 0
nav_count = 1 if nav_start >= 0 and nav_end >= len('</nav>') else 0
if nav_count:
    page = page[:nav_start] + nav8 + page[nav_end:]
if nav_count != 1:
    raise SystemExit("Could not locate bottom navigation for v8 redesign")

js8 = r"""
<script id="nova-v8-clean-controls">
(()=> {
 const $=s=>document.querySelector(s);
 function apply(){
  // Keep menu button in the DOM because the app's startup code binds its click handler.
  const menu=$('#menu-btn'); if(menu) menu.setAttribute('aria-hidden','true');
  // Move reasoning/search controls out of the composer and into a dedicated strip below the header.
  const modes=$('.nova-v7-modes'), chat=$('#screen-chat'), scroll=$('#c-scroll');
  if(modes&&chat&&scroll&&modes.parentElement!==chat) chat.insertBefore(modes,scroll);
  // Restore a proper paperclip and a clear arrow send icon; keep the real file input and handlers intact.
  const clip=$('#c-attach');
  if(clip&&!clip.dataset.novaClip){clip.dataset.novaClip='1';clip.style.display='grid';clip.style.visibility='visible';clip.innerHTML='<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="m8 12.5 7.1-7.1a3.2 3.2 0 0 1 4.5 4.5l-8.8 8.8a5 5 0 0 1-7.1-7.1l8.5-8.5"/></svg>';}
  const send=$('#c-send');
  if(send&&!send.dataset.novaArrow){send.dataset.novaArrow='1';send.innerHTML='<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';}
  // Remove any redundant "Ещё" controls from the composer and navigation.
  document.querySelectorAll('button,a,[role="button"]').forEach(b=>{if((b.textContent||'').trim().toLowerCase()==='ещё'||(b.textContent||'').trim().toLowerCase()==='еще')b.remove();});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',apply,{once:true});else apply();
 new MutationObserver(apply).observe(document.documentElement,{childList:true,subtree:true});
 setTimeout(()=>{},0);
})();
</script>
"""
if 'id="nova-v8-clean-controls"' not in page:
    page = page.replace("</body>", js8 + "\n</body>")
html.write_text(page, encoding="utf-8")

# Add useful, persistent appearance controls to the existing settings screen.
settings_file = next(root.rglob("settings.js"))
st = settings_file.read_text(encoding="utf-8")
if "novaAppearanceSettings" not in st:
    st = st.replace(
        "export function renderSettings() {",
        """export function renderSettings() {
  const appearance = h('div', { class: 'card novaAppearanceSettings' },
    h('b', {}, 'Внешний вид'),
    h('small', {}, 'Чёрная тема включена постоянно. Можно настроить плотность интерфейса.'),
    h('div', { class: 'sec' }, 'Плотность сообщений'),
    h('div', { class: 'seg' },
      ...[['Компактно','compact'],['Обычно','normal'],['Свободно','spacious']].map(([label,value]) =>
        h('button', { class: 'btn' + ((cache.chatDensity || 'normal') === value ? ' on' : ''),
          onclick: async () => { await setSetting('chatDensity', value); document.body.dataset.chatDensity=value; renderSettings(); } }, label))),
    h('div', { class: 'sec' }, 'Поведение'),
    h('label', { class: 'row-card' }, h('span', { class: 'grow' }, h('b', {}, 'Показывать анимации'), h('small', {}, 'Плавные переходы интерфейса')),
      h('input', { type: 'checkbox', class: 'sw', checked: cache.animations !== false,
        onchange: async e => { await setSetting('animations', e.target.checked); document.body.classList.toggle('reduce', !e.target.checked); } }))
  );
  document.body.dataset.chatDensity = cache.chatDensity || 'normal';""",
        1
    )
    st = st.replace(
        "h('div', { class: 'card' }, h('b', {}, 'Размер текста'), seg),",
        "h('div', { class: 'card' }, h('b', {}, 'Размер текста'), seg),\n    appearance,",
        1
    )
    settings_file.write_text(st, encoding="utf-8")

# Add density presentation rules and invalidate the previous web cache.
density_css = r"""
<style id="nova-v8-density">
body[data-chat-density="compact"] .msg{margin-block:5px!important}
body[data-chat-density="compact"] .msg .bubble{padding:9px 12px!important}
body[data-chat-density="normal"] .msg{margin-block:9px!important}
body[data-chat-density="spacious"] .msg{margin-block:15px!important}
body[data-chat-density="spacious"] .msg .bubble{padding:16px 17px!important}
body.reduce *,body.reduce *:before,body.reduce *:after{animation:none!important;transition:none!important}
</style>
"""
if 'id="nova-v8-density"' not in page:
    page = page.replace("</head>", density_css + "\n</head>")
    html.write_text(page, encoding="utf-8")

for sw in root.rglob("service-worker.js"):
    s = sw.read_text(encoding="utf-8")
    s = re.sub(r"nova-ai-v\d+", "nova-ai-v20", s)
    s = re.sub(r"nova-ai-liquid-v\d+", "nova-ai-liquid-v20", s)
    sw.write_text(s, encoding="utf-8")
print("NOVA v8 black clean UI applied")
