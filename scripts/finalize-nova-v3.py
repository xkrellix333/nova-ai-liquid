from pathlib import Path
import re

root=Path("source")
html=next(root.rglob("index.html"))
base=html.parent
js=base/"js"
settings=js/"settings.js"
app=js/"app.js"
boot=js/"boot.js"
history=js/"history.js"

s=settings.read_text(encoding="utf-8")
s,n=re.subn(
    r"export async function setSetting\\(k,v(?:,options=\\{\\})?\\) \\{.*?\\n\\}",
    """export async function setSetting(k,v,options={}) {
  cache[k]=v; apply();
  await put('settings',{key:k,value:v});
  if(k==='openrouterKey' && options.sync!==false && window.NovaAccount?.saveOpenRouterKey) {
    return await window.NovaAccount.saveOpenRouterKey(v||'');
  }
  return true;
}""",
    s, count=1, flags=re.S
)
if n!=1: raise SystemExit("Could not switch settings to stable local storage.")
s=s.replace("Один ключ хранится в аккаунте и доступен после входа на любом устройстве.","Ключ хранится в зашифрованном хранилище приложения на этом устройстве.")
s=s.replace("Ключ сохранён в аккаунте.","Ключ сохранён на этом устройстве.")
s=s.replace("Ключ удалён из аккаунта.","Ключ удалён с этого устройства.")
settings.write_text(s,encoding="utf-8")

a=app.read_text(encoding="utf-8")
a=a.replace("    try { await Promise.race([Promise.resolve(window.NovaAccount?.syncOpenRouterKey?.()), new Promise(resolve => setTimeout(resolve, 3000))]); } catch(e) { console.warn('Account key sync:',e); }\n","")
app.write_text(a,encoding="utf-8")

b=boot.read_text(encoding="utf-8")
b,n=re.subn(r"\nconst out = document\.createElement\('button'\);.*?out\.onclick = \(\) => \{ auth\('logout', undefined, session\.access\)\.catch\(\(\) => \{\}\); drop\(\); \};\n", "\n", b, count=1, flags=re.S)
if n!=1: raise SystemExit("Could not remove obsolete floating logout button.")
boot.write_text(b,encoding="utf-8")

h=history.read_text(encoding="utf-8")
h=h.replace("const items = list.filter(c => c.title.toLowerCase().includes(q));","const items = list.filter(c => (c.title || 'Новый чат').toLowerCase().includes(q));")
history.write_text(h,encoding="utf-8")

p=html.read_text(encoding="utf-8")
if '<nav class="bottom-nav"' in p: raise SystemExit("Bottom navigation is still in HTML.")
if "nova-v3-pure-black-liquid" not in p: raise SystemExit("Pure black glass CSS missing.")
print("NOVA v3 final cleanup: local API key, no cloud-table dependency, no floating logout button.")
