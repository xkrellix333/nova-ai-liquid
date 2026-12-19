package com.xkrellix.nova

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

private val Ink = Color(0xFF080811)
private val Panel = Color(0xFF171626)
private val Purple = Color(0xFF9B72FF)
private val Muted = Color(0xFF9291A8)
private val Cyan = Color(0xFF72DDF2)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(8, 8, 17)
        window.navigationBarColor = android.graphics.Color.rgb(8, 8, 17)
        setContent { NovaApp(this) }
    }
}

private data class ChatMessage(val id: Long, val role: String, val text: String)
private enum class Provider(val title: String, val endpoint: String, val defaultModel: String) {
    OPENROUTER("OpenRouter", "https://openrouter.ai/api/v1/chat/completions", "openrouter/free"),
    DEEPSEEK("DeepSeek", "https://api.deepseek.com/chat/completions", "deepseek-chat")
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun NovaApp(activity: ComponentActivity) {
    val prefs = remember {
        val master = MasterKey.Builder(activity).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
        EncryptedSharedPreferences.create(activity, "nova_secure", master,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM)
    }
    var page by remember { mutableStateOf("chat") }
    var provider by remember { mutableStateOf(runCatching { Provider.valueOf(prefs.getString("provider", "OPENROUTER") ?: "OPENROUTER") }.getOrDefault(Provider.OPENROUTER)) }
    var model by remember { mutableStateOf(prefs.getString("model", "openrouter/free") ?: "openrouter/free") }
    var apiKey by remember { mutableStateOf(prefs.getString("key_" + provider.name, "") ?: "") }
    var draft by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var messages by remember { mutableStateOf(listOf<ChatMessage>()) }
    var error by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    val listState = rememberLazyListState()
    val client = remember { OkHttpClient.Builder().callTimeout(180, TimeUnit.SECONDS).build() }

    MaterialTheme(colorScheme = darkColorScheme(background = Ink, surface = Panel, primary = Purple, secondary = Cyan)) {
        Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF1A122B), Ink, Color(0xFF090D19))))) {
            Column(Modifier.fillMaxSize()) {
                Row(Modifier.fillMaxWidth().statusBarsPadding().padding(horizontal = 18.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(38.dp).clip(RoundedCornerShape(13.dp)).background(Brush.linearGradient(listOf(Purple, Color(0xFF4E3B9A)))), contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.AutoAwesome, null, tint = Color.White)
                    }
                    Spacer(Modifier.width(11.dp))
                    Column(Modifier.weight(1f)) {
                        Text("NOVA", fontWeight = FontWeight.Bold, letterSpacing = 2.sp, fontSize = 17.sp)
                        Text(if (page == "chat") model else pageTitle(page), color = Muted, fontSize = 11.sp)
                    }
                    IconButton(onClick = { page = "settings" }) { Icon(Icons.Default.Settings, null, tint = Muted) }
                }
                AnimatedContent(page, transitionSpec = { fadeIn() togetherWith fadeOut() }, label = "page") { current ->
                    when (current) {
                        "settings" -> SettingsPage(provider, model, apiKey,
                            onProvider = { p -> provider = p; model = p.defaultModel; apiKey = prefs.getString("key_" + p.name, "") ?: ""; prefs.edit().putString("provider", p.name).putString("model", model).apply() },
                            onModel = { model = it; prefs.edit().putString("model", it).apply() },
                            onKey = { apiKey = it; prefs.edit().putString("key_" + provider.name, it).apply() })
                        "history" -> InfoPage("История", "Сохранённые диалоги появятся здесь.")
                        "memory" -> InfoPage("Память", "Управление контекстом NOVA появится здесь.")
                        else -> Column(Modifier.fillMaxSize()) {
                            LazyColumn(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 18.dp), state = listState,
                                contentPadding = PaddingValues(vertical = 18.dp), verticalArrangement = Arrangement.spacedBy(18.dp)) {
                                if (messages.isEmpty()) item { Welcome(model) }
                                items(messages, key = { it.id }) { MessageView(it) }
                                if (busy) item { Text("NOVA думает…", color = Cyan, fontSize = 13.sp) }
                            }
                            error?.let { Text(it, color = Color(0xFFFF8C9B), modifier = Modifier.padding(horizontal = 18.dp), fontSize = 12.sp) }
                            Row(Modifier.fillMaxWidth().navigationBarsPadding().padding(12.dp).clip(RoundedCornerShape(25.dp)).background(Color(0xDD191827)).padding(10.dp), verticalAlignment = Alignment.CenterVertically) {
                                BasicTextField(draft, { draft = it }, Modifier.weight(1f).padding(8.dp), textStyle = androidx.compose.ui.text.TextStyle(color = Color.White, fontSize = 15.sp),
                                    decorationBox = { inner -> Box { if (draft.isEmpty()) Text("Написать NOVA…", color = Muted); inner() } })
                                IconButton(enabled = draft.isNotBlank() && !busy, onClick = {
                                    val prompt = draft.trim()
                                    draft = ""; error = null
                                    val history = messages + ChatMessage(System.currentTimeMillis(), "user", prompt)
                                    messages = history; busy = true
                                    scope.launch {
                                        try {
                                            val answer = withContext(Dispatchers.IO) { askNova(client, provider, model, apiKey, history) }
                                            messages = messages + ChatMessage(System.currentTimeMillis() + 1, "assistant", answer)
                                        } catch (e: Exception) { error = e.message ?: "Не удалось получить ответ." }
                                        finally { busy = false }
                                    }
                                }, modifier = Modifier.clip(CircleShape).background(Purple)) { Icon(Icons.AutoMirrored.Filled.Send, null, tint = Color.White) }
                            }
                        }
                    }
                }
                NavigationBar(containerColor = Color(0xF20D0C18), tonalElevation = 0.dp) {
                    listOf(Triple("chat", "Чат", Icons.Default.ChatBubbleOutline), Triple("history", "История", Icons.Default.History), Triple("memory", "Память", Icons.Default.Memory), Triple("settings", "Настройки", Icons.Default.Settings)).forEach { (key, label, icon) ->
                        NavigationBarItem(selected = page == key, onClick = { page = key }, icon = { Icon(icon, null) }, label = { Text(label, fontSize = 10.sp) })
                    }
                }
            }
        }
    }
    LaunchedEffect(messages.size) { if (messages.isNotEmpty()) listState.animateScrollToItem(messages.size - 1) }
}

