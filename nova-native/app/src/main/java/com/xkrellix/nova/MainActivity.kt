package com.xkrellix.nova

import android.os.Bundle
import android.net.Uri
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.Base64
import java.io.ByteArrayOutputStream
import android.content.ClipboardManager
import android.content.Context
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.lifecycle.lifecycleScope
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.togetherWith
import androidx.compose.animation.core.tween
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.Canvas
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.*
import androidx.compose.ui.window.Dialog
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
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

private val Ink = Color(0xFF05040B)
private val Panel = Color(0xFF14111F)
private val Purple = Color(0xFF9B55FF)
private val Lilac = Color(0xFFC7A4FF)
private val Muted = Color(0xFF9992AD)
private val Cyan = Color(0xFF83DDF2)
private val Line = Color(0xFF392653)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(5, 4, 11)
        window.navigationBarColor = android.graphics.Color.rgb(5, 4, 11)
        setContent { NovaApp(this) }
    }
}

private data class ChatMessage(val id: Long, val role: String, val text: String, val imageAttached: Boolean = false, val thinkingStatus: String = "", val thinkingDone: Boolean = false)
private data class ChatSession(val id: Long, val title: String, val updatedAt: Long, val messages: List<ChatMessage>)

private fun loadChatSessions(prefs: android.content.SharedPreferences): List<ChatSession> = runCatching {
    val root = JSONArray(prefs.getString("nova_chat_sessions", "[]") ?: "[]")
    (0 until root.length()).map { i ->
        val item = root.getJSONObject(i)
        val arr = item.getJSONArray("messages")
        val msgs = (0 until arr.length()).map { j ->
            val m = arr.getJSONObject(j)
            ChatMessage(m.getLong("id"), m.getString("role"), m.getString("text"), m.optBoolean("imageAttached", false), m.optString("thinkingStatus", ""), m.optBoolean("thinkingDone", false))
        }
        ChatSession(item.getLong("id"), item.optString("title", "Новый чат"), item.optLong("updatedAt"), msgs)
    }.sortedByDescending { it.updatedAt }
}.getOrDefault(emptyList())

