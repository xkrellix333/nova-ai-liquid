from pathlib import Path
import re
root=Path("source")
html=next(root.rglob("index.html")); boot=next(root.rglob("boot.js"))
page=html.read_text(encoding="utf-8"); b=boot.read_text(encoding="utf-8")
# Prevent the earlier v8 observer from pulling the mode controls away from the composer.
page=page.replace("if(modes&&chat&&scroll&&modes.parentElement!==chat) chat.insertBefore(modes,scroll);","if(!window.NOVA_V9&&modes&&chat&&scroll&&modes.parentElement!==chat) chat.insertBefore(modes,scroll);")
start=b.find("const apiKey = getSetting('openrouterKey');")
if start<0: raise SystemExit("NOVA v9: provider transport anchor not found.")
pos=b.find("if (done) break;",start)
if pos<0: pos=b.find("if(done)break;",start)
if pos<0: raise SystemExit("NOVA v9: stream parser end not found.")
end=b.find("\\n",pos)
if end<0: end=len(b)
transport=r"""const savedConfig = (() => { try { return JSON.parse(localStorage.getItem('nova_api_config_v1') || '{}'); } catch { return {}; } })();
            const provider = savedConfig.provider || 'openrouter';
            const defaults = {
              openrouter:{baseUrl:'https://openrouter.ai/api/v1',model:'openrouter/free'},
              deepseek:{baseUrl:'https://api.deepseek.com/v1',model:'deepseek-chat'},
              openai:{baseUrl:'https://api.openai.com/v1',model:'gpt-4o-mini'},
              gemini:{baseUrl:'https://generativelanguage.googleapis.com/v1beta/openai',model:'gemini-2.5-flash'},
              custom:{baseUrl:'',model:''}
            };
            const preset=defaults[provider]||defaults.custom;
            const apiKey=String(savedConfig.key||getSetting('openrouterKey')||'').trim();
            const baseUrl=String(savedConfig.baseUrl||preset.baseUrl||'').trim().replace(/\/+$/,'');
            const model=String(savedConfig.model||preset.model||'').trim();
            if(!apiKey)throw new Error('Добавьте API-ключ в боковом меню NOVA → API-ключи.');
            if(!baseUrl||!/^https?:\/\//i.test(baseUrl))throw new Error('Проверьте адрес API в настройках провайдера.');
            if(!model)throw new Error('Укажите название модели в настройках API.');
            if(path==='vision'&&media?.type==='application/pdf')throw new Error('Для этой версии подключите PDF как текстовый файл.');
            const content=path==='vision'
              ?[{type:'text',text:text||'Что изображено на фото?'},{type:'image_url',image_url:{url:'data:'+payload.image.mimeType+';base64,'+payload.image.data}}]
              :payload.messages.map(m=>({role:m.role,content:m.content}));
            const modeGuide=window.NOVA_MODES?.reasoning?'Внимательно проанализируй задачу, проверь выводы и дай точный ответ. Не показывай скрытые внутренние рассуждения.':'';
            const messages=[{role:'system',content:'Ты — NOVA AI, точный и доброжелательный универсальный помощник. '+styleGuide+' '+modeGuide},...(path==='vision'?[{role:'user',content}]:content)];
            const requestBody={model,messages,stream:true};
            if(provider==='openrouter'&&window.NOVA_MODES?.search)requestBody.plugins=[{id:'web'}];
            if(provider==='openrouter'&&window.NOVA_MODES?.reasoning)requestBody.reasoning={effort:'high'};
            const headers={'Authorization':'Bearer '+apiKey,'Content-Type':'application/json'};
            if(provider==='openrouter'){headers['HTTP-Referer']='https://github.com/xkrellix333/nova-ai-liquid';headers['X-Title']='NOVA AI';}
            const request=await fetch(baseUrl+'/chat/completions',{method:'POST',signal,headers,body:JSON.stringify(requestBody)});
            if(!request.ok){const err=await request.json().catch(()=>({}));throw new Error(err.error?.message||err.message||provider+': '+request.status);}
            const reader=request.body.getReader(),decoder=new TextDecoder();let buffer='';
            for(;;){
              const {done,value}=await reader.read();
              buffer+=decoder.decode(value||new Uint8Array(),{stream:!done});
              const lines=buffer.split('\n');buffer=lines.pop()||'';
              for(const line of lines){
                const v=line.trim();if(!v.startsWith('data:'))continue;
                const data=v.slice(5).trim();if(data==='[DONE]')return;
                try{const part=JSON.parse(data).choices?.[0]?.delta?.content;if(typeof part==='string'&&part)yield part;}catch{}
              }
              if(done)break;"""
