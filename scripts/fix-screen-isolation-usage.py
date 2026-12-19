from pathlib import Path

root = Path("source")
html = next(root.rglob("index.html"))
chat = next(root.rglob("chat.js"))
page = html.read_text(encoding="utf-8")
c = chat.read_text(encoding="utf-8")

# Count provider requests locally, once per attempt.
if "novaUsageCounted" not in c:
    anchor = "async function run() {\n  hideNotice();"
    if anchor not in c:
        raise SystemExit("Chat request entry point not found")
    c = c.replace(anchor, """async function run() {
  hideNotice();
  if (provider) {
    try {
      const day = new Date().toLocaleDateString('en-CA');
      if (localStorage.getItem('nova_usage_day') !== day) localStorage.setItem('nova_usage_today', '0');
      localStorage.setItem('nova_usage_day', day);
      localStorage.setItem('nova_usage_today', String((Number(localStorage.getItem('nova_usage_today')) || 0) + 1));
      localStorage.setItem('nova_usage_total', String((Number(localStorage.getItem('nova_usage_total')) || 0) + 1));
    } catch {}
  }""", 1)
    chat.write_text(c, encoding="utf-8")

css = r"""
<style id="nova-screen-isolation-usage">
/* A non-chat screen must never show the previous conversation behind it. */
.screen{background:#08090d!important;isolation:isolate}
.screen.active{z-index:2}
body[data-screen]:not([data-screen="chat"]) #screen-chat{
  display:none!important;visibility:hidden!important;pointer-events:none!important
}
body[data-screen="chat"] #screen-chat{z-index:2}
#screen-settings,#screen-memory{background:#08090d!important}
.or-stats-card{display:none!important}
.nova-usage-card{display:grid;gap:12px;margin-bottom:14px}
.nova-usage-head{display:flex;align-items:center;justify-content:space-between;gap:10px}
.nova-usage-head b{font-size:15px}
.nova-usage-head small,.nova-usage-note{display:block;color:var(--muted,#a1a1aa);font-size:11px;line-height:1.5}
.nova-usage-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
.nova-usage-metric{padding:12px;border:1px solid #ffffff14;border-radius:14px;background:#ffffff06;min-width:0}
.nova-usage-metric small{display:block;color:#a1a1aa;font-size:11px}
.nova-usage-metric b{display:block;margin-top:5px;font-size:19px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.nova-usage-detail{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-top:1px solid #ffffff12;font-size:12px}
.nova-usage-detail b{text-align:right;font-variant-numeric:tabular-nums}
.nova-usage-card button:disabled{opacity:.55}
</style>
"""
if 'id="nova-screen-isolation-usage"' not in page:
    page = page.replace("</head>", css + "\n</head>", 1)