private fun encodeChatSessions(sessions: List<ChatSession>): String {
    val root = JSONArray()
    sessions.take(100).forEach { session ->
        val arr = JSONArray()
        session.messages.forEach { m -> arr.put(JSONObject().put("id",m.id).put("role",m.role).put("text",m.text).put("imageAttached",m.imageAttached).put("thinkingStatus",m.thinkingStatus).put("thinkingDone",m.thinkingDone)) }
        root.put(JSONObject().put("id",session.id).put("title",session.title).put("updatedAt",session.updatedAt).put("messages",arr))
    }
    return root.toString()
}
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
    var sessions by remember { mutableStateOf(loadChatSessions(prefs)) }
    var currentChatId by remember { mutableLongStateOf(prefs.getLong("active_chat_id", 0L)) }
    var imageUri by remember { mutableStateOf<Uri?>(null) }
    var imageName by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }
    var messages by remember { mutableStateOf(sessions.firstOrNull { it.id == currentChatId }?.messages ?: emptyList()) }
    var activeCall by remember { mutableStateOf<okhttp3.Call?>(null) }
    var requestJob by remember { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    var modelMenu by remember { mutableStateOf(false) }
    var attachmentMenu by remember { mutableStateOf(false) }
    var thinkingMode by remember { mutableStateOf(false) }
    var searchMode by remember { mutableStateOf(false) }
    var showModelPicker by remember { mutableStateOf(false) }
    var customModel by remember { mutableStateOf("") }
    var requests by remember { mutableIntStateOf(prefs.getInt("usage_requests", 0)) }
    var usedTokens by remember { mutableIntStateOf(prefs.getInt("usage_tokens", 0)) }
    var memories by remember { mutableStateOf(prefs.getStringSet("nova_memories", emptySet())?.toList() ?: emptyList()) }
    var drawerOpen by remember { mutableStateOf(false) }
    val scope = activity.lifecycleScope
    val listState = rememberLazyListState()
    val client = remember { OkHttpClient.Builder().callTimeout(180, TimeUnit.SECONDS).build() }
    val context = LocalContext.current
    val persistMessages: (List<ChatMessage>) -> Unit = { updated ->
        messages = updated
        if (updated.isNotEmpty()) {
            val chatId = if (currentChatId == 0L) System.currentTimeMillis() else currentChatId
            currentChatId = chatId
            val firstPrompt = updated.firstOrNull { it.role == "user" }?.text ?: "Новый чат"
            val session = ChatSession(chatId, firstPrompt.replace("\n", " ").take(48), System.currentTimeMillis(), updated)
            sessions = (listOf(session) + sessions.filterNot { it.id == chatId }).take(100)
            prefs.edit().putLong("active_chat_id", chatId).putString("nova_chat_sessions", encodeChatSessions(sessions)).apply()
        }
    }
    val imagePicker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri -> if (uri != null) { imageUri = uri; imageName = uri.lastPathSegment?.substringAfterLast('/') ?: "Выбрано фото" } }
    val filePicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> if (uri != null) draft = (draft + "\\n[Файл: " + (uri.lastPathSegment?.substringAfterLast(":") ?: "документ") + "]").trim() }

    MaterialTheme(colorScheme = darkColorScheme(background = Ink, surface = Panel, primary = Purple, secondary = Cyan)) {
        Box(Modifier.fillMaxSize().background(Ink)) {
        Box(Modifier.fillMaxSize()) {
            WaveBackdrop()
            Column(Modifier.fillMaxSize()) {
                Header(page, model, onMenu = { drawerOpen = true }, onNew = {
                    currentChatId = 0L; prefs.edit().putLong("active_chat_id", 0L).apply()
                    messages = emptyList(); draft = ""; error = null; page = "chat"
                })
                AnimatedContent(page, transitionSpec = {
                    (fadeIn(animationSpec = tween(220)) + slideInVertically(animationSpec = tween(280)) { it / 18 } + scaleIn(initialScale = .985f, animationSpec = tween(280))) togetherWith
                        (fadeOut(animationSpec = tween(150)) + slideOutVertically(animationSpec = tween(150)) { -it / 24 } + scaleOut(targetScale = .99f, animationSpec = tween(150)))
                }, label = "nova-page") { current ->
                    when (current) {
                        "settings" -> SettingsPage(provider, model, apiKey,
                            onProvider = { p ->
                                provider = p; model = p.defaultModel
                                apiKey = prefs.getString("key_" + p.name, "") ?: ""
                                prefs.edit().putString("provider", p.name).putString("model", model).apply()
                            },
                            onModel = { model = it; prefs.edit().putString("model", it).apply() },
                            onKey = { apiKey = it; prefs.edit().putString("key_" + provider.name, it).apply() })
                        "history" -> HistoryPage(sessions,
                            onOpen = { session -> currentChatId = session.id; messages = session.messages; prefs.edit().putLong("active_chat_id", session.id).apply(); page = "chat" },
                            onDelete = { session ->
                                sessions = sessions.filterNot { it.id == session.id }
                                prefs.edit().putString("nova_chat_sessions", encodeChatSessions(sessions)).apply()
                                if (currentChatId == session.id) { currentChatId = 0L; messages = emptyList(); prefs.edit().putLong("active_chat_id", 0L).apply() }
                            },
                            onClear = { sessions = emptyList(); currentChatId = 0L; messages = emptyList(); prefs.edit().putString("nova_chat_sessions","[]").putLong("active_chat_id",0L).apply() })
                        "memory" -> MemoryPage(memories, onDelete = { item -> memories = memories.filterNot { it == item }; prefs.edit().putStringSet("nova_memories", memories.toSet()).apply() })
                        "limits" -> LimitsPage(requests, usedTokens, onReset = { requests = 0; usedTokens = 0; prefs.edit().putInt("usage_requests",0).putInt("usage_tokens",0).apply() })
                        else -> Column(Modifier.fillMaxSize()) {
                            LazyColumn(
                                Modifier.weight(1f).fillMaxWidth().padding(horizontal = 18.dp),
                                state = listState,
                                contentPadding = PaddingValues(top = 12.dp, bottom = 18.dp),
                                verticalArrangement = Arrangement.spacedBy(16.dp)
                            ) {
                                if (messages.isEmpty()) item {
                                    WelcomeScreen(
                                        onPrompt = { draft = it },
                                        model = model
                                    )
                                }
                                items(messages, key = { it.id }) { MessageView(it) }
                            }
                            error?.let {
                                Text(it, color = Color(0xFFFF91A5), modifier = Modifier.padding(horizontal = 18.dp, vertical = 5.dp), fontSize = 12.sp)
                            }
                            Composer(
                                draft = draft,
                                onDraft = { draft = it },
                                provider = provider,
                                modelMenu = modelMenu,
                                onModelMenu = { modelMenu = it },
                                onChooseModel = { model = it; prefs.edit().putString("model", it).apply() },
                                onOpenModelPicker = { showModelPicker = true },
                                attachmentMenu = attachmentMenu, onAttachmentMenu = { attachmentMenu = it },
                                onPickImage = { attachmentMenu = false; imagePicker.launch("image/*") },
                                onPickFile = { attachmentMenu = false; filePicker.launch(arrayOf("*/*")) },
                                thinkingMode = thinkingMode, onThinking = { enabled -> thinkingMode = enabled; if(provider==Provider.DEEPSEEK) { model = if(enabled) "deepseek-reasoner" else "deepseek-chat"; prefs.edit().putString("model",model).apply() } },
                                searchMode = searchMode, onSearch = { searchMode = it },
                                busy = busy,
                                onCancel = { requestJob?.cancel(); activeCall?.cancel(); activeCall = null; busy = false },
                                selectedImageName = imageName,
                                onRemoveImage = { imageUri = null; imageName = null },
                                onSend = {
                                    val prompt = draft.trim()
                                    val requestImage = imageUri
                                    if ((prompt.isNotEmpty() || requestImage != null) && !busy) {
                                        val visiblePrompt = prompt.ifBlank { "Проанализируй прикреплённое изображение." }
                                        draft = ""; imageUri = null; imageName = null; error = null
                                        val history = messages + ChatMessage(System.currentTimeMillis(), "user", visiblePrompt, requestImage != null)
                                        persistMessages(history); busy = true
                                        val assistantId = System.currentTimeMillis() + 1
                                        persistMessages(history + ChatMessage(assistantId, "assistant", "", thinkingStatus = "Анализирую запрос…"))
                                        requestJob = scope.launch {
                                            try {
                                                val encodedImage = requestImage?.let { uri -> withContext(Dispatchers.IO) { encodeImage(activity.contentResolver, uri) } }
                                                val answer = withContext(Dispatchers.IO) {
                                                    askNova(client, provider, model, apiKey, history, thinkingMode, searchMode, encodedImage,
                                                        onCallCreated = { call -> withContext(Dispatchers.Main) { activeCall = call } },
                                                        onThinkingStatus = { status -> withContext(Dispatchers.Main) {
                                                            persistMessages(messages.map { if (it.id == assistantId) it.copy(thinkingStatus = status) else it })
                                                        } })
                                                }
                                                persistMessages(messages.map { if (it.id == assistantId) it.copy(text = answer, thinkingStatus = "Анализ завершён", thinkingDone = true) else it })
                                                requests += 1
                                                usedTokens += ((prompt.length + answer.length) / 4).coerceAtLeast(1)
                                                prefs.edit().putInt("usage_requests", requests).putInt("usage_tokens", usedTokens).apply()
                                                val saved = autoRemember(prompt, memories)
                                                if (saved != memories) { memories = saved; prefs.edit().putStringSet("nova_memories", saved.toSet()).apply() }
                                            } catch (e: Exception) {
                                                if (busy) {
                                                    error = e.message ?: "Не удалось получить ответ."
                                                    persistMessages(messages.map { if (it.id == assistantId) it.copy(thinkingStatus = "Не удалось завершить", thinkingDone = true) else it })
                                                }
                                            } finally { activeCall = null; requestJob = null; busy = false }
                                        }
                                    }
                                }
                            )
                        }
                    }
                }
                BottomNavigation(page) { page = it }
            }
            if (showModelPicker) ModelPicker(provider, model, customModel, onCustom = { customModel = it },
                onProvider = { p -> provider = p; model = p.defaultModel; apiKey = prefs.getString("key_" + p.name, "") ?: ""; prefs.edit().putString("provider", p.name).putString("model", model).apply() },
                onChoose = { model = it; prefs.edit().putString("model", it).apply(); showModelPicker = false }, onClose = { showModelPicker = false })
        }
        if (drawerOpen) {
            Box(Modifier.fillMaxSize().background(Color.Black.copy(alpha = .68f)).clickable { drawerOpen = false })
        }
        AnimatedVisibility(
            visible = drawerOpen,
            enter = slideInHorizontally(initialOffsetX = { -it }, animationSpec = tween(340)) + fadeIn(animationSpec = tween(260)),
            exit = slideOutHorizontally(targetOffsetX = { -it }, animationSpec = tween(260)) + fadeOut(animationSpec = tween(180)),
            modifier = Modifier.align(Alignment.CenterStart)
        ) {
            Surface(
                modifier = Modifier.fillMaxHeight().width(305.dp).padding(end = 7.dp),
                shape = RoundedCornerShape(topEnd = 28.dp, bottomEnd = 28.dp),
                color = Color(0xFF100C1B),
                tonalElevation = 12.dp,
                shadowElevation = 18.dp
            ) {
                Sidebar(page, model, requests, usedTokens,
                    onSelect = { page = it; drawerOpen = false },
                    onNew = {
                        currentChatId = 0L; prefs.edit().putLong("active_chat_id", 0L).apply()
                        messages = emptyList(); error = null; page = "chat"; draft = ""
                        drawerOpen = false
                    })
            }
        }
        }
    }
    LaunchedEffect(messages.size, messages.lastOrNull()?.text?.length, busy) {
        if (messages.isNotEmpty()) listState.animateScrollToItem(messages.size - 1)
    }
}


