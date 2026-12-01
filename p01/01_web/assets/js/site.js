/* ส่วนกลางของเว็บโครงการ: ตัวเปิด PDF และรายการเอกสารอ้างอิง
   เอกสารกำหนดใน window.SITE.docs = [{title, sub, href, type:'pdf'|'docx'|'md'}] */
{
  const S = window.SITE || { docs: [] };
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const small = () => window.matchMedia('(max-width:700px)').matches || /iPhone|iPad|Android/i.test(navigator.userAgent);
  const icon = {
    open: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M14 3h7v7M10 14 21 3M21 14v5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5"/></svg>',
    view: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>',
    dl: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v12m0 0 5-5m-5 5-5-5M4 21h16"/></svg>',
    x: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>'
  };
  const dlg = document.createElement('dialog');
  dlg.className = 'pdfv';
  dlg.setAttribute('aria-label', 'ดูเอกสาร');
  document.body.appendChild(dlg);
  const close = () => { dlg.close(); dlg.innerHTML = ''; };
  dlg.addEventListener('click', e => { if (e.target === dlg) close(); });
  dlg.addEventListener('close', () => { dlg.innerHTML = ''; });

  function openPdf(href, title) {
    if (small()) { window.open(href, '_blank', 'noopener'); return; }
    dlg.innerHTML = `<div class="bar"><b>${esc(title)}</b><a class="btn" href="${esc(href)}" target="_blank" rel="noopener">${icon.open}<span>เปิดแท็บใหม่</span></a><button class="btn" type="button" data-close>${icon.x}<span>ปิด</span></button></div><iframe src="${esc(href)}" title="${esc(title)}"></iframe>`;
    dlg.querySelector('[data-close]').onclick = close;
    dlg.showModal();
  }
  function docRow(d) {
    const ft = d.type === 'pdf' ? '<span class="ft">PDF</span>' : d.type === 'docx' ? '<span class="ft w">DOCX</span>' : '<span class="ft m">MD</span>';
    const acts = d.type === 'pdf'
      ? `<button class="btn" type="button" data-pdf="${esc(d.href)}" data-title="${esc(d.title)}">${icon.view}<span>เปิดดู</span></button><a class="btn" href="${esc(d.href)}" target="_blank" rel="noopener">${icon.open}<span>แท็บใหม่</span></a>`
      : `<a class="btn" href="${esc(d.href)}" ${d.type === 'md' ? 'target="_blank" rel="noopener"' : 'download'}>${d.type === 'md' ? icon.open : icon.dl}<span>${d.type === 'md' ? 'เปิด' : 'ดาวน์โหลด'}</span></a>`;
    return `<div class="doc">${ft}<div><b>${esc(d.title)}</b><small>${esc(d.sub || '')}</small></div><div class="acts">${acts}</div></div>`;
  }
  function openDrawer() {
    dlg.innerHTML = `<div class="bar"><b>เอกสารอ้างอิงของโครงการ</b><button class="btn" type="button" data-close>${icon.x}<span>ปิด</span></button></div><div class="drawer-list"><div class="docs">${S.docs.map(docRow).join('')}</div><p class="small" style="margin-top:12px">ไฟล์ PDF และ Word อยู่ในโฟลเดอร์โครงการ ถัดขึ้นไปหนึ่งชั้นจากโฟลเดอร์เว็บ</p></div>`;
    dlg.querySelector('[data-close]').onclick = close;
    dlg.showModal();
  }
  for (const el of document.querySelectorAll('[data-docs-list]')) el.innerHTML = S.docs.map(docRow).join('');
  document.addEventListener('click', e => {
    const p = e.target.closest('[data-pdf]');
    if (p) { e.preventDefault(); if (dlg.open) dlg.close(); openPdf(p.dataset.pdf, p.dataset.title || p.textContent.trim()); return; }
    if (e.target.closest('[data-open-docs]')) { e.preventDefault(); openDrawer(); }
  });
  window.SITE_UI = { openPdf, openDrawer };
}
