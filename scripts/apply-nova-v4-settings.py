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
    try{await setSetting('openrouterKey',value);keyField.value='';status.textContent='ИИ подключён. Ключ сохранён локально.';toast('ИИ подключён');}
    catch(e){status.textContent=e.message;toast(e.message,'error');}
    finally{save.disabled=false;}
  }},'Сохранить ключ');
  const remove=h('button',{class:'btn ghost',onclick:async()=>{
    try{await setSetting('openrouterKey','');status.textContent='Ключ удалён с этого устройства.';toast('Ключ удалён');}
    catch(e){toast(e.message,'error');}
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
