from pathlib import Path
import re

root=Path("source")
html=next(root.rglob("index.html"))
page=html.read_text(encoding="utf-8")
js=html.parent/"js"

header="""<header class="topbar nova-topbar">
<button class="icon-btn liquid-glass" id="menu-btn" aria-label="Открыть меню"><svg class="i"><use href="#i-menu"/></svg></button>
<button class="connect-pill liquid-glass" id="connect-btn"><span class="spark">✧</span><span>Подключить</span></button>
<div class="ttl"><div id="top-title">NOVA</div><div id="top-sub" hidden></div></div>
<button class="icon-btn liquid-glass" id="new-btn" aria-label="Новый чат"><svg class="i"><use href="#i-plus"/></svg></button>
</header>"""
page,n=re.subn(r'<header class="topbar">.*?</header>',lambda m:header,page,count=1,flags=re.S)
if n!=1: raise SystemExit("Header not found")
page,n=re.subn(r'<div id="c-welcome" class="welcome">.*?</div>\s*<div id="c-list">',
'<div id="c-welcome" class="welcome" aria-hidden="true"><span id="c-hello" hidden></span></div>\n<div id="c-list">',page,count=1,flags=re.S)
if n!=1: raise SystemExit("Welcome not found")
page=page.replace('placeholder="Сообщение для NOVA…" aria-label="Сообщение"','placeholder="Спросить NOVA" aria-label="Спросить NOVA"')
page=page.replace('<button class="icon-btn" id="c-attach" aria-label="Прикрепить файл"><svg class="i"><use href="#i-clip"/></svg></button>','<button class="icon-btn liquid-glass" id="c-attach" aria-label="Добавить фото или файл"><svg class="i"><use href="#i-plus"/></svg></button>')
page=page.replace('<button class="icon-btn" id="c-image" aria-label="Загрузить изображение"><svg class="i"><use href="#i-image"/></svg></button>','<button class="icon-btn liquid-glass" id="c-image" aria-label="Загрузить изображение" hidden><svg class="i"><use href="#i-image"/></svg></button>')
page=page.replace('<button class="icon-btn" id="c-voice" aria-label="Голосовой ввод">','<button class="icon-btn liquid-glass" id="c-voice" aria-label="Голосовой ввод">')
page=page.replace('<button class="send" id="c-send" aria-label="Отправить" disabled>','<button class="send liquid-glass" id="c-send" aria-label="Отправить" disabled>')

drawer="""<aside id="drawer" aria-label="Боковое меню">
<div class="d-head nova-d-head"><b>NOVA AI</b><button class="icon-btn liquid-glass" id="d-focus-search" aria-label="Поиск"><svg class="i"><use href="#i-search"/></svg></button><button class="icon-btn liquid-glass" id="d-new-top" aria-label="Новый чат"><svg class="i"><use href="#i-refresh"/></svg></button></div>
<div class="d-menu">
<button class="d-item" id="d-images" type="button">▧　Изображения</button>
<button class="d-item" data-go="history">▤　Библиотека</button>
<button class="d-item" data-go="settings">☷　Настроить</button>
<button class="d-item" data-go="projects">▱　Проекты</button>
<button class="d-item is-disabled" type="button" disabled>▣　Удалённо <small>Скоро</small></button>
<button class="d-item" data-go="tools">◷　Запланировано</button>
<button class="d-item is-disabled" type="button" disabled>⊞　Плагины <small>Скоро</small></button>
<button class="d-item" data-go="memory">⠿　Ещё</button></div>
<div class="d-section-title">История чатов</div>
<label class="d-search liquid-glass"><svg class="i"><use href="#i-search"/></svg><input id="d-search" type="search" placeholder="Поиск по чатам…" autocomplete="off"></label>
<div id="d-history" class="d-history"><div class="d-empty">Загрузка истории…</div></div>
<button class="d-show-all" id="d-show-all" type="button">Показать все…</button>
<div class="d-bottom"><button class="d-chat-button liquid-glass" id="d-new">＋ Чат</button><button class="profile-button liquid-glass" id="d-profile">P</button><button class="audio-button liquid-glass" id="d-audio">∿</button></div>
</aside>"""
page,n=re.subn(r'<aside id="drawer".*?</aside>',lambda m:drawer,page,count=1,flags=re.S)
if n!=1: raise SystemExit("Drawer not found")
page=page.replace('<meta name="theme-color" content="#000000">','<meta name="theme-color" content="#050507">')

