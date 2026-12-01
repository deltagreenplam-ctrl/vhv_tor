/* ตัวแสดงและแก้ไข TOR แบบหน้ากระดาษ Word
   ต้องมี window.TOR = {ppr, rpr, opaque, sect, page, docx(base64)} จาก tor-data.js และ JSZip
   ส่งออก: แทนเนื้อหา word/document.xml ในไฟล์ต้นฉบับ จึงคงหัวกระดาษ เลขหน้า สไตล์ และฟอนต์เดิม */
{
  const T = window.TOR;
  const KEY = 'vhv-tor-draft:' + (document.body.dataset.project || 'p');
  const $ = s => document.querySelector(s);
  const root = $('#doc'), src = $('#src');
  const TW = 15; // twip -> css px (1440 twip = 96px)
  const P = { w: T.page.w / TW, h: T.page.h / TW, t: T.page.top / TW, b: T.page.bottom / TW, l: T.page.left / TW, r: T.page.right / TW };
  let mode = window.matchMedia('(max-width:820px)').matches ? 'fit' : 'paper';
  let editing = false, dirty = false, hist = [], fut = [], timer = null;
  const status = $('#tstatus');
  if (T.defaults && T.defaults.spacing_pt) root.style.letterSpacing = T.defaults.spacing_pt + 'pt';

  // ---------- pages ----------
  function blocks() { return [...root.querySelectorAll('p[data-p], p, .opaque')].filter((el, i, a) => a.indexOf(el) === i && !el.closest('.pno')); }
  function newPage(n) {
    const pg = document.createElement('div');
    pg.className = 'page';
    pg.innerHTML = `<div class="pno" contenteditable="false">${n > 1 ? '- ' + n + ' -' : ''}</div><div class="pbody"></div>`;
    root.appendChild(pg);
    return pg.lastChild;
  }
  function normalize() {
    // ทุกอย่างที่ผู้ใช้พิมพ์นอก <p> ให้ห่อเป็น <p>
    for (const body of root.querySelectorAll('.pbody')) {
      for (const n of [...body.childNodes]) {
        if (n.nodeType === 3 && n.textContent.trim()) { const p = document.createElement('p'); n.replaceWith(p); p.appendChild(n); }
        else if (n.nodeType === 1 && !n.matches('p,.opaque')) {
          const p = document.createElement('p');
          if (n.matches('div')) { while (n.firstChild) p.appendChild(n.firstChild); n.replaceWith(p); }
          else { n.replaceWith(p); p.appendChild(n); }
        }
      }
    }
    let last = null;
    for (const p of root.querySelectorAll('p')) {
      if (!p.dataset.p) { const ref = last || p.nextElementSibling; p.dataset.p = ref ? ref.dataset.p : 3; p.dataset.r0 = ref ? ref.dataset.r0 : 1; if (ref) p.setAttribute('style', ref.getAttribute('style') || ''); }
      last = p;
    }
  }
  function saveSel() {
    const s = getSelection();
    if (!s.rangeCount || !root.contains(s.anchorNode)) return null;
    return [s.anchorNode, s.anchorOffset, s.focusNode, s.focusOffset];
  }
  function restoreSel(v) {
    if (!v || !v[0].isConnected || !v[2].isConnected) return;
    try { getSelection().setBaseAndExtent(v[0], v[1], v[2], v[3]); } catch (e) { }
  }
  function layout() {
    const sel = saveSel();
    normalize();
    const list = blocks();
    root.querySelectorAll('.page').forEach(p => p.remove());
    root.classList.toggle('fit', mode === 'fit');
    root.style.zoom = '';
    if (mode === 'fit') {
      const b = newPage(1);
      list.forEach(x => b.appendChild(x));
    } else {
      root.style.setProperty('--pw', P.w + 'px'); root.style.setProperty('--ph', P.h + 'px');
      root.style.setProperty('--pt', P.t + 'px'); root.style.setProperty('--pb', P.b + 'px');
      root.style.setProperty('--pl', P.l + 'px'); root.style.setProperty('--pr', P.r + 'px');
      let n = 1, body = newPage(n);
      const limit = P.h - P.t - P.b;
      for (const el of list) {
        body.appendChild(el);
        if (body.scrollHeight > limit + 1 && body.children.length > 1) {
          const move = [el];
          const prev = el.previousElementSibling;
          if (prev && prev.dataset.keep && body.children.length > 2) move.unshift(prev);
          body = newPage(++n);
          move.forEach(m => body.appendChild(m));
        }
      }
      fitZoom();
    }
    $('#tpages').textContent = root.querySelectorAll('.page').length;
    restoreSel(sel);
  }
  function fitZoom() {
    if (mode !== 'paper') return;
    const avail = root.parentElement.clientWidth - 8;
    const z = Math.min(1, avail / (P.w + 2));
    root.style.zoom = z < 1 ? z.toFixed(3) : '';
  }
  addEventListener('resize', () => { clearTimeout(window.__rz); window.__rz = setTimeout(fitZoom, 150); });

  // ---------- editing ----------
  function setEdit(on) {
    editing = on;
    root.contentEditable = on ? 'true' : 'false';
    root.classList.toggle('editing', on);
    $('#bEdit').setAttribute('aria-pressed', on);
    $('#bEdit span').textContent = on ? 'กำลังแก้ไข' : 'เปิดแก้ไข';
    if (on) root.focus({ preventScroll: true });
  }
  function snap() { hist.push(root.innerHTML); if (hist.length > 60) hist.shift(); fut = []; }
  function changed() {
    dirty = true;
    clearTimeout(timer);
    timer = setTimeout(() => { if (mode === 'paper') layout(); saveDraft(); refreshSide(); }, 700);
  }
  function cmd(name, val) {
    if (!editing) setEdit(true);
    const s = getSelection();
    if (!s.rangeCount || s.isCollapsed || !root.contains(s.anchorNode)) { flash('เลือกข้อความก่อน แล้วกดปุ่มนี้'); return; }
    snap();
    document.execCommand('styleWithCSS', false, true);
    document.execCommand(name, false, val);
    changed();
  }
  function undo() { if (!hist.length) return; fut.push(root.innerHTML); root.innerHTML = hist.pop(); layout(); changed(); }
  function redo() { if (!fut.length) return; hist.push(root.innerHTML); root.innerHTML = fut.pop(); layout(); changed(); }
  root.addEventListener('beforeinput', e => {
    if (e.inputType === 'historyUndo') { e.preventDefault(); undo(); return; }
    if (e.inputType === 'historyRedo') { e.preventDefault(); redo(); return; }
    if (!e.inputType.startsWith('format')) { if (!root.__typing) { snap(); root.__typing = true; setTimeout(() => root.__typing = false, 1200); } }
  });
  root.addEventListener('input', changed);
  root.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); e.shiftKey ? redo() : undo(); }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'y') { e.preventDefault(); redo(); }
  });
  root.addEventListener('paste', e => {
    e.preventDefault();
    const t = (e.clipboardData || window.clipboardData).getData('text/plain');
    snap();
    document.execCommand('insertText', false, t);
  });

  // ---------- draft ----------
  function body() { return blocks().map(b => b.outerHTML).join(''); }
  function saveDraft() {
    try { localStorage.setItem(KEY, JSON.stringify({ t: Date.now(), h: body() })); setStatus('บันทึกร่างในเบราว์เซอร์นี้แล้ว ' + new Date().toLocaleTimeString('th-TH', { hour: '2-digit', minute: '2-digit' })); } catch (e) { setStatus('เบราว์เซอร์นี้บันทึกร่างไม่ได้ ส่งออก Word เพื่อเก็บงาน'); }
  }
  function loadDraft() { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }
  function setStatus(s) { status.textContent = s; }
  function flash(s) { const f = $('#tflash'); f.textContent = s; f.hidden = false; clearTimeout(f.__t); f.__t = setTimeout(() => f.hidden = true, 2600); }
  function useHtml(h) { root.querySelectorAll('.page').forEach(p => p.remove()); const b = newPage(1); b.innerHTML = h; layout(); refreshSide(); }

  // ---------- side: index, highlights, search ----------
  const isYellow = c => { const m = c.match(/\d+/g); return m && +m[0] > 200 && +m[1] > 200 && +m[2] < 160 && (m[3] === undefined || +m[3] > 0); };
  function bgOf(n) { for (let e = n.parentElement; e && e !== root; e = e.parentElement) { const c = e.style.backgroundColor; if (c && c !== 'transparent' && !/rgba\([^)]*,\s*0\)$/.test(c)) return c; if (e.tagName === 'P') break; } return ''; }
  function refreshSide() {
    const toc = [], marks = [];
    blocks().forEach((p, i) => {
      if (!p.id) p.id = 'tp' + i;
      const tx = p.textContent.trim();
      const first = p.querySelector('span');
      const bold = first && (first.style.fontWeight === '700' || first.style.fontWeight === 'bold');
      const m = tx.match(/^(\d+(?:\.\d+)*)\.?\s/);
      if (m && (bold || m[1].split('.').length >= 2) && m[1].split('.').length <= 3 && tx.length < 120) toc.push([p.id, tx, m[1].split('.').length]);
      const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
      let n, buf = '';
      while ((n = w.nextNode())) { if (isYellow(bgOf(n))) buf += n.textContent; else if (buf) { marks.push([p.id, buf]); buf = ''; } }
      if (buf) marks.push([p.id, buf]);
    });
    const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
    $('#ttoc').innerHTML = toc.map(([id, t, l]) => `<a href="#${id}" class="${l > 1 ? 'sub' : ''}">${esc(t.length > 60 ? t.slice(0, 58) + '…' : t)}</a>`).join('');
    $('#tmarks').innerHTML = marks.length ? marks.map(([id, t]) => `<a href="#${id}" class="mark-item">${esc(t.length > 80 ? t.slice(0, 78) + '…' : t)}</a>`).join('') : '<p class="small">ยังไม่มีข้อความที่เน้นสี เลือกข้อความแล้วกด "เน้นสีเหลือง"</p>';
    $('#tmarkn').textContent = marks.length;
  }
  $('#tsearch').addEventListener('input', e => {
    const q = e.target.value.trim(), out = $('#tresults');
    if (q.length < 2) { out.innerHTML = ''; return; }
    const hits = blocks().filter(p => p.textContent.includes(q)).slice(0, 30);
    out.innerHTML = hits.length ? hits.map(p => { const t = p.textContent, i = t.indexOf(q); const s = t.slice(Math.max(0, i - 30), i + q.length + 40).replace(/[&<>]/g, ''); return `<a href="#${p.id}">…${s.replace(q, '<mark>' + q + '</mark>')}…</a>`; }).join('') : '<p class="small">ไม่พบ</p>';
  });
  document.querySelector('.tside').addEventListener('click', e => {
    const a = e.target.closest('a[href^="#tp"]'); if (!a) return;
    e.preventDefault(); const t = document.getElementById(a.getAttribute('href').slice(1));
    if (t) { t.scrollIntoView({ block: 'center' }); t.classList.add('ping'); setTimeout(() => t.classList.remove('ping'), 1400); }
    if (window.matchMedia('(max-width:1100px)').matches) $('#tside').removeAttribute('open');
  });

  // ---------- export to Word ----------
  const xesc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  function props(textNode, p) {
    let el = textNode.parentElement, base = null, u = false, hl = false;
    for (let e = el; e && e !== p.parentElement; e = e.parentElement) {
      if (base === null && e.dataset && e.dataset.r !== undefined) base = +e.dataset.r;
      const st = e.style;
      if (st && (st.textDecoration || st.textDecorationLine || '').includes('underline') || e.tagName === 'U') u = true;
      if (!hl && st && st.backgroundColor && isYellow(st.backgroundColor)) hl = true;
      if (e === p) break;
    }
    if (base === null) base = +(p.dataset.r0 || 0);
    const cs = getComputedStyle(el);
    return { base, b: parseInt(cs.fontWeight, 10) >= 600, i: cs.fontStyle === 'italic', u, hl };
  }
  function rpr(pr, withHl) {
    const d = T.rpr[pr.base] || T.rpr[0];
    let f = d.rFonts;
    if (!pr.b && d.b) f = f.replace(/ Bold"/g, '"');
    let x = f;
    if (pr.b) x += '<w:b/><w:bCs/>';
    if (pr.i) x += '<w:i/><w:iCs/>';
    if (d.color) x += `<w:color w:val="${d.color}"/>`;
    x += `<w:sz w:val="${d.sz}"/><w:szCs w:val="${d.szCs}"/>`;
    if (pr.hl && withHl) x += '<w:highlight w:val="yellow"/>';
    if (pr.u) x += '<w:u w:val="single"/>';
    if (d.cs) x += '<w:cs/>';
    x += d.lang;
    return `<w:rPr>${x}</w:rPr>`;
  }
  function paraXml(p, withHl) {
    const ppr = T.ppr[+p.dataset.p] !== undefined ? T.ppr[+p.dataset.p] : T.ppr[3] || '';
    const runs = [];
    const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    let n;
    while ((n = w.nextNode())) {
      if (n.nodeType === 1) { if (n.tagName === 'BR' && n.nextSibling) runs.push({ br: true }); continue; }
      const t = n.textContent.replace(/ /g, ' ').replace(/[​﻿]/g, '');
      if (!t) continue;
      const pr = props(n, p), k = JSON.stringify(pr);
      const last = runs[runs.length - 1];
      if (last && last.k === k) last.t += t; else runs.push({ k, pr, t });
    }
    const rx = runs.map(r => r.br ? '<w:r><w:br/></w:r>' : `<w:r>${rpr(r.pr, withHl)}<w:t xml:space="preserve">${xesc(r.t)}</w:t></w:r>`).join('');
    return `<w:p>${ppr}${rx}</w:p>`;
  }
  async function exportDocx() {
    const withHl = $('#tkeephl').checked;
    flash('กำลังสร้างไฟล์ Word…');
    const zip = await JSZip.loadAsync(T.docx, { base64: true });
    const xml = await zip.file('word/document.xml').async('string');
    const parts = blocks().map(b => b.classList.contains('opaque') ? (T.opaque[+b.dataset.o] || '') : paraXml(b, withHl)).join('');
    const a = xml.indexOf('<w:body>') + 8, z = xml.indexOf('</w:body>');
    zip.file('word/document.xml', xml.slice(0, a) + parts + T.sect + xml.slice(z));
    const blob = await zip.generateAsync({ type: 'blob', mimeType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', compression: 'DEFLATE' });
    const d = new Date(), ds = `${d.getFullYear() + 543}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    const url = URL.createObjectURL(blob), link = document.createElement('a');
    link.href = url; link.download = `${document.body.dataset.torname || 'TOR'}_แก้ไข_${ds}.docx`;
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    flash('ส่งออกไฟล์ Word แล้ว ดูในโฟลเดอร์ดาวน์โหลด');
  }

  // ---------- toolbar ----------
  const on = (id, f) => $(id).addEventListener('click', f);
  on('#bEdit', () => setEdit(!editing));
  on('#bHl', () => cmd('hiliteColor', '#ffff00'));
  on('#bUnhl', () => cmd('hiliteColor', 'transparent'));
  on('#bBold', () => cmd('bold'));
  on('#bUndo', undo); on('#bRedo', redo);
  on('#bExport', () => exportDocx().catch(err => flash('ส่งออกไม่สำเร็จ: ' + err.message)));
  on('#bPrint', () => { const m = mode; if (m !== 'paper') { mode = 'paper'; layout(); } root.style.zoom = ''; window.print(); if (m !== 'paper') { mode = m; layout(); } else fitZoom(); });
  on('#bReset', () => { $('#confirm').hidden = false; });
  on('#cNo', () => { $('#confirm').hidden = true; });
  on('#cYes', () => { $('#confirm').hidden = true; try { localStorage.removeItem(KEY); } catch (e) { } hist = []; useHtml(src.innerHTML); setStatus('กลับไปใช้ต้นฉบับแล้ว'); });
  for (const b of document.querySelectorAll('[data-mode]')) b.addEventListener('click', () => {
    mode = b.dataset.mode; document.querySelectorAll('[data-mode]').forEach(x => x.setAttribute('aria-pressed', x === b)); layout();
  });
  document.querySelectorAll('[data-mode]').forEach(x => x.setAttribute('aria-pressed', x.dataset.mode === mode));
  // keep selection when pressing toolbar buttons
  document.querySelector('.ttools').addEventListener('mousedown', e => { if (e.target.closest('button[data-keepsel]')) e.preventDefault(); });
  addEventListener('beforeunload', e => { if (dirty) saveDraft(); });

  // ---------- start ----------
  if (window.matchMedia('(max-width:1100px)').matches) $('#tside').removeAttribute('open');
  const draft = loadDraft();
  const start = () => { useHtml(src.innerHTML); setStatus('ต้นฉบับ'); };
  if (draft && draft.h) {
    const when = new Date(draft.t).toLocaleString('th-TH', { dateStyle: 'medium', timeStyle: 'short' });
    $('#draftbar').hidden = false;
    $('#draftwhen').textContent = when;
    on('#dUse', () => { $('#draftbar').hidden = true; useHtml(draft.h); setStatus('ฉบับร่างจาก ' + when); });
    on('#dSkip', () => { $('#draftbar').hidden = true; });
    start();
  } else start();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => layout());
}
