from pathlib import Path
import re

root=Path("source")
html=next(root.rglob("index.html"))
page=html.read_text(encoding="utf-8")

# Final auth repair runs after the v2-v4 scripts, because those legacy
# patches can rewrite the login template after the earlier auth repair step.
boot = next(root.rglob("boot.js"))
b = boot.read_text(encoding="utf-8")
login_start = b.find("function login(")
login_end = b.find("\n}", login_start)
if login_start < 0 or login_end < 0:
    raise SystemExit("Final auth repair: login() was not found.")
login_block = b[login_start:login_end]
if not re.search(r'<button[^>]*data-google-login', login_block):
    forgot = '<button type="button" data-forgot-password>Забыли пароль?</button>'
    if forgot not in login_block:
        forgot = '<button type="button">Забыли пароль?</button>'
    if forgot not in login_block:
        raise SystemExit("Final auth repair: forgot-password button not found.")
    b = b.replace(forgot,
        '<button type="button" data-google-login>Войти через Google</button>' + forgot, 1)
boot.write_text(b, encoding="utf-8")


# Distinctive NOVA brand mark in the app header and browser/app metadata.
brand=r'''<div class="nova-brand" aria-label="NOVA AI">
  <span class="nova-brand-icon"><svg viewBox="0 0 48 48" aria-hidden="true">
    <path d="M24 3 29.5 18.5 45 24 29.5 29.5 24 45 18.5 29.5 3 24 18.5 18.5Z" fill="url(#novaStar)"/>
    <defs><linearGradient id="novaStar" x1="8" y1="5" x2="39" y2="44" gradientUnits="userSpaceOnUse"><stop stop-color="#fff"/><stop offset=".45" stop-color="#c9a7ff"/><stop offset="1" stop-color="#783cff"/></linearGradient></defs>
  </svg></span><span>NOVA <b>AI</b></span>
</div>'''
if "class=\"nova-brand\"" not in page:
    page,n=re.subn(r'(<button[^>]*id="menu-btn"[^>]*>.*?</button>)',lambda m:m.group(1)+brand,page,count=1,flags=re.S)
    if n!=1: raise SystemExit("Could not place NOVA brand mark in header.")
if "<title>NOVA AI</title>" not in page:
    page=re.sub(r"<title>.*?</title>","<title>NOVA AI</title>",page,count=1,flags=re.S)
