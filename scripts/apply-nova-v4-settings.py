from pathlib import Path
p=next(Path("source").rglob("settings.js"))
s=p.read_text(encoding="utf-8")
start=s.find("export function renderSettings() {")
if start<0: raise SystemExit("Settings renderer missing")
s=s[:start]+r'''
export function renderSettings() {
  const styles={default:'По умолчанию',concise:'Кратко',friendly:'Дружелюбно'};
  const current=cache.assistantStyle||'default';
  const row=(ico,name,status,action,disabled=false,color='')=>h('button',{
    class:'settings-row',type:'button',disabled,onclick:action
  },h('span',{class:'settings-icon',style:color?'color:'+color:''},ico),
    h('span',{class:'settings-copy'},h('b',{},name)),
    h('span',{class:'settings-meta'},status),
    h('span',{class:'settings-chevron'},'›'));
  const group=(name,...items)=>h('section',{class:'settings-group'},
    h('div',{class:'settings-group-title'},name),h('div',{class:'settings-card'},...items));
  const keyField=h('input',{class:'in',type:'password',placeholder:'Вставьте ключ OpenRouter (sk-or-…)',autocomplete:'off',spellcheck:'false'});
  const status=h('small',{class:'status'},cache.openrouterKey?'ИИ подключён на этом устройстве.':'Чтобы работали чат и анализ фото, подключите API-ключ. Он хранится локально на этом устройстве.');
  const save=h('button',{class:'btn primary',onclick:async()=>{
    const value=keyField.value.trim();
    if(!value.startsWith('sk-or-')){toast('Проверьте формат ключа OpenRouter','error');return;}
    save.disabled=true;
    try{const synced=await setSetting('openrouterKey',value);keyField.value='';status.textContent=synced?'ИИ подключён. Ключ синхронизирован с аккаунтом.':'ИИ подключён. Ключ сохранён на этом устройстве; синхронизация аккаунта недоступна.';toast('ИИ подключён');}
    catch(e){status.textContent='Не удалось сохранить ключ на устройстве: '+e.message;toast('Не удалось сохранить ключ','error');}
    finally{save.disabled=false;}
  }},'Сохранить ключ');
  const remove=h('button',{class:'btn ghost',onclick:async()=>{
    try{const synced=await setSetting('openrouterKey','');status.textContent=synced?'Ключ удалён из аккаунта.':'Ключ удалён с этого устройства; синхронизация аккаунта недоступна.';toast('Ключ удалён');}
    catch(e){toast('Не удалось удалить ключ с устройства','error');}
  }},'Удалить');
  const api=h('div',{class:'settings-api'},h('b',{},'ИИ-провайдер · OpenRouter'),
    h('small',{},'Один ключ включает текстовый чат и анализ изображений. Не публикуйте его и не отправляйте в переписке.'),
    keyField,h('div',{class:'row'},save,remove),status);
  const integrations=[['✉','Электронная почта'],['▦','Календарь'],['♙','Контакты'],['◈','Кошелёк'],['▣','Пароли']];
  $('#s-body').replaceChildren(h('div',{class:'settings-page'},
    h('div',{class:'settings-top'},
      h('button',{class:'icon-btn liquid-glass settings-back',type:'button','aria-label':'Назад',onclick:()=>{location.hash='chat';}},'‹'),
      h('h2',{},'Настроить')),
    group('ИИ И ПАМЯТЬ',
      row('✣','Плагины','Скоро',null,true,'#5ed89a'),
      row('▤','Память','Локальные записи',()=>{location.hash='memory';},false,'#f3a45d'),
      row('✧','Характер',styles[current],async()=>{
        const next=current==='default'?'concise':current==='concise'?'friendly':'default';
        await setSetting('assistantStyle',next);renderSettings();
      },false,'#74cfff')),
    api,
    group('ИНТЕГРАЦИИ И СЕРВИСЫ',
      ...integrations.map(([ico,name])=>row(ico,name,'Скоро',null,true,name==='Кошелёк'?'#f0a35b':name==='Контакты'?'#64a8ff':'#b59aff'))),
    group('ГЕОЛОКАЦИЯ',row('⌖','Местоположение','Не подключено',null,true,'#78c9ff')),
    group('АККАУНТ И ДАННЫЕ',
      row('◉','Аккаунт','Выйти',()=>window.NovaAccount?.logout?.(),false,'#b6a0ff'),
      row('⇩','Резервная копия','Экспорт',()=>exportData().catch(e=>toast(e.message,'error')),false,'#80d5ff'))
  ));
}
'''
p.write_text(s,encoding="utf-8")

