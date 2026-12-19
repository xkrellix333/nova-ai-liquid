from pathlib import Path
import re
import xml.etree.ElementTree as ET

base = Path("web-wrapper/app/src/main")
java = base / "java/com/xkrell/nova/MainActivity.java"
manifest = base / "AndroidManifest.xml"
html = base / "assets/index.html"
gradle = Path("web-wrapper/app/build.gradle")

s = java.read_text(encoding="utf-8")
anchor = "    settings.setDatabaseEnabled(true);"
if anchor not in s:
    raise SystemExit("WebView settings anchor missing; refusing partial native-wrapper patch.")
if "setSupportZoom(false)" not in s:
    s = s.replace(anchor, anchor + """
    // Native-app behavior: no browser pinch zoom or floating zoom controls.
    settings.setSupportZoom(false);
    settings.setBuiltInZoomControls(false);
    settings.setDisplayZoomControls(false);
    settings.setUseWideViewPort(false);
    settings.setLoadWithOverviewMode(false);
    settings.setTextZoom(100);
    settings.setSupportMultipleWindows(false);
    settings.setJavaScriptCanOpenWindowsAutomatically(false);
    web.setVerticalScrollBarEnabled(false);
    web.setHorizontalScrollBarEnabled(false);
    web.setOverScrollMode(android.view.View.OVER_SCROLL_NEVER);
    web.setBackgroundColor(android.graphics.Color.rgb(8, 9, 18));
    getWindow().setStatusBarColor(android.graphics.Color.rgb(8, 9, 18));
    getWindow().setNavigationBarColor(android.graphics.Color.rgb(8, 9, 18));
    getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
    if (android.os.Build.VERSION.SDK_INT >= 29) {
      getWindow().setNavigationBarContrastEnforced(false);
      getWindow().setStatusBarContrastEnforced(false);
    }""", 1)
java.write_text(s, encoding="utf-8")

m = manifest.read_text(encoding="utf-8")
ET.fromstring(m)
if 'android:windowSoftInputMode="adjustResize"' not in m:
    m = m.replace('android:name=".MainActivity" android:exported="true" android:launchMode="singleTop"',
                  'android:name=".MainActivity" android:exported="true" android:launchMode="singleTop" android:windowSoftInputMode="adjustResize"')
ET.fromstring(m)
manifest.write_text(m, encoding="utf-8")

page = html.read_text(encoding="utf-8")
viewport = re.search(r'<meta[^>]+name=["\']viewport["\'][^>]*>', page, re.I)
meta = '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">'
if viewport:
    page = page[:viewport.start()] + meta + page[viewport.end():]
elif "</head>" in page:
    page = page.replace("</head>", meta + "\n</head>", 1)
else:
    raise SystemExit("HTML head missing; cannot enforce mobile app viewport.")
css = """
<style id="nova-native-touch">
html,body{width:100%;min-height:100%;margin:0;overscroll-behavior:none;-webkit-text-size-adjust:100%;touch-action:pan-y}
body{padding-bottom:env(safe-area-inset-bottom,0px)}
button,[role=button],.nav-item,.icon-btn{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
input,textarea,[contenteditable=true]{-webkit-user-select:text;user-select:text;touch-action:pan-y}
</style>
"""
if 'id="nova-native-touch"' not in page:
    page = page.replace("</head>", css + "\n</head>", 1)
html.write_text(page, encoding="utf-8")

g = gradle.read_text(encoding="utf-8")
# Always use a stable debug keystore generated once and supplied by the workflow.
if "stableDebug" not in g:
    marker = "  signingConfigs {\n"
    if marker not in g:
        raise SystemExit("Gradle signing config anchor missing.")
    g = g.replace(marker, """  signingConfigs {
    stableDebug {
      storeFile file('nova-stable-debug.jks')
      storePassword System.getenv('NOVA_STABLE_DEBUG_PASSWORD')
      keyAlias 'nova'
      keyPassword System.getenv('NOVA_STABLE_DEBUG_PASSWORD')
    }
""", 1)
if "debug { }" in g:
    g = g.replace("debug { }", "debug { signingConfig signingConfigs.stableDebug }", 1)
if "signingConfig signingConfigs.stableDebug" not in g:
    raise SystemExit("Stable debug signing was not configured.")
gradle.write_text(g, encoding="utf-8")
print("Disabled WebView zoom and browser overscroll; locked app viewport; themed Android system bars; enabled keyboard resize.")