if 'id="nova-v5-fluid-glass"' not in page:
    page=page.replace("</head>",r"""
<style id="nova-v5-fluid-glass">
:root{--nova-font:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif}
html,body,button,input,textarea,select{font-family:var(--nova-font)!important;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
.nova-topbar{gap:9px!important}
.nova-brand{display:flex;align-items:center;gap:8px;min-width:0;white-space:nowrap;color:#f7f2ff;font-size:15px;font-weight:650;letter-spacing:-.035em}
.nova-brand b{color:#bd91ff}
.nova-brand-icon{width:31px;height:31px;display:grid;place-items:center;border-radius:11px;background:linear-gradient(145deg,rgba(190,142,255,.35),rgba(94,49,190,.12));border:1px solid rgba(202,165,255,.35);box-shadow:inset 0 1px rgba(255,255,255,.35),0 0 22px rgba(134,73,255,.25)}
.nova-brand-icon svg{width:22px;height:22px;filter:drop-shadow(0 0 5px rgba(177,117,255,.8))}
.nova-topbar .connect-pill{margin-left:auto;min-width:0;padding-inline:12px}
.nova-topbar #new-btn{margin-left:0}
#c-scroll{scroll-behavior:smooth}
.msg{transform-origin:50% 100%;will-change:transform,opacity}
.msg.assistant{animation:novaMessageEnter .52s cubic-bezier(.2,1.1,.3,1) both}
.msg.user{animation:novaUserEnter .36s cubic-bezier(.2,1.1,.3,1) both}
.msg.assistant .bubble{position:relative;border:1px solid rgba(255,255,255,.13)!important;border-radius:21px!important;background:linear-gradient(145deg,rgba(255,255,255,.105),rgba(255,255,255,.025)),rgba(25,22,39,.46)!important;box-shadow:inset 0 1px rgba(255,255,255,.15),0 12px 32px rgba(0,0,0,.17)!important;backdrop-filter:blur(28px) saturate(175%);-webkit-backdrop-filter:blur(28px) saturate(175%)}
.msg.assistant .bubble:after{content:"";position:absolute;inset:0;pointer-events:none;border-radius:inherit;background:linear-gradient(125deg,rgba(255,255,255,.12),transparent 30%,transparent 75%,rgba(161,104,255,.08))}
.msg.assistant .md{position:relative;z-index:1}
.msg.assistant .md p{line-height:1.62}
.msg.assistant .md pre{border:1px solid rgba(255,255,255,.12);border-radius:16px;background:rgba(4,4,10,.55);backdrop-filter:blur(20px)}
.msg.assistant .md code{border-radius:5px}
.msg.user .bubble{border-radius:21px!important;background:linear-gradient(135deg,rgba(130,81,218,.32),rgba(74,54,116,.38))!important;border:1px solid rgba(196,160,255,.19)!important;box-shadow:inset 0 1px rgba(255,255,255,.16),0 8px 25px rgba(0,0,0,.16)!important;backdrop-filter:blur(25px) saturate(170%)}
@keyframes novaMessageEnter{0%{opacity:0;transform:translateY(13px) scale(.985);filter:blur(5px)}65%{opacity:1;filter:blur(0)}100%{opacity:1;transform:translateY(0) scale(1)}}
@keyframes novaUserEnter{0%{opacity:0;transform:translateY(8px) scale(.99)}100%{opacity:1;transform:translateY(0) scale(1)}}
.liquid-glass,.settings-card,.settings-api,.cbox{border-color:rgba(255,255,255,.17)!important;box-shadow:inset 0 1px rgba(255,255,255,.2),inset 0 -1px rgba(255,255,255,.035),0 14px 36px rgba(0,0,0,.22)}
.liquid-glass:before{background:radial-gradient(circle at var(--glint-x,35%) var(--glint-y,0%),rgba(255,255,255,.2),transparent 52%),linear-gradient(135deg,rgba(255,255,255,.23),transparent 38%,transparent 72%,rgba(255,255,255,.05))}
#drawer{background:linear-gradient(145deg,rgba(39,33,57,.82),rgba(8,8,14,.94))!important}
@media(max-width:370px){.nova-brand{font-size:13px;gap:5px}.nova-brand-icon{width:28px;height:28px}.nova-topbar .connect-pill{padding-inline:9px;font-size:11px}}
@media(prefers-reduced-motion:reduce){.msg.assistant,.msg.user{animation:none!important}*{scroll-behavior:auto!important}}
</style>
</head>""")

