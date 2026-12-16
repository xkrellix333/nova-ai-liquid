from pathlib import Path
import re

base=Path("web-wrapper/app/src/main")
java=base/"java/com/xkrellix/nova/MainActivity.java"
manifest=base/"AndroidManifest.xml"
s=java.read_text(encoding="utf-8")
nl=chr(10)
s=s.replace('private String pendingFragment = "";','private String pendingFragment = "";'+nl+'  private String pendingQuery = "";')
s=s.replace('''    web.loadUrl(APP_URL + (pendingFragment.isEmpty() ? "" : "#" + pendingFragment));
    pendingFragment = "";''','''    String query = pendingQuery.isEmpty() ? "" : "?" + pendingQuery;
    String fragment = pendingFragment.isEmpty() ? "" : "#" + pendingFragment;
    web.loadUrl(APP_URL + query + fragment);
    pendingQuery = "";
    pendingFragment = "";''')
s=s.replace('''      pendingFragment = uri.getFragment() == null ? "" : uri.getFragment();''','''      pendingQuery = uri.getQuery() == null ? "" : uri.getQuery();
      pendingFragment = uri.getFragment() == null ? "" : uri.getFragment();''')
s=s.replace('''    if (web != null && !pendingFragment.isEmpty()) loadApp();''','''    if (web != null && (!pendingQuery.isEmpty() || !pendingFragment.isEmpty())) loadApp();''')
s=s.replace('''    setContentView(web);''','''    web.setBackgroundColor(android.graphics.Color.BLACK);
    setContentView(web);''')
s=s.replace('''  @Override public void onBackPressed() {
    if (web != null && web.canGoBack()) web.goBack(); else super.onBackPressed();
  }
}''','''  @Override protected void onDestroy() {
    if (fileCallback != null) { fileCallback.onReceiveValue(null); fileCallback = null; }
    if (web != null) { web.stopLoading(); web.destroy(); web = null; }
    super.onDestroy();
  }

  @Override public void onBackPressed() {
    if (web != null && web.canGoBack()) web.goBack(); else super.onBackPressed();
  }
}''')
if "pendingQuery" not in s or "uri.getQuery()" not in s: raise SystemExit("Android OAuth query callback patch failed.")
java.write_text(s,encoding="utf-8")
m=manifest.read_text(encoding="utf-8")
if 'android:scheme="novaai"' not in m:
    m=m.replace("</activity>",'''<intent-filter>
          <action android:name="android.intent.action.VIEW" />
          <category android:name="android.intent.category.DEFAULT" />
          <category android:name="android.intent.category.BROWSABLE" />
          <data android:scheme="novaai" android:host="auth-callback" />
        </intent-filter>
      </activity>''',1)
m=re.sub(r'(<activity\s+android:name="\.MainActivity"[^>]*?)>',lambda x: x.group(1) if 'android:launchMode=' in x.group(1) else x.group(1)+' android:launchMode="singleTop"',m,count=1)
manifest.write_text(m,encoding="utf-8")
print("Native OAuth deep links now forward query parameters and fragments to the WebView.")