app=next(Path("source").rglob("app.js"))
a=app.read_text(encoding="utf-8")
anchor="    await novaStartupStep(loadSettings(), 'настройки');"
if anchor in a and "syncOpenRouterKey" not in a:
    a=a.replace(anchor,anchor+"""
    try {
      await Promise.race([
        Promise.resolve(window.NovaAccount?.syncOpenRouterKey?.()),
        new Promise(resolve => setTimeout(resolve, 2200))
      ]);
    } catch (e) { console.warn('Optional account key restore:', e); }
""",1)
app.write_text(a,encoding="utf-8")
print("Settings rebuilt with working local API-key setup and honest integration statuses.")


# NOVA v5 preferences: remove Google OAuth UI and unify settings typography.
from pathlib import Path as _P
import re as _re
_root=_P("source")
_html=next(_root.rglob("index.html"))
_page=_html.read_text(encoding="utf-8")
_v5_css=r"""
<style id="nova-v5-settings-polish">
:root{--nova-font:Inter,"SF Pro Display","Segoe UI",Roboto,Arial,sans-serif}
html,body,button,input,textarea,select{font-family:var(--nova-font)!important;font-synthesis:none;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
.settings-page,.settings-page *{font-family:var(--nova-font)!important;letter-spacing:normal}
.settings-page{padding:12px 16px 40px;max-width:600px;margin:0 auto}
.settings-top{padding:12px 0 24px}
.settings-top h2{font-size:20px;font-weight:650;letter-spacing:-.035em}
.settings-group-title{font-size:10px;font-weight:700;letter-spacing:.09em;color:rgba(224,222,238,.58);margin:0 10px 10px}
.settings-card,.settings-api{border-radius:19px;border-color:rgba(255,255,255,.13);background:linear-gradient(145deg,rgba(255,255,255,.105),rgba(255,255,255,.025)),rgba(20,19,28,.62);box-shadow:inset 0 1px rgba(255,255,255,.16),0 10px 30px rgba(0,0,0,.2)}
.settings-row{min-height:58px;padding:9px 14px;gap:12px}
.settings-icon{width:35px;height:35px;border-radius:12px;font-size:16px}
.settings-copy b{font-size:14px;font-weight:560;letter-spacing:-.01em}
.settings-meta{font-size:11px}
.settings-api{padding:17px}
.settings-api>b{font-size:15px;font-weight:650;letter-spacing:-.02em}
.settings-api>small{font-size:12px;line-height:1.55;color:rgba(231,229,240,.62)}
.settings-api .in{min-height:47px;padding:0 14px;border-radius:14px;font-size:14px}
.settings-api .btn{min-height:42px;border-radius:13px;font-size:13px;font-weight:600}
.settings-api .status{font-size:11px;line-height:1.5}
.settings-row:active{background:rgba(255,255,255,.055)}
@media(prefers-reduced-motion:no-preference){.settings-row,.settings-card,.settings-api{transition:background .2s ease,border-color .2s ease,transform .2s ease}.settings-row:active{transform:scale(.995)}}
</style>
"""
if "nova-v5-settings-polish" not in _page:
    _page=_page.replace("</head>",_v5_css+"\n</head>")
_page=_re.sub(r'<button[^>]*data-google-login[^>]*>.*?</button>\s*',"",_page,flags=_re.S)
_html.write_text(_page,encoding="utf-8")
_boot=next(_root.rglob("boot.js"))
_b=_boot.read_text(encoding="utf-8")
_b=_b.replace('<button type="button" data-google-login>Войти через Google</button>', '')
_b=_re.sub(r"""f\.querySelector\(['"]\[data-google-login\]['"]\)\.onclick\s*=\s*\(\)\s*=>\s*\{.*?\n\s*\};""","",_b,count=1,flags=_re.S)
_boot.write_text(_b,encoding="utf-8")
print("NOVA v5 settings typography polished; Google sign-in removed from the login UI.")


# Keep the single OpenRouter key in the signed-in account, not only in local storage.
_settings=next(_root.rglob("settings.js"))
_ss=_settings.read_text(encoding="utf-8")
_ss,n=_re.subn(
    r"export async function setSetting\(k,v(?:,options=\{\})?\) \{.*?\n\}",
    """export async function setSetting(k,v,options={}) {
  cache[k]=v; apply();
  await put('settings',{key:k,value:v});
  if(k==='openrouterKey' && options.sync!==false && window.NovaAccount?.saveOpenRouterKey) {
    return await window.NovaAccount.saveOpenRouterKey(v||'');
  }
  return true;
}""",
    _ss,count=1,flags=_re.S
)
if n!=1: raise SystemExit("Could not install persistent account-level API key storage.")
_settings.write_text(_ss,encoding="utf-8")
print("OpenRouter key now persists in the signed-in NOVA account until explicitly erased.")