# Reference-screen visual pass: deep violet glass, luminous orbit mark, soft wave lighting.
if 'id="nova-reference-design"' not in page:
    reference_css = r"""
<style id="nova-reference-design">
:root{color-scheme:dark;--nova-purple:#7c3aed;--nova-violet:#a855f7;--nova-lilac:#c4b5fd;--nova-night:#070610;--nova-font:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif}
html,body,button,input,textarea,select{font-family:var(--nova-font)!important;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
body{font-size:15px;line-height:1.5;letter-spacing:-.012em}
h1,h2,h3,h4,b,strong{font-weight:650;letter-spacing:-.025em}
small,.muted,.hint{letter-spacing:0}
html,body{background-color:#070610!important}
body{background-image:radial-gradient(ellipse 70% 38% at 4% -4%,rgba(88,28,190,.35),transparent 72%),radial-gradient(ellipse 60% 34% at 100% 72%,rgba(91,33,182,.2),transparent 72%),radial-gradient(ellipse 90% 28% at 40% 110%,rgba(124,58,237,.17),transparent 72%),linear-gradient(155deg,#090714,#05050d 62%,#0c0719)!important;background-attachment:fixed!important}
.nova-topbar,.topbar,header{background:rgba(8,7,18,.74)!important;border-color:rgba(190,155,255,.12)!important;backdrop-filter:blur(30px) saturate(170%)!important;-webkit-backdrop-filter:blur(30px) saturate(170%)!important}
.card,.settings-card,.settings-api,.settings-group,.bubble,.cbox,.search,.modal,.drawer-panel{background:linear-gradient(145deg,rgba(47,37,72,.72),rgba(19,16,34,.76))!important;border:1px solid rgba(196,181,253,.15)!important;border-radius:22px!important;box-shadow:inset 0 1px rgba(255,255,255,.09),0 14px 38px rgba(0,0,0,.28),0 0 24px rgba(109,40,217,.06)!important;backdrop-filter:blur(25px) saturate(155%)!important;-webkit-backdrop-filter:blur(25px) saturate(155%)!important}
.msg.assistant .bubble{background:linear-gradient(145deg,rgba(43,35,67,.9),rgba(25,21,42,.84))!important;border-radius:22px!important;border-color:rgba(196,181,253,.16)!important}
.msg.user .bubble{background:linear-gradient(135deg,rgba(91,33,182,.58),rgba(59,35,105,.7))!important;border:1px solid rgba(196,181,253,.22)!important;border-radius:22px!important}
input,textarea,select,.in,.tool-input,#c-input{background:rgba(15,12,28,.72)!important;border:1px solid rgba(196,181,253,.2)!important;border-radius:16px!important;color:#f7f2ff!important}
input:focus,textarea:focus,select:focus,.in:focus,#c-input:focus{border-color:rgba(168,85,247,.8)!important;box-shadow:0 0 0 3px rgba(124,58,237,.18),0 0 22px rgba(124,58,237,.13)!important}
button,.btn,.icon-btn{border-radius:16px;transition:transform .22s ease,background .22s ease,box-shadow .22s ease}
.btn.primary,.send,.send-btn{background:linear-gradient(135deg,#9333ea,#6d28d9)!important;border:1px solid rgba(221,214,254,.28)!important;box-shadow:0 5px 22px rgba(124,58,237,.36),inset 0 1px rgba(255,255,255,.28)!important}
button:active,.btn:active{transform:scale(.97)}
.settings-group-title,.section-title{color:#c4b5fd!important;letter-spacing:.08em}
.settings-icon,.tool-icon,.nova-brand-icon{background:linear-gradient(145deg,rgba(139,92,246,.38),rgba(76,29,149,.22))!important;border:1px solid rgba(196,181,253,.28)!important;box-shadow:inset 0 1px rgba(255,255,255,.22),0 0 22px rgba(124,58,237,.2)!important}
.nova-brand{color:#faf7ff!important;letter-spacing:-.04em}
.nova-brand b{color:#c4b5fd!important}
.nova-brand-icon{border-radius:12px!important}
#drawer,.drawer,.sidebar{background:linear-gradient(160deg,rgba(23,16,42,.96),rgba(7,6,16,.98))!important;border-color:rgba(196,181,253,.14)!important;backdrop-filter:blur(32px)!important}
.voice-active .orb,.voice-orb,.voice-mic{filter:drop-shadow(0 0 18px rgba(139,92,246,.75))}
@keyframes novaPurplePulse{0%,100%{box-shadow:0 0 16px rgba(124,58,237,.22)}50%{box-shadow:0 0 34px rgba(124,58,237,.48)}}
.voice-active .orb{animation:novaPurplePulse 1.5s ease-in-out infinite}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
</style>
"""
    page = page.replace("</head>", reference_css + "\n</head>")

# Reference layout: two-button glass navigation on the bottom edge.
page = page.replace('</div><b>NOVA AI</b><p id="splash-msg">', '</div><p id="splash-msg">', 1)
nav = """<nav class="nova-bottom-nav" aria-label="Основная навигация">
  <button type="button" data-go="chat" aria-label="Чат">
    <svg class="i" aria-hidden="true"><use href="#i-chat"/></svg><span>Чат</span>
  </button>
  <button type="button" data-go="settings" aria-label="Настройки">
    <svg class="i" aria-hidden="true"><use href="#i-settings"/></svg><span>Настройки</span>
  </button>
</nav>"""
if 'class="nova-bottom-nav"' not in page:
    anchor = "</main>\\n\\n</div>\\n\\n<div id=\\"scrim\\">"
    if anchor not in page:
        raise SystemExit("Could not locate app footer insertion point for NOVA navigation.")
    page = page.replace(anchor, "</main>\\n" + nav + "\\n</div>\\n\\n<div id=\\"scrim\\">", 1)
