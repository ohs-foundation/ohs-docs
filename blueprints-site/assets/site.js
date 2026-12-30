/* OHS Blueprints site: status/tag/search filtering, overlays, code copy, and diagram zoom. */
(() => {
  const DATA = JSON.parse(document.getElementById('blueprints-data').textContent);
  const BPS = DATA.blueprints;
  const STATUS = Object.fromEntries(DATA.statuses.map(s => [s.id, s]));
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  /* ---------- filtering & search ---------- */
  const grid = document.getElementById('cards');
  const searchInput = document.getElementById('bp-search');
  const clearBtn = document.getElementById('tag-clear');
  const empty = document.createElement('div');
  empty.className = 'empty';

  let activeStatus = 'all';
  let activeTag = '';
  let searchQuery = '';

  function applyFilters() {
    let shown = 0;
    const q = searchQuery.trim().toLowerCase();
    grid.querySelectorAll('.card').forEach(c => {
      const okStatus = activeStatus === 'all' || c.dataset.status === activeStatus;
      const tags = (c.dataset.tags || '').split('|').filter(Boolean);
      const okTag = !activeTag || tags.includes(activeTag);
      const okQuery = !q || (c.dataset.search || '').includes(q);
      const on = okStatus && okTag && okQuery;
      c.style.display = on ? '' : 'none';
      shown += on ? 1 : 0;
    });
    if (clearBtn) clearBtn.hidden = !activeTag;
    if (!shown) {
      const reason = activeTag
        ? `tagged with "${esc(activeTag)}"`
        : activeStatus !== 'all'
          ? `in status "${esc(STATUS[activeStatus]?.label || activeStatus)}"`
          : 'matching your search';
      empty.innerHTML = `<b>No blueprints found ${reason}.</b><br/>Try clearing a filter or proposing a new blueprint on GitHub.`;
      grid.appendChild(empty);
    } else {
      empty.remove();
    }
  }

  document.querySelectorAll('.chip').forEach(ch => ch.addEventListener('click', () => {
    document.querySelectorAll('.chip').forEach(c => c.classList.toggle('active', c === ch));
    activeStatus = ch.dataset.f;
    applyFilters();
  }));

  document.querySelectorAll('.tag-chip').forEach(tc => tc.addEventListener('click', () => {
    const tag = tc.dataset.tag;
    activeTag = activeTag === tag ? '' : tag;
    document.querySelectorAll('.tag-chip').forEach(x => x.classList.toggle('active', x.dataset.tag === activeTag));
    applyFilters();
  }));

  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      activeTag = '';
      document.querySelectorAll('.tag-chip').forEach(x => x.classList.remove('active'));
      applyFilters();
    });
  }

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      searchQuery = searchInput.value;
      applyFilters();
    });
  }

  document.querySelectorAll('.step[data-jump]').forEach(st => st.addEventListener('click', () => {
    const btn = document.querySelector(`.chip[data-f="${st.dataset.jump}"]`);
    if (btn) btn.click();
  }));

  /* ---------- diagram lightbox ---------- */
  const lb = document.getElementById('lightbox');
  const lbImg = document.getElementById('lb-img');
  const lbCap = document.getElementById('lb-cap');

  function openLightbox(src, cap) {
    if (!lb || !lbImg) return;
    lbImg.src = src;
    lbImg.alt = cap || 'Architecture diagram';
    if (lbCap) lbCap.textContent = cap || 'Architecture diagram';
    lb.classList.add('open');
  }

  function closeLightbox() {
    if (!lb) return;
    lb.classList.remove('open');
    if (lbImg) lbImg.src = '';
  }

  if (lb) {
    lb.addEventListener('click', ev => {
      if (ev.target.closest('[data-lb-close]')) closeLightbox();
    });
  }

  /* ---------- blueprint overlay ---------- */
  const ov = document.getElementById('overlay');
  const panel = document.getElementById('panel');
  let lastFocus = null;

  function open(slug) {
    const bp = BPS.find(x => x.slug === slug);
    if (!bp) return close(true);
    lastFocus = document.activeElement;
    const inv = bp.involve || {};
    const impl = bp.implementers || [];
    const isPilot = bp.status === 'pilot';
    const implHtml = impl.length
      ? `<div class="panel-impl${isPilot ? ' is-pilot' : ''}">
           <span class="impl-lbl">${isPilot ? 'Developed &amp; piloted by' : 'Implemented in the field by'}</span>
           <div class="impl-pills">
             ${impl.map(g => `<span class="group-pill">${esc(g)}</span>`).join('')}
             ${bp.project ? `<span class="project-pill">${esc(bp.project)}</span>` : ''}
             ${bp.implementers_status ? `<span class="tbc-pill">${esc(bp.implementers_status)}</span>` : ''}
           </div>
           ${bp.deployment_context ? `<span class="panel-impl-ctx">${esc(bp.deployment_context)}</span>` : ''}
         </div>`
      : '';

    const sysHtml = (bp.systems || []).length
      ? `<div class="panel-sys"><span class="tag-bar-lbl">Target systems</span>${bp.systems.map(s => `<span class="sys-pill">${esc(s)}</span>`).join('')}</div>`
      : '';

    panel.innerHTML = `
      <div class="panel-hero" style="${esc(bp.style || '')}">
        <div class="panel-top">
          <div class="panel-badges">
            <span class="stage st-${esc(bp.status)}">${esc(STATUS[bp.status].label)}</span>
            <span class="bp-id">${esc(bp.id)} · ${esc(bp.category)}</span>
          </div>
          <button class="x" data-close aria-label="Close">×</button>
        </div>
        <h2 id="ov-title">${esc(bp.title)}</h2>
        <p class="panel-question">${esc(bp.question)}</p>
        <p class="panel-sum">${esc(bp.summary)}</p>
        ${implHtml}
        ${sysHtml}
        ${bp.byline ? `<div class="byline">${esc(bp.byline)}</div>` : ''}
      </div>
      <div class="panel-body">
        <div class="linkbar">${(bp.links || []).map(l => {
          const isHash = String(l.url || '').startsWith('#');
          return `<a class="pill pill-sm ${l.primary ? 'pill-cream' : 'pill-ghost'}" href="${esc(l.url)}"${isHash ? '' : ' target="_blank" rel="noopener"'}>${esc(l.label)}${isHash ? ' →' : ' ↗'}</a>`;
        }).join('')}</div>
        ${document.getElementById('body-' + slug).innerHTML}
        <div class="cta-block">
          <div><h3>${esc(inv.title || 'Implemented this pattern or seeing a gap?')}</h3><p>${esc(inv.text || 'Tag your organization, share field metrics, or propose refinements via GitHub or Discord.')}</p></div>
          <div style="display:flex;gap:10px;flex-wrap:wrap"><a class="pill pill-sm pill-cream" href="https://discord.gg/sfgUU7AHZT" target="_blank" rel="noopener">Join Discord</a><a class="pill pill-sm pill-ghost" href="https://github.com/ohs-foundation" target="_blank" rel="noopener">OHS on GitHub</a></div>
        </div>
      </div>`;

    ov.classList.add('open');
    document.body.style.overflow = 'hidden';
    requestAnimationFrame(() => {
      ov.classList.add('show');
      panel.scrollTop = 0;
      panel.querySelector('.x').focus();
    });
    document.title = `${bp.title} — OHS Blueprints`;
  }

  function close(silent) {
    closeLightbox();
    ov.classList.remove('show');
    document.body.style.overflow = '';
    document.title = 'OHS Blueprints — Open Health Stack Software Foundation';
    setTimeout(() => ov.classList.remove('open'), 260);
    if (!silent && location.hash.startsWith('#/')) {
      history.pushState('', document.title, location.pathname + location.search);
    }
    if (lastFocus) lastFocus.focus();
  }

  ov.addEventListener('click', ev => {
    if (ev.target.closest('[data-close]')) {
      close();
      return;
    }
    const zoomBtn = ev.target.closest('[data-zoom-img]');
    if (zoomBtn) {
      openLightbox(zoomBtn.dataset.zoomImg, zoomBtn.dataset.zoomCap);
      return;
    }
    const copyBtn = ev.target.closest('[data-copy]');
    if (copyBtn) {
      const pre = copyBtn.closest('.code-block')?.querySelector('pre code');
      if (pre && navigator.clipboard) {
        navigator.clipboard.writeText(pre.textContent).then(() => {
          copyBtn.textContent = 'Copied';
          setTimeout(() => { copyBtn.textContent = 'Copy'; }, 1500);
        });
      }
    }
  });

  document.addEventListener('keydown', ev => {
    if (ev.key !== 'Escape') return;
    if (lb && lb.classList.contains('open')) closeLightbox();
    else if (ov.classList.contains('open')) close();
  });

  const route = () => {
    const h = location.hash;
    if (h.startsWith('#/')) open(decodeURIComponent(h.slice(2)));
    else if (ov.classList.contains('open')) close(true);
  };
  window.addEventListener('hashchange', route);

  route();
})();