css=r"""
<style id="nova-v4-liquid-glass">
:root{color-scheme:dark;--bg:#050507}
html,body{background:#050507!important;color:#fff}
body{isolation:isolate;background:#050507!important}
body:before,body:after{content:"";position:fixed;z-index:-1;pointer-events:none;width:68vw;height:56vh;filter:blur(78px);opacity:.4;border-radius:50%;mix-blend-mode:screen}
body:before{left:-22vw;top:-18vh;background:radial-gradient(ellipse,rgba(138,43,226,.52),transparent 70%);animation:novaGlowA 27s ease-in-out infinite alternate}
body:after{right:-25vw;bottom:-20vh;background:radial-gradient(ellipse,rgba(37,99,235,.46),rgba(6,182,212,.22) 40%,transparent 72%);animation:novaGlowB 32s ease-in-out infinite alternate}
@keyframes novaGlowA{to{transform:translate(18vw,15vh) scale(1.2)}}
@keyframes novaGlowB{to{transform:translate(-16vw,-12vh) scale(1.18)}}
#app,main,.screen,#screen-chat,#c-scroll{background:transparent!important}
.topbar.nova-topbar{height:calc(58px + env(safe-area-inset-top));padding:calc(8px + env(safe-area-inset-top)) 15px 8px;display:flex;align-items:center;gap:10px;background:rgba(8,8,13,.35)!important;border:0!important;backdrop-filter:blur(28px) saturate(190%);-webkit-backdrop-filter:blur(28px) saturate(190%)}
.nova-topbar .ttl{display:none}.nova-topbar #new-btn{margin-left:auto}
.icon-btn.liquid-glass{width:42px;height:42px;flex:none;border-radius:50%;display:grid;place-items:center;background:linear-gradient(145deg,rgba(255,255,255,.19),rgba(255,255,255,.035));border:1px solid rgba(255,255,255,.20);box-shadow:inset 0 1px rgba(255,255,255,.26),0 7px 24px rgba(0,0,0,.35);backdrop-filter:blur(28px) saturate(190%)}
.connect-pill{height:42px;min-width:118px;padding:0 16px;display:flex;align-items:center;justify-content:center;gap:8px;border-radius:999px;color:#9bdfff;font-size:13px;font-weight:650;background:linear-gradient(145deg,rgba(100,193,255,.2),rgba(255,255,255,.04));border:1px solid rgba(145,215,255,.3);box-shadow:inset 0 1px rgba(255,255,255,.24),0 6px 24px rgba(35,111,220,.13);backdrop-filter:blur(28px) saturate(190%)}
.spark{font-size:19px;color:#8de2ff}
.liquid-glass{position:relative;isolation:isolate;overflow:hidden}
.liquid-glass:before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;background:linear-gradient(135deg,rgba(255,255,255,.24),transparent 38%,transparent 72%,rgba(255,255,255,.045))}
.liquid-glass:after{content:"";position:absolute;inset:-40% -90%;pointer-events:none;background:linear-gradient(105deg,transparent 38%,rgba(255,255,255,.28) 49%,transparent 62%);transform:translateX(-70%);transition:transform .75s}
.liquid-glass:active:after{transform:translateX(70%)}
.icon-btn:active,.btn:active,.send:active,.connect-pill:active,.d-item:active{transform:scale(.94,.97);transition:transform .18s cubic-bezier(.2,1.4,.35,1)}
#c-welcome{display:none!important}#c-scroll{padding-top:12px}
.composer{padding:8px 13px calc(12px + env(safe-area-inset-bottom));background:linear-gradient(180deg,transparent,rgba(5,5,7,.72))!important}
.composer .cbox{position:relative;overflow:hidden;padding:10px 11px 8px 15px;border-radius:29px;background:linear-gradient(145deg,rgba(255,255,255,.15),rgba(255,255,255,.035)),rgba(18,17,24,.62)!important;border:1px solid rgba(255,255,255,.2)!important;box-shadow:inset 0 1px rgba(255,255,255,.24),0 16px 45px rgba(0,0,0,.48)!important;backdrop-filter:blur(30px) saturate(190%)}
#c-input{color:#fff;font-size:16px}#c-input::placeholder{color:rgba(255,255,255,.48)}
.ctools{gap:6px}.ctools .icon-btn{width:39px;height:39px;border-radius:50%;background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.1)}
#c-send{width:43px;height:43px;border-radius:50%;color:#fff;background:radial-gradient(circle at 32% 25%,#e4d5ff,#a56bff 38%,#7137d8 78%)!important;border:1px solid rgba(224,200,255,.54);box-shadow:inset 0 1px rgba(255,255,255,.6),0 0 18px rgba(151,91,255,.42),0 8px 24px rgba(0,0,0,.34)!important}
body.voice-active #c-voice{color:#e6d7ff;box-shadow:0 0 0 5px rgba(151,91,255,.12),0 0 28px rgba(151,91,255,.5);animation:novaVoicePulse 1.1s ease-in-out infinite}
@keyframes novaVoicePulse{50%{transform:scale(1.08);filter:brightness(1.25)}}
.msg.user .bubble{background:linear-gradient(145deg,rgba(106,89,148,.4),rgba(53,48,69,.48))!important;border:1px solid rgba(255,255,255,.15)!important;backdrop-filter:blur(24px)}
.msg.assistant .bubble{background:transparent!important;border:0!important;box-shadow:none!important}
#scrim{background:rgba(0,0,0,.62)!important;backdrop-filter:blur(7px)}
#drawer{width:min(82vw,350px)!important;border-radius:0 29px 29px 0;background:linear-gradient(145deg,rgba(38,36,49,.74),rgba(12,12,17,.92)),rgba(15,14,20,.9)!important;border:1px solid rgba(255,255,255,.16)!important;border-left:0;box-shadow:24px 0 75px rgba(0,0,0,.58),inset 1px 0 rgba(255,255,255,.1)!important;backdrop-filter:blur(38px) saturate(185%)!important;transform:translate3d(-105%,0,0) perspective(900px) rotateY(7deg);transform-origin:left center;transition:transform .58s cubic-bezier(.2,1.12,.32,1)!important;padding:calc(17px + env(safe-area-inset-top)) 14px calc(14px + env(safe-area-inset-bottom));gap:5px}
body.drawer #drawer{transform:translate3d(0,0,0) perspective(900px) rotateY(0)}
.nova-d-head{display:flex;align-items:center;gap:8px;padding:4px 3px 16px;margin-bottom:3px;border-bottom:1px solid rgba(255,255,255,.1)}
.nova-d-head b{font-size:22px;margin-right:auto}.nova-d-head .icon-btn{width:37px;height:37px}
.d-menu{display:grid;gap:2px;padding:5px 0 10px;border-bottom:1px solid rgba(255,255,255,.1)}
.d-item{min-height:41px!important;display:flex;align-items:center;gap:13px;padding:0 11px!important;border-radius:13px!important;color:rgba(255,255,255,.88)!important;font-size:14px;text-align:left;background:transparent!important}
.d-item small{margin-left:auto;color:rgba(255,255,255,.38);font-size:10px}.d-item.is-disabled{opacity:.42}
.d-section-title{padding:12px 8px 2px;color:rgba(255,255,255,.47);font-size:11px}
.d-search{height:38px;display:flex;align-items:center;gap:8px;padding:0 10px;border-radius:12px;background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.1)}
.d-search input{width:100%;background:transparent;border:0;outline:0;color:#fff;font-size:12px}
.d-history{flex:1;min-height:45px;overflow:auto;display:flex;flex-direction:column;gap:2px;padding:4px 0}
.d-history-item{min-height:37px;padding:7px 10px;border:1px solid transparent;border-radius:11px;background:transparent;color:rgba(255,255,255,.82);text-align:left;font:inherit;font-size:12px}
.d-history-item span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.d-show-all{flex:none;text-align:left;padding:7px 10px;color:rgba(255,255,255,.42);font-size:12px}
.d-bottom{flex:none;display:flex;align-items:center;gap:9px;padding-top:12px;border-top:1px solid rgba(255,255,255,.1)}
.d-chat-button{height:43px;flex:1;display:flex;align-items:center;justify-content:center;gap:8px;border-radius:15px;color:white;background:linear-gradient(120deg,rgba(135,80,245,.86),rgba(96,62,190,.72));border:1px solid rgba(211,181,255,.42)}
.profile-button,.audio-button{width:43px;height:43px;flex:none;border-radius:50%;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,rgba(255,255,255,.17),rgba(255,255,255,.04));border:1px solid rgba(255,255,255,.17)}
.audio-button{color:#c59aff}
.settings-page{padding:10px 14px 36px;max-width:620px;margin:0 auto}
.settings-top{display:flex;align-items:center;justify-content:center;position:relative;padding:9px 0 22px}.settings-top h2{font-size:18px;margin:0}
.settings-back{position:absolute;left:0;width:39px;height:39px}
.settings-group{margin:0 0 20px}.settings-group-title{margin:0 8px 9px;color:rgba(255,255,255,.47);font-size:11px;font-weight:650;letter-spacing:.06em}
.settings-card{overflow:hidden;border-radius:21px;background:linear-gradient(145deg,rgba(255,255,255,.11),rgba(255,255,255,.035)),rgba(24,23,31,.48);border:1px solid rgba(255,255,255,.14);box-shadow:inset 0 1px rgba(255,255,255,.18),0 12px 34px rgba(0,0,0,.26);backdrop-filter:blur(30px) saturate(180%)}
.settings-row{width:100%;min-height:61px;display:flex;align-items:center;gap:12px;padding:8px 13px;text-align:left;border:0;border-bottom:1px solid rgba(255,255,255,.075);background:transparent;color:#fff}
.settings-row:last-child{border-bottom:0}.settings-row:disabled{opacity:.42}
.settings-icon{width:33px;height:33px;flex:none;display:grid;place-items:center;border-radius:11px;background:rgba(255,255,255,.075);font-size:17px}
.settings-copy{min-width:0;flex:1}.settings-copy b{display:block;font-size:13px;font-weight:560}
.settings-meta{font-size:11px;color:rgba(255,255,255,.48);white-space:nowrap}.settings-meta.link{color:#b69aff}.settings-chevron{color:rgba(255,255,255,.3);font-size:21px}
.settings-api{padding:15px;border-radius:20px;background:linear-gradient(145deg,rgba(255,255,255,.12),rgba(255,255,255,.035)),rgba(20,19,27,.56);border:1px solid rgba(255,255,255,.15);box-shadow:inset 0 1px rgba(255,255,255,.18),0 12px 30px rgba(0,0,0,.25);backdrop-filter:blur(28px) saturate(180%)}
.settings-api b{display:block;font-size:14px}.settings-api small{display:block;margin:5px 0 11px;color:rgba(255,255,255,.48);font-size:11px;line-height:1.5}
.settings-api .in{width:100%;margin:4px 0 9px;background:rgba(0,0,0,.24);border:1px solid rgba(255,255,255,.15);color:#fff;border-radius:13px}
.settings-api .row{justify-content:flex-start;flex-wrap:wrap}.settings-api .status{margin-top:9px;color:rgba(255,255,255,.53)}
.screen.active{animation:novaScreenSpring .52s cubic-bezier(.2,1.25,.35,1) both}
@keyframes novaScreenSpring{from{opacity:0;transform:translateY(12px) scale(.985)}to{opacity:1;transform:translateY(0) scale(1)}}
@media(max-width:370px){#drawer{width:86vw!important}.connect-pill{min-width:108px;padding:0 12px}}
@media(prefers-reduced-motion:reduce){body:before,body:after{animation:none!important}.screen.active{animation:none!important}*,*:before,*:after{transition:none!important}}
</style>
"""
if 'nova-v4-liquid-glass' not in page: page=page.replace('</head>',css+'\n</head>')
html.write_text(page,encoding="utf-8")