b=b[:start]+transport+b[end:]; boot.write_text(b,encoding="utf-8")

css=r"""
<style id="nova-v9-black-sidebar">
:root{color-scheme:dark;--nv-bg:#000;--nv-panel:#0b0b0d;--nv-card:#111114;--nv-line:#25252b;--nv-muted:#92929b;--nv-purple:#9b72ef}
html,body,#app,main,.screen,#screen-chat,#c-scroll{background:#000!important;color:#f5f5f7!important}
html,body{width:100%;max-width:100%;overflow-x:hidden!important}body{background-image:none!important}body:before,body:after{display:none!important}
*{box-sizing:border-box}
.nova-topbar,.topbar,header{background:#000!important;border:0!important;box-shadow:none!important;backdrop-filter:none!important}
.nova-brand-icon,.nova-topbar .orb,.topbar .orb{display:none!important}.nova-brand{gap:0!important;margin-left:8px!important;font-size:16px!important}
#menu-btn{display:grid!important;visibility:visible!important;opacity:1!important;pointer-events:auto!important;position:relative!important;z-index:40!important;width:40px!important;height:40px!important;border-radius:12px!important;background:#101014!important;border:1px solid #292930!important;color:#eee!important}
.nova-bottom-nav,.bottom-nav{display:none!important;visibility:hidden!important;pointer-events:none!important}
#drawer{z-index:1001!important;background:#09090b!important;border:0!important;border-right:1px solid #27272d!important;border-radius:0 18px 18px 0!important;box-shadow:20px 0 60px #000b!important;backdrop-filter:blur(24px)!important}
#scrim{z-index:1000!important;background:#000b!important;backdrop-filter:blur(5px)!important}
#drawer .d-menu{display:flex!important;flex-direction:column!important;gap:5px!important}
#drawer .d-item{min-height:46px!important;border:1px solid transparent!important;border-radius:12px!important;background:transparent!important;color:#e8e8ed!important}
#drawer .d-item[data-nova-api-entry]{background:linear-gradient(100deg,#21172f,#111014)!important;border-color:#5c4385!important;color:#d9c7ff!important}
#screen-chat{min-width:0!important;width:100%!important}
#c-scroll,.msg,.msg .bubble,.msg .md{min-width:0!important;max-width:100%!important}
.msg .bubble,.msg .md,.msg p,.msg li{overflow-wrap:anywhere!important;word-break:break-word!important}
.msg pre,.msg code{max-width:100%!important;white-space:pre-wrap!important;overflow-wrap:anywhere!important}
.msg table{display:block!important;max-width:100%!important;overflow-x:auto!important}
img,video,canvas,svg{max-width:100%}
.composer,.cbox,#c-input-wrap,#composer{background:#09090b!important;border-color:#29292f!important;box-shadow:none!important}
.composer .cbox,#c-input-wrap,#composer{border:1px solid #29292f!important;border-radius:18px!important}
#c-input{min-width:0!important;width:100%!important;color:#f5f5f7!important;background:transparent!important;overflow-wrap:anywhere!important}
#c-input::placeholder{color:#777780!important}
.ctools{display:flex!important;align-items:center!important;justify-content:flex-end!important;gap:6px!important;flex-wrap:nowrap!important;min-width:0!important}
#c-attach,#c-voice,#c-send{display:grid!important;visibility:visible!important;opacity:1!important;pointer-events:auto!important;position:relative!important;inset:auto!important;transform:none!important;place-items:center!important;flex:0 0 40px!important;width:40px!important;height:40px!important;min-width:40px!important;max-width:40px!important;border-radius:12px!important}
#c-attach,#c-voice{background:#151518!important;border:1px solid #303037!important;color:#d5d5dc!important;box-shadow:none!important}
#c-send,.send:not(.stop){background:linear-gradient(145deg,#a982f5,#7446c7)!important;border:1px solid #b79af4!important;color:#fff!important;box-shadow:0 3px 14px #7446c733!important;align-self:center!important;margin:0!important}
#c-send svg{width:20px!important;height:20px!important;stroke:#fff!important;fill:none!important;display:block!important;margin:auto!important}
#c-send svg path{stroke:#fff!important}
.nova-v7-modes{display:flex!important;align-items:center!important;gap:5px!important;padding:0!important;margin:0!important;background:transparent!important;border:0!important;order:0!important;flex:0 1 auto!important;min-width:0!important}
.nova-v7-modes button{min-height:34px!important;padding:0 8px!important;border-radius:10px!important;background:#141418!important;border:1px solid #303037!important;color:#bdbdc7!important;font-size:10px!important;white-space:nowrap!important}
.nova-v7-modes button[aria-pressed="true"]{background:#261d36!important;border-color:#8662bc!important;color:#e0ceff!important}
.nova-composer-modes{display:flex!important;align-items:center!important;gap:5px!important;flex:0 1 auto!important;min-width:0!important}
.nova-api-card{margin:0 0 14px!important;padding:17px!important;border-radius:16px!important;background:#101014!important;border:1px solid #292930!important;display:grid!important;gap:11px!important}
.nova-api-card h3{font-size:17px!important;margin:0!important;color:#f4f1fa!important}
.nova-api-card p{font-size:12px!important;line-height:1.5!important;color:#92929b!important;margin:0!important}
.nova-api-card label{display:grid!important;gap:6px!important;font-size:12px!important;color:#bdbdc7!important;min-width:0!important}
.nova-api-card input,.nova-api-card select{width:100%!important;min-width:0!important;height:43px!important;padding:0 11px!important;border-radius:10px!important;background:#08080a!important;border:1px solid #303037!important;color:#f4f4f5!important;font:inherit!important;outline:none!important}
.nova-api-card input:focus,.nova-api-card select:focus{border-color:#8965c2!important;box-shadow:0 0 0 3px #8a62c21f!important}
.nova-api-card .nova-api-actions{display:flex!important;gap:8px!important;flex-wrap:wrap!important}
.nova-api-card button{min-height:40px!important;padding:0 14px!important;border-radius:10px!important;border:1px solid #4d3a6b!important;background:#21172f!important;color:#e8dcff!important}
.nova-api-card button.secondary{background:#17171b!important;border-color:#303037!important;color:#c5c5ce!important}
.nova-api-status{font-size:11px!important;color:#9b9ba5!important;overflow-wrap:anywhere!important}
.settings-page,.settings-page *{min-width:0!important;max-width:100%!important}
.settings-copy,.settings-meta{min-width:0!important;overflow-wrap:anywhere!important;white-space:normal!important}
button,.btn,.icon-btn,.nav-item{transition:transform .32s cubic-bezier(.22,1,.36,1),background-color .28s ease,border-color .28s ease,box-shadow .28s ease!important}
button:active,.btn:active,.icon-btn:active{transform:scale(.97)!important}
#drawer{transition:transform .42s cubic-bezier(.22,1,.36,1),opacity .3s ease!important}
@media(max-width:390px){.nova-composer-modes button{padding:0 6px!important;font-size:9px!important}.ctools{gap:4px!important}#c-attach,#c-voice,#c-send{flex-basis:36px!important;width:36px!important;height:36px!important;min-width:36px!important}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>
"""
if 'id="nova-v9-black-sidebar"' not in page: page=page.replace("</head>",css+"\n</head>")

