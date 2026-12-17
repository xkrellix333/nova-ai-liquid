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
