from pathlib import Path

# The native wrapper is generated earlier in the workflow. Its system bars are
# already themed by fix-native-android-experience.py; avoid brittle Java anchors.
html = next(Path("web-wrapper/app/src/main/assets").rglob("index.html"))
page = html.read_text(encoding="utf-8")
css = r"""
<style id="nova-native-polish">
:root{color-scheme:dark;--nova-purple:#8b35ff;--nova-lilac:#c4a2ff}
html,body{height:100%;overscroll-behavior:none;-webkit-tap-highlight-color:transparent}
body{touch-action:pan-y;background-color:#05030d!important;background-image:
radial-gradient(ellipse at 8% 4%,rgba(87,25,190,.22),transparent 36%),
radial-gradient(ellipse at 94% 96%,rgba(92,22,210,.18),transparent 34%),
url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 900 1600'%3E%3Cdefs%3E%3ClinearGradient id='w' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop stop-color='%238b35ff' stop-opacity='.62'/%3E%3Cstop offset='1' stop-color='%234a16b8' stop-opacity='.04'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cpath d='M-80 210C170 40 280 80 480-80S850-20 980 80' fill='none' stroke='url(%23w)' stroke-width='3'/%3E%3Cpath d='M-90 280C140 80 300 150 510 10S840 20 980 160' fill='none' stroke='%237c2cff' stroke-opacity='.24' stroke-width='2'/%3E%3Cpath d='M-100 1370C130 1170 300 1270 500 1110S830 1130 1000 1250' fill='none' stroke='url(%23w)' stroke-width='4'/%3E%3Cpath d='M-100 1490C130 1290 320 1410 530 1230S850 1280 1000 1390' fill='none' stroke='%238b35ff' stroke-opacity='.28' stroke-width='2'/%3E%3C/svg%3E");
background-size:cover;background-position:center;background-attachment:fixed}
#app,.app,.app-shell{background:transparent!important}
button,.btn,.icon-btn,.send,.nav-item{transition:background-color .16s ease,border-color .16s ease,opacity .16s ease,box-shadow .16s ease!important}
button:active,.btn:active,.icon-btn:active,.send:active,.nav-item:active{transform:none!important;filter:brightness(1.12)}
input:focus,textarea:focus,[contenteditable=true]:focus{transform:none!important;outline:none}
input,textarea,[contenteditable=true]{scroll-margin-block:100px}
.screen{animation:novaScreenIn .18s ease-out both}
.screen:not(.active){animation:none!important}
@keyframes novaScreenIn{from{opacity:.86;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}
.message,.msg,.message-row,.chat-message{animation:novaMessageIn .16s ease-out both}
@keyframes novaMessageIn{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}
.typing,.typing-indicator,.thinking-indicator{animation:novaBreath 1.6s ease-in-out infinite}
@keyframes novaBreath{0%,100%{opacity:.55}50%{opacity:1}}
.orb,.avatar-orb,.logo-orb{animation:none!important}
*:focus-visible{outline:2px solid rgba(167,139,250,.72);outline-offset:2px}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>
"""
if 'id="nova-native-polish"' not in page:
    page = page.replace("</head>", css + "\\n</head>", 1)
html.write_text(page, encoding="utf-8")
print("Applied NOVA purple-wave background and restrained native-app transitions.")
