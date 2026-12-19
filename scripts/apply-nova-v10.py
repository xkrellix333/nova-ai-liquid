from pathlib import Path
import re

root=Path("source")
html=next(root.rglob("index.html"))
boot=next(root.rglob("boot.js"))
page=html.read_text(encoding="utf-8")
b=boot.read_text(encoding="utf-8")

# Fix the runtime ReferenceError introduced by the previous provider patch.
if "const styleGuide=" not in b:
    anchor="const modeGuide=window.NOVA_MODES?.reasoning?"
    guide="""const assistantStyle=getSetting('assistantStyle')||'default';
            const styleGuide=assistantStyle==='concise'?'Отвечай кратко и по делу.':assistantStyle==='friendly'?'Отвечай дружелюбно и естественно.':'Отвечай ясно, спокойно и сбалансированно.';
            """
    if anchor not in b: raise SystemExit("NOVA v10: style guide insertion point not found")
    b=b.replace(anchor,guide+anchor,1)

# Give API errors useful, provider-specific explanations instead of a vague 403.
old="""if(!request.ok){const err=await request.json().catch(()=>({}));throw new Error(err.error?.message||err.message||provider+': '+request.status);}"""
new="""if(!request.ok){
              const err=await request.json().catch(()=>({}));
              const detail=err.error?.message||err.message||err.error?.code||'';
              if(request.status===401)throw new Error('401: API-ключ не принят провайдером. Проверь ключ и выбранный сервис.');
              if(request.status===403)throw new Error('403: провайдер запретил запрос. Проверь доступ ключа, баланс/лимиты и доступность модели «'+model+'». Ответ сервера: '+detail);
              if(request.status===404)throw new Error('404: модель или адрес API не найдены. Проверь название модели и адрес API.');
              if(request.status===429)throw new Error('429: превышен лимит запросов или закончилась квота. '+detail);
              throw new Error(detail||provider+': HTTP '+request.status);
            }"""
if old not in b: raise SystemExit("NOVA v10: API error handler anchor not found")
b=b.replace(old,new,1)
# Keep provider credentials separate; a DeepSeek key must never be reused for OpenRouter or Gemini.
b=b.replace("const apiKey=String(savedConfig.key||getSetting('openrouterKey')||'').trim();", "const apiKey=String(savedConfig.keys?.[provider]||(savedConfig.provider===provider?savedConfig.key:'')||(provider==='openrouter'?getSetting('openrouterKey'):'')||'').trim();", 1)
boot.write_text(b,encoding="utf-8")