js=r"""
<script id="nova-v9-api-sidebar-controls">
(()=>{
 window.NOVA_V9=true;
 const $=s=>document.querySelector(s);
 const defaults={openrouter:{baseUrl:'https://openrouter.ai/api/v1',model:'openrouter/free'},deepseek:{baseUrl:'https://api.deepseek.com/v1',model:'deepseek-chat'},openai:{baseUrl:'https://api.openai.com/v1',model:'gpt-4o-mini'},gemini:{baseUrl:'https://generativelanguage.googleapis.com/v1beta/openai',model:'gemini-2.5-flash'},custom:{baseUrl:'',model:''}};
 const read=()=>{try{return JSON.parse(localStorage.getItem('nova_api_config_v1')||'{}')}catch{return {}}};
 function addSidebarEntry(){
  const menu=$('#menu-btn');if(menu){menu.removeAttribute('aria-hidden');menu.style.display='grid';menu.setAttribute('aria-label','Открыть меню');}
  const list=$('#drawer .d-menu');
  if(list&&!list.querySelector('[data-nova-api-entry]')){const item=document.createElement('button');item.type='button';item.className='d-item';item.dataset.go='settings';item.dataset.novaApiEntry='1';item.innerHTML='<span>⌘</span><span>API-ключи</span><small>Провайдеры</small>';list.prepend(item);}
 }
 function makeApiCard(){
  const body=$('#s-body');if(!body)return;
  body.querySelectorAll('.settings-api').forEach(x=>x.remove());
  let card=body.querySelector('.nova-api-card');
  if(!card){
   card=document.createElement('section');card.className='nova-api-card';
   card.innerHTML='<h3>API-ключи и модели</h3><p>Подключай разные ИИ-сервисы или собственный OpenAI-совместимый API. Настройки сохраняются только на этом устройстве.</p><label>Провайдер<select id="nova-api-provider"><option value="openrouter">OpenRouter</option><option value="deepseek">DeepSeek</option><option value="openai">OpenAI</option><option value="gemini">Google Gemini (совместимый API)</option><option value="custom">Другой OpenAI-совместимый API</option></select></label><label>Адрес API<input id="nova-api-url" type="url" inputmode="url" placeholder="https://api.example.com/v1"></label><label>Название модели<input id="nova-api-model" type="text" placeholder="Название модели"></label><label>API-ключ<input id="nova-api-key" type="password" autocomplete="off" spellcheck="false" placeholder="Вставь API-ключ"></label><div class="nova-api-actions"><button type="button" id="nova-api-save">Сохранить подключение</button><button type="button" class="secondary" id="nova-api-clear">Удалить ключ</button></div><div class="nova-api-status" id="nova-api-status" role="status" aria-live="polite"></div>';
   body.prepend(card);
   const provider=card.querySelector('#nova-api-provider'),url=card.querySelector('#nova-api-url'),model=card.querySelector('#nova-api-model'),key=card.querySelector('#nova-api-key'),status=card.querySelector('#nova-api-status');
   provider.addEventListener('change',()=>{const d=defaults[provider.value]||defaults.custom;url.value=d.baseUrl;model.value=d.model;key.value='';});
   card.querySelector('#nova-api-save').addEventListener('click',()=>{
    const p=provider.value,u=url.value.trim().replace(/\/+$/,''),m=model.value.trim(),k=key.value.trim();
    if(!/^https?:\/\//i.test(u)){status.textContent='Укажи корректный адрес API.';return;}
    if(!m){status.textContent='Укажи название модели.';return;}
    if(!k&&!read().key){status.textContent='Введи API-ключ.';return;}
    try{const old=read();localStorage.setItem('nova_api_config_v1',JSON.stringify({provider:p,baseUrl:u,model:m,key:k||old.key||''}));key.value='';status.textContent='Подключение сохранено: '+p+' · '+m+'.';}
    catch(e){status.textContent='Не удалось сохранить: '+e.message;}
   });
   card.querySelector('#nova-api-clear').addEventListener('click',()=>{try{localStorage.removeItem('nova_api_config_v1');key.value='';status.textContent='Сохранённый API-ключ удалён.';}catch(e){status.textContent=e.message;}});
  }
  const c=read(),provider=card.querySelector('#nova-api-provider'),url=card.querySelector('#nova-api-url'),model=card.querySelector('#nova-api-model'),status=card.querySelector('#nova-api-status');
  if(c.provider){provider.value=c.provider;url.value=c.baseUrl||'';model.value=c.model||'';status.textContent='Сохранено: '+c.provider+' · '+(c.model||'модель не указана')+'.';}
  else{provider.value='openrouter';url.value=defaults.openrouter.baseUrl;model.value=defaults.openrouter.model;status.textContent='Добавь ключ и нажми «Сохранить подключение».';}
 }
 function moveModes(){
  const modes=$('.nova-v7-modes'),tools=$('.ctools'),send=$('#c-send');
  if(modes&&tools&&send&&modes.parentElement!==tools){modes.classList.add('nova-composer-modes');tools.insertBefore(modes,send);}
  if(tools)tools.querySelectorAll('button').forEach(btn=>{if(btn.closest('.nova-composer-modes'))return;if(!['c-attach','c-voice','c-send','c-stop'].includes(btn.id))btn.style.display='none';});
 }
 function apply(){
  addSidebarEntry();document.querySelectorAll('.nova-brand-icon,.nova-topbar .orb,.topbar .orb').forEach(x=>x.remove());
  if($('#menu-btn')){$('#menu-btn').removeAttribute('aria-hidden');$('#menu-btn').style.display='grid';}
  moveModes();if($('#s-body'))makeApiCard();
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',apply,{once:true});else apply();
 let busy=false;const observer=new MutationObserver(()=>{if(busy)return;busy=true;requestAnimationFrame(()=>{apply();busy=false;});});
 observer.observe(document.documentElement,{childList:true,subtree:true});setTimeout(()=>observer.disconnect(),30000);
})();
</script>
"""
if 'id="nova-v9-api-sidebar-controls"' not in page: page=page.replace("</body>",js+"\n</body>")
for sw in root.rglob("service-worker.js"):
 s=sw.read_text(encoding="utf-8");s=re.sub(r"nova-ai-v\d+","nova-ai-v29",s);s=re.sub(r"nova-ai-liquid-v\d+","nova-ai-liquid-v29",s);sw.write_text(s,encoding="utf-8")
html.write_text(page,encoding="utf-8")
print("NOVA v9 provider transport, API keys panel, black sidebar and composer layout applied.")
