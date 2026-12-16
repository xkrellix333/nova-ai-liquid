from pathlib import Path
import re

root = Path("source")
html = next(root.rglob("index.html"))
base = html.parent
db = base / "js" / "database.js"
hist = base / "js" / "history.js"
if not db.is_file() or not hist.is_file():
    raise SystemExit("NOVA database/history modules not found")

# Stable device-local database. Keep old account-scoped DBs intact and copy their
# records into the stable DB so signing in/out cannot switch the visible history.
db.write_text(r'''// Device-local IndexedDB: data stays available across NOVA account changes.
const NAME = 'nova-ai-local', VERSION = 1;
export const STORES = ['conversations', 'messages', 'memories', 'projects', 'settings'];
let dbp = null;
export const uid = () => (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2));

function openNamed(name) {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(name, VERSION);
    req.onupgradeneeded = () => {
      const d = req.result;
      if (!d.objectStoreNames.contains('conversations')) d.createObjectStore('conversations', { keyPath: 'id' }).createIndex('updatedAt', 'updatedAt');
      if (!d.objectStoreNames.contains('messages')) d.createObjectStore('messages', { keyPath: 'id' }).createIndex('conversationId', 'conversationId');
      if (!d.objectStoreNames.contains('memories')) d.createObjectStore('memories', { keyPath: 'id' });
      if (!d.objectStoreNames.contains('projects')) d.createObjectStore('projects', { keyPath: 'id' });
      if (!d.objectStoreNames.contains('settings')) d.createObjectStore('settings', { keyPath: 'key' });
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error || new Error('Не удалось открыть локальную базу'));
    req.onblocked = () => reject(new Error('База заблокирована другой вкладкой'));
  });
}
function readAll(db, store) {
  return new Promise(resolve => {
    if (!db.objectStoreNames.contains(store)) return resolve([]);
    const req = db.transaction(store, 'readonly').objectStore(store).getAll();
    req.onsuccess = () => resolve(req.result || []);
    req.onerror = () => resolve([]);
  });
}
async function migrateLegacy(target) {
  const marker = 'nova_local_db_migrated_v1';
  if (localStorage.getItem(marker) === '1') return;
  let names = ['nova-ai-guest'];
  try {
    if (indexedDB.databases) {
      const all = await indexedDB.databases();
      names = [...new Set([...names, ...all.map(x => x.name).filter(n => /^nova-ai-.+/.test(n) && n !== NAME)])];
    } else {
      const uidNow = localStorage.getItem('nova_uid');
      if (uidNow) names.push('nova-ai-' + uidNow);
    }
  } catch {}
  for (const name of names) {
    let old;
    try {
      old = await openNamed(name);
      const rows = {};
      for (const store of STORES) rows[store] = await readAll(old, store);
      const stores = STORES.filter(s => rows[s].length);
      if (stores.length) await new Promise((resolve, reject) => {
        const tx = target.transaction(stores, 'readwrite');
        for (const store of stores) for (const item of rows[store]) tx.objectStore(store).put(item);
        tx.oncomplete = resolve; tx.onerror = () => reject(tx.error); tx.onabort = () => reject(tx.error);
      });
    } catch (e) { console.warn('NOVA: legacy database migration skipped', name, e); }
    finally { if (old) old.close(); }
  }
  localStorage.setItem(marker, '1');
}
export function openDB() {
  if (dbp) return dbp;
  dbp = openNamed(NAME).then(async d => { await migrateLegacy(d); return d; }).catch(e => { dbp = null; throw e; });
  return dbp;
}
function tx(store, mode, fn) {
  return openDB().then(db => new Promise((res, rej) => {
    const t = db.transaction(store, mode);
    let out;
    const rq = fn(t.objectStore(store));
    if (rq) rq.onsuccess = () => { out = rq.result; };
    t.oncomplete = () => res(out);
    t.onerror = () => rej(t.error);
    t.onabort = () => rej(t.error || new Error('Транзакция прервана'));
  }));
}
export const put = (s, v) => tx(s, 'readwrite', o => o.put(v));
export const get = (s, k) => tx(s, 'readonly', o => o.get(k));
export const getAll = s => tx(s, 'readonly', o => o.getAll());
export const del = (s, k) => tx(s, 'readwrite', o => o.delete(k));
export const clear = s => tx(s, 'readwrite', o => o.clear());
export const getByIndex = (s, i, k) => tx(s, 'readonly', o => o.index(i).getAll(k));
export const deleteByIndex = (s, i, k) => tx(s, 'readwrite', o => {
  const rq = o.index(i).openCursor(IDBKeyRange.only(k));
  rq.onsuccess = () => { const c = rq.result; if (c) { c.delete(); c.continue(); } };
});
''', encoding="utf-8")

