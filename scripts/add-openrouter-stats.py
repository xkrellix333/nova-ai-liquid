from pathlib import Path

root = Path("source")
settings = next(root.rglob("settings.js"))
html = next(root.rglob("index.html"))
s = settings.read_text()

anchor = "    h('div', { class: 'sec' }, 'Данные на устройстве'),"
if "Лимиты и расход" not in s:
    panel = r"""    (() => {
      const body = h('div', { class: 'or-stats-body' }, h('small', {}, 'Нажмите «Обновить статистику».'));
      let busy = false;
      const row = (label, value) => h('div', { class: 'or-stat-row' }, h('span', {}, label), h('b', {}, value));
      const money = n => Number.isFinite(Number(n)) ? Number(n).toFixed(4) + ' USD' : '—';
      const refresh = h('button', { class: 'btn', onclick: async () => {
        if (busy) return;
        const key = cache.openrouterKey || '';
        if (!key) { body.replaceChildren(h('small', {}, 'Сначала сохраните OpenRouter API-ключ выше.')); return; }
        busy = true; refresh.disabled = true; refresh.textContent = 'Загрузка…';
        try {
          const response = await fetch('https://openrouter.ai/api/v1/key', {
            method: 'GET', headers: { Authorization: 'Bearer ' + key }
          });
          const json = await response.json().catch(() => ({}));
          if (!response.ok) throw new Error(response.status === 401 ? 'Ключ недействителен или отключён (401).' : (json.error?.message || 'Ошибка OpenRouter: ' + response.status));
          const d = json.data || {};
          const quota = d.free_model_daily_requests || {};
          const rows = [
            row('Лимит этого ключа', d.limit == null ? 'Не установлен' : money(d.limit)),
            row('Остаток по лимиту', d.limit_remaining == null ? 'Без отдельного лимита' : money(d.limit_remaining)),
            row('Потрачено всего', money(d.usage)),
            row('Потрачено сегодня (UTC)', money(d.usage_daily)),
            row('Потрачено за неделю (UTC)', money(d.usage_weekly)),
            row('Потрачено за месяц (UTC)', money(d.usage_monthly))
          ];
          if (Number.isFinite(Number(quota.remaining)) && Number.isFinite(Number(quota.limit))) {
            rows.push(row('Бесплатные запросы сегодня', String(quota.remaining) + ' из ' + String(quota.limit)));
          }
          if (d.effective_budget && d.effective_budget.remaining_usd != null) {
            rows.push(row('Остаток действующего бюджета', money(d.effective_budget.remaining_usd)));
          }
          rows.push(row('Срок действия ключа', d.expires_at ? new Date(d.expires_at).toLocaleString('ru-RU') : 'Без даты окончания'));
          rows.push(h('small', { class: 'or-updated' }, 'Обновлено: ' + new Date().toLocaleTimeString('ru-RU')));
          body.replaceChildren(...rows);
        } catch (error) {
          body.replaceChildren(h('small', { class: 'or-error' }, error.message || 'Не удалось получить статистику. Проверьте интернет.'));
        } finally {
          busy = false; refresh.disabled = false; refresh.textContent = 'Обновить статистику';
        }
      } }, 'Обновить статистику');
      return h('div', { class: 'card or-stats-card' },
        h('div', { class: 'or-stats-head' },
          h('span', {}, h('b', {}, 'Лимиты и расход'), h('small', {}, 'Данные напрямую из OpenRouter')),
          refresh),
        body,
        h('small', { class: 'or-footnote' }, 'Статистика относится к этому ключу. Число оставшихся сообщений заранее не фиксировано: оно зависит от модели и размера запросов.')
      );
    })(),
"""
    if anchor not in s:
        raise SystemExit("Settings insertion point missing")
    s = s.replace(anchor, panel + anchor, 1)
settings.write_text(s)

page = html.read_text()
style = """
<style id="nova-usage-stats">
.or-stats-card{display:grid;gap:12px}
.or-stats-head{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.or-stats-head b{display:block;font-size:15px}
.or-stats-head small,.or-footnote,.or-updated{display:block;color:var(--muted,#a1a1aa);font-size:11px;line-height:1.5}
.or-stats-body{display:grid;gap:0}
.or-stat-row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 0;border-top:1px solid #ffffff12;font-size:12px}
.or-stat-row b{text-align:right;font-variant-numeric:tabular-nums}
.or-error{color:#fda4af;font-size:12px}
.or-stats-card button:disabled{opacity:.55}
</style>
"""
if "nova-usage-stats" not in page:
    page = page.replace("</head>", style + "\n</head>", 1)
html.write_text(page)
print("OpenRouter usage dashboard injected.")

# Add the dynamic in-chat OpenRouter model selector.
exec(compile(Path('scripts/add-nova-model-picker.py').read_text(encoding='utf-8'), 'scripts/add-nova-model-picker.py', 'exec'))