nav_css = r"""
.nova-topbar .ttl{display:none!important}
.nova-bottom-nav{flex:none;display:grid;grid-template-columns:1fr 1fr;gap:7px;margin:8px 12px calc(8px + env(safe-area-inset-bottom));padding:7px;min-height:66px;border:1px solid rgba(202,180,255,.18);border-radius:24px;background:linear-gradient(145deg,rgba(34,26,54,.88),rgba(13,11,25,.86));box-shadow:inset 0 1px rgba(255,255,255,.12),0 12px 36px rgba(0,0,0,.28),0 0 26px rgba(109,40,217,.08);backdrop-filter:blur(30px) saturate(175%);-webkit-backdrop-filter:blur(30px) saturate(175%)}
.nova-bottom-nav [data-go]{display:flex;flex-direction:column;justify-content:center;align-items:center;gap:3px;min-width:0;min-height:50px;border:1px solid transparent;border-radius:17px;color:rgba(232,226,248,.64);font-size:11px;font-weight:560;letter-spacing:.01em;transition:background .22s ease,color .22s ease,box-shadow .22s ease,transform .22s ease}
.nova-bottom-nav [data-go] .i{width:21px;height:21px}
.nova-bottom-nav [data-go].active{color:#fff;border-color:rgba(210,190,255,.24);background:linear-gradient(135deg,rgba(139,92,246,.38),rgba(91,33,182,.24));box-shadow:inset 0 1px rgba(255,255,255,.2),0 4px 18px rgba(124,58,237,.22)}
.nova-bottom-nav [data-go]:active{transform:scale(.97)}
body.kb .nova-bottom-nav{display:none!important}
body.drawer .nova-bottom-nav{pointer-events:none;opacity:.55}
#splash .nova-wordmark{gap:18px}
#splash .nova-splash-icon{width:124px;height:124px;border-radius:32px}
#splash .nova-splash-icon svg{width:98px;height:98px}
"""
if "nova-reference-bottom-navigation" not in page:
    nav_css = '<style id="nova-reference-bottom-navigation">\\n' + nav_css + '\\n</style>\\n'
    page = page.replace("</head>", nav_css + "</head>", 1)

html.write_text(page,encoding="utf-8")

# Settings only show working features; remove dummy integrations, geolocation and "coming soon" rows.
settings=next(root.rglob("settings.js"))
s=settings.read_text(encoding="utf-8")
start=s.find("export function renderSettings() {")
if start<0: raise SystemExit("Settings renderer not found.")
s=s[:start]+r'''
export function renderSettings() {
  const styles={default:'По умолчанию',concise:'Кратко',friendly:'Дружелюбно'};
  const current=cache.assistantStyle||'default';
  const group=(name,...items)=>h('section',{class:'settings-group'},
    h('div',{class:'settings-group-title'},name),h('div',{class:'settings-card'},...items));
  const row=(ico,name,status,action)=>h('button',{class:'settings-row',type:'button',onclick:action},
    h('span',{class:'settings-icon'},ico),
    h('span',{class:'settings-copy'},h('b',{},name)),
    h('span',{class:'settings-meta'},status),
    h('span',{class:'settings-chevron'},'›'));
  const keyField=h('input',{class:'in',type:'password',placeholder:'Ключ OpenRouter (sk-or-…)',autocomplete:'off',spellcheck:'false'});
  const status=h('small',{class:'status'},cache.openrouterKey?'Ключ подключён и сохранён в аккаунте.':'Добавьте ключ, чтобы пользоваться ИИ. Он сохранится в аккаунте.');
  const save=h('button',{class:'btn primary',onclick:async()=>{
    const value=keyField.value.trim();
    if(!value.startsWith('sk-or-')){toast('Проверьте формат ключа OpenRouter','error');return;}
    save.disabled=true;
    try{await setSetting('openrouterKey',value);keyField.value='';status.textContent='Ключ сохранён в аккаунте NOVA.';toast('Ключ сохранён');}
    catch(e){status.textContent=e.message;toast(e.message,'error');}
    finally{save.disabled=false;}
  }},'Сохранить ключ');
  const erase=h('button',{class:'btn ghost',onclick:async()=>{
    try{await setSetting('openrouterKey','');status.textContent='Ключ стёрт из аккаунта.';toast('Ключ удалён');}
    catch(e){status.textContent=e.message;toast(e.message,'error');}
  }},'Стереть');
  const api=h('div',{class:'settings-api'},h('b',{},'API-ключ OpenRouter'),
    h('small',{},'Один ключ для NOVA. Он остаётся в аккаунте, пока вы не нажмёте «Стереть».'),
    keyField,h('div',{class:'row'},save,erase),status);
  const styleRow=row('✧','Стиль ответов',styles[current],async()=>{
    const next=current==='default'?'concise':current==='concise'?'friendly':'default';
    await setSetting('assistantStyle',next);renderSettings();
  });
  const memoryRow=row('▤','Память','Открыть',()=>{location.hash='memory';});
  const exportRow=row('⇩','Экспорт данных','Скачать',()=>exportData().catch(e=>toast(e.message,'error')));
  const logoutRow=row('◉','Аккаунт','Выйти',()=>window.NovaAccount?.logout?.());
  $('#s-body').replaceChildren(h('div',{class:'settings-page'},
    h('div',{class:'settings-top'},
      h('button',{class:'icon-btn liquid-glass settings-back',type:'button','aria-label':'Назад',onclick:()=>{location.hash='chat';}},'‹'),
      h('h2',{},'Настройки')),
    group('ИСКУССТВЕННЫЙ ИНТЕЛЛЕКТ',api,styleRow),
    group('ПАМЯТЬ И ДАННЫЕ',memoryRow,exportRow),
    group('АККАУНТ',logoutRow)
  ));
}
'''
settings.write_text(s,encoding="utf-8")