@Composable
private fun NovaMark(modifier: Modifier = Modifier) {
    Box(modifier.clip(RoundedCornerShape(14.dp)).background(Brush.linearGradient(listOf(Color(0xFF9C50FF),Color(0xFF35165F),Color(0xFF151026)))).border(1.dp,Lilac.copy(alpha=.5f),RoundedCornerShape(14.dp)),contentAlignment=Alignment.Center) {
        Canvas(Modifier.fillMaxSize().padding(7.dp)) {
            val p=Path().apply {
                moveTo(size.width*.5f,size.height*.02f)
                cubicTo(size.width*.63f,size.height*.35f,size.width*.84f,size.height*.38f,size.width*.98f,size.height*.5f)
                cubicTo(size.width*.65f,size.height*.62f,size.width*.62f,size.height*.84f,size.width*.5f,size.height*.98f)
                cubicTo(size.width*.38f,size.height*.65f,size.width*.16f,size.height*.62f,size.width*.02f,size.height*.5f)
                cubicTo(size.width*.35f,size.height*.38f,size.width*.38f,size.height*.16f,size.width*.5f,size.height*.02f)
                close()
            }
            drawPath(p,Brush.verticalGradient(listOf(Color.White,Lilac,Purple)))
            drawCircle(Color.White,radius=size.minDimension*.05f,center=Offset(size.width*.5f,size.height*.5f))
        }
    }
}

@Composable
private fun Sidebar(page:String,model:String,requests:Int,tokens:Int,onSelect:(String)->Unit,onNew:()->Unit) {
    Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding().padding(18.dp)) {
        Row(verticalAlignment=Alignment.CenterVertically) { NovaMark(Modifier.size(44.dp)); Spacer(Modifier.width(12.dp)); Column { Text("NOVA",fontSize=20.sp,fontWeight=FontWeight.ExtraBold,letterSpacing=2.sp); Text("Твой ИИ-помощник",fontSize=11.sp,color=Muted) } }
        Spacer(Modifier.height(24.dp))
        Button(onClick=onNew,modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(15.dp),colors=ButtonDefaults.buttonColors(containerColor=Color(0xFF7137C8))) { Icon(Icons.Default.Add,null); Spacer(Modifier.width(8.dp)); Text("Новый чат") }
        Spacer(Modifier.height(22.dp)); Text("РАБОЧЕЕ ПРОСТРАНСТВО",color=Muted,fontSize=10.sp,letterSpacing=1.2.sp); Spacer(Modifier.height(8.dp))
        DrawerItem("chat","Чат",Icons.Default.ChatBubbleOutline,page,onSelect)
        DrawerItem("history","История",Icons.Default.History,page,onSelect)
        DrawerItem("memory","Память",Icons.Default.AutoAwesome,page,onSelect)
        DrawerItem("limits","Лимиты",Icons.Default.DataUsage,page,onSelect)
        Spacer(Modifier.weight(1f))
        Divider(color=Line.copy(alpha=.7f))
        DrawerItem("settings","Настройки",Icons.Default.Settings,page,onSelect)
        Spacer(Modifier.height(10.dp))
        Surface(color=Color(0xFF1B1429),shape=RoundedCornerShape(18.dp),modifier=Modifier.fillMaxWidth().border(1.dp,Line,RoundedCornerShape(18.dp))) {
            Column(Modifier.padding(14.dp)) { Text("ТЕКУЩАЯ МОДЕЛЬ",color=Muted,fontSize=9.sp); Text(model,maxLines=1,fontSize=12.sp,color=Lilac); Spacer(Modifier.height(8.dp)); Text("$requests запросов  •  ~$tokens токенов",fontSize=10.sp,color=Muted) }
        }
    }
}

@Composable
private fun DrawerItem(key:String,label:String,icon:androidx.compose.ui.graphics.vector.ImageVector,page:String,onSelect:(String)->Unit) {
    val selected = page == key
    val tileColor by animateColorAsState(if (selected) Color(0xFF35204F) else Color.Transparent, animationSpec = tween(220), label = "drawer-item-color")
    val iconColor by animateColorAsState(if (selected) Lilac else Muted, animationSpec = tween(220), label = "drawer-icon-color")
    Row(Modifier.fillMaxWidth().animateContentSize().clip(RoundedCornerShape(14.dp)).background(tileColor).clickable { onSelect(key) }.padding(horizontal=13.dp,vertical=13.dp),verticalAlignment=Alignment.CenterVertically) {
        Icon(icon,null,tint=iconColor); Spacer(Modifier.width(13.dp)); Text(label,color=if(selected)Color.White else Color(0xFFD0C9DC),fontSize=14.sp)
    }
}


@Composable
private fun ModelAvatar(model:String) {
    val initial=when { model.contains("qwen") -> "Q"; model.contains("llama") -> "L"; model.contains("deepseek") -> "D"; else -> "✦" }
    val colors=when(initial) { "Q" -> listOf(Color(0xFF18A7B5),Color(0xFF2455A8)); "L" -> listOf(Color(0xFF4B78D1),Color(0xFF182C68)); "D" -> listOf(Color(0xFF3986D8),Color(0xFF172C57)); else -> listOf(Purple,Color(0xFF3C1B70)) }
    Box(Modifier.size(40.dp).clip(CircleShape).background(Brush.linearGradient(colors)).border(1.dp,Color.White.copy(alpha=.25f),CircleShape),contentAlignment=Alignment.Center) { Text(initial,color=Color.White,fontSize=19.sp,fontWeight=FontWeight.Bold) }
}
private fun modelDisplayName(id:String):String = when(id) {
    "openrouter/free" -> "Автовыбор NOVA"
    "qwen/qwen3-32b:free" -> "Qwen 3"
    "meta-llama/llama-3.3-70b-instruct:free" -> "Llama 3.3"
    "deepseek-reasoner" -> "DeepSeek Reasoner"
    else -> id.substringAfterLast("/").substringBefore(":")
}

@Composable
private fun ModelPicker(provider:Provider,model:String,custom:String,onCustom:(String)->Unit,onProvider:(Provider)->Unit,onChoose:(String)->Unit,onClose:()->Unit) {
    val models=if(provider==Provider.DEEPSEEK) listOf("deepseek-chat","deepseek-reasoner") else listOf("openrouter/free","qwen/qwen3-32b:free","meta-llama/llama-3.3-70b-instruct:free")
    Dialog(onDismissRequest=onClose) {
        Surface(color=Color(0xFF151020),shape=RoundedCornerShape(25.dp),modifier=Modifier.fillMaxWidth().border(1.dp,Purple.copy(alpha=.55f),RoundedCornerShape(25.dp))) {
            Column(Modifier.padding(18.dp),verticalArrangement=Arrangement.spacedBy(11.dp)) {
                Row(verticalAlignment=Alignment.CenterVertically) { Text("Выбор модели",fontSize=21.sp,fontWeight=FontWeight.Bold,modifier=Modifier.weight(1f)); IconButton(onClick=onClose){Icon(Icons.Default.Close,null,tint=Muted)} }
                Text("ПРОВАЙДЕР",fontSize=10.sp,color=Muted)
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) { Provider.entries.forEach { p -> FilterChip(selected=provider==p,onClick={onProvider(p)},label={Text(p.title,fontSize=12.sp)}) } }
                Text("МОДЕЛИ",fontSize=10.sp,color=Muted)
                models.forEach { m -> Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(13.dp)).background(if(model==m)Color(0xFF302047) else Color(0xFF201A2D)).clickable{onChoose(m)}.padding(12.dp),verticalAlignment=Alignment.CenterVertically) { ModelAvatar(m); Spacer(Modifier.width(10.dp)); Column(Modifier.weight(1f)) { Text(modelDisplayName(m),fontSize=13.sp,fontWeight=FontWeight.SemiBold); Text(if(m=="openrouter/free") "Автоматический выбор" else "Доступная модель",fontSize=10.sp,color=Muted) }; if(model==m) Icon(Icons.Default.CheckCircle,null,tint=Cyan) } }
                OutlinedTextField(custom,onCustom,Modifier.fillMaxWidth(),singleLine=true,shape=RoundedCornerShape(13.dp),label={Text("Своя модель")},placeholder={Text("ID модели провайдера")})
                Button(onClick={if(custom.isNotBlank())onChoose(custom.trim())},enabled=custom.isNotBlank(),modifier=Modifier.fillMaxWidth()) { Text("Использовать модель") }
            }
        }
    }
}

