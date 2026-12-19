from pathlib import Path
import re
root=Path("source")
html=next(root.rglob("index.html"))
js_dir=html.parent/"js"
boot=js_dir/"boot.js"; settings=js_dir/"settings.js"; app=js_dir/"app.js"; css=html.parent/"css"/"liquid.css"
if not all(p.is_file() for p in (boot,settings,app,css)):
    raise SystemExit("The selected HTML app is missing a required JS/CSS module")
b=boot.read_text()
if "data-google-login" not in b:
    b=b.replace('<button type="button">Забыли пароль?</button>',
      '<button type="button" data-google-login>Войти через Google</button><button type="button">Забыли пароль?</button>',1)
    anchor="    const back = encodeURIComponent(location.origin + location.pathname);"
    insert="""    const back = encodeURIComponent(window.NovaAuth ? 'novaai://auth-callback' : (location.origin + location.pathname));
    f.querySelector('[data-google-login]').onclick = () => {
      const url = URL_ + '/auth/v1/authorize?provider=google&redirect_to=' + back + '&prompt=select_account';
      if (window.NovaAuth?.open) window.NovaAuth.open(url); else location.href = url;
    };"""
    if anchor not in b: raise SystemExit("Google login insertion point missing")
    b=b.replace(anchor,insert,1)
if "window.NovaAccount" not in b:
    anchor="if (!session) await login();"
    account=r"""
if (!session) await login();
window.NovaAccount = {
  async saveOpenRouterKey(value) {
    try {
      const access=await token();
      const response=await fetch(URL_+'/rest/v1/nova_user_settings?on_conflict=user_id',{
        method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+access,'Content-Type':'application/json',Prefer:'resolution=merge-duplicates,return=minimal'},
        body:JSON.stringify({user_id:session.uid,openrouter_key:value||''})
      });
      if(!response.ok){console.warn('NOVA account key sync unavailable:',response.status);return false;}
      return true;
    } catch(error) { console.warn('NOVA account key sync unavailable:',error);return false; }
  },
  async syncOpenRouterKey() {
    try {
      const access=await token();
      const response=await fetch(URL_+'/rest/v1/nova_user_settings?select=openrouter_key&user_id=eq.'+encodeURIComponent(session.uid),{
        headers:{apikey:KEY,Authorization:'Bearer '+access}
      });
      if(!response.ok){console.warn('NOVA account key table unavailable:',response.status);return false;}
      const rows=await response.json();
      const {getSetting,setSetting}=await import('./settings.js');
      if(rows[0] && typeof rows[0].openrouter_key==='string') {
        await setSetting('openrouterKey',rows[0].openrouter_key,{sync:false});
      } else {
        const local=getSetting('openrouterKey')||'';
        if(local) await this.saveOpenRouterKey(local);
      }
      return true;
    } catch(error) { console.warn('NOVA account key sync unavailable:',error);return false; }
  },
  logout() { auth('logout',undefined,session.access).catch(()=>{}); drop(); }
};
"""
    if anchor not in b: raise SystemExit("Account API insertion point missing")
    b=b.replace(anchor,account,1)
boot.write_text(b)

