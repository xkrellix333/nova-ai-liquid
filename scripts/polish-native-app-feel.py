from pathlib import Path

# Make the Android host behave like a native app: keep system bars visible.
java = Path("web-wrapper/app/src/main/java/com/xkrellix/nova/MainActivity.java")
s = java.read_text(encoding="utf-8")
anchor = "      super.onCreate(state);"
if anchor not in s:
    raise SystemExit("MainActivity onCreate anchor missing")
if "NOVA_NATIVE_SYSTEM_BARS" not in s:
    patch = """      // NOVA_NATIVE_SYSTEM_BARS: never launch in browser-like immersive/fullscreen mode.
      getWindow().getDecorView().setSystemUiVisibility(android.view.View.SYSTEM_UI_FLAG_VISIBLE);
      getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN);
      getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
      getWindow().setStatusBarColor(android.graphics.Color.rgb(8, 9, 18));
      getWindow().setNavigationBarColor(android.graphics.Color.rgb(8, 9, 18));
      if (android.os.Build.VERSION.SDK_INT >= 29) {
        getWindow().setStatusBarContrastEnforced(false);
        getWindow().setNavigationBarContrastEnforced(false);
      }
      if (android.os.Build.VERSION.SDK_INT >= 30) {
        getWindow().setDecorFitsSystemWindows(true);
        getWindow().getInsetsController().show(
          android.view.WindowInsets.Type.statusBars() | android.view.WindowInsets.Type.navigationBars());
      }
"""
    s = s.replace(anchor, anchor + "\n" + patch, 1)
# Reassert visible bars when returning from another activity / keyboard / voice UI.
if "NOVA_RESTORE_SYSTEM_BARS" not in s:
    marker = "            @Override public void onBackPressed() {"
    hook = """            @Override protected void onResume() {
              super.onResume();
              // NOVA_RESTORE_SYSTEM_BARS
              getWindow().getDecorView().setSystemUiVisibility(android.view.View.SYSTEM_UI_FLAG_VISIBLE);
              getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN);
              if (android.os.Build.VERSION.SDK_INT >= 30) {
                getWindow().getInsetsController().show(
                  android.view.WindowInsets.Type.statusBars() | android.view.WindowInsets.Type.navigationBars());
              }
            }

"""
    if marker not in s:
        raise SystemExit("MainActivity back handler anchor missing")
    s = s.replace(marker, hook + marker, 1)
java.write_text(s, encoding="utf-8")

# Replace web-page-like motion with restrained native-app transitions.
html = next(Path("web-wrapper/app/src/main/assets").rglob("index.html"))
page = html.read_text(encoding="utf-8")
css = r"""
<style id="nova-native-polish">
:root{color-scheme:dark}
html,body{height:100%;overscroll-behavior:none;-webkit-tap-highlight-color:transparent}
body{touch-action:pan-y}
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
    page = page.replace("</head>", css + "\n</head>", 1)
html.write_text(page, encoding="utf-8")
print("Native system bars are forced visible; web motion is restrained and no longer scales the chat controls.")