# Voice JS: use the native SpeechRecognizer bridge only, never browser Google speech UI.
voice=next(root.rglob("voice.js"))
voice.write_text(r'''export function startVoice(input, toast) {
  const finish=()=>document.body.classList.remove('voice-active');
  const add=text=>{
    const clean=String(text||'').trim();
    if(clean){input.value=(input.value+' '+clean).trim();input.dispatchEvent(new Event('input'));}
    finish();
  };
  window.novaSpeech=add;
  window.addEventListener('nova-voice-end',finish,{once:true});
  window.addEventListener('nova-voice-error',e=>{
    finish();
    toast(e.detail||'Не удалось распознать речь. Попробуйте ещё раз.','error');
  },{once:true});
  if(!window.NovaVoice?.start){
    toast('Голосовой ввод доступен в установленном приложении NOVA.','info');
    return;
  }
  document.body.classList.add('voice-active');
  window.NovaVoice.start();
}
''',encoding="utf-8")

# Deepen the working settings glass and use a proper app icon instead of a letter.
base=Path("web-wrapper/app/src/main")
java=base/"java/com/xkrellix/nova/MainActivity.java"
manifest=base/"AndroidManifest.xml"
if not java.exists(): raise SystemExit("Android MainActivity not generated before NOVA v5 patch.")
j=java.read_text(encoding="utf-8")
if "import android.speech.SpeechRecognizer;" not in j:
    j=j.replace("import android.app.Activity;","import android.app.Activity;\nimport android.Manifest;\nimport android.content.pm.PackageManager;\nimport android.os.Build;\nimport android.speech.SpeechRecognizer;\nimport android.speech.RecognitionListener;")