private fun autoRemember(prompt:String,existing:List<String>):List<String> {
    val low=prompt.lowercase()
    val cues=listOf("мне нравится","я предпочитаю","я учусь","мой проект","я разрабатываю","запомни, что","запомни что")
    if(cues.none{low.contains(it)}) return existing
    val item=prompt.trim().take(180)
    if(item.length<12 || item in existing) return existing
    return (existing+item).takeLast(30)
}

@Composable
private fun MemoryPage(memories:List<String>,onDelete:(String)->Unit) {
    Column(Modifier.fillMaxSize().padding(20.dp)) {
        Text("Память NOVA",fontSize=27.sp,fontWeight=FontWeight.Bold)
        Text("Полезные предпочтения и факты, которые NOVA сохраняет автоматически.",fontSize=12.sp,color=Muted)
        Spacer(Modifier.height(18.dp))
        if(memories.isEmpty()) { Surface(color=Panel,shape=RoundedCornerShape(20.dp),modifier=Modifier.fillMaxWidth().border(1.dp,Line,RoundedCornerShape(20.dp))) { Column(Modifier.padding(20.dp),horizontalAlignment=Alignment.CenterHorizontally) { Icon(Icons.Default.AutoAwesome,null,tint=Lilac,modifier=Modifier.size(34.dp)); Spacer(Modifier.height(10.dp)); Text("Пока память пуста",fontWeight=FontWeight.SemiBold); Text("Факты о предпочтениях и проектах будут сохраняться здесь.",color=Muted,fontSize=12.sp) } } }
        else LazyColumn(verticalArrangement=Arrangement.spacedBy(9.dp)) { items(memories) { item -> Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(15.dp)).background(Panel).border(1.dp,Line,RoundedCornerShape(15.dp)).padding(12.dp),verticalAlignment=Alignment.CenterVertically) { Icon(Icons.Default.Bookmark,null,tint=Lilac); Spacer(Modifier.width(9.dp)); Text(item,fontSize=12.sp,modifier=Modifier.weight(1f)); IconButton(onClick={onDelete(item)}){Icon(Icons.Default.DeleteOutline,null,tint=Muted)} } } }
    }
}

@Composable
private fun LimitsPage(requests:Int,tokens:Int,onReset:()->Unit) {
    Column(Modifier.fillMaxSize().padding(20.dp),verticalArrangement=Arrangement.spacedBy(13.dp)) {
        Text("Использование",fontSize=27.sp,fontWeight=FontWeight.Bold); Text("Локальная статистика NOVA на этом устройстве",fontSize=12.sp,color=Muted)
        Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) { UsageCard("Запросы",requests.toString(),Modifier.weight(1f)); UsageCard("Токены ~",tokens.toString(),Modifier.weight(1f)) }
        Surface(color=Panel,shape=RoundedCornerShape(18.dp),modifier=Modifier.fillMaxWidth().border(1.dp,Line,RoundedCornerShape(18.dp))) { Column(Modifier.padding(16.dp)) { Text("Важно",fontWeight=FontWeight.SemiBold); Text("Это счётчик NOVA, а не лимит API. Реальные ограничения и стоимость определяет провайдер.",fontSize=12.sp,color=Muted,lineHeight=18.sp) } }
        OutlinedButton(onClick=onReset,modifier=Modifier.fillMaxWidth()) { Icon(Icons.Default.Refresh,null); Spacer(Modifier.width(8.dp)); Text("Сбросить статистику") }
    }
}
@Composable
private fun UsageCard(title:String,value:String,modifier:Modifier) {
    Surface(color=Color(0xFF1B1429),shape=RoundedCornerShape(18.dp),modifier=modifier.border(1.dp,Line,RoundedCornerShape(18.dp))) { Column(Modifier.padding(15.dp)) { Text(title,color=Muted,fontSize=11.sp); Spacer(Modifier.height(7.dp)); Text(value,fontSize=24.sp,fontWeight=FontWeight.Bold,color=Lilac) } }
}

@Composable
private fun WaveBackdrop() {
    Canvas(Modifier.fillMaxSize()) {
        drawRect(Brush.verticalGradient(listOf(Color(0xFF11091F), Ink, Color(0xFF090817))))
        val w = size.width
        val h = size.height
        val glow = Color(0xFF7B2CFF)
        val top = Path().apply {
            moveTo(-w * .1f, h * .22f)
            cubicTo(w * .22f, h * .05f, w * .45f, h * .2f, w * .68f, h * .08f)
            cubicTo(w * .83f, h * .01f, w * 1.02f, h * .12f, w * 1.1f, h * .17f)
        }
        drawPath(top, glow.copy(alpha = .34f), style = Stroke(width = 2.dp.toPx()))
        val bottom = Path().apply {
            moveTo(-w * .12f, h * .82f)
            cubicTo(w * .18f, h * .69f, w * .38f, h * .88f, w * .58f, h * .79f)
            cubicTo(w * .78f, h * .7f, w * .9f, h * .83f, w * 1.1f, h * .73f)
        }
        drawPath(bottom, Brush.linearGradient(listOf(Color.Transparent, glow.copy(alpha = .55f), Color.Transparent)), style = Stroke(width = 2.4.dp.toPx()))
        drawCircle(glow.copy(alpha = .07f), radius = w * .48f, center = Offset(w * .5f, h * .34f))
    }
}

@Composable
private fun Header(page: String, model: String, onMenu: () -> Unit, onNew: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().statusBarsPadding().padding(horizontal = 18.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        IconButton(onClick = onMenu) { Icon(Icons.Default.Menu, "Меню", tint = Lilac) }
        NovaMark(Modifier.size(42.dp))
        Spacer(Modifier.width(11.dp))
        Column(Modifier.weight(1f)) {
            Text("NOVA", fontSize = 19.sp, fontWeight = FontWeight.ExtraBold, letterSpacing = 2.5.sp)
            Text(if (page == "chat") model else pageTitle(page), fontSize = 10.sp, color = Muted, maxLines = 1)
        }
        IconButton(onClick = onNew) {
            Icon(Icons.Default.Add, "Новый чат", tint = Lilac, modifier = Modifier.size(25.dp))
        }
    }
}

