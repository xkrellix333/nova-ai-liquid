from pathlib import Path
import re

root = Path("source")
chat = next(root.rglob("chat.js"))
settings = next(root.rglob("settings.js"))
html = next(root.rglob("index.html"))
boot = next(root.rglob("boot.js"))

# Count one request when a real provider call starts; keep counters local to this device.
c = chat.read_text(encoding="utf-8")
if "novaUsageCounted" not in c:
    c = c.replace(
        "async function run() {\n  hideNotice();",
        """async function run() {
  hideNotice();
  if (provider) {
    try {
      const day = new Date().toLocaleDateString('en-CA');
      const oldDay = localStorage.getItem('nova_usage_day');
      if (oldDay !== day) localStorage.setItem('nova_usage_today', '0');
      localStorage.setItem('nova_usage_day', day);
      localStorage.setItem('nova_usage_today', String((Number(localStorage.getItem('nova_usage_today')) || 0) + 1));
      localStorage.setItem('nova_usage_total', String((Number(localStorage.getItem('nova_usage_total')) || 0) + 1));
    } catch {}
  }""", 1)
chat.write_text(c, encoding="utf-8")

# Local request counters alongside OpenRouter's authoritative spend/quota stats.
s = settings.read_text(encoding="utf-8")
anchor_match = re.search(r"^\s*h\('div',\s*\{\s*class:\s*'sec'\s*\},\s*'[^']+'\),\s*$", s, re.M)
panel = """    (() => {
      const day = new Date().toLocaleDateString('en-CA');
      const savedDay = localStorage.getItem('nova_usage_day');
      const today = savedDay === day ? (Number(localStorage.getItem('nova_usage_today')) || 0) : 0;
      const total = Number(localStorage.getItem('nova_usage_total')) || 0;
      return h('div', { class: 'card nova-local-usage' },
        h('b', {}, 'Использование NOVA'),
        h('div', { class: 'or-stat-row' }, h('span', {}, 'Запросов сегодня'), h('b', {}, String(today))),
        h('div', { class: 'or-stat-row' }, h('span', {}, 'Всего запросов'), h('b', {}, String(total))),
        h('small', {}, 'Счётчик хранится на этом устройстве. Лимиты и расходы провайдера показаны выше.'));
    })(),
"""
if "Использование NOVA" not in s:
    if not anchor_match: raise SystemExit("Settings usage insertion point missing")
    s = s[:anchor_match.start()] + panel + s[anchor_match.start():]
settings.write_text(s, encoding="utf-8")

# Make send/stop occupy exactly the same fixed position and dimensions.
page = html.read_text(encoding="utf-8")
css = r"""<style id="nova-stable-send-stop">
.composer .crow{position:relative!important;min-height:46px!important;padding-right:54px!important;justify-content:flex-start!important}
.composer .ctools{margin:0!important;padding:0!important;flex:1 1 auto!important;min-width:0!important}
.composer #c-send,.composer #c-stop{position:absolute!important;right:0!important;top:0!important;width:46px!important;height:46px!important;min-width:46px!important;max-width:46px!important;flex:0 0 46px!important;margin:0!important;transform-origin:center!important}
.composer #c-send{border-radius:50%!important}
.composer #c-stop{border-radius:13px!important}
.composer #c-send[hidden],.composer #c-stop[hidden]{display:none!important}
</style>"""
if 'id="nova-stable-send-stop"' not in page:
    page = page.replace("</head>", css + "\n</head>", 1)