private fun pageTitle(page: String) = when(page) { "settings" -> "Настройки"; "history" -> "История"; "memory" -> "Память"; else -> "NOVA AI" }

@Composable
private fun Welcome(model: String) {
    Column(Modifier.fillMaxWidth().padding(top = 72.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(Modifier.size(92.dp).clip(RoundedCornerShape(30.dp)).background(Brush.linearGradient(listOf(Color(0xFFB9A0FF), Purple, Color(0xFF30215B)))), contentAlignment = Alignment.Center) {
            Icon(Icons.Default.AutoAwesome, null, tint = Color.White, modifier = Modifier.size(42.dp))
        }
        Spacer(Modifier.height(22.dp))
        Text("Чем займёмся?", fontSize = 27.sp, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(8.dp))
        Text("Спроси что угодно — NOVA поможет разобраться.", color = Muted, fontSize = 13.sp)
        Spacer(Modifier.height(18.dp))
        Text(model, color = Cyan, fontSize = 11.sp)
    }
}

@Composable
private fun MessageView(message: ChatMessage) {
    Column(Modifier.fillMaxWidth(), horizontalAlignment = if (message.role == "user") Alignment.End else Alignment.Start) {
        if (message.role == "assistant") Text("NOVA", color = Purple, fontWeight = FontWeight.Bold, fontSize = 10.sp, letterSpacing = 1.3.sp)
        Surface(color = if (message.role == "user") Color(0xFF29213F) else Color.Transparent, shape = RoundedCornerShape(17.dp)) {
            Text(message.text, Modifier.padding(horizontal = 14.dp, vertical = 10.dp), color = Color.White, fontSize = 15.sp, lineHeight = 22.sp)
        }
    }
}

@Composable
private fun SettingsPage(provider: Provider, model: String, key: String, onProvider: (Provider) -> Unit, onModel: (String) -> Unit, onKey: (String) -> Unit) {
    var modelText by remember(model) { mutableStateOf(model) }
    var keyText by remember(key) { mutableStateOf(key) }
    Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        Text("Подключение ИИ", fontSize = 23.sp, fontWeight = FontWeight.SemiBold)
        Text("Провайдер", color = Muted, fontSize = 12.sp)
        Provider.entries.forEach { p ->
            Surface(color = if (provider == p) Purple.copy(alpha = .2f) else Panel, shape = RoundedCornerShape(15.dp),
                modifier = Modifier.fillMaxWidth().clickable { onProvider(p); modelText = p.defaultModel; keyText = "" }) {
                Text(p.title, Modifier.padding(16.dp))
            }
        }
        Text("Модель", color = Muted, fontSize = 12.sp)
        OutlinedTextField(modelText, { modelText = it; onModel(it) }, Modifier.fillMaxWidth(), singleLine = true, placeholder = { Text("Название модели") })
        Text("API-ключ", color = Muted, fontSize = 12.sp)
        OutlinedTextField(keyText, { keyText = it; onKey(it) }, Modifier.fillMaxWidth(), singleLine = true, placeholder = { Text("Вставь ключ провайдера") })
        Text("Ключ шифруется на устройстве. У каждого провайдера отдельный ключ.", color = Muted, fontSize = 11.sp)
    }
}

@Composable
private fun InfoPage(title: String, description: String) {
    Column(Modifier.fillMaxSize().padding(24.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(title, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        Text(description, color = Muted)
    }
}

private suspend fun askNova(client: OkHttpClient, provider: Provider, model: String, apiKey: String, history: List<ChatMessage>): String {
    require(apiKey.isNotBlank()) { "Открой Настройки и добавь API-ключ " + provider.title + "." }
    val msgs = JSONArray()
    msgs.put(JSONObject().put("role", "system").put("content", "Ты — NOVA AI, точный и доброжелательный универсальный помощник. Отвечай на языке пользователя, не выдумывай факты, выполняй все пункты заданий и проверяй ответы. Пиши ясно и без лишней воды."))
    history.takeLast(24).forEach { msgs.put(JSONObject().put("role", it.role).put("content", it.text)) }
    val payload = JSONObject().put("model", model).put("messages", msgs).put("stream", false).toString()
    val request = Request.Builder().url(provider.endpoint).post(payload.toRequestBody("application/json; charset=utf-8".toMediaType()))
        .header("Authorization", "Bearer " + apiKey).header("Content-Type", "application/json")
        .apply { if (provider == Provider.OPENROUTER) header("HTTP-Referer", "https://github.com/xkrellix333/nova-ai-liquid").header("X-Title", "NOVA AI") }.build()
    return client.newCall(request).execute().use { response ->
        val raw = response.body?.string().orEmpty()
        if (!response.isSuccessful) {
            val detail = runCatching { JSONObject(raw).getJSONObject("error").optString("message") }.getOrNull()
            throw IllegalStateException(detail?.takeIf { it.isNotBlank() } ?: ("Ошибка " + response.code))
        }
        JSONObject(raw).getJSONArray("choices").getJSONObject(0).getJSONObject("message").optString("content").ifBlank { "Модель вернула пустой ответ." }
    }
}