@Composable
private fun WelcomeScreen(model: String, onPrompt: (String) -> Unit) {
    Column(Modifier.fillMaxWidth().padding(top = 30.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(Modifier.size(142.dp), contentAlignment = Alignment.Center) {
            Canvas(Modifier.fillMaxSize()) {
                val c = Offset(size.width / 2, size.height / 2)
                drawCircle(Purple.copy(alpha = .13f), radius = size.minDimension * .48f, center = c)
                drawCircle(Purple.copy(alpha = .45f), radius = size.minDimension * .39f, center = c, style = Stroke(width = 1.2.dp.toPx()))
                val star = Path().apply {
                    moveTo(c.x, c.y - size.height * .43f)
                    cubicTo(c.x + 5, c.y - 15, c.x + 18, c.y - 5, c.x + size.width * .43f, c.y)
                    cubicTo(c.x + 18, c.y + 5, c.x + 5, c.y + 15, c.x, c.y + size.height * .43f)
                    cubicTo(c.x - 5, c.y + 15, c.x - 18, c.y + 5, c.x - size.width * .43f, c.y)
                    cubicTo(c.x - 18, c.y - 5, c.x - 5, c.y - 15, c.x, c.y - size.height * .43f)
                    close()
                }
                drawPath(star, Brush.verticalGradient(listOf(Color.White, Lilac, Purple)))
            }
        }
        Spacer(Modifier.height(8.dp))
        Text("Чем займёмся?", fontSize = 29.sp, fontWeight = FontWeight.SemiBold, letterSpacing = (-.7).sp)
        Spacer(Modifier.height(8.dp))
        Text("Твой универсальный ИИ-помощник", color = Muted, fontSize = 13.sp)
        Spacer(Modifier.height(26.dp))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            SuggestionCard("Учёба", Icons.Default.School, Modifier.weight(1f)) { onPrompt("Помоги мне с учёбой: ") }
            SuggestionCard("Идеи", Icons.Default.Lightbulb, Modifier.weight(1f)) { onPrompt("Помоги придумать идеи для ") }
            SuggestionCard("Код", Icons.Default.Code, Modifier.weight(1f)) { onPrompt("Помоги написать код для ") }
        }
        Spacer(Modifier.height(22.dp))
        Text("АКТИВНАЯ МОДЕЛЬ", color = Muted, fontSize = 9.sp, letterSpacing = 1.8.sp)
        Spacer(Modifier.height(5.dp))
        Text(model, color = Cyan, fontSize = 11.sp)
    }
}

@Composable
private fun SuggestionCard(title: String, icon: androidx.compose.ui.graphics.vector.ImageVector, modifier: Modifier, onClick: () -> Unit) {
    Column(
        modifier.clip(RoundedCornerShape(22.dp))
            .background(Brush.verticalGradient(listOf(Color(0xD51C1230), Color(0xCC100D1D))))
            .border(1.dp, Line, RoundedCornerShape(22.dp))
            .clickable(onClick = onClick).padding(horizontal = 12.dp, vertical = 17.dp),
        verticalArrangement = Arrangement.spacedBy(13.dp)
    ) {
        Icon(icon, null, tint = Lilac, modifier = Modifier.size(27.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(title, fontSize = 13.sp, fontWeight = FontWeight.Medium, modifier = Modifier.weight(1f))
            Icon(Icons.Default.ChevronRight, null, tint = Muted, modifier = Modifier.size(18.dp))
        }
    }
}

@Composable
private fun Composer(
    draft: String, onDraft: (String) -> Unit, provider: Provider, modelMenu: Boolean,
    onModelMenu: (Boolean) -> Unit, onChooseModel: (String) -> Unit, onOpenModelPicker: () -> Unit,
    attachmentMenu:Boolean, onAttachmentMenu:(Boolean)->Unit, onPickImage:()->Unit, onPickFile:()->Unit,
    thinkingMode:Boolean,onThinking:(Boolean)->Unit,searchMode:Boolean,onSearch:(Boolean)->Unit,busy: Boolean,
    selectedImageName:String?, onRemoveImage:()->Unit, onSend: () -> Unit, onCancel: () -> Unit
) {
    val options = if (provider == Provider.DEEPSEEK) listOf("deepseek-reasoner") else listOf("openrouter/free", "qwen/qwen3-32b:free", "meta-llama/llama-3.3-70b-instruct:free")
    Column(
        Modifier.fillMaxWidth().navigationBarsPadding().padding(start = 12.dp, end = 12.dp, top = 7.dp, bottom = 8.dp)
            .clip(RoundedCornerShape(27.dp))
            .background(Brush.verticalGradient(listOf(Color(0xF21B1528), Color(0xF20D0B17))))
            .border(1.dp, Purple.copy(alpha = .48f), RoundedCornerShape(27.dp))
            .padding(horizontal = 13.dp, vertical = 10.dp)
    ) {
        if (selectedImageName != null) {
            Row(Modifier.fillMaxWidth().padding(bottom = 8.dp).clip(RoundedCornerShape(12.dp)).background(Color(0xFF251A38)).padding(start = 10.dp, end = 4.dp, top = 5.dp, bottom = 5.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Default.Image, null, tint = Cyan, modifier = Modifier.size(17.dp))
                Spacer(Modifier.width(7.dp))
                Text(selectedImageName, color = Lilac, fontSize = 11.sp, maxLines = 1, modifier = Modifier.weight(1f))
                IconButton(onClick = onRemoveImage, modifier = Modifier.size(30.dp)) { Icon(Icons.Default.Close, "Убрать фото", tint = Muted, modifier = Modifier.size(16.dp)) }
            }
        }
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box {
                IconButton(onClick = { onAttachmentMenu(true) }, modifier = Modifier.size(38.dp).clip(CircleShape).background(Color(0xFF241A39))) { Icon(Icons.Default.Add, "Добавить вложение", tint = Lilac) }
                DropdownMenu(expanded=attachmentMenu,onDismissRequest={onAttachmentMenu(false)}) {
                    DropdownMenuItem(text={Text("Фото и изображения")},leadingIcon={Icon(Icons.Default.Image,null)},onClick=onPickImage)
                    DropdownMenuItem(text={Text("Файлы и документы")},leadingIcon={Icon(Icons.Default.AttachFile,null)},onClick=onPickFile)
                }
            }
            Spacer(Modifier.width(10.dp))
            BasicTextField(
                value = draft, onValueChange = onDraft, modifier = Modifier.weight(1f).defaultMinSize(minHeight = 42.dp).padding(vertical = 10.dp),
                textStyle = androidx.compose.ui.text.TextStyle(color = Color.White, fontSize = 15.sp, lineHeight = 21.sp),
                decorationBox = { inner -> Box { if (draft.isEmpty()) Text("Спросить NOVA...", color = Muted, fontSize = 15.sp); inner() } }
            )
            Spacer(Modifier.width(7.dp))
            IconButton(
                onClick = if (busy) onCancel else onSend,
                enabled = busy || draft.isNotBlank() || selectedImageName != null,
                modifier = Modifier.size(46.dp).clip(CircleShape).background(Brush.linearGradient(if (busy) listOf(Color(0xFFFF6688), Color(0xFFB72E55)) else listOf(Color(0xFF9C45FF), Color(0xFF6324E8))))
            ) { Icon(if (busy) Icons.Default.Stop else Icons.AutoMirrored.Filled.Send, if (busy) "Остановить генерацию" else "Отправить", tint = Color.White) }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement=Arrangement.spacedBy(6.dp), verticalAlignment=Alignment.CenterVertically) {
            Surface(color=Color(0xFF211832),shape=RoundedCornerShape(18.dp),modifier=Modifier.clickable { onOpenModelPicker() }.border(1.dp,Line,RoundedCornerShape(18.dp))) {
                Row(Modifier.padding(horizontal=10.dp,vertical=7.dp),verticalAlignment=Alignment.CenterVertically) {
                    Icon(Icons.Default.AutoAwesome,null,tint=Lilac,modifier=Modifier.size(15.dp)); Spacer(Modifier.width(5.dp))
                    Text(if(provider==Provider.DEEPSEEK) "DeepSeek" else "Модель",fontSize=11.sp); Icon(Icons.Default.ExpandMore,null,tint=Muted,modifier=Modifier.size(16.dp))
                }
            }
            FilterChip(selected=thinkingMode,onClick={onThinking(!thinkingMode)},label={Text("Размышление",fontSize=10.sp)},leadingIcon={Icon(Icons.Default.Psychology,null,modifier=Modifier.size(15.dp))})
            FilterChip(selected=searchMode,onClick={onSearch(!searchMode)},label={Text("Поиск",fontSize=10.sp)},leadingIcon={Icon(Icons.Default.Search,null,modifier=Modifier.size(15.dp))})
        }
    }
}