js = r"""
<script id="nova-screen-isolation-usage-js">
(()=>{
 'use strict';
 const $=s=>document.querySelector(s);
 const read=()=>{try{return JSON.parse(localStorage.getItem('nova_api_config_v1')||'{}')}catch{return {}}};
 const dayKey=()=>new Date().toLocaleDateString('en-CA');
 const usd=n=>Number.isFinite(Number(n))?'$'+Number(n).toFixed(4):'—';
 let card=null, busy=false;
 function metric(label,value){const x=document.createElement('div');x.className='nova-usage-metric';const l=document.createElement('small'),v=document.createElement('b');l.textContent=label;v.textContent=value;x.append(l,v);return x}
 function detail(label,value){const x=document.createElement('div');x.className='nova-usage-detail';const l=document.createElement('span'),v=document.createElement('b');l.textContent=label;v.textContent=value;x.append(l,v);return x}
 function ensure(){
  const body=$('#s-body');if(!body)return;
  if(!$('#nova-usage-dashboard')){
   card=document.createElement('section');card.id='nova-usage-dashboard';card.className='card nova-usage-card';
   const head=document.createElement('div');head.className='nova-usage-head';
   const title=document.createElement('div'),b=document.createElement('b'),sub=document.createElement('small');
   b.textContent='Использование и лимиты';sub.textContent='Расход запросов NOVA и квота провайдера';title.append(b,sub);
   const btn=document.createElement('button');btn.type='button';btn.className='btn';btn.textContent='Обновить';btn.addEventListener('click',refresh);
   head.append(title,btn);
   const grid=document.createElement('div');grid.className='nova-usage-grid';grid.id='nova-usage-metrics';
   const details=document.createElement('div');details.id='nova-usage-details';
   const note=document.createElement('small');note.className='nova-usage-note';note.id='nova-usage-note';
   card.append(head,grid,details,note);body.prepend(card);
   refresh();
  }else card=$('#nova-usage-dashboard');
 }
 async function refresh(){
  if(busy)return;busy=true;
  const btn=card?.querySelector('button');if(btn){btn.disabled=true;btn.textContent='Загрузка…'}
  try{
   const d=$('#nova-usage-metrics'),details=$('#nova-usage-details'),note=$('#nova-usage-note');
   if(!d||!details||!note)return;
   const today=localStorage.getItem('nova_usage_day')===dayKey()?(Number(localStorage.getItem('nova_usage_today'))||0):0;
   const total=Number(localStorage.getItem('nova_usage_total'))||0;
   const cfg=read(),provider=cfg.provider||'не выбран',model=cfg.model||'—';
   d.replaceChildren(metric('Запросов сегодня',String(today)),metric('Всего запросов',String(total)));
   details.replaceChildren(detail('Провайдер',provider),detail('Текущая модель',model));
   note.textContent='Счётчик NOVA хранится на этом устройстве. Считает отправленные запросы, включая неудачные попытки.';
   if(provider==='openrouter'&&cfg.key){
    const res=await fetch('https://openrouter.ai/api/v1/key',{headers:{Authorization:'Bearer '+cfg.key}});
    const json=await res.json().catch(()=>({}));
    if(!res.ok)throw new Error(json.error?.message||'OpenRouter: '+res.status);
    const data=json.data||{},free=data.free_model_daily_requests;
    details.append(detail('Потрачено сегодня',usd(data.usage_daily)),detail('Потрачено всего',usd(data.usage)));
    details.append(detail('Остаток бюджета',data.limit_remaining==null?'Не установлен':usd(data.limit_remaining)));
    if(free&&typeof free==='object'&&free.limit!=null){
      const used=Math.max(0,Number(free.limit)-Number(free.remaining||0));
      details.append(detail('Бесплатные запросы сегодня',used+' / '+free.limit),detail('Осталось бесплатных запросов',String(free.remaining??'—')));
    }else if(typeof free==='number')details.append(detail('Бесплатные запросы сегодня',String(free)));
    note.textContent='Финансовая статистика и доступная квота получены напрямую из OpenRouter. Лимит зависит от ключа и выбранной модели.';
   }else{
    note.textContent='Этот провайдер не сообщает приложению остаток квоты через совместимый API. Здесь показан фактический локальный счётчик запросов; внешний лимит зависит от тарифа провайдера.';
   }
  }catch(e){
   const note=$('#nova-usage-note');if(note)note.textContent='Не удалось обновить квоту: '+(e.message||e)+'. Локальный счётчик запросов сохранён.';
  }finally{
   busy=false;if(btn){btn.disabled=false;btn.textContent='Обновить'}
  }
 }
 function sync(){
  const screen=document.body.dataset.screen;
  if(screen==='settings')ensure();
  if(screen==='settings'&&card)refresh();
 }
 const observer=new MutationObserver(sync);
 function start(){
  observer.observe(document.body,{attributes:true,attributeFilter:['data-screen']});
  const body=$('#s-body');if(body)new MutationObserver(()=>{if(document.body.dataset.screen==='settings')ensure()}).observe(body,{childList:true});
  sync();
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();
</script>
"""
if 'id="nova-screen-isolation-usage-js"' not in page:
    page = page.replace("</body>", js + "\n</body>", 1)
html.write_text(page, encoding="utf-8")
print("NOVA screen isolation and live usage/quota dashboard added.")
