const statusEl = document.getElementById('status');
const formEl = document.getElementById('askForm');
const queryEl = document.getElementById('query');
const sendBtn = document.getElementById('sendBtn');
const historyEl = document.getElementById('history');
let appMeta = {};

fetch('./api/health')
  .then(r => r.json())
  .then(d => {
    appMeta = d;
    statusEl.textContent = `${d.model} · ${d.collection} · ${d.ranker}`;
  })
  .catch(() => {
    statusEl.textContent = 'Veza sa serverom nije dostupna';
  });

document.querySelectorAll('.chip').forEach(btn => {
  btn.addEventListener('click', () => {
    queryEl.value = btn.dataset.q;
    queryEl.focus();
  });
});

queryEl.addEventListener('keydown', e => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
    e.preventDefault();
    formEl.requestSubmit();
  }
});

function esc(s) {
  return String(s || '').replace(/[&<>"]/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
  }[c]));
}

formEl.addEventListener('submit', async e => {
  e.preventDefault();
  const q = queryEl.value.trim();
  if (!q) return;

  sendBtn.disabled = true;
  sendBtn.textContent = 'Tražim...';

  const card = document.createElement('div');
  card.className = 'card';
  card.innerHTML = `<div class="q">${esc(q)}</div><div class="meta">Pretraga i generisanje odgovora...</div>`;
  historyEl.prepend(card);

  try {
    const res = await fetch('./api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: q }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);

    const warnings = (data.warnings || []).map(w => `<div class="warn">⚠ ${esc(w)}</div>`).join('');
    const err = data.error ? `<div class="err">Greška: ${esc(data.error)}</div>` : '';
    const t = data.timings || {};
    const timing = `Pretraga: ${(t.retrieval_seconds || 0).toFixed(2)}s · Ukupno: ${(t.total_seconds || 0).toFixed(2)}s`;
    const srcs = (data.sources || []).map(s => `
      <div class="src-item">
        <div class="src-head">[${esc(s.citation)}] ${esc(s.path)}:${esc(s.line_start)}-${esc(s.line_end)} ${s.section ? '· ' + esc(s.section) : ''}</div>
        <div class="src-text">${esc(s.text)}</div>
      </div>`).join('');

    card.innerHTML = `
      <div class="q">${esc(q)}</div>
      <div class="ans">${esc(data.answer || '(nema odgovora)')}</div>
      ${warnings}${err}
      <div class="timing">${timing}</div>
      ${srcs ? `<details><summary>Izvori (${data.sources.length})</summary>${srcs}</details>` : ''}
      <div class="fb">
        <button type="button" class="up" data-r="up">👍 Korisno</button>
        <button type="button" class="down" data-r="down">👎 Netačno / fali info</button>
        <input type="text" placeholder="Opciona napomena (npr. tačna forma ili korak)...">
      </div>`;

    const fbBox = card.querySelector('.fb');
    const noteEl = fbBox.querySelector('input');
    fbBox.querySelectorAll('button').forEach(b => {
      b.addEventListener('click', async () => {
        const rating = b.dataset.r;
        const payload = {
          query: q,
          answer: data.answer || '',
          rating,
          note: noteEl.value.trim(),
          sources: (data.sources || []).map(s => ({
            citation: s.citation,
            path: s.path,
            line_start: s.line_start,
            line_end: s.line_end,
          })),
          model: appMeta.model || '',
          collection: appMeta.collection || '',
        };
        const r = await fetch('./api/feedback', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        if (r.ok) {
          fbBox.innerHTML = `<span class="fb-done">Sačuvano (${rating === 'up' ? '👍' : '👎'}). Hvala!</span>`;
        }
      });
    });
  } catch (err) {
    card.innerHTML = `<div class="q">${esc(q)}</div><div class="err">Greška: ${esc(err.message)}</div>`;
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = 'Pitaj';
  }
});
