const statusEl = document.getElementById('status');
const formEl = document.getElementById('askForm');
const queryEl = document.getElementById('query');
const sendBtn = document.getElementById('sendBtn');
const historyEl = document.getElementById('history');
const lookupPanel = document.getElementById('lookupPanel');
const lookupForm = document.getElementById('lookupForm');
const lookupInput = document.getElementById('lookupInput');
const lookupResults = document.getElementById('lookupResults');
const verWrap = document.getElementById('verWrap');
const verSelect = document.getElementById('verSelect');
const newChatBtn = document.getElementById('newChatBtn');
let appMeta = {};

function makeThreadId() {
  return 'thr_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 8);
}

let threadId = sessionStorage.getItem('apollo_thread_id');
if (!threadId) {
  threadId = makeThreadId();
  sessionStorage.setItem('apollo_thread_id', threadId);
}

if (newChatBtn) {
  newChatBtn.addEventListener('click', async () => {
    const oldId = threadId;
    threadId = makeThreadId();
    sessionStorage.setItem('apollo_thread_id', threadId);
    historyEl.innerHTML = '';
    queryEl.value = '';
    queryEl.focus();
    try {
      await fetch('./api/thread/clear', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ thread_id: oldId }),
      });
    } catch (_) {
      // ignore network error on reset
    }
  });
}

