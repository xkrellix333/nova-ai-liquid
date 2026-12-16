from pathlib import Path
import re

root = Path("source")
html = next(root.rglob("index.html"))
base = html.parent
js = base / "js"
boot = js / "boot.js"
chat = js / "chat.js"
history = js / "history.js"
app = js / "app.js"
settings = js / "settings.js"
p = html.read_text(encoding="utf-8")
b = boot.read_text(encoding="utf-8")
c = chat.read_text(encoding="utf-8")

# OAuth uses PKCE: keep the verifier in the app WebView before opening the browser.
old = """    f.querySelector('[data-google-login]').onclick = () => {
      const url = URL_ + '/auth/v1/authorize?provider=google&redirect_to=' + back + '&prompt=select_account';
      if (window.NovaAuth?.open) window.NovaAuth.open(url); else location.href = url;
    };"""
new = """    f.querySelector('[data-google-login]').onclick = async () => {
      const button = f.querySelector('[data-google-login]');
      button.disabled = true; say('Открываю Google…');
      try {
        const bytes = crypto.getRandomValues(new Uint8Array(32));
        const verifier = btoa(String.fromCharCode(...bytes)).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'');
        const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier));
        const challenge = btoa(String.fromCharCode(...new Uint8Array(digest))).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'');
        localStorage.setItem('nova_pkce_verifier', verifier);
        const redirect = window.NovaAuth ? 'novaai://auth-callback' : (location.origin + location.pathname);
        const url = URL_ + '/auth/v1/authorize?provider=google&redirect_to=' + encodeURIComponent(redirect) +
          '&code_challenge=' + encodeURIComponent(challenge) + '&code_challenge_method=s256&prompt=select_account';
        if (window.NovaAuth?.open) window.NovaAuth.open(url); else location.href = url;
      } catch (error) { say('Не удалось открыть Google: ' + error.message); button.disabled = false; }
    };"""
if old not in b:
    raise SystemExit("Google login handler not found.")
b = b.replace(old, new, 1)

start = b.find("// Переход по ссылке из письма")
end = b.find("if (!session) await login();", start)
if start < 0 or end < 0:
    raise SystemExit("OAuth callback block not found.")
callback = """// OAuth callback: Supabase PKCE query code and legacy access-token fragment.
const callbackParams = new URLSearchParams(location.search.slice(1));
const hashParams = new URLSearchParams(location.hash.slice(1));
try {
  if (callbackParams.get('code')) {
    const verifier = localStorage.getItem('nova_pkce_verifier');
    if (!verifier) throw new Error('Не найден код подтверждения. Повторите вход через Google.');
    const result = await auth('token?grant_type=pkce', {
      auth_code: callbackParams.get('code'), code_verifier: verifier
    });
    localStorage.removeItem('nova_pkce_verifier');
    save(result);
    history.replaceState(null, '', location.pathname);
  } else if (hashParams.get('access_token')) {
    const access = hashParams.get('access_token');
    const refresh = hashParams.get('refresh_token');
    const user = await auth('user', undefined, access, 'GET');
    save({ access_token: access, refresh_token: refresh, expires_in: +(hashParams.get('expires_in') || 3600), user });
    history.replaceState(null, '', location.pathname);
  } else if (callbackParams.get('error_description') || hashParams.get('error_description')) {
    throw new Error(callbackParams.get('error_description') || hashParams.get('error_description'));
  }
} catch (error) {
  localStorage.removeItem('nova_pkce_verifier');
  console.error('NOVA OAuth callback:', error);
  window.__novaAuthCallbackError = String(error.message || error);
}
"""
b = b[:start] + callback + b[end:]
b = b.replace("if (!session) await login();", "if (!session) { await login(); if (window.__novaAuthCallbackError) document.querySelector('.nova-auth-status,[role=status]')?.replaceChildren(window.__novaAuthCallbackError); }", 1)

# OpenRouter's free router supports image input, but choose a dedicated free vision model for deterministic photo handling.
needle = "body: JSON.stringify({ model: 'openrouter/free', messages:"
replacement = "body: JSON.stringify({ model: path === 'vision' ? 'nvidia/nemotron-3.5-super-vl:free' : 'openrouter/free', messages:"
if needle not in b:
    raise SystemExit("OpenRouter request body not found.")
b = b.replace(needle, replacement, 1)

