from pathlib import Path
p=next(Path("source").rglob("boot.js"))
s=p.read_text(encoding="utf-8")
if "if (initialMessage) say(initialMessage);" not in s:
    needle="    const back = encodeURIComponent(window.NovaAuth ? 'novaai://auth-callback' : (location.origin + location.pathname));"
    if needle not in s: raise SystemExit("Login redirect anchor missing")
    s=s.replace(needle,"    if (initialMessage) say(initialMessage);\n"+needle,1)
p.write_text(s,encoding="utf-8")
print("OAuth callback failure is visible immediately instead of being hidden behind the login promise.")
