from pathlib import Path

root = Path("source")
html = next(root.rglob("index.html"))
page = html.read_text(encoding="utf-8")

css = r"""<style id="nova-v11-final-fixes">
/* The stop control must only exist while a response is streaming. */
#c-stop[hidden], .send.stop[hidden] { display:none!important; visibility:hidden!important; }
#c-send { margin-left:auto!important; flex:0 0 39px!important; }
#c-stop:not([hidden]) { margin-left:auto!important; flex:0 0 39px!important; }
.composer .cbox { width:100%!important; }
.composer .crow { display:flex!important; align-items:center!important; justify-content:space-between!important; width:100%!important; }
.composer .ctools { margin-right:auto!important; }
#nova-model-bar { display:flex!important; justify-content:flex-start!important; width:100%!important; padding:0 2px 7px!important; }
#nova-model-trigger { max-width:100%!important; }
#drawer [data-go="projects"], #drawer [data-go="tools"],
#drawer [data-go="image"], #drawer [data-go="images"],
#drawer [data-go="scheduled"], #drawer [data-go="more"],
#drawer [data-nova-hide="1"] { display:none!important; }
#drawer .d-item[data-nova-api-entry] { display:flex!important; }
#drawer #d-images, #drawer #d-new, #drawer #d-audio { display:none!important; }
#topbar .orb, .topbar .orb, .topbar .brand-orb, .topbar .logo-orb,
#topbar .nova-mark, .topbar .nova-mark, #topbar .brand-icon { display:none!important; }
#c-image, .composer #c-image { display:none!important; visibility:hidden!important; pointer-events:none!important; }
.bottom-nav, .nova-bottom-nav, #bottom-nav, .mobile-bottom-nav, .bottom-switcher,
#bottom-tabs, .bottom-tabs, [data-bottom-nav] { display:none!important; visibility:hidden!important; pointer-events:none!important; }
</style>"""

js = r"""<script id="nova-v11-sidebar-cleanup">
(()=>{
 'use strict';
 const norm=s=>(s||'').replace(/\s+/g,' ').trim().toLowerCase();
 const blocked=/^(проекты|projects|изображение|изображения|image|images|запланировано|запланированные|scheduled|инструменты|tools|ещё|еще|more|~|\+ чат|чат \+|\+ новый чат)$/i;
 let initialized=false;
 function clean(){
  const drawer=document.querySelector('#drawer');
  if(!initialized){
   const idleStop=document.querySelector('#c-stop');
   if(idleStop) idleStop.hidden=true;
   initialized=true;
  }
  if(drawer){
   drawer.querySelectorAll('#d-images,#d-new,#d-audio,[data-go="projects"],[data-go="tools"],[data-go="image"],[data-go="images"],[data-go="scheduled"],[data-go="more"]').forEach(el=>el.remove());
   drawer.querySelectorAll('button,a,[role="button"],.d-item').forEach(el=>{
    if(el.hasAttribute('data-nova-api-entry'))return;
    const t=norm(el.innerText||el.textContent).replace(/^[^\\p{L}\\p{N}]+/u,'');
    const a=norm(el.getAttribute('aria-label')||el.getAttribute('title'));
    const id=norm(el.id);
    if(blocked.test(t)||blocked.test(a)||id==='d-new'||id==='d-images'||id==='d-audio')el.remove();
   });
   const api=drawer.querySelector('[data-nova-api-entry]');
   if(api) drawer.insertBefore(api,drawer.children[1]||drawer.firstChild);
  }
  }
  document.querySelectorAll('.bottom-nav,.nova-bottom-nav,#bottom-nav,.mobile-bottom-nav,.bottom-switcher,#bottom-tabs,.bottom-tabs,[data-bottom-nav]').forEach(el=>el.remove());
  document.querySelectorAll('button,a,[role="button"],.nav-item,span').forEach(el=>{
   if(el.closest('#nova-model-panel'))return;
   const t=norm(el.innerText||el.textContent),a=norm(el.getAttribute('aria-label')||el.getAttribute('title'));
   if((t==='~'||a==='~')&&(el.children.length===0||el.matches('button,a,[role="button"],.nav-item')))el.remove();
  });
  const stop=document.querySelector('#c-stop'),send=document.querySelector('#c-send');
  if(stop&&stop.hidden){stop.style.setProperty('display','none','important');}
  if(send){send.style.setProperty('margin-left','auto','important');}
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',clean,{once:true});else clean();
 let queued=false;
 new MutationObserver(()=>{
  if(queued)return;queued=true;
  requestAnimationFrame(()=>{clean();queued=false;});
 }).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden','class']});
})();
</script>"""

if 'id="nova-v11-final-fixes"' not in page:
    page = page.replace("</head>", css + "\n</head>", 1)
if 'id="nova-v11-sidebar-cleanup"' not in page:
    page = page.replace("</body>", js + "\n</body>", 1)
html.write_text(page, encoding="utf-8")
print("NOVA v11 composer and sidebar fixes applied.")
