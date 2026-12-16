from pathlib import Path
p=next(Path("source").rglob("boot.js"))
s=p.read_text()
s=s.replace("function login() {","function login(initialMessage = '') {")
s=s.replace("if (!session) { await login(); if (window.__novaAuthCallbackError) document.querySelector('.nova-auth-status,[role=status]')?.replaceChildren(window.__novaAuthCallbackError); }","if (!session) await login(window.__novaAuthCallbackError || '');")
p.write_text(s)