# Downscale photos with a fallback for Android WebViews without createImageBitmap.
old_shrink = """async function shrink(blob) {
  const img = await createImageBitmap(blob), k = Math.min(1, 1600 / Math.max(img.width, img.height));
  const c = document.createElement('canvas'); c.width = img.width * k; c.height = img.height * k;
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  return new Promise(ok => c.toBlob(ok, 'image/jpeg', 0.85));
}"""
new_shrink = """async function shrink(blob) {
  let source, width, height, cleanup = () => {};
  if ('createImageBitmap' in window) {
    try { source = await createImageBitmap(blob); width = source.width; height = source.height; cleanup = () => source.close?.(); } catch {}
  }
  if (!source) {
    const url = URL.createObjectURL(blob), image = new Image();
    cleanup = () => URL.revokeObjectURL(url);
    await new Promise((resolve, reject) => { image.onload = resolve; image.onerror = () => reject(new Error('Не удалось прочитать фото. Выберите JPG или PNG.')); image.src = url; });
    source = image; width = image.naturalWidth; height = image.naturalHeight;
  }
  if (!width || !height) { cleanup(); throw new Error('Не удалось определить размер фото.'); }
  const scale = Math.min(1, 1600 / Math.max(width, height));
  const canvas = document.createElement('canvas');
  canvas.width = Math.max(1, Math.round(width * scale)); canvas.height = Math.max(1, Math.round(height * scale));
  const context = canvas.getContext('2d');
  if (!context) { cleanup(); throw new Error('Обработка фото недоступна.'); }
  context.drawImage(source, 0, 0, canvas.width, canvas.height); cleanup();
  return new Promise((resolve, reject) => canvas.toBlob(result => result ? resolve(result) : reject(new Error('Не удалось подготовить фото.')), 'image/jpeg', 0.84));
}"""
if old_shrink not in b:
    raise SystemExit("Photo shrink function not found.")
b = b.replace(old_shrink, new_shrink, 1)
boot.write_text(b, encoding="utf-8")

# Infer image MIME from file extension when Android's document provider returns an empty type.
old_listener = """  for (const i of [el.file, el.imgfile]) i.addEventListener('change', () => { Promise.all([...i.files].map(async f => new File([await f.arrayBuffer()], f.name, { type: f.type || (/\\.(jpe?g|png|webp)$/i.test(f.name) || i === el.imgfile ? 'image/jpeg' : '') }))).then(addFiles).catch(() => toast('Не удалось прочитать файл')).finally(() => i.value = ''); });"""
new_listener = """  for (const i of [el.file, el.imgfile]) i.addEventListener('change', async () => {
    const selected = Array.from(i.files || []);
    if (!selected.length) return;
    try {
      const normalized = await Promise.all(selected.map(async file => {
        const ext = (file.name.split('.').pop() || '').toLowerCase();
        const inferred = ({jpg:'image/jpeg',jpeg:'image/jpeg',png:'image/png',webp:'image/webp',gif:'image/gif',heic:'image/heic',heif:'image/heif',pdf:'application/pdf',txt:'text/plain',md:'text/markdown',csv:'text/csv',json:'application/json'})[ext] || '';
        const type = file.type || inferred || (i === el.imgfile ? 'image/jpeg' : 'application/octet-stream');
        return new File([await file.arrayBuffer()], file.name || ('attachment.' + (ext || 'bin')), { type, lastModified: file.lastModified || Date.now() });
      }));
      addFiles(normalized);
    } catch (error) {
      console.error('NOVA file picker:', error);
      toast('Не удалось прочитать выбранный файл. Попробуйте ещё раз.', 'error');
    } finally { i.value = ''; }
  });"""
if old_listener not in c:
    raise SystemExit("Image/file picker handler not found.")
c = c.replace(old_listener, new_listener, 1)
chat.write_text(c, encoding="utf-8")

# Avoid requiring a Supabase table that is not part of the APK; retain the API key locally on this device.
s = settings.read_text(encoding="utf-8")
s = re.sub(r"export async function setSetting\(k,v\) \{.*?\\n\}", """export async function setSetting(k,v) {
  cache[k]=v; apply();
  await put('settings',{key:k,value:v});
}""", s, count=1, flags=re.S)
settings.write_text(s, encoding="utf-8")
a = app.read_text(encoding="utf-8")
a = re.sub(r"\\s*try \\{ await Promise\\.race\\(\\[Promise\\.resolve\\(window\\.NovaAccount\\?\\.syncOpenRouterKey\\?\\.\\(\\)\\), new Promise\\(resolve => setTimeout\\(resolve, 3000\\)\\)\\]\\); \\} catch\\(e\\) \\{ console\\.warn\\('Account key sync:',e\\); \\}", "", a)
app.write_text(a, encoding="utf-8")

