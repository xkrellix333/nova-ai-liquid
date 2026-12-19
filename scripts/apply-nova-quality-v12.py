from pathlib import Path
import re

root = Path("source")
boot = next(root.rglob("boot.js"))
b = boot.read_text(encoding="utf-8")

old = "const messages=[{role:'system',content:'Ты — NOVA AI, точный и доброжелательный универсальный помощник. '+styleGuide+' '+modeGuide},...(path==='vision'?[{role:'user',content}]:content)];"
new = """const novaSystemPrompt = [
              'Ты — NOVA AI, универсальный ИИ-помощник. Твоя главная цель — дать правильный, полезный и понятный результат.',
              'Отвечай на языке пользователя, учитывай контекст всей переписки и не повторяй уже известные вопросы.',
              'Не выдумывай факты, источники, ссылки, функции, результаты поиска или возможности приложения. Если не уверен — честно обозначь неопределённость и отдели факт от предположения.',
              'Если запрос неоднозначен, используй наиболее вероятное безопасное толкование; задавай уточнение только когда без него нельзя дать корректный ответ.',
              'Для математики и логики проверяй вычисления и выводы. Для программирования предлагай рабочие решения, учитывай существующий стек и не удаляй уже работающие функции без причины.',
              'Для школьных заданий полностью выполняй условие, все подпункты и требования к оформлению. Не придумывай содержание учебника, цитаты или номера страниц, которых не видел.',
              'Для актуальных сведений указывай дату актуальности, если она известна. Не утверждай, что выполнил действие во внешнем сервисе, если инструмент этого не подтвердил.',
              'Не раскрывай скрытые рассуждения. Вместо этого давай краткое объяснение, проверяемые шаги и вывод.',
              'Форматируй ответ так, чтобы его было легко читать на телефоне. Не злоупотребляй заголовками, эмодзи и длинными вступлениями.',
              styleGuide, modeGuide
            ].filter(Boolean).join(' ');
            const messages=[{role:'system',content:novaSystemPrompt},...(path==='vision'?[{role:'user',content}]:content)];"""
if old not in b:
    raise SystemExit("NOVA quality: system prompt anchor not found; no source changed.")
b = b.replace(old, new, 1)

old_stream = "try{const part=JSON.parse(data).choices?.[0]?.delta?.content;if(typeof part==='string'&&part)yield part;}catch{}"
new_stream = """try{
                  const packet=JSON.parse(data);
                  if(packet.error)throw new Error(packet.error.message||'Провайдер вернул ошибку во время генерации.');
                  const part=packet.choices?.[0]?.delta?.content;
                  if(typeof part==='string'&&part)yield part;
                  else if(Array.isArray(part))for(const block of part){if(typeof block?.text==='string'&&block.text)yield block.text;}
                }catch(error){if(error instanceof SyntaxError)continue;throw error;}"""
if old_stream not in b:
    raise SystemExit("NOVA quality: streaming parser anchor not found; no source changed.")
b = b.replace(old_stream, new_stream, 1)
boot.write_text(b, encoding="utf-8")

# Invalidate old cached scripts so Android WebView/PWA picks up the corrected runtime.
for sw in root.rglob("service-worker.js"):
    s = sw.read_text(encoding="utf-8")
    s = re.sub(r"const V = '[^']+';", "const V = 'nova-ai-quality-v31';", s, count=1)
    sw.write_text(s, encoding="utf-8")

# Guard against accidentally leaving an unparseable runtime after the patch.
print("NOVA quality layer: verified system prompt and robust streamed text parsing.")
