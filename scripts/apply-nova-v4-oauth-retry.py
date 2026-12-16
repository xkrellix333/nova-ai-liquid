from pathlib import Path
p=next(Path("source").rglob("boot.js"))
s=p.read_text(encoding="utf-8")
needle="      button.disabled = true; say('Открываю Google…');"
if needle in s and "nova:resume" not in s:
    s=s.replace(needle,needle+"""
      window.addEventListener('nova:resume', () => {
        button.disabled = false;
        say('Если вход не завершился, проверьте настройки Google и попробуйте снова.');
      }, { once: true });""",1)
needle="        if (window.NovaAuth?.open) window.NovaAuth.open(url); else location.href = url;"
if needle in s and "button.isConnected" not in s:
    s=s.replace(needle,needle+"""
        setTimeout(() => { if (!session && button.isConnected) button.disabled = false; }, 30000);""",1)
s=s.replace("""  } else if (callbackParams.get('error_description') || hashParams.get('error_description')) {
    throw new Error(callbackParams.get('error_description') || hashParams.get('error_description'));
  }""","""  } else if (callbackParams.get('error_description') || hashParams.get('error_description') || callbackParams.get('error') || hashParams.get('error')) {
    throw new Error(callbackParams.get('error_description') || hashParams.get('error_description') || callbackParams.get('error') || hashParams.get('error'));
  }""")
p.write_text(s,encoding="utf-8")
print("Google sign-in button is restored on Android return and callback errors are surfaced.")