# Keep old conversations without a title visible.
hist = history.read_text(encoding="utf-8")
hist = hist.replace("const items = list.filter(c => c.title.toLowerCase().includes(q));", "const items = list.filter(c => (c.title || 'Новый чат').toLowerCase().includes(q));")
history.write_text(hist, encoding="utf-8")

# Remove bottom tabs entirely and keep a compact ChatGPT-like sidebar.
p = re.sub(r'<nav class="bottom-nav".*?</nav>\s*', '', p, count=1, flags=re.S)
if '<nav class="bottom-nav"' in p:
    raise SystemExit("Bottom navigation could not be removed.")
drawer = '''<aside id="drawer" aria-label="Меню">
  <div class="d-head"><div class="d-mark">N</div><div><b>NOVA AI</b><small>AI assistant</small></div></div>
  <button class="btn primary wide" id="d-new">＋ Новый чат</button>
  <button class="d-item" data-go="chat"><svg class="i"><use href="#i-chat"/></svg>Чат</button>
  <button class="d-item" data-go="history"><svg class="i"><use href="#i-history"/></svg>История чатов</button>
  <label class="d-search"><svg class="i"><use href="#i-search"/></svg><input id="d-search" type="search" placeholder="Поиск по чатам…" autocomplete="off"></label>
  <div class="d-section-title">Недавние</div>
  <div id="d-history" class="d-history"><div class="d-empty">Загрузка истории…</div></div>
  <div class="d-bottom"><button class="d-item" data-go="settings"><svg class="i"><use href="#i-settings"/></svg>Настройки</button></div>
</aside>'''
p, count = re.subn(r'<aside id="drawer".*?</aside>', drawer, p, count=1, flags=re.S)
if count != 1:
    raise SystemExit("Sidebar replacement failed.")
