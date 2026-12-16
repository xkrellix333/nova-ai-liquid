from pathlib import Path
p=Path("web-wrapper/app/src/main/java/com/xkrellix/nova/MainActivity.java")
if not p.exists():
    raise SystemExit("MainActivity.java not found")
s=p.read_text(encoding="utf-8")
s=s.replace("uri.getQuery()", "uri.getEncodedQuery()")
if "uri.getEncodedQuery()" not in s:
    raise SystemExit("Encoded OAuth query forwarding was not installed")
if "nova:resume" not in s:
    marker="  @Override public void onBackPressed() {"
    hook="""  @Override protected void onResume() {
    super.onResume();
    if (web != null) web.evaluateJavascript("window.dispatchEvent(new Event('nova:resume'))", null);
  }

"""
    if marker not in s: raise SystemExit("onBackPressed insertion point missing")
    s=s.replace(marker,hook+marker,1)
s=s.replace('web.evaluateJavascript("window.novaSpeech && window.novaSpeech(" + JSONObject.quote(results.get(0)) + ")", null);',
'''web.evaluateJavascript("window.novaSpeech && window.novaSpeech(" + JSONObject.quote(results.get(0)) + ");window.dispatchEvent(new Event('nova-voice-end'))", null);''')
if "requestCode == VOICE_REQ && (resultCode != RESULT_OK || data == null)" not in s:
    s=s.replace('''    if (requestCode == VOICE_REQ && resultCode == RESULT_OK && data != null && web != null) {''',
'''    if (requestCode == VOICE_REQ && (resultCode != RESULT_OK || data == null) && web != null) {
      web.evaluateJavascript("window.dispatchEvent(new Event('nova-voice-end'))", null);
      return;
    }
    if (requestCode == VOICE_REQ && resultCode == RESULT_OK && data != null && web != null) {''')
p.write_text(s,encoding="utf-8")
print("Native WebView preserves encoded OAuth query values and notifies JS when returning from Chrome/voice.")
