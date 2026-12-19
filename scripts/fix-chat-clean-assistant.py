from pathlib import Path

root = Path("source")
html = next(root.rglob("index.html"))
page = html.read_text(encoding="utf-8")

style = r"""
<style id="nova-clean-assistant-messages">
/* Assistant replies are plain text, like a modern AI chat; keep user bubbles. */
#c-list .msg.assistant {
  display: block !important;
  width: 100% !important;
  max-width: 100% !important;
  padding: 10px 16px !important;
  margin: 0 !important;
}
#c-list .msg.assistant > .orb { display: none !important; }
#c-list .msg.assistant > .bubble {
  display: block !important;
  width: 100% !important;
  max-width: 100% !important;
  min-width: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
  color: inherit !important;
  background: transparent !important;
  border: 0 !important;
  border-radius: 0 !important;
  outline: 0 !important;
  box-shadow: none !important;
  -webkit-backdrop-filter: none !important;
  backdrop-filter: none !important;
}
#c-list .msg.assistant .md {
  width: 100% !important;
  padding: 0 !important;
  margin: 0 !important;
  background: transparent !important;
  border: 0 !important;
  border-radius: 0 !important;
  box-shadow: none !important;
}
#c-list .msg.assistant .acts { margin: 7px 0 0 !important; }
</style>
"""
if 'id="nova-clean-assistant-messages"' not in page:
    page = page.replace("</head>", style + "\n</head>", 1)
html.write_text(page, encoding="utf-8")
print("Assistant messages are plain text without cards, frames, or bubbles.")
