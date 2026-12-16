from pathlib import Path
import re
import xml.etree.ElementTree as ET

manifest=Path("web-wrapper/app/src/main/AndroidManifest.xml")
java=Path("web-wrapper/app/src/main/java/com/xkrellix/nova/MainActivity.java")
m=manifest.read_text(encoding="utf-8")
def close_activity(match):
    attrs=match.group(1)
    if "android:launchMode=" not in attrs:
        attrs += ' android:launchMode="singleTop"'
    return attrs + ">"
m,n=re.subn(r'(<activity\s+android:name="\.MainActivity"[^>\n]*)(?:>)?',close_activity,m,count=1)
if n!=1: raise SystemExit("Could not repair MainActivity manifest declaration.")
if 'android:scheme="novaai"' not in m:
    m=m.replace("</activity>",'''<intent-filter>
          <action android:name="android.intent.action.VIEW" />
          <category android:name="android.intent.category.DEFAULT" />
          <category android:name="android.intent.category.BROWSABLE" />
          <data android:scheme="novaai" android:host="auth-callback" />
        </intent-filter>
      </activity>''',1)
ET.fromstring(m)
manifest.write_text(m,encoding="utf-8")
s=java.read_text(encoding="utf-8")
if "pendingQuery" not in s or "uri.getEncodedQuery()" not in s:
    raise SystemExit("Android OAuth callback forwarding is missing.")
if "FileChooserParams.parseResult(resultCode, data)" not in s:
    raise SystemExit("Android file chooser result handling is missing.")
print("Android manifest XML validated; MainActivity singleTop and OAuth deep link verified.")