j=j.replace("private static final int VOICE_REQ = 412;","private static final int VOICE_REQ = 412;\n  private static final int VOICE_PERMISSION_REQ = 414;\n  private SpeechRecognizer novaRecognizer;")
bridge=r'''  private class NovaVoiceBridge {
    @JavascriptInterface public void start() {
      runOnUiThread(() -> beginVoiceRecognition());
    }
    @JavascriptInterface public void stop() {
      runOnUiThread(() -> {
        if (novaRecognizer != null) {
          try { novaRecognizer.cancel(); } catch (Exception ignored) {}
          try { novaRecognizer.destroy(); } catch (Exception ignored) {}
          novaRecognizer = null;
        }
        dispatchVoiceEvent("nova-voice-end", null);
      });
    }
  }

  private void dispatchVoiceEvent(String name, String detail) {
    if (web == null) return;
    String script = "window.dispatchEvent(new CustomEvent(" + JSONObject.quote(name) +
      (detail == null ? "))" : ",{detail:" + JSONObject.quote(detail) + "}))");
    web.evaluateJavascript(script, null);
  }

  private void beginVoiceRecognition() {
    if (Build.VERSION.SDK_INT >= 23 &&
        checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
      requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, VOICE_PERMISSION_REQ);
      return;
    }
    if (!SpeechRecognizer.isRecognitionAvailable(this)) {
      dispatchVoiceEvent("nova-voice-error", "На устройстве нет службы распознавания речи.");
      return;
    }
    try {
      if (novaRecognizer != null) { novaRecognizer.destroy(); novaRecognizer = null; }
      novaRecognizer = SpeechRecognizer.createSpeechRecognizer(this);
      novaRecognizer.setRecognitionListener(new RecognitionListener() {
        @Override public void onReadyForSpeech(Bundle params) {
          dispatchVoiceEvent("nova-voice-start", null);
        }
        @Override public void onBeginningOfSpeech() {}
        @Override public void onRmsChanged(float rmsdB) {}
        @Override public void onBufferReceived(byte[] buffer) {}
        @Override public void onEndOfSpeech() {}
        @Override public void onError(int error) {
          String message = error == SpeechRecognizer.ERROR_NO_MATCH ? "Не удалось разобрать речь. Попробуйте ещё раз." :
            error == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS ? "Разрешите доступ к микрофону." :
            "Распознавание остановлено. Попробуйте ещё раз.";
          dispatchVoiceEvent("nova-voice-error", message);
          if (novaRecognizer != null) { novaRecognizer.destroy(); novaRecognizer = null; }
        }
        @Override public void onResults(Bundle results) {
          ArrayList<String> matches = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
          if (matches != null && !matches.isEmpty() && web != null) {
            web.evaluateJavascript("window.novaSpeech&&window.novaSpeech(" +
              JSONObject.quote(matches.get(0)) + ");window.dispatchEvent(new Event('nova-voice-end'));", null);
          } else dispatchVoiceEvent("nova-voice-end", null);
          if (novaRecognizer != null) { novaRecognizer.destroy(); novaRecognizer = null; }
        }
        @Override public void onPartialResults(Bundle partialResults) {}
        @Override public void onEvent(int eventType, Bundle params) {}
      });
      Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
      intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
      intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ru-RU");
      intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, false);
      novaRecognizer.startListening(intent);
    } catch (Exception e) {
      dispatchVoiceEvent("nova-voice-error", "Не удалось запустить микрофон.");
      if (novaRecognizer != null) { novaRecognizer.destroy(); novaRecognizer = null; }
    }
  }

'''
j,n=re.subn(r'  private class NovaVoiceBridge \{.*?(?=  private class NovaAuthBridge \{)',bridge,j,count=1,flags=re.S)
if n!=1: raise SystemExit("Could not replace native voice bridge.")
if "VOICE_PERMISSION_REQ" in j and "onRequestPermissionsResult" not in j:
    marker="  @Override protected void onActivityResult("
    permission=r'''  @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
    super.onRequestPermissionsResult(requestCode, permissions, grantResults);
    if (requestCode == VOICE_PERMISSION_REQ) {
      if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) beginVoiceRecognition();
      else dispatchVoiceEvent("nova-voice-error", "Для голосового ввода разрешите доступ к микрофону.");
    }
  }

'''
    if marker not in j: raise SystemExit("Permission callback insertion point missing.")
    j=j.replace(marker,permission+marker,1)
if "novaRecognizer.destroy()" not in j[j.find("@Override protected void onDestroy"):]:
    j=j.replace("if (web != null) { web.stopLoading(); web.destroy(); web = null; }",
      "if (novaRecognizer != null) { novaRecognizer.destroy(); novaRecognizer = null; }\n    if (web != null) { web.stopLoading(); web.destroy(); web = null; }")
java.write_text(j,encoding="utf-8")

m=manifest.read_text(encoding="utf-8")
if 'android:name="android.permission.RECORD_AUDIO"' not in m:
    m=m.replace('<uses-permission android:name="android.permission.INTERNET" />',
      '<uses-permission android:name="android.permission.INTERNET" />\n  <uses-permission android:name="android.permission.RECORD_AUDIO" />')
m=re.sub(r'android:icon="@drawable/ic_launcher"', 'android:icon="@drawable/ic_launcher"',m)
manifest.write_text(m,encoding="utf-8")

# Replace placeholder N launcher with an original orbiting-star NOVA icon.
icon=base/"res/drawable/ic_launcher.xml"
icon.parent.mkdir(parents=True,exist_ok=True)
icon.write_text(r'''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
  <path android:fillColor="#080713" android:pathData="M0,0h108v108h-108z"/>
  <path android:fillColor="#25104B" android:pathData="M54,10a44,44 0,1 0,0 88a44,44 0,1 0,0 -88"/>
  <path android:fillColor="#00000000" android:strokeColor="#9B62FF" android:strokeWidth="3"
      android:pathData="M12,54 C12,36 91,22 96,51 C99,72 24,88 12,54"/>
  <path android:fillColor="#A66BFF" android:pathData="M54,18 L63,43 L90,54 L63,65 L54,90 L45,65 L18,54 L45,43 Z"/>
  <path android:fillColor="#F5EFFF" android:pathData="M54,36 L59,49 L72,54 L59,59 L54,72 L49,59 L36,54 L49,49 Z"/>
</vector>
''',encoding="utf-8")
print("NOVA v5: brand mark, true app icon, account-only settings, native in-app speech recognition and smoother glass response animations installed.")