# Replace the broken picker click (it currently resolves to window.open) with a working model sheet.
picker = r"""<style id="nova-model-menu-fix">
#nova-model-overlay{position:fixed;inset:0;z-index:2500;background:#000b;backdrop-filter:blur(8px);display:flex;align-items:flex-end;justify-content:center;padding:12px}
#nova-model-panel{width:min(560px,100%);max-height:82dvh;background:#101018;border:1px solid #ffffff22;border-radius:22px;display:flex;flex-direction:column;overflow:hidden;color:#f7f5ff;box-shadow:0 22px 80px #000c}
#nova-model-head{display:flex;align-items:center;justify-content:space-between;padding:16px;font-weight:700}
#nova-model-close{width:36px;height:36px;border-radius:11px;background:#ffffff12;color:white;font-size:22px}
#nova-model-search{margin:0 14px 10px;padding:12px;border-radius:12px;background:#08080e;border:1px solid #ffffff22;color:white;outline:0}
#nova-model-list{overflow:auto;padding:0 12px 14px}
.nmf-option{width:100%;display:flex;align-items:center;gap:10px;text-align:left;padding:12px;border-radius:12px;border:1px solid transparent;color:#f4f0ff;background:transparent}
.nmf-option:active,.nmf-option.selected{background:#302346;border-color:#8b5cf688}
.nmf-option span:first-child{flex:1;min-width:0}
.nmf-option b{display:block;font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nmf-option small{font-size:10px;color:#aaa}
.nmf-tag{font-size:10px;color:#9ce8c4;background:#15382d;padding:4px 7px;border-radius:7px}
#nova-model-foot{padding:12px 16px;border-top:1px solid #ffffff16;color:#999;font-size:11px}
@media(min-width:700px){#nova-model-overlay{align-items:center}}
</style>
<script id="nova-model-menu-fix-js">
(()=>{
'use strict';
const $=s=>document.querySelector(s),KEY='nova_api_config_v1';
const read=()=>{try{return JSON.parse(localStorage.getItem(KEY)||'{}')}catch{return {}}};
const write=v=>localStorage.setItem(KEY,JSON.stringify(v));
let models=[],overlay=null;
const current=()=>read().model||'openrouter/free';
function paintTrigger(){
 const b=$('#nova-model-trigger');if(!b)return;
 const m=models.find(x=>x.id===current());b.replaceChildren();
 const n=document.createElement('span');n.className='nm-name';n.textContent=m?(m.name||m.id):current();b.append(n);
 const t=document.createElement('span');t.className='nm-tag';t.textContent=m&&Number(m.pricing?.prompt)===0&&Number(m.pricing?.completion)===0?'FREE':'MODEL';b.append(t);
 const a=document.createElement('span');a.textContent='⌄';b.append(a);
}
async function load(){
 if(models.length)return;
 const r=await fetch('https://openrouter.ai/api/v1/models',{headers:{'HTTP-Referer':'https://github.com/xkrellix333/nova-ai-liquid','X-Title':'NOVA AI'}});
 if(!r.ok)throw Error('Не удалось загрузить модели: '+r.status);
 const j=await r.json();models=(j.data||[]).filter(m=>m.id).sort((a,b)=>{
  const af=Number(a.pricing?.prompt)===0&&Number(a.pricing?.completion)===0;
  const bf=Number(b.pricing?.prompt)===0&&Number(b.pricing?.completion)===0;
  return Number(bf)-Number(af)||(a.name||a.id).localeCompare(b.name||b.id);
 });
}
function close(){overlay?.remove();overlay=null}
function renderList(q=''){
 const list=$('#nova-model-list');if(!list)return;
 const term=q.trim().toLowerCase(),items=models.filter(m=>(m.name+' '+m.id).toLowerCase().includes(term)).slice(0,100);
 list.replaceChildren();
 if(!items.length){const e=document.createElement('p');e.textContent='Модели не найдены';e.style.padding='14px';list.append(e);return}
 for(const m of items){
  const b=document.createElement('button');b.type='button';b.className='nmf-option'+(m.id===current()?' selected':'');
  const left=document.createElement('span'),name=document.createElement('b'),meta=document.createElement('small'),tag=document.createElement('span');
  name.textContent=m.name||m.id;meta.textContent=m.id;left.append(name,meta);
  const free=Number(m.pricing?.prompt)===0&&Number(m.pricing?.completion)===0;
  tag.className='nmf-tag';tag.textContent=free?'FREE':'PAID';
  b.append(left,tag);b.onclick=()=>{const c=read();c.provider='openrouter';c.model=m.id;write(c);localStorage.setItem('nova_selected_model_meta',JSON.stringify({id:m.id,image:m.architecture?.input_modalities?.includes('image')===true}));paintTrigger();close()};
  list.append(b);
 }
}
async function openPicker(){
 close();overlay=document.createElement('div');overlay.id='nova-model-overlay';
 const panel=document.createElement('section');panel.id='nova-model-panel';
 const head=document.createElement('div');head.id='nova-model-head';head.textContent='Выбрать модель';
 const closeBtn=document.createElement('button');closeBtn.id='nova-model-close';closeBtn.type='button';closeBtn.textContent='×';closeBtn.onclick=close;head.append(closeBtn);
 const search=document.createElement('input');search.id='nova-model-search';search.placeholder='Поиск модели…';search.type='search';search.oninput=()=>renderList(search.value);
 const list=document.createElement('div');list.id='nova-model-list';list.textContent='Загружаю модели…';
 const foot=document.createElement('div');foot.id='nova-model-foot';foot.textContent='Бесплатные и платные модели OpenRouter. Доступность зависит от провайдера и API-ключа.';
 panel.append(head,search,list,foot);overlay.append(panel);overlay.addEventListener('click',e=>{if(e.target===overlay)close()});document.body.append(overlay);
 try{await load();renderList();search.focus()}catch(e){list.textContent=e.message}
}
function bind(){
 const b=$('#nova-model-trigger');if(b&&!b.dataset.nmfBound){
  b.dataset.nmfBound='1';b.addEventListener('click',e=>{e.preventDefault();e.stopImmediatePropagation();openPicker()},true);paintTrigger();
 }
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',bind);else bind();
new MutationObserver(bind).observe(document.documentElement,{childList:true,subtree:true});
})();
</script>"""
if 'id="nova-model-menu-fix-js"' not in page:
    page = page.replace("</body>", picker + "\n</body>", 1)
html.write_text(page, encoding="utf-8")

# The OpenRouter stream must use the selected model rather than hardcoding the free router.
b = boot.read_text(encoding="utf-8")
b2 = b.replace("model: 'openrouter/free', messages:", "model: (JSON.parse(localStorage.getItem('nova_api_config_v1') || '{}').model || 'openrouter/free'), messages:", 1)
if b2 == b and "nova_api_config_v1') || '{}').model" not in b:
    raise SystemExit("Could not patch OpenRouter model selection in boot.js")
boot.write_text(b2, encoding="utf-8")
print("Chat controls, usage counters and working model picker patched.")