fetch('./api/health')
  .then(r => r.json())
  .then(d => {
    appMeta = d;
    const eng = d.engine ? ` · ${d.engine}` : '';
    statusEl.textContent = `${d.model} · ${d.collection} · ${d.ranker}${eng}`;
    if (d.lookup_available) lookupPanel.hidden = false;
    if (Array.isArray(d.versions) && d.versions.length && verSelect && verWrap) {
      d.versions.forEach(v => {
        const opt = document.createElement('option');
        opt.value = v.ver;
        opt.textContent = `${v.ver} (${v.forms} formi)`;
        verSelect.appendChild(opt);
      });
      verWrap.hidden = false;
    }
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
    const selectedVer = verSelect ? verSelect.value : '';
    const askPayload = { query: q, thread_id: threadId };
    if (selectedVer) askPayload.ver = selectedVer;
    const res = await fetch('./api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(askPayload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);

    const warnings = (data.warnings || []).map(w => `<div class="warn">⚠ ${esc(w)}</div>`).join('');
    const err = data.error ? `<div class="err">Greška: ${esc(data.error)}</div>` : '';
    const t = data.timings || {};
    const traceInfo = data.engine === 'langgraph'
      ? ` · langgraph (${data.llm_calls || 1} LLM${data.retries ? ', retry=' + data.retries : ''}${data.route ? ', ' + data.route : ''})`
      : '';
    const timing = `Pretraga: ${(t.retrieval_seconds || 0).toFixed(2)}s · Ukupno: ${(t.total_seconds || 0).toFixed(2)}s${traceInfo}`;
    const rewrittenNote = (data.standalone_query && data.standalone_query !== q)
      ? `<div class="meta">Kontekstualni upit: ${esc(data.standalone_query)}</div>`
      : '';
    const srcs = (data.sources || []).map(s => `
      <div class="src-item">
        <div class="src-head">[${esc(s.citation)}] ${esc(s.path)}:${esc(s.line_start)}-${esc(s.line_end)} ${s.section ? '· ' + esc(s.section) : ''}</div>
        <div class="src-text">${esc(s.text)}</div>
      </div>`).join('');

    card.innerHTML = `
      <div class="q">${esc(q)}</div>
      ${rewrittenNote}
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

lookupForm.addEventListener('submit', async e => {
  e.preventDefault();
  const q = lookupInput.value.trim();
  if (!q) return;
  lookupResults.innerHTML = '<div class="meta">Pretraga SQLite baze...</div>';
  try {
    const selectedVer = verSelect ? verSelect.value : '';
    const verParam = selectedVer ? '&ver=' + encodeURIComponent(selectedVer) : '';
    const res = await fetch('./api/lookup?q=' + encodeURIComponent(q) + verParam);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    const parts = [];
    if (data.forms && data.forms.length) {
      parts.push(`<div class="lookup-group"><h3>G5 Forme (${data.forms.length})</h3>` +
        data.forms.map(f => `<div class="lookup-row"><code>${esc(f.form)}</code> — <strong>${esc(f.title_ser || f.title_en || '')}</strong> (${esc(f.form_type)}) · blokovi: <code>${esc(f.block_schemas || '—')}</code> · tabele: <code>${esc(f.tables_used || '—')}</code></div>`).join('') +
        '</div>');
    }
    if (data.tables && data.tables.length) {
      parts.push(`<div class="lookup-group"><h3>Tabele / Pogledi (${data.tables.length})</h3>` +
        data.tables.map(t => {
          const cols = (t.columns || []).map(c => `<code>${esc(c.column_name)}</code>${c.is_pk ? ' [PK]' : ''} ${esc(c.data_type)}${c.dsc_ser ? ' — ' + esc(c.dsc_ser) : ''}`).join('<br>');
          return `<details class="lookup-row"><summary><code>${esc(t.name)}</code> (${esc(t.object_type)}, ${esc(t.scopes)}) — <strong>${esc(t.dsc_ser || t.dsc_en || '')}</strong> · PK: <code>${esc(t.pk_cols || '—')}</code> (${esc(t.column_count)} kol.)</summary><div class="sql-pre">${cols || '(nema kolona)'}</div></details>`;
        }).join('') +
        '</div>');
    }
    if (data.doc_types && data.doc_types.length) {
      parts.push(`<div class="lookup-group"><h3>Tipovi dokumenata CDC001 (${data.doc_types.length})</h3>` +
        data.doc_types.map(d => {
          const modes = (d.modes || []).map(m => `${esc(m.docmode)}${m.genproc ? ' → ' + esc(m.genproc) : ''}${m.doc_c ? ' (storno: ' + esc(m.doc_c) + ')' : ''}`).join(', ');
          const f2 = (d.fdc002 || []).map(r => `POSFIN=${r.posfin} ${esc(r.side)} LACC=${esc(r.lacc || '(zaliha)')} CURR=${esc(r.stamcurr || '')}${r.stif && r.stif !== '1' ? ' [STIF: ' + esc(r.stif) + ']' : ''}`).join('\n');
          const f2Html = f2 ? `<details><summary>FDC002 šema knjiženja (${d.fdc002.length} stavki)</summary><pre class="sql-pre">${f2}</pre></details>` : '';
          return `<div class="lookup-row"><code>${esc(d.doc)}</code> — <strong>${esc(d.dsc)}</strong> (tip=${esc(d.doctyp)}, nalog=${esc(d.fjrn || '—')})${modes ? ' · procesi: ' + modes : ''}${f2Html}</div>`;
        }).join('') +
        '</div>');
    }
    if (data.messages && data.messages.length) {
      parts.push(`<div class="lookup-group"><h3>Poruke i greške SLC004 (${data.messages.length})</h3>` +
        data.messages.map(m => `<div class="lookup-row"><code>${esc(m.tp)}:${esc(m.mess)}</code> [${esc(m.lang)}/${esc(m.ver)}] — <strong>${esc(m.dsc)}</strong>${m.used_in && m.used_in.length ? ' · koristi: <code>' + esc(m.used_in.join(', ')) + '</code>' : ''}</div>`).join('') +
        '</div>');
    }
    if (data.menus && data.menus.length) {
      parts.push(`<div class="lookup-group"><h3>Meniji (${data.menus.length})</h3>` +
        data.menus.map(m => `<div class="lookup-row"><code>${esc(m.form)}</code> · <code>${esc(m.menu)}</code> (ver=${esc(m.ver)}, c1=${esc(m.code1)}, c2=${esc(m.code2)}): ${esc(m.path)} → <strong>${esc(m.title)}</strong>${m.roles ? ' · role: <code>' + esc(m.roles) + '</code>' : ''}</div>`).join('') +
        '</div>');
    }
    if (data.fields && data.fields.length) {
      parts.push(`<div class="lookup-group"><h3>SLC001 polja (${data.fields.length})</h3>` +
        data.fields.map(f => `<div class="lookup-row"><code>${esc(f.frm)}.${esc(f.field)}</code> "${esc(f.value || f.ttip || '')}" ${f.item_type ? `(${esc(f.item_type)})` : ''} ${f.lov1 ? `lov=<code>${esc(f.lov1)}</code>` : ''} [ver=${esc(f.ver)}, ${esc(f.code1)}/${esc(f.code2)}]</div>`).join('') +
        '</div>');
    }
    if (data.lovs && data.lovs.length) {
      parts.push(`<div class="lookup-group"><h3>LOV definicije (${data.lovs.length})</h3>` +
        data.lovs.map(l => `<details class="lookup-row"><summary><code>${esc(l.lovid)}</code> → <code>${esc(l.queryid || '—')}</code> (${esc(l.tables_used || '—')})</summary><pre class="sql-pre">${esc(l.querytext || '')}\n\nKolone: ${esc(l.columns_json)}\nBindovi: ${esc(l.binds_json)}</pre></details>`).join('') +
        '</div>');
    }
    if (data.functions && data.functions.length) {
      parts.push(`<div class="lookup-group"><h3>PL/pgSQL funkcije (${data.functions.length})</h3>` +
        data.functions.map(fn => `<details class="lookup-row"><summary><code>${esc(fn.schema)}.${esc(fn.name)}</code> (${esc(fn.path)})${fn.tables_used ? ' · tabele: <code>' + esc(fn.tables_used) + '</code>' : ''}</summary><pre class="sql-pre">${esc(fn.sql)}</pre></details>`).join('') +
        '</div>');
    }
    lookupResults.innerHTML = parts.length ? parts.join('') : '<div class="meta">Nema rezultata u sw3_lookup.sqlite.</div>';
  } catch (err) {
    lookupResults.innerHTML = `<div class="err">Greška: ${esc(err.message)}</div>`;
  }
});