p = p.replace('<meta name="theme-color" content="#080912">', '<meta name="theme-color" content="#000000">')
style = r'''
<style id="nova-v3-pure-black-liquid">
:root{color-scheme:dark;--bg:#000;--nova-glass:rgba(24,24,28,.72)}
html,body{background:#000!important}body{background:#000!important;color:#f5f5f7}
#app,main,.screen,#screen-chat,#c-scroll{background:#000!important}
.topbar{background:rgba(0,0,0,.76)!important;border-bottom:1px solid rgba(255,255,255,.08)!important;backdrop-filter:blur(28px) saturate(160%);-webkit-backdrop-filter:blur(28px) saturate(160%)}
.composer{background:linear-gradient(180deg,transparent,rgba(0,0,0,.92) 30%)!important}
.composer .cbox{background:linear-gradient(145deg,rgba(48,48,54,.70),rgba(18,18,22,.82))!important;border:1px solid rgba(255,255,255,.17)!important;border-radius:26px!important;box-shadow:inset 0 1px rgba(255,255,255,.16),0 14px 42px rgba(0,0,0,.55)!important;backdrop-filter:blur(30px) saturate(170%);-webkit-backdrop-filter:blur(30px) saturate(170%)}
.card,.search,.notice,.chip{background:linear-gradient(145deg,rgba(255,255,255,.075),rgba(255,255,255,.018))!important;border:1px solid rgba(255,255,255,.10)!important;box-shadow:inset 0 1px rgba(255,255,255,.07),0 12px 32px rgba(0,0,0,.30)!important;backdrop-filter:blur(22px) saturate(150%);-webkit-backdrop-filter:blur(22px) saturate(150%)}
.msg.assistant .bubble{background:transparent!important;border:0!important;box-shadow:none!important;padding-left:0!important;padding-right:0!important}
.msg.user{justify-content:flex-end}.msg.user .bubble{max-width:min(86%,640px);background:linear-gradient(145deg,rgba(48,48,54,.82),rgba(28,28,32,.90))!important;border:1px solid rgba(255,255,255,.10)!important;border-radius:23px!important;box-shadow:inset 0 1px rgba(255,255,255,.08),0 8px 24px rgba(0,0,0,.28)!important}
#drawer{width:min(88vw,330px)!important;background:rgba(15,15,18,.94)!important;border-right:1px solid rgba(255,255,255,.12)!important;backdrop-filter:blur(36px) saturate(170%)!important;-webkit-backdrop-filter:blur(36px) saturate(170%)!important;box-shadow:24px 0 70px rgba(0,0,0,.65),inset -1px 0 rgba(255,255,255,.04)!important;overflow:hidden}
.d-head{display:flex;align-items:center;gap:13px;padding:8px 8px 18px;border-bottom:1px solid rgba(255,255,255,.08);margin-bottom:8px}
.d-head b{display:block;font-size:16px;letter-spacing:.02em}.d-head small{display:block;color:#96969e;font-size:11px;margin-top:4px}
.d-mark{width:42px;height:42px;display:grid;place-items:center;border-radius:14px;background:linear-gradient(145deg,rgba(255,255,255,.19),rgba(255,255,255,.035));border:1px solid rgba(255,255,255,.19);box-shadow:inset 0 1px rgba(255,255,255,.22);font-weight:850;font-size:20px}
#d-new{flex:none;margin:2px 0 8px!important;background:linear-gradient(145deg,rgba(255,255,255,.17),rgba(255,255,255,.055))!important;border:1px solid rgba(255,255,255,.19)!important;box-shadow:inset 0 1px rgba(255,255,255,.18),0 8px 24px rgba(0,0,0,.32)!important}
.d-item{flex:none;min-height:43px!important;border:1px solid transparent!important;border-radius:13px!important;color:rgba(245,245,247,.86)!important}
.d-item.active,.d-item:active{background:rgba(255,255,255,.09)!important;border-color:rgba(255,255,255,.09)!important;color:#fff!important}
.d-search{flex:none;display:flex;align-items:center;gap:9px;margin:8px 1px 2px;padding:10px 12px;border-radius:13px;background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.09);color:#a8a8b0}
.d-search .i{width:17px;height:17px;flex:none}.d-search input{width:100%;min-width:0;background:transparent;border:0;outline:0;color:#fff;font:inherit;font-size:13px}
.d-section-title{flex:none;padding:10px 9px 3px;color:#85858e;text-transform:uppercase;letter-spacing:.11em;font-size:10px;font-weight:700}
.d-history{flex:1;min-height:60px;overflow:auto;overscroll-behavior:contain;display:flex;flex-direction:column;gap:3px;padding:0 1px 8px}
.d-history-item{display:flex;align-items:center;width:100%;min-height:39px;padding:8px 10px;border:1px solid transparent;border-radius:11px;background:transparent;color:#e8e8eb;text-align:left;font:inherit;font-size:12px;line-height:1.35}
.d-history-item:active,.d-history-item:hover{background:rgba(255,255,255,.075);border-color:rgba(255,255,255,.06)}
.d-history-item span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.d-empty{padding:12px 10px;color:#85858e;font-size:12px;line-height:1.5}.d-bottom{flex:none;padding-top:8px;border-top:1px solid rgba(255,255,255,.08)}
#scrim{background:rgba(0,0,0,.72)!important;backdrop-filter:blur(4px)}
.nova-auth-overlay{background:rgba(0,0,0,.92)!important}.nova-auth-card{background:linear-gradient(145deg,rgba(36,36,42,.96),rgba(12,12,15,.98))!important}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{transition:none!important;animation:none!important}}
</style>
'''
if 'nova-v3-pure-black-liquid' not in p:
    p = p.replace('</head>', style + '\n</head>')
html.write_text(p, encoding="utf-8")

# Remove stale bottom navigation behavior and update the offline cache.
a = app.read_text(encoding="utf-8")
a = re.sub(r"\s*const navIndex = \['chat', 'history', 'projects', 'memory', 'tools'\].*?;\s*document.querySelector\('\.bottom-nav'\)\?\.classList\.toggle\('nav-hidden', navIndex < 0\);", "", a, count=1, flags=re.S)
app.write_text(a, encoding="utf-8")
for sw in root.rglob("service-worker.js"):
    t = sw.read_text(encoding="utf-8")
    t = re.sub(r"nova-ai-liquid-v[0-9]+", "nova-ai-liquid-v23", t)
    t = re.sub(r"nova-v[0-9]+", "nova-v23", t)
    sw.write_text(t, encoding="utf-8")

if re.search(r'<nav class="bottom-nav"', html.read_text(encoding="utf-8")):
    raise SystemExit("Bottom navigation survived NOVA v3.")
if "nova-v3-pure-black-liquid" not in html.read_text(encoding="utf-8"):
    raise SystemExit("Pure black glass style was not installed.")
print("NOVA v3: pure black glass UI, PKCE Google callback, robust image picker and dedicated free vision model.")