@Composable
private fun MessageView(message: ChatMessage) {
    val clipboard = LocalClipboardManager.current
    var thinkingExpanded by remember(message.id) { mutableStateOf(false) }
    val codePattern = Regex("```([a-zA-Z0-9_+-]*)\\n?([\\s\\S]*?)```")
    val codeBlocks = codePattern.findAll(message.text).map { it.groupValues[2].trimEnd() }.toList()
    val plainText = codePattern.replace(message.text, "").trim()
    Column(Modifier.fillMaxWidth(), horizontalAlignment = if (message.role == "user") Alignment.End else Alignment.Start) {
        if (message.role == "assistant") {
            Row(verticalAlignment = Alignment.CenterVertically) {
                NovaMark(Modifier.size(22.dp))
                Spacer(Modifier.width(7.dp))
                Text("NOVA", color = Lilac, fontWeight = FontWeight.Bold, fontSize = 10.sp, letterSpacing = 1.3.sp)
            }
            Spacer(Modifier.height(5.dp))
        }
        if (message.role == "assistant" && message.thinkingStatus.isNotBlank()) {
            Surface(color = Color(0xFF171222), shape = RoundedCornerShape(14.dp), modifier = Modifier.fillMaxWidth().padding(bottom = 7.dp).border(1.dp, Purple.copy(alpha = .35f), RoundedCornerShape(14.dp)).animateContentSize().clickable { thinkingExpanded = !thinkingExpanded }) {
                Column(Modifier.padding(horizontal = 12.dp, vertical = 10.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        if (!message.thinkingDone) CircularProgressIndicator(Modifier.size(14.dp), color = Lilac, strokeWidth = 1.8.dp) else Icon(Icons.Default.CheckCircle, null, tint = Cyan, modifier = Modifier.size(15.dp))
                        Spacer(Modifier.width(8.dp)); Text("Размышление", color = Lilac, fontSize = 12.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                        Text(message.thinkingStatus, color = Muted, fontSize = 10.sp, maxLines = 1); Spacer(Modifier.width(5.dp))
                        Icon(if (thinkingExpanded) Icons.Default.ExpandLess else Icons.Default.ExpandMore, null, tint = Muted, modifier = Modifier.size(18.dp))
                    }
                    AnimatedVisibility(visible = thinkingExpanded, enter = fadeIn(tween(180)) + slideInVertically(tween(180)) { -it / 5 }, exit = fadeOut(tween(120))) {
                        Text(if (message.thinkingDone) "Обработка запроса завершена. Ниже представлен ответ модели." else "NOVA обрабатывает запрос. Скрытые внутренние рассуждения модели не отображаются.", color = Muted, fontSize = 11.sp, lineHeight = 16.sp, modifier = Modifier.padding(top = 9.dp))
                    }
                }
            }
        }
        Surface(
            color = if (message.role == "user") Color(0xFF2A1D42) else Color(0x99120F1C),
            shape = RoundedCornerShape(18.dp),
            modifier = Modifier.widthIn(max = 330.dp).then(if (message.role == "assistant") Modifier.border(1.dp, Line.copy(alpha = .7f), RoundedCornerShape(18.dp)) else Modifier)
        ) {
            SelectionContainer { Text(plainText.ifBlank { if(codeBlocks.isEmpty()) message.text else "" }, Modifier.padding(horizontal = 15.dp, vertical = 12.dp), color = Color.White, fontSize = 15.sp, lineHeight = 22.sp) }
        }
        codeBlocks.forEachIndexed { index, code ->
            Spacer(Modifier.height(7.dp))
            Surface(color=Color(0xFF0B0912),shape=RoundedCornerShape(14.dp),modifier=Modifier.fillMaxWidth().border(1.dp,Line,RoundedCornerShape(14.dp))) {
                Column(Modifier.padding(11.dp)) {
                    Row(verticalAlignment=Alignment.CenterVertically) { Text("Код ${index+1}",color=Lilac,fontSize=11.sp,fontWeight=FontWeight.SemiBold,modifier=Modifier.weight(1f)); TextButton(onClick={clipboard.setText(AnnotatedString(code))}) { Icon(Icons.Default.ContentCopy,null,modifier=Modifier.size(14.dp)); Spacer(Modifier.width(5.dp)); Text("Скопировать код",fontSize=11.sp) } }
                    SelectionContainer { Text(code,color=Color(0xFFE7DFFF),fontSize=12.sp,lineHeight=18.sp) }
                }
            }
        }
        if(message.role=="assistant") { Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.End) { TextButton(onClick={clipboard.setText(AnnotatedString(message.text))}) { Icon(Icons.Default.ContentCopy,null,modifier=Modifier.size(14.dp)); Spacer(Modifier.width(5.dp)); Text("Скопировать ответ",fontSize=11.sp) } } }
    }
}

@Composable
private fun ThinkingIndicator() {
    Row(Modifier.padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        CircularProgressIndicator(Modifier.size(15.dp), color = Lilac, strokeWidth = 2.dp)
        Spacer(Modifier.width(9.dp))
        Text("NOVA думает…", color = Cyan, fontSize = 12.sp)
    }
}

@Composable
private fun BottomNavigation(page: String, onPage: (String) -> Unit) {
    NavigationBar(containerColor = Color(0xF20B0913), tonalElevation = 0.dp) {
        listOf(
            Triple("chat", "Чат", Icons.Default.ChatBubbleOutline),
            Triple("history", "История", Icons.Default.History),
            Triple("memory", "Память", Icons.Default.AutoAwesome),
            Triple("limits", "Лимиты", Icons.Default.DataUsage)
        ).forEach { (key, label, icon) ->
            NavigationBarItem(selected = page == key, onClick = { onPage(key) },
                icon = { Icon(icon, null) }, label = { Text(label, fontSize = 10.sp) })
        }
    }
}

