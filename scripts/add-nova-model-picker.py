from pathlib import Path

root = Path("source")
html = next(root.rglob("index.html"))
page = html.read_text(encoding="utf-8")

style = r"""<style id="nova-model-picker">
#nova-model-bar{padding:0 2px 9px}
#nova-model-trigger{display:flex;align-items:center;gap:8px;padding:8px 11px;border:1px solid #393044;border-radius:13px;background:linear-gradient(135deg,#1c1727,#101014);color:#f4edff;font-size:12px;font-weight:650}
#nova-model-trigger .nm-name{max-width:55vw;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nm-tag{padding:3px 6px;border-radius:6px;background:#183b31;color:#8af0c1;font-size:9px;font-weight:800}
.nm-tag.paid{background:#30263e;color:#d5b7ff}
#nova-model-overlay{position:fixed;inset:0;z-index:1200;display:flex;align-items:flex-end;justify-content:center;padding:14px;background:#0009;backdrop-filter:blur(5px)}
#nova-model-panel{width:min(560px,100%);max-height:78vh;display:flex;flex-direction:column;overflow:hidden;border:1px solid #ffffff20;border-radius:22px;background:linear-gradient(160deg,#191622,#0b0b10);color:#f5f2fb;box-shadow:0 24px 90px #000c}
#nova-model-head{display:flex;justify-content:space-between;align-items:center;padding:16px}
#nova-model-close{width:34px;height:34px;border:1px solid #ffffff20;border-radius:10px;background:#ffffff0c;color:white;font-size:20px}
#nova-model-search{margin:0 14px 10px;padding:12px;border:1px solid #ffffff20;border-radius:12px;background:#08080d;color:white;font:inherit}
#nova-model-list{overflow:auto;padding:0 12px 14px}
.nm-section{padding:10px 6px 6px;color:#ad9bc5;font-size:10px;font-weight:800;letter-spacing:1px}
.nm-option{width:100%;display:flex;align-items:center;gap:10px;padding:11px 10px;border:1px solid transparent;border-radius:12px;background:transparent;color:#f0edf5;text-align:left}
.nm-option.selected{background:#33264a66;border-color:#8d6bc066}
.nm-main{flex:1;min-width:0}.nm-name{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12px;font-weight:650}
.nm-meta{display:block;margin-top:3px;color:#92909d;font-size:10px}
.nm-option .nm-tag{flex:none}
#nova-model-foot{padding:10px 15px 14px;border-top:1px solid #ffffff12;color:#92909d;font-size:10px;line-height:1.4}
@media(min-width:700px){#nova-model-overlay{align-items:center}}
</style>"""

script = r"""<script id="nova-model-picker">
(()=>{
'use strict';
const CONFIG='nova_api_config_v1',META='nova_selected_model_meta',FREE='openrouter/free';
const $=s=>document.querySelector(s);let models=[],overlay=null,q='';
const cfg=()=>{try{return JSON.parse(localStorage.getItem(CONFIG)||'{}')}catch{return {}}};
const save=x=>localStorage.setItem(CONFIG,JSON.stringify(x));
const current=()=>{let c=cfg();return c.provider==='openrouter'?(c.model||FREE):c.model||'deepseek-chat'};
const free=m=>Number(m.pricing?.prompt)===0&&Number(m.pricing?.completion)===0;
const vision=m=>m.architecture?.input_modalities?.includes('image')===true;
const label=m=>m.name||m.id;
function button(){
 const composer=$('.composer');if(!composer||$('#nova-model-bar'))return;
 const bar=document.createElement('div');bar.id='nova-model-bar';
 const b=document.createElement('button');b.id='nova-model-trigger';b.type='button';b.onclick=open;
 bar.append(b);composer.insertBefore(bar,composer.firstElementChild);refresh();
}
function refresh(){
 const b=$('#nova-model-trigger');if(!b)return;let id=current(),m=models.find(x=>x.id===id),c=cfg();
 b.replaceChildren();let n=document.createElement('span');n.className='nm-name';n.textContent=m?label(m):id;b.append(n);
 let tag=document.createElement('span');tag.className='nm-tag'+(m&&!free(m)?' paid':'');tag.textContent=m?(free(m)?'FREE':'PAID'):String(c.provider||'OPENROUTER').toUpperCase();b.append(tag);
 let arrow=document.createElement('span');arrow.textContent='⌄';b.append(arrow);
}
async function load(force=false){
 if(models.length&&!force)return;
 let r=await fetch('https://openrouter.ai/api/v1/models',{headers:{'HTTP-Referer':'https://github.com/xkrellix333/nova-ai-liquid','X-Title':'NOVA AI'}});
 if(!r.ok)throw Error('OpenRouter: '+r.status);
 let j=await r.json(),all=(j.data||[]).filter(x=>x.id&&x.pricing);
 const pick=(tests,used)=>all.find(m=>!used.has(m.id)&&tests.some(re=>re.test(m.id)));
 const used=new Set(),chosen=[];
 const add=(tests)=>{const m=pick(tests,used);if(m){used.add(m.id);chosen.push(m)}};
 // Короткий список сильных моделей для объяснений, задач и анализа.
 add([/deepseek.*r1.*:free/i,/deepseek.*reasoner.*:free/i]);
 add([/qwen.*qwen3.*235b.*:free/i,/qwen.*qwen3.*:free/i]);
 add([/google.*gemini.*flash.*:free/i,/google.*gemma.*27b.*:free/i,/meta-llama.*70b.*:free/i]);
 add([/anthropic.*claude.*sonnet/i]);
 add([/openai.*gpt-5(?!-nano|-mini)/i,/openai.*gpt-4\.1/i]);
 add([/google.*gemini.*pro/i]);
 // Если конкретное семейство временно недоступно — подставить ближайшую сильную модель.
 if(chosen.length<5){
  for(const m of all.filter(x=>x.id.toLowerCase().includes(':free')&&/deepseek|qwen|google|meta-llama/i.test(x.id)).sort((a,b)=>Number(vision(b))-Number(vision(a)))){
   if(!used.has(m.id)){used.add(m.id);chosen.push(m);if(chosen.length>=5)break;}
  }
 }
 models=chosen;
}
function checkImageFiles(e){
 const c=cfg();if(c.provider!=='openrouter')return;
 let meta={};try{meta=JSON.parse(localStorage.getItem(META)||'{}')}catch{}
 if(e.target.files?.length&&Array.from(e.target.files).some(f=>f.type.startsWith('image/'))&&meta.id===current()&&!meta.image){
  e.target.value='';alert('Выбранная модель не поддерживает изображения. Сначала выберите модель с Vision.');
 }
}
function init(){button();load().then(refresh).catch(()=>{});['#c-file','#c-imgfile'].forEach(s=>$(s)?.addEventListener('change',checkImageFiles));}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
new MutationObserver(()=>{if(!$('#nova-model-bar'))button()}).observe(document.body,{childList:true,subtree:true});
})();
</script>"""
if 'id="nova-model-picker"' not in page:
    page=page.replace('</head>',style+'\n</head>',1)
    page=page.replace('</body>',script+'\n</body>',1)
html.write_text(page,encoding='utf-8')
print("NOVA model selector added.")