# Remove the bottom navigation and make the drawer the primary navigation surface.
page = html.read_text(encoding="utf-8")
page, count = re.subn(r'<nav class="bottom-nav".*?</nav>\s*', '', page, count=1, flags=re.S)
if count != 1:
    raise SystemExit("Could not find the bottom navigation to replace")
drawer = '''<aside id="drawer" aria-label="Меню">
  <div class="d-head"><div class="d-mark">N</div><div><b>NOVA AI</b><small>Ваш помощник</small></div></div>
  <button class="btn primary wide" id="d-new">＋ Новый чат</button>
  <button class="d-item" data-go="chat"><svg class="i"><use href="#i-chat"/></svg>Чат</button>
  <button class="d-item" data-go="history"><svg class="i"><use href="#i-history"/></svg>Все чаты</button>
  <label class="d-search"><svg class="i"><use href="#i-search"/></svg><input id="d-search" type="search" placeholder="Найти чат…" autocomplete="off"></label>
  <div class="d-section-title">Недавние</div>
  <div id="d-history" class="d-history"><div class="d-empty">Загрузка истории…</div></div>
  <div class="d-bottom"><button class="d-item" data-go="settings"><svg class="i"><use href="#i-settings"/></svg>Настройки</button></div>
</aside>'''
page, count = re.subn(r'<aside id="drawer".*?</aside>', drawer, page, count=1, flags=re.S)
if count != 1:
    raise SystemExit("Could not find the sidebar drawer")
page = page.replace('<meta name="theme-color" content="#07070c">','<meta name="theme-color" content="#080912">')
style = r'''
<style id="nova-chat-layout-v2">
:root{--nova-glass:rgba(20,22,39,.72)}
body{background:radial-gradient(ellipse at 12% 0%,rgba(110,91,230,.15),transparent 42%),radial-gradient(ellipse at 100% 90%,rgba(49,190,205,.08),transparent 38%),#080912}
#app{min-height:var(--app-h,100dvh)}
main{min-height:0;flex:1}
.topbar{background:rgba(9,11,22,.72)!important;backdrop-filter:blur(28px) saturate(170%);-webkit-backdrop-filter:blur(28px) saturate(170%);border-bottom:1px solid rgba(255,255,255,.08)!important}
.cbox,.card,.search{background:linear-gradient(145deg,rgba(255,255,255,.085),rgba(255,255,255,.025))!important;border:1px solid rgba(255,255,255,.11)!important;box-shadow:0 14px 42px rgba(0,0,0,.20),inset 0 1px rgba(255,255,255,.08);backdrop-filter:blur(22px) saturate(145%);-webkit-backdrop-filter:blur(22px) saturate(145%)}
.composer{background:linear-gradient(180deg,transparent,rgba(8,9,18,.9) 22%)!important}
#drawer{width:min(86vw,340px);gap:7px;background:rgba(12,14,27,.91)!important;backdrop-filter:blur(34px) saturate(180%)!important;-webkit-backdrop-filter:blur(34px) saturate(180%)!important;border-right:1px solid rgba(255,255,255,.12)!important;box-shadow:24px 0 70px rgba(0,0,0,.42),inset -1px 0 rgba(255,255,255,.04);overflow:hidden}
.d-head{display:flex;align-items:center;gap:13px;padding:7px 7px 18px;border-bottom:1px solid rgba(255,255,255,.08);margin-bottom:7px}
.d-head b{display:block;font-size:16px;letter-spacing:.02em}.d-head small{display:block;color:var(--mu,#9b9caf);font-size:11px;margin-top:4px}
.d-mark{width:42px;height:42px;display:grid;place-items:center;border-radius:15px;background:linear-gradient(145deg,rgba(151,139,255,.42),rgba(75,211,220,.22));border:1px solid rgba(255,255,255,.2);box-shadow:inset 0 1px rgba(255,255,255,.25),0 6px 22px rgba(107,95,230,.2);font-weight:900;font-size:21px}
#d-new{flex:none;margin:2px 0 8px;border:1px solid rgba(255,255,255,.17)!important;background:linear-gradient(110deg,rgba(120,104,238,.72),rgba(46,160,178,.55))!important;box-shadow:inset 0 1px rgba(255,255,255,.2),0 8px 24px rgba(79,76,190,.2)}
.d-item{flex:none;min-height:43px!important;border:1px solid transparent!important;border-radius:13px!important;color:rgba(238,240,255,.82)!important}
.d-item.active{background:linear-gradient(110deg,rgba(143,125,255,.20),rgba(83,200,211,.10))!important;border-color:rgba(255,255,255,.09)!important;color:#fff!important}
.d-search{flex:none;display:flex;align-items:center;gap:9px;margin:8px 1px 2px;padding:10px 12px;border-radius:13px;background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.09);color:#aeb3c9}
.d-search .i{width:17px;height:17px;flex:none}.d-search input{width:100%;min-width:0;background:transparent;border:0;outline:0;color:#fff;font:inherit;font-size:13px}
.d-section-title{flex:none;padding:10px 9px 3px;color:#858ba5;text-transform:uppercase;letter-spacing:.11em;font-size:10px;font-weight:700}
.d-history{flex:1;min-height:60px;overflow:auto;overscroll-behavior:contain;display:flex;flex-direction:column;gap:3px;padding:0 1px 8px}
.d-history-item{display:flex;align-items:center;width:100%;min-height:39px;padding:8px 10px;border:1px solid transparent;border-radius:11px;background:transparent;color:#e8eaf5;text-align:left;font:inherit;font-size:12px;line-height:1.35}
.d-history-item:active,.d-history-item:hover{background:rgba(255,255,255,.075);border-color:rgba(255,255,255,.06)}
.d-history-item span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.d-empty{padding:12px 10px;color:#858ba5;font-size:12px;line-height:1.5}
.d-bottom{flex:none;padding-top:8px;border-top:1px solid rgba(255,255,255,.08)}
#scrim{background:rgba(1,2,10,.64)!important;backdrop-filter:blur(3px)}
.icon-btn,.send,.btn{transition:transform .2s ease,background .2s ease,box-shadow .2s ease}
.icon-btn:active,.send:active,.btn:active{transform:scale(.95)}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
</style>
'''
if 'nova-chat-layout-v2' not in page:
    page = page.replace('</head>', style + '\n</head>')