@Composable
private fun SettingsPage(provider: Provider, model: String, key: String, onProvider: (Provider) -> Unit, onModel: (String) -> Unit, onKey: (String) -> Unit) {
    var modelText by remember(model) { mutableStateOf(model) }
    var keyText by remember(key) { mutableStateOf(key) }
    var showKey by remember { mutableStateOf(false) }
    val clipboard = LocalClipboardManager.current
    val configured = key.isNotBlank()
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 18.dp, vertical = 17.dp).navigationBarsPadding(), verticalArrangement = Arrangement.spacedBy(15.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("API-центр", fontSize = 28.sp, fontWeight = FontWeight.Bold, letterSpacing = (-.6).sp)
                Text("Управление подключениями NOVA", color = Muted, fontSize = 12.sp)
            }
            Box(Modifier.size(46.dp).clip(RoundedCornerShape(15.dp)).background(Color(0xFF291A43)), contentAlignment = Alignment.Center) {
                Icon(Icons.Default.Hub, null, tint = Lilac, modifier = Modifier.size(25.dp))
            }
        }
        Surface(color = Color(0xFF191326), shape = RoundedCornerShape(23.dp), modifier = Modifier.fillMaxWidth().border(1.dp, Purple.copy(alpha = .48f), RoundedCornerShape(23.dp))) {
            Column(Modifier.padding(17.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("ТЕКУЩЕЕ ПОДКЛЮЧЕНИЕ", color = Muted, fontSize = 9.sp, letterSpacing = 1.2.sp, modifier = Modifier.weight(1f))
                    Surface(color = if (configured) Color(0xFF17392F) else Color(0xFF40251F), shape = RoundedCornerShape(20.dp)) {
                        Text(if (configured) "КЛЮЧ ДОБАВЛЕН" else "НУЖЕН КЛЮЧ", color = if (configured) Color(0xFF8DE4B8) else Color(0xFFFFB38D), fontSize = 9.sp, modifier = Modifier.padding(horizontal = 9.dp, vertical = 5.dp))
                    }
                }
                Text(provider.title, color = Color.White, fontSize = 21.sp, fontWeight = FontWeight.Bold)
                Text(model, color = Lilac, fontSize = 13.sp)
                Text(if (configured) "API-ключ сохранён на этом устройстве." else "Добавь ключ провайдера ниже, чтобы начать общение.", color = Muted, fontSize = 11.sp)
            }
        }
        Text("1. ВЫБЕРИ ПРОВАЙДЕРА", color = Muted, fontSize = 10.sp, letterSpacing = 1.3.sp)
        Provider.entries.forEach { p ->
            val selected = provider == p
            Surface(color = if (selected) Color(0xFF291A43) else Color(0xCC15111F), shape = RoundedCornerShape(18.dp),
                modifier = Modifier.fillMaxWidth().border(1.dp, if (selected) Purple.copy(alpha = .75f) else Line, RoundedCornerShape(18.dp)).clickable {
                    onProvider(p); modelText = p.defaultModel
                }) {
                Row(Modifier.padding(15.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(42.dp).clip(RoundedCornerShape(13.dp)).background(if (p == Provider.DEEPSEEK) Color(0xFF17345B) else Color(0xFF30204A)), contentAlignment = Alignment.Center) {
                        Icon(if (p == Provider.DEEPSEEK) Icons.Default.Bolt else Icons.Default.Language, null, tint = if (p == Provider.DEEPSEEK) Cyan else Lilac)
                    }
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(p.title, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                        Text(if (p == Provider.DEEPSEEK) "Официальный API DeepSeek" else "Каталог моделей разных разработчиков", color = Muted, fontSize = 10.sp)
                    }
                    if (selected) Icon(Icons.Default.CheckCircle, null, tint = Cyan)
                }
            }
        }
        Text("2. НАСТРОЙ МОДЕЛЬ", color = Muted, fontSize = 10.sp, letterSpacing = 1.3.sp)
        Surface(color = Color(0xCC15111F), shape = RoundedCornerShape(18.dp), modifier = Modifier.fillMaxWidth().border(1.dp, Line, RoundedCornerShape(18.dp))) {
            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("ID модели", fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                OutlinedTextField(value = modelText, onValueChange = { modelText = it; onModel(it) }, modifier = Modifier.fillMaxWidth(), singleLine = true, shape = RoundedCornerShape(13.dp), placeholder = { Text("Например: openrouter/free") })
                Text("Укажи точный ID модели из каталога выбранного провайдера.", color = Muted, fontSize = 10.sp)
            }
        }
        Text("3. API-КЛЮЧ", color = Muted, fontSize = 10.sp, letterSpacing = 1.3.sp)
        Surface(color = Color(0xCC15111F), shape = RoundedCornerShape(20.dp), modifier = Modifier.fillMaxWidth().border(1.dp, Line, RoundedCornerShape(20.dp))) {
            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Key, null, tint = Lilac)
                    Spacer(Modifier.width(8.dp))
                    Text("Ключ доступа", fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                    Icon(Icons.Default.Lock, null, tint = Cyan, modifier = Modifier.size(16.dp))
                }
                OutlinedTextField(value = keyText, onValueChange = { keyText = it; onKey(it) }, modifier = Modifier.fillMaxWidth(), singleLine = true, shape = RoundedCornerShape(13.dp), placeholder = { Text(if (provider == Provider.DEEPSEEK) "sk-..." else "sk-or-v1-...") },
                    visualTransformation = if (showKey) androidx.compose.ui.text.input.VisualTransformation.None else androidx.compose.ui.text.input.PasswordVisualTransformation(),
                    trailingIcon = {
                        Row {
                            IconButton(onClick = { clipboard.getText()?.let { keyText = it.text; onKey(it.text) } }) { Icon(Icons.Default.ContentPaste, "Вставить", tint = Cyan) }
                            IconButton(onClick = { showKey = !showKey }) { Icon(if (showKey) Icons.Default.VisibilityOff else Icons.Default.Visibility, "Показать или скрыть", tint = Muted) }
                        }
                    })
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Security, null, tint = Cyan, modifier = Modifier.size(16.dp))
                    Spacer(Modifier.width(7.dp))
                    Text("Сохраняется зашифрованно только на этом устройстве.", color = Muted, fontSize = 10.sp)
                }
            }
        }
        Surface(color = Color(0xFF171321), shape = RoundedCornerShape(16.dp), modifier = Modifier.fillMaxWidth()) {
            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Как это работает", color = Lilac, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                Text("Провайдер обрабатывает запросы и может взимать плату по своим тарифам. NOVA не выдаёт API-доступ бесплатно — условия и баланс проверяются в кабинете провайдера.", color = Muted, fontSize = 11.sp, lineHeight = 16.sp)
            }
        }
    }
}
@Composable
private fun HistoryPage(sessions: List<ChatSession>, onOpen: (ChatSession) -> Unit, onDelete: (ChatSession) -> Unit, onClear: () -> Unit) {
    Column(Modifier.fillMaxSize().padding(horizontal = 18.dp, vertical = 16.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("История чатов", fontSize = 27.sp, fontWeight = FontWeight.Bold)
                Text(sessions.size.toString() + " сохранённых диалогов", color = Muted, fontSize = 12.sp)
            }
            if (sessions.isNotEmpty()) TextButton(onClick = onClear) { Text("Очистить", color = Color(0xFFFF91A5)) }
        }
        Spacer(Modifier.height(16.dp))
        if (sessions.isEmpty()) {
            Surface(color = Panel, shape = RoundedCornerShape(22.dp), modifier = Modifier.fillMaxWidth().border(1.dp, Line, RoundedCornerShape(22.dp))) {
                Column(Modifier.padding(25.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                    Icon(Icons.Default.Forum, null, tint = Lilac, modifier = Modifier.size(38.dp))
                    Spacer(Modifier.height(12.dp))
                    Text("Здесь будут твои чаты", fontWeight = FontWeight.SemiBold)
                    Text("Диалоги сохраняются автоматически на устройстве.", color = Muted, fontSize = 12.sp)
                }
            }
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                items(sessions, key = { it.id }) { session ->
                    Surface(color = Color(0xCC171321), shape = RoundedCornerShape(18.dp), modifier = Modifier.fillMaxWidth().border(1.dp, Line, RoundedCornerShape(18.dp)).clickable { onOpen(session) }) {
                        Row(Modifier.padding(start = 14.dp, end = 5.dp, top = 12.dp, bottom = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                            Box(Modifier.size(39.dp).clip(RoundedCornerShape(12.dp)).background(Color(0xFF2B1C43)), contentAlignment = Alignment.Center) { Icon(Icons.Default.Chat, null, tint = Lilac) }
                            Spacer(Modifier.width(11.dp))
                            Column(Modifier.weight(1f)) {
                                Text(session.title.ifBlank { "Новый чат" }, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                                Text(session.messages.size.toString() + " сообщений · " + java.text.SimpleDateFormat("dd.MM.yyyy  HH:mm", java.util.Locale.getDefault()).format(java.util.Date(session.updatedAt)), color = Muted, fontSize = 10.sp)
                                Text(session.messages.lastOrNull()?.text.orEmpty().take(65), color = Muted, fontSize = 10.sp, maxLines = 1)
                            }
                            IconButton(onClick = { onDelete(session) }) { Icon(Icons.Default.DeleteOutline, "Удалить чат", tint = Muted) }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun SimplePage(title: String, subtitle: String, icon: androidx.compose.ui.graphics.vector.ImageVector, description: String) {
    Column(Modifier.fillMaxSize().padding(22.dp), horizontalAlignment = Alignment.Start) {
        Text(title, fontSize = 27.sp, fontWeight = FontWeight.Bold)
        Text(subtitle, color = Muted, fontSize = 12.sp)
        Spacer(Modifier.height(28.dp))
        Box(Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(Color(0xCC15111F)).border(1.dp, Line, RoundedCornerShape(24.dp)).padding(25.dp), contentAlignment = Alignment.Center) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Icon(icon, null, tint = Lilac, modifier = Modifier.size(38.dp))
                Spacer(Modifier.height(14.dp))
                Text(description, color = Muted, fontSize = 13.sp, lineHeight = 19.sp)
            }
        }
    }
}

private fun pageTitle(page: String) = when(page) {
    "settings" -> "Настройки"; "history" -> "История"; "memory" -> "Память"; else -> "NOVA AI"
}

private fun encodeImage(resolver: android.content.ContentResolver, uri: Uri): String {
    val bitmap = resolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it) }
        ?: throw IllegalStateException("Не удалось открыть выбранное изображение.")
    val maxSide = 1440
    val scale = minOf(1f, maxSide.toFloat() / maxOf(bitmap.width, bitmap.height).toFloat())
    val resized = if (scale < 1f) Bitmap.createScaledBitmap(bitmap, (bitmap.width * scale).toInt().coerceAtLeast(1), (bitmap.height * scale).toInt().coerceAtLeast(1), true) else bitmap
    val output = ByteArrayOutputStream()
    resized.compress(Bitmap.CompressFormat.JPEG, 82, output)
    if (resized !== bitmap) resized.recycle()
    bitmap.recycle()
    return Base64.encodeToString(output.toByteArray(), Base64.NO_WRAP)
}

private suspend fun askNova(
    client: OkHttpClient, provider: Provider, model: String, apiKey: String,
    history: List<ChatMessage>, thinking: Boolean, search: Boolean, imageData: String? = null,
    onCallCreated: suspend (okhttp3.Call) -> Unit = {},
    onThinkingStatus: suspend (String) -> Unit = {}
): String {
    require(apiKey.isNotBlank()) { "Открой Настройки и добавь API-ключ " + provider.title + "." }
    val msgs = JSONArray()
    msgs.put(JSONObject().put("role", "system").put("content", "Ты — NOVA AI, точный и доброжелательный универсальный помощник. Отвечай на языке пользователя, не выдумывай факты, выполняй все пункты заданий и проверяй ответы. Пиши ясно и без лишней воды."))
    history.takeLast(24).forEach { message ->
        val content: Any = if (message.role == "user" && message.id == history.lastOrNull()?.id && imageData != null) {
            JSONArray()
                .put(JSONObject().put("type", "text").put("text", message.text))
                .put(JSONObject().put("type", "image_url").put("image_url", JSONObject().put("url", "data:image/jpeg;base64," + imageData)))
        } else message.text
        msgs.put(JSONObject().put("role", message.role).put("content", content))
    }
    if (search && history.lastOrNull()?.role == "user") {
        val q = history.last().text
        val searchUrl = okhttp3.HttpUrl.Builder().scheme("https").host("html.duckduckgo.com").addPathSegment("html").addQueryParameter("q", q).build()
        val html = runCatching { client.newCall(Request.Builder().url(searchUrl).header("User-Agent","Mozilla/5.0").build()).execute().use { it.body?.string().orEmpty().take(12000) } }.getOrDefault("")
        val snippets = Regex("(?is)<a[^>]*class=\\\"result__a\\\"[^>]*>(.*?)</a>|<a[^>]*class=\\\"result__snippet[^>]*>(.*?)</a>").findAll(html).map { it.value.replace(Regex("<[^>]+>")," ").replace("&amp;","&").trim() }.take(8).joinToString("\\n")
        msgs.put(JSONObject().put("role","system").put("content","Результаты веб-поиска DuckDuckGo. Проверь их релевантность, не выдумывай ссылки:\\n"+snippets))
    }
    val payloadObject=JSONObject().put("model",model).put("messages",msgs).put("stream",true)
    if (thinking && provider==Provider.OPENROUTER) payloadObject.put("reasoning",JSONObject().put("effort","high"))
    val payload=payloadObject.toString()
    val request = Request.Builder().url(provider.endpoint).post(payload.toRequestBody("application/json; charset=utf-8".toMediaType()))
        .header("Authorization", "Bearer " + apiKey).header("Content-Type", "application/json")
        .apply { if (provider == Provider.OPENROUTER) header("HTTP-Referer", "https://github.com/xkrellix333/nova-ai-liquid").header("X-Title", "NOVA AI") }.build()
    val call = client.newCall(request)
    onCallCreated(call)
    return call.execute().use { response ->
        if (!response.isSuccessful) {
            val raw = response.body?.string().orEmpty()
            val detail = runCatching { JSONObject(raw).getJSONObject("error").optString("message") }.getOrNull()
            throw IllegalStateException(detail?.takeIf { it.isNotBlank() } ?: ("Ошибка " + response.code))
        }
        val body = response.body ?: throw IllegalStateException("Сервер вернул пустой ответ.")
        val accumulated = StringBuilder()
        var reasoningSeen = false
        onThinkingStatus("Анализирую запрос…")
        body.byteStream().bufferedReader().use { reader ->
            while (true) {
                val line = reader.readLine() ?: break
                if (!line.startsWith("data:")) continue
                val data = line.removePrefix("data:").trim()
                if (data == "[DONE]") break
                val parsed = runCatching {
                    val choice = JSONObject(data).getJSONArray("choices").getJSONObject(0)
                    val part = choice.optJSONObject("delta") ?: return@runCatching Pair("", false)
                    Pair(part.optString("content"), part.optString("reasoning").isNotBlank() || part.optString("reasoning_content").isNotBlank())
                }.getOrDefault(Pair("", false))
                if (parsed.second && !reasoningSeen) { reasoningSeen = true; onThinkingStatus("Модель анализирует задачу…") }
                if (parsed.first.isNotEmpty()) {
                    if (accumulated.isEmpty()) onThinkingStatus("Формирую ответ…")
                    accumulated.append(parsed.first)
                }
            }
        }
        onThinkingStatus("Ответ готов")
        accumulated.toString().ifBlank { throw IllegalStateException("Модель вернула пустой ответ.") }
    }
}