s=settings.read_text()
old="export async function setSetting(k,v,options={}) {
  cache[k]=v; apply();
  await put('settings',{key:k,value:v});
  if(k==='openrouterKey' && options.sync!==false && window.NovaAccount?.saveOpenRouterKey) {
    return await window.NovaAccount.saveOpenRouterKey(v||'');
  }
  return true;
}"
new="""export async function setSetting(k,v) {
  cache[k]=v; apply();
  if(k==='openrouterKey') {
    if(window.NovaAccount?.saveOpenRouterKey) {
      // Account storage is authoritative. A local cache write must not turn
      // a successful remote save into a misleading error notification.
      await window.NovaAccount.saveOpenRouterKey(v||'');
      try { await put('settings',{key:k,value:''}); }
      catch (error) { console.warn('NOVA: account key saved; local cache cleanup skipped.',error); }
      return;
    }
    // When signed out, keep the key locally so it remains available next launch.
    await put('settings',{key:k,value:v||''});
    return;
  }
  await put('settings',{key:k,value:v});
}"""
if old not in s: raise SystemExit("setSetting function not found")
s=s.replace(old,new,1)
start=s.find("export function renderSettings() {")
if start<0: raise SystemExit("renderSettings not found")
s=s[:start]+r"""
export function renderSettings() {
  const field=h('input',{class:'in',type:'password',placeholder:'OpenRouter API-ключ',autocomplete:'off',spellcheck:'false'});
  const status=h('small',{},'Один ключ хранится в аккаунте и доступен после входа на любом устройстве.');
  const save=h('button',{class:'btn primary',onclick:async()=>{
    const value=field.value.trim(); if(!value.startsWith('sk-or-')){toast('Проверьте формат ключа OpenRouter','error');return;}
    save.disabled=true;save.textContent='Сохраняю…';
    const synced=await setSetting('openrouterKey',value);field.value='';status.textContent=synced?'Ключ сохранён и синхронизирован с аккаунтом.':'Ключ сохранён на этом устройстве. Синхронизация аккаунта временно недоступна.';toast('Ключ сохранён');
    finally{save.disabled=false;save.textContent='Сохранить ключ';}
  }},'Сохранить ключ');
  const clearKey=h('button',{class:'btn ghost',onclick:async()=>{
    const synced=await setSetting('openrouterKey','');status.textContent=synced?'Ключ удалён из аккаунта.':'Ключ удалён с этого устройства. Синхронизация аккаунта временно недоступна.';toast('Ключ удалён');
  }},'Удалить ключ');
  const apiCard=h('div',{class:'card nova-settings-card'},h('div',{},h('b',{},'OpenRouter'),h('small',{},'Единый ключ ИИ для всех ваших устройств.')),field,h('div',{class:'row'},save,clearKey),status);
  const stats=h('div',{class:'card nova-settings-card'},h('b',{},'Расход и лимиты'),h('small',{},'Статистика по текущему ключу.'),h('div',{class:'or-stats-body'},'Нажмите «Обновить».'));
  const statsBody=stats.querySelector('.or-stats-body');
  const refresh=h('button',{class:'btn',onclick:async()=>{
    const key=cache.openrouterKey||'';if(!key){statsBody.textContent='Сначала добавьте API-ключ.';return;}
    refresh.disabled=true;refresh.textContent='Загрузка…';
    try{
      const response=await fetch('https://openrouter.ai/api/v1/key',{headers:{Authorization:'Bearer '+key}});
      const json=await response.json().catch(()=>({}));if(!response.ok)throw new Error(json.error?.message||'OpenRouter: '+response.status);
      const d=json.data||{},money=n=>n==null?'—':Number(n).toFixed(4)+' USD';
      const rows=[['Остаток лимита',d.limit_remaining==null?'Не задан':money(d.limit_remaining)],['Потрачено всего',money(d.usage)],['Сегодня',money(d.usage_daily)],['За неделю',money(d.usage_weekly)],['За месяц',money(d.usage_monthly)],['Срок действия',d.expires_at?new Date(d.expires_at).toLocaleDateString('ru-RU'):'Без срока']];
      statsBody.replaceChildren(...rows.map(([a,b])=>h('div',{class:'or-stat-row'},h('span',{},a),h('b',{},b))));
    }catch(e){statsBody.textContent=e.message;}
    finally{refresh.disabled=false;refresh.textContent='Обновить';}
  }},'Обновить');stats.append(refresh);
  const profile=h('div',{class:'card nova-settings-card'},h('b',{},'Аккаунт'),h('small',{},'Вход через Google или электронную почту.'),h('button',{class:'btn',onclick:()=>window.NovaAccount?.logout?.()},'Выйти из аккаунта'));
  const backup=h('div',{class:'card nova-settings-card'},h('b',{},'Резервная копия'),h('small',{},'Скачать локальные чаты, проекты и память.'),h('button',{class:'btn',onclick:()=>exportData().catch(err=>toast('Не удалось экспортировать: '+err.message,'error'))},'Экспорт данных'));
  $('#s-body').replaceChildren(apiCard,stats,profile,backup);
}
"""
settings.write_text(s)
a=app.read_text(); anchor="    await loadSettings();"
if "syncOpenRouterKey" not in a:
    if anchor not in a: raise SystemExit("app startup anchor missing")
    a=a.replace(anchor,anchor+"\n    try { await window.NovaAccount?.syncOpenRouterKey?.(); } catch(e) { console.warn('Account key sync:',e); }",1)
app.write_text(a)
c=css.read_text()
c=re.sub(r"\.bottom-nav::before\s*\{.*?\n\}",".bottom-nav::before { content:none !important; display:none !important; }",c,count=1,flags=re.S)
c=c.replace(""".nav-item.active {
  color: #fff;
  filter: drop-shadow(0 1px 8px rgba(142,133,255,.36));
}""",""".nav-item.active {
  color:#fff;background:linear-gradient(145deg,rgba(255,255,255,.18),rgba(255,255,255,.055));
  border:1px solid rgba(255,255,255,.20);border-radius:16px;
  box-shadow:inset 0 1px rgba(255,255,255,.22),0 4px 16px rgba(0,0,0,.16);filter:none;
}""")
c=c.replace(".nav-item.active .i { transform: translateY(-1px) scale(1.10); filter: drop-shadow(0 0 7px rgba(124,211,255,.45)); }",".nav-item.active .i { transform:translateY(-1px) scale(1.06);filter:none;}")
c+="\n.nova-settings-card{display:grid;gap:12px;padding:17px;border-radius:21px}.nova-settings-card small{display:block;color:var(--muted,#a1a1aa);font-size:12px;line-height:1.5}\n"
css.write_text(c)
html.write_text(html.read_text().replace("v1.3 · Liquid update","v1.6 · Account sync"))
for sw in root.rglob("service-worker.js"):
    sw.write_text(re.sub(r"nova-ai-liquid-v\d+","nova-ai-liquid-v16",sw.read_text()))
print("Account sync, Google login, compact settings and glass navigation patched.")