css=r"""
<style id="nova-v10-chatgpt-layout">
:root{color-scheme:dark;--nv-bg:#000;--nv-surface:#101012;--nv-border:#29292e;--nv-text:#f5f5f7;--nv-muted:#92929b;--nv-accent:#a78bfa}
html,body,#app,main,.screen,#screen-chat,#c-scroll{background:#000!important;color:var(--nv-text)!important}
body{background:#000!important;background-image:none!important}
body:before,body:after{display:none!important}
.topbar{height:58px!important;padding:0 13px!important;background:#000!important;border:0!important;box-shadow:none!important}
.topbar .ttl{font-size:16px!important;font-weight:650!important;letter-spacing:-.2px!important}
#menu-btn,#new-btn{display:grid!important;visibility:visible!important;opacity:1!important;pointer-events:auto!important;position:relative!important;z-index:30!important;width:40px!important;height:40px!important;min-width:40px!important;border-radius:13px!important;background:#111113!important;border:1px solid #28282e!important;color:#f4f4f5!important;box-shadow:none!important}
#new-btn{margin-left:auto!important}
#menu-btn .i,#new-btn .i{width:19px!important;height:19px!important}
.nova-bottom-nav,.bottom-nav{display:none!important;visibility:hidden!important;pointer-events:none!important}
#drawer{z-index:1001!important;background:#09090b!important;border-right:1px solid #27272d!important;border-radius:0 20px 20px 0!important;box-shadow:22px 0 70px #000b!important;backdrop-filter:blur(24px)!important;padding:20px 14px!important}
#scrim{z-index:1000!important;background:#000b!important;backdrop-filter:blur(5px)!important}
#drawer .d-head .orb{display:none!important}
#drawer .d-head{padding:10px 8px 22px!important;border-bottom:1px solid #242429!important;margin-bottom:12px!important}
#drawer .d-head b{font-size:16px!important;letter-spacing:.2px!important}
#drawer #d-new{display:none!important}
#drawer [data-go="projects"],#drawer [data-go="tools"]{display:none!important}
#drawer .d-item{display:flex!important;align-items:center!important;min-height:46px!important;padding:0 12px!important;border:1px solid transparent!important;border-radius:12px!important;background:transparent!important;color:#dedee4!important;font-size:14px!important}
#drawer .d-item[data-nova-api-entry]{display:flex!important;order:-1!important;background:#19151f!important;border:1px solid #4b3b60!important;color:#e5d5ff!important;margin-bottom:5px!important}
#drawer [data-nova-hide="1"]{display:none!important}
#screen-chat{min-width:0!important;width:100%!important}
#c-scroll{padding:16px 16px 12px!important;min-width:0!important}
#c-welcome{max-width:560px!important;width:100%!important;margin:clamp(34px,10vh,100px) auto 28px!important;padding:0 4px!important;text-align:left!important}
#c-welcome .orb{display:none!important}
#c-welcome h1{font-size:clamp(26px,7vw,34px)!important;line-height:1.17!important;letter-spacing:-1.1px!important;font-weight:650!important;margin:0 0 10px!important;color:#f5f5f7!important}
#c-welcome p{font-size:14px!important;line-height:1.55!important;color:#9999a2!important;margin:0!important;max-width:360px!important}
.nova-v10-prompts{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:9px!important;margin-top:23px!important;max-width:500px!important}
.nova-v10-prompts button{min-height:62px!important;padding:11px 12px!important;text-align:left!important;white-space:normal!important;line-height:1.35!important;border-radius:14px!important;background:#101012!important;border:1px solid #25252b!important;color:#d8d8df!important;font-size:12px!important;font-weight:500!important}
.nova-v10-prompts button:active{background:#1a1720!important;border-color:#57446f!important}
.composer{padding:8px 12px calc(10px + env(safe-area-inset-bottom))!important;background:#000!important}
.cbox,#c-input-wrap,#composer{background:#111113!important;border:1px solid #303036!important;border-radius:21px!important;box-shadow:0 8px 28px #0008!important;padding:11px 11px 9px!important}
#c-input{display:block!important;width:100%!important;min-height:42px!important;max-height:150px!important;padding:2px 3px 9px!important;color:#f5f5f7!important;background:transparent!important;border:0!important;outline:0!important;box-shadow:none!important;font-size:15px!important;line-height:1.45!important;overflow-wrap:anywhere!important}
#c-input::placeholder{color:#777780!important}
.crow{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:8px!important}
.ctools{display:flex!important;align-items:center!important;justify-content:flex-start!important;gap:7px!important;min-width:0!important}
#c-image{display:none!important;visibility:hidden!important;pointer-events:none!important}
#c-attach{display:grid!important;visibility:visible!important;opacity:1!important;pointer-events:auto!important;place-items:center!important;width:38px!important;height:38px!important;min-width:38px!important;border-radius:12px!important;background:#202024!important;border:1px solid #34343b!important;color:#eee!important}
#c-attach .i{width:20px!important;height:20px!important}
#c-voice{display:grid!important;place-items:center!important;width:38px!important;height:38px!important;min-width:38px!important;border-radius:12px!important;background:transparent!important;border:1px solid #34343b!important;color:#c5c5ce!important}
#c-send,#c-stop{display:grid!important;place-items:center!important;width:39px!important;height:39px!important;min-width:39px!important;border-radius:13px!important;background:#f4f4f5!important;border:0!important;color:#09090b!important;box-shadow:none!important}
#c-send svg,#c-stop svg{width:20px!important;height:20px!important;stroke:#09090b!important}
.nova-v7-modes{display:flex!important;align-items:center!important;gap:6px!important;margin:0 0 8px!important;padding:0!important;background:transparent!important;border:0!important}
.nova-v7-modes button{min-height:30px!important;padding:0 9px!important;border-radius:10px!important;background:#1a1a1e!important;border:1px solid #303037!important;color:#c6c6cf!important;font-size:11px!important}
.nova-v7-modes button[aria-pressed="true"]{background:#282132!important;border-color:#66527f!important;color:#e8d9ff!important}
.msg,.msg .bubble,.msg .md{min-width:0!important;max-width:100%!important}
.msg .bubble,.msg .md,.msg p,.msg li{overflow-wrap:anywhere!important;word-break:break-word!important}
.msg pre,.msg code{max-width:100%!important;white-space:pre-wrap!important;overflow-wrap:anywhere!important}
.msg table{display:block!important;max-width:100%!important;overflow-x:auto!important}
.nova-api-card{background:#101012!important;border:1px solid #29292f!important;border-radius:16px!important}
.nova-api-card .nova-api-actions{display:flex!important;gap:8px!important;flex-wrap:wrap!important}
.nova-api-card #nova-api-test{background:#18151f!important;border:1px solid #514064!important;color:#e5d5ff!important}
button,.btn,.icon-btn{transition:background-color .2s ease,border-color .2s ease,transform .2s ease!important}
button:active,.btn:active,.icon-btn:active{transform:scale(.97)!important}
@media(max-width:380px){#c-scroll{padding-left:12px!important;padding-right:12px!important}.nova-v10-prompts{gap:7px!important}.nova-v10-prompts button{padding:9px!important;font-size:11px!important}.ctools{gap:5px!important}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
</style>
"""
if 'id="nova-v10-chatgpt-layout"' not in page:
    page=page.replace("</head>",css+"\n</head>")
