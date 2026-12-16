from pathlib import Path
import re

base=Path("web-wrapper/app/src/main")
java=base/"java/com/xkrellix/nova/MainActivity.java"
manifest=base/"AndroidManifest.xml"
s=java.read_text()
s=r'''package com.xkrellix.nova;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.speech.RecognizerIntent;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebSettings;
import android.webkit.WebChromeClient;
import android.webkit.ValueCallback;
import android.net.Uri;
import androidx.webkit.WebViewAssetLoader;
import androidx.webkit.WebViewClientCompat;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.Locale;

public class MainActivity extends Activity {
  private static final int VOICE_REQ = 412;
  private static final int FILE_REQ = 413;
  private ValueCallback<Uri[]> fileCallback;
  private static final String APP_URL = "https://appassets.androidplatform.net/assets/index.html";
  private WebView web;
  private String pendingFragment = "";

  private class NovaVoiceBridge {
    @JavascriptInterface public void start() {
      runOnUiThread(() -> {
        try {
          Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
          intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
          intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ru-RU");
          intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Говорите");
          startActivityForResult(intent, VOICE_REQ);
        } catch (Exception e) {
          if (web != null) web.evaluateJavascript("window.dispatchEvent(new CustomEvent('nova-voice-error'))", null);
        }
      });
    }
  }

  private class NovaAuthBridge {
    @JavascriptInterface public void open(String url) {
      runOnUiThread(() -> {
        try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); }
        catch (Exception ignored) {
          if (web != null) web.evaluateJavascript("alert('Не удалось открыть браузер для входа')", null);
        }
      });
    }
  }

  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    web = new WebView(this);
    WebSettings settings = web.getSettings();
    settings.setJavaScriptEnabled(true);
    settings.setDomStorageEnabled(true);
    settings.setAllowFileAccess(false);
    settings.setAllowContentAccess(true);
    settings.setDatabaseEnabled(true);
    web.addJavascriptInterface(new NovaVoiceBridge(), "NovaVoice");
    web.addJavascriptInterface(new NovaAuthBridge(), "NovaAuth");
    WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
      .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this)).build();
    web.setWebChromeClient(new WebChromeClient() {
      @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
        if (fileCallback != null) fileCallback.onReceiveValue(null);
        fileCallback = callback;
        Intent intent = params.createIntent();
        if (params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        try { startActivityForResult(intent, FILE_REQ); }
        catch (Exception e) { fileCallback = null; callback.onReceiveValue(null); return false; }
        return true;
      }
    });
    web.setWebViewClient(new WebViewClientCompat() {
      @Override public android.webkit.WebResourceResponse shouldInterceptRequest(
          WebView view, android.webkit.WebResourceRequest request) {
        return loader.shouldInterceptRequest(request.getUrl());
      }
    });
    setContentView(web);
    handleAuthIntent(getIntent());
    loadApp();
  }

  private void loadApp() {
    web.loadUrl(APP_URL + (pendingFragment.isEmpty() ? "" : "#" + pendingFragment));
    pendingFragment = "";
  }

  private void handleAuthIntent(Intent intent) {
    Uri uri = intent == null ? null : intent.getData();
    if (uri != null && "novaai".equals(uri.getScheme()) && "auth-callback".equals(uri.getHost())) {
      pendingFragment = uri.getFragment() == null ? "" : uri.getFragment();
    }
  }

  @Override protected void onNewIntent(Intent intent) {
    super.onNewIntent(intent);
    setIntent(intent);
    handleAuthIntent(intent);
    if (web != null && !pendingFragment.isEmpty()) loadApp();
  }

  @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
    super.onActivityResult(requestCode, resultCode, data);
    if (requestCode == FILE_REQ) {
      if (fileCallback != null) {
        Uri[] result = WebChromeClient.FileChooserParams.parseResult(resultCode, data);
        fileCallback.onReceiveValue(result); fileCallback = null;
      }
      return;
    }
    if (requestCode == VOICE_REQ && resultCode == RESULT_OK && data != null && web != null) {
      ArrayList<String> results = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
      if (results != null && !results.isEmpty()) {
        web.evaluateJavascript("window.novaSpeech && window.novaSpeech(" + JSONObject.quote(results.get(0)) + ")", null);
      }
    }
  }

  @Override public void onBackPressed() {
    if (web != null && web.canGoBack()) web.goBack(); else super.onBackPressed();
  }
}
'''
java.write_text(s)
m=manifest.read_text()
m=m.replace('<uses-permission android:name="android.permission.INTERNET" />',
'''<uses-permission android:name="android.permission.INTERNET" />
  <uses-permission android:name="android.permission.RECORD_AUDIO" />''')
m=m.replace('<activity android:name=".MainActivity" android:exported="true">',
'''<activity android:name=".MainActivity" android:exported="true" android:launchMode="singleTop">''')
m=m.replace('</activity>', '''<intent-filter>
          <action android:name="android.intent.action.VIEW" />
          <category android:name="android.intent.category.DEFAULT" />
          <category android:name="android.intent.category.BROWSABLE" />
          <data android:scheme="novaai" android:host="auth-callback" />
        </intent-filter>
      </activity>''')
manifest.write_text(m)
print("Native voice recognition, external Google OAuth and deep-link callback installed.")
