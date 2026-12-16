from pathlib import Path
p=next(Path("source").rglob("voice.js"))
p.write_text("""export function startVoice(input, toast) {
  const finish=()=>document.body.classList.remove('voice-active');
  const add=text=>{input.value=(input.value+' '+text).trim();input.dispatchEvent(new Event('input'));finish();};
  window.addEventListener('nova-voice-end',finish,{once:true});
  window.addEventListener('nova-voice-error',finish,{once:true});
  window.addEventListener('nova:resume',finish,{once:true});
  if(window.NovaVoice){document.body.classList.add('voice-active');window.novaSpeech=add;window.NovaVoice.start();return;}
  const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!Recognition)return toast('Голосовой ввод не поддерживается на этом устройстве');
  const recognition=new Recognition();recognition.lang='ru-RU';
  recognition.onstart=()=>document.body.classList.add('voice-active');
  recognition.onresult=e=>add(e.results[0][0].transcript);
  recognition.onerror=e=>{finish();toast(e.error==='not-allowed'?'Разрешите доступ к микрофону':'Не удалось распознать речь. Попробуйте ещё раз.');};
  recognition.onend=finish;recognition.start();toast('Говорите…');
}
""",encoding="utf-8")
print("Voice button now has an active listening pulse and reliably clears it on completion or cancellation.")