app=next(js.glob("app.js"))
a=app.read_text(encoding="utf-8")
a=a.replace("const TITLES = { chat: 'NOVA', history: 'История', projects: 'Проекты', memory: 'Память', tools: 'Инструменты', settings: 'Настройки' };",
            "const TITLES = { chat: 'NOVA', history: 'Библиотека', projects: 'Проекты', memory: 'Память', tools: 'Запланировано', settings: 'Настроить' };")
a=a.replace("  $('#menu-btn').addEventListener('click', () => setDrawer(true));","""  $('#menu-btn').addEventListener('click', () => setDrawer(true));
  $('#connect-btn')?.addEventListener('click', () => { location.hash = 'settings'; });
  $('#d-focus-search')?.addEventListener('click', () => $('#d-search')?.focus());
  $('#d-new-top')?.addEventListener('click', () => fresh());
  $('#d-show-all')?.addEventListener('click', () => { go('history'); setDrawer(false); });
  $('#d-profile')?.addEventListener('click', () => { go('settings'); setDrawer(false); });
  $('#d-audio')?.addEventListener('click', () => { setDrawer(false); go('chat'); setTimeout(() => $('#c-voice')?.click(), 180); });
  $('#d-images')?.addEventListener('click', () => { setDrawer(false); go('chat'); setTimeout(() => $('#c-imgfile')?.click(), 180); });""")
if "connect-btn" not in a: raise SystemExit("Connect handler missing")
app.write_text(a,encoding="utf-8")

for sw in root.rglob("service-worker.js"):
    t=sw.read_text(encoding="utf-8")
    t=re.sub(r"const V = '[^']+';","const V = 'nova-v4-liquid-glass';",t,count=1)
    sw.write_text(t,encoding="utf-8")
print("NOVA v4 Liquid Glass interface applied.")