# Store API keys per provider and restore the matching key when switching services.
page=page.replace("key:k||old.key||''}", "key:k||((old.provider===p)?old.key:'')||old.keys?.[p]||'',keys:{...(old.keys||{}),[p]:k||old.keys?.[p]||((old.provider===p)?old.key:'')||''}})")
page=page.replace("key.value='';});", "key.value=(read().keys?.[provider.value]||(read().provider===provider.value?read().key:''))||'';});")

js=r"""
<script id="nova-v10-clean-controls">
(()=> {
 const $=s=>document.querySelector(s);
 const read=()=>{try{return JSON.parse(localStorage.getItem('nova_api_config_v1')||'{}')}catch{return {}}};
 function hideDrawerItems(){
  const drawer=$('#drawer');if(!drawer)return;
  drawer.querySelectorAll('button,a,[role="button"]').forEach(el=>{
   const t=(el.textContent||'').trim().toLowerCase().replace(/\s+/g,' ');
   if(el.id==='d-new'||/^(изображение|image|проекты|projects|запланировано|scheduled|инструменты|tools|ещё|еще|more|\+ чат|чат \+|~)$/.test(t))el.dataset.novaHide='1';
  });
  let entry=drawer.querySelector('[data-nova-api-entry]');
  if(!entry){
   entry=document.createElement('button');entry.type='button';entry.className='d-item';entry.dataset.go='settings';entry.dataset.novaApiEntry='1';
   entry.innerHTML='<svg class="i"><use href="#i-settings"/></svg><span>API-ключи</span>';
   drawer.insertBefore(entry,drawer.children[1]||null);
  }
 }
 function replaceAttachWithPlus(){
  const attach=$('#c-attach');
  if(attach&&!attach.dataset.novaPlus){
   attach.dataset.novaPlus='1';attach.setAttribute('aria-label','Добавить вложение');
   attach.innerHTML='<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>';
  }
  const image=$('#c-image');if(image)image.style.display='none';
 }
 function prompts(){
  const welcome=$('#c-welcome');if(!welcome||welcome.querySelector('.nova-v10-prompts'))return;
  const p=document.createElement('div');p.className='nova-v10-prompts';
  p.innerHTML='<button type="button">✦ Объясни сложную тему</button><button type="button">✎ Помоги написать текст</button><button type="button">⌕ Найди нужную информацию</button><button type="button">⌘ Помоги с идеей</button>';
  p.querySelectorAll('button').forEach(btn=>btn.addEventListener('click',()=>{
   const input=$('#c-input');if(!input)return;
   input.value=btn.textContent.replace(/^[^А-Яа-яA-Za-z]+/,'').trim()+': ';
   input.dispatchEvent(new Event('input',{bubbles:true}));input.focus();
  }));
  welcome.append(p);
 }
 function addApiTest(){
  const card=$('.nova-api-card'),actions=card?.querySelector('.nova-api-actions');if(!actions||$('#nova-api-test'))return;
  const btn=document.createElement('button');btn.type='button';btn.id='nova-api-test';btn.textContent='Проверить подключение';
  actions.append(btn);
  btn.addEventListener('click',async()=>{
   const cfg=read(),status=$('#nova-api-status'),apiKey=cfg.keys?.[cfg.provider]||cfg.key;
   if(!apiKey||!cfg.baseUrl||!cfg.model){if(status)status.textContent='Сначала сохрани провайдера, модель и API-ключ.';return;}
   btn.disabled=true;btn.textContent='Проверяю…';
   try{
    const headers={'Authorization':'Bearer '+apiKey,'Content-Type':'application/json'};
    if(cfg.provider==='openrouter'){headers['HTTP-Referer']='https://github.com/xkrellix333/nova-ai-liquid';headers['X-Title']='NOVA AI';}
    const res=await fetch(cfg.baseUrl.replace(/\/+$/,'')+'/chat/completions',{method:'POST',headers,body:JSON.stringify({model:cfg.model,messages:[{role:'user',content:'Ответь одним словом: OK'}],max_tokens:8,stream:false})});
    const data=await res.json().catch(()=>({}));
    if(!res.ok){const msg=data.error?.message||data.message||'';if(status)status.textContent=res.status+' — '+(res.status===403?'Доступ запрещён: проверь права ключа, квоту и доступ к модели. ':res.status===401?'Ключ не принят. ':'')+msg;return;}
    if(status)status.textContent='Подключение работает. Модель ответила: '+(data.choices?.[0]?.message?.content||'OK');
   }catch(e){if(status)status.textContent='Ошибка сети/API: '+e.message;}
   finally{btn.disabled=false;btn.textContent='Проверить подключение';}
  });
 }
 function apply(){
  hideDrawerItems();replaceAttachWithPlus();prompts();addApiTest();
  const newBtn=$('#new-btn');if(newBtn){newBtn.style.display='grid';newBtn.setAttribute('aria-label','Новый чат');}
  const menu=$('#menu-btn');if(menu){menu.style.display='grid';menu.removeAttribute('aria-hidden');}
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',apply,{once:true});else apply();
 let busy=false;const obs=new MutationObserver(()=>{if(busy)return;busy=true;requestAnimationFrame(()=>{apply();busy=false;});});
 obs.observe(document.documentElement,{childList:true,subtree:true});setTimeout(()=>obs.disconnect(),45000);
})();
</script>
"""
if 'id="nova-v10-clean-controls"' not in page:
    page=page.replace("</body>",js+"\n</body>")
html.write_text(page,encoding="utf-8")
for sw in root.rglob("service-worker.js"):
    s=sw.read_text(encoding="utf-8")
    s=re.sub(r"nova-ai-v\d+","nova-ai-v30",s)
    s=re.sub(r"nova-ai-liquid-v\d+","nova-ai-liquid-v30",s)
    sw.write_text(s,encoding="utf-8")
print("NOVA v10 fixed provider prompt, diagnostics, clean drawer and ChatGPT-like composer.")