html.write_text(page, encoding="utf-8")

# Render the same recent-chat list in the sidebar and the full history screen.
s = hist.read_text(encoding="utf-8")
if "function renderDrawerHistory" not in s:
    marker = "export async function renderHistory() {"
    helper = r'''
let drawerQuery = '';
function renderDrawerHistory(list) {
  const drawer = document.querySelector('#d-history');
  if (!drawer) return;
  const filtered = list.filter(c => (c.title || 'Новый чат').toLowerCase().includes(drawerQuery)).slice(0, 30);
  if (!filtered.length) {
    drawer.replaceChildren(h('div', { class: 'd-empty' }, drawerQuery ? 'Ничего не найдено' : 'Здесь появятся ваши недавние чаты.'));
    return;
  }
  drawer.replaceChildren(...filtered.map(c => h('button', {
    class: 'd-history-item', type: 'button', title: c.title || 'Новый чат',
    onclick: () => document.dispatchEvent(new CustomEvent('nova:open', { detail: { id: c.id } }))
  }, h('span', {}, c.title || 'Новый чат'))));
}
'''
    if marker not in s: raise SystemExit("History renderer entry not found")
    s = s.replace(marker, helper + marker, 1)
s = s.replace("  $('#h-search').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); renderHistory(); });",
"""  $('#h-search').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); renderHistory(); });
  document.querySelector('#d-search')?.addEventListener('input', e => { drawerQuery = e.target.value.trim().toLowerCase(); renderHistory(); });""")
s = s.replace("    const pn = Object.fromEntries(projects.map(p => [p.id, p.name]));",
"""    const pn = Object.fromEntries(projects.map(p => [p.id, p.name]));
    renderDrawerHistory(list);""")
s = s.replace(
    "  await put('conversations', c); return c;",
    "  await put('conversations', c); document.dispatchEvent(new Event('nova:history-changed')); return c;"
)
s = s.replace(
    "export const touchConversation = c => { c.updatedAt = Date.now(); return put('conversations', c); };",
    "export const touchConversation = async c => { c.updatedAt = Date.now(); await put('conversations', c); document.dispatchEvent(new Event('nova:history-changed')); };"
)
s = s.replace(
    "  document.querySelector('#d-search')?.addEventListener('input', e => { drawerQuery = e.target.value.trim().toLowerCase(); renderHistory(); });",
    "  document.querySelector('#d-search')?.addEventListener('input', e => { drawerQuery = e.target.value.trim().toLowerCase(); renderHistory(); });\n  document.addEventListener('nova:history-changed', renderHistory);\n  renderHistory();"
)
hist.write_text(s, encoding="utf-8")

# Give the app full height after removing the footer navigation.
maincss = base / "css" / "main.css"
if maincss.exists():
    c = maincss.read_text(encoding="utf-8")
    c += "\n/* NOVA v2: sidebar-only navigation */\n#app{min-height:var(--app-h,100dvh)}main{flex:1;min-height:0}.screen{min-height:0}\n"
    maincss.write_text(c, encoding="utf-8")

print("NOVA v2 layout applied: bottom bar removed, glass sidebar and live recent-chat history added; local database unified.")
