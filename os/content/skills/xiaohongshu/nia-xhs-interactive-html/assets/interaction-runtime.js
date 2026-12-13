/* Optional interaction layer. No topic, layout, font or palette is imposed. */
(() => {
  function init(root) {
    if (root.dataset.niaReady) return;
    root.dataset.niaReady = 'true';
    const pages = [...root.querySelectorAll('[data-nia-page]')];
    let current = 0, touch = null, opener = null;
    const byId = id => [...root.querySelectorAll('[id]')].find(e => e.id === id);
    const count = root.querySelector('[data-nia-count]');
    const status = root.querySelector('[data-nia-status]');
    function go(index, focus = false, writeUrl = true) {
      if (!pages.length) return;
      current = Math.max(0, Math.min(pages.length - 1, index));
      pages.forEach((p, i) => { p.hidden = i !== current; });
      root.querySelectorAll('[data-nia-go]').forEach(b => {
        const active = pages[current].id === b.dataset.niaGo;
        if (active) b.setAttribute('aria-current', 'page');
        else b.removeAttribute('aria-current');
      });
      root.querySelectorAll('[data-nia-prev]').forEach(b => { b.disabled = current === 0; });
      root.querySelectorAll('[data-nia-next]').forEach(b => { b.disabled = current === pages.length - 1; });
      if (count) count.textContent = `${current + 1} / ${pages.length}`;
      if (writeUrl && root.hasAttribute('data-nia-url') && pages[current].id) {
        try { history.replaceState(null, '', '#' + encodeURIComponent(pages[current].id)); } catch {}
      }
      window.scrollTo(0, 0);
      if (focus) {
        const h = pages[current].querySelector('h1,h2,h3') || pages[current];
        h.tabIndex = -1;
        h.focus({ preventScroll: true });
      }
    }
    function show(group, key) {
      const panes = [...group.querySelectorAll('[data-nia-panel]')];
      if (!panes.some(p => p.dataset.niaPanel === key)) return;
      panes.forEach(p => { p.hidden = p.dataset.niaPanel !== key; });
      group.querySelectorAll('[data-nia-show]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.niaShow === key)));
    }
    root.querySelectorAll('[data-nia-compare]').forEach(g => {
      const b = g.querySelector('[data-nia-show][aria-pressed="true"]') || g.querySelector('[data-nia-show]');
      if (b) show(g, b.dataset.niaShow);
    });
    root.querySelectorAll('dialog').forEach(d => d.addEventListener('close', () => {
      if (opener && opener.isConnected && opener.getClientRects().length) opener.focus({ preventScroll: true });
      opener = null;
    }));
    root.addEventListener('click', async e => {
      const b = e.target.closest('button,a');
      if (!b || !root.contains(b) || b.disabled) return;
      if (b.hasAttribute('data-nia-go')) {
        const i = pages.findIndex(p => p.id === b.dataset.niaGo);
        if (i >= 0) { e.preventDefault(); go(i, true); }
      } else if (b.hasAttribute('data-nia-prev')) go(current - 1, true);
      else if (b.hasAttribute('data-nia-next')) go(current + 1, true);
      else if (b.hasAttribute('data-nia-show')) {
        const g = b.closest('[data-nia-compare]');
        if (g) show(g, b.dataset.niaShow);
      } else if (b.hasAttribute('data-nia-zoom')) {
        const d = root.querySelector('[data-nia-viewer]');
        const source = b.dataset.niaZoom || b.querySelector('img')?.currentSrc;
        if (!d || !source || !d.querySelector('img')) return;
        const image = d.querySelector('img');
        image.src = source;
        image.alt = b.querySelector('img')?.alt || b.getAttribute('aria-label') || '完整图片';
        const caption = d.querySelector('[data-nia-image-caption]');
        if (caption) caption.textContent = b.dataset.niaCaption || b.closest('figure')?.querySelector('figcaption')?.textContent || '';
        opener = b; d.showModal();
      } else if (b.hasAttribute('data-nia-open')) {
        const d = byId(b.dataset.niaOpen);
        if (d?.tagName === 'DIALOG') { opener = b; d.showModal(); }
      } else if (b.hasAttribute('data-nia-close')) b.closest('dialog')?.close();
      else if (b.hasAttribute('data-nia-copy')) {
        const source = byId(b.dataset.niaCopy);
        if (!source) return;
        const value = 'value' in source ? source.value : source.textContent;
        b.disabled = true; b.setAttribute('aria-busy', 'true');
        try {
          await navigator.clipboard.writeText(value);
          if (status) status.textContent = '已复制。';
        } catch {
          if (status) status.textContent = '浏览器未允许复制，请选中原文复制。';
          source.tabIndex = -1; source.focus({ preventScroll: true });
        } finally { b.disabled = false; b.removeAttribute('aria-busy'); }
      }
    });
    const widget = e => e.target.closest('input,textarea,select,[contenteditable="true"],[role="tablist"],[data-nia-compare]');
    root.addEventListener('keydown', e => {
      if (e.ctrlKey || e.altKey || e.metaKey || widget(e) || root.querySelector('dialog[open]')) return;
      let next;
      if (e.key === 'ArrowRight') next = current + 1;
      if (e.key === 'ArrowLeft') next = current - 1;
      if (e.key === 'Home') next = 0;
      if (e.key === 'End') next = pages.length - 1;
      if (e.code === 'Space' && !e.target.closest('button,a')) next = current + 1;
      if (next !== undefined) { e.preventDefault(); go(next, true); }
    });
    root.addEventListener('touchstart', e => {
      touch = !e.target.closest('button,a,input,textarea,select,dialog,[data-nia-compare]') && e.touches.length === 1
        ? [e.touches[0].clientX, e.touches[0].clientY] : null;
    }, { passive: true });
    root.addEventListener('touchend', e => {
      if (!touch || root.querySelector('dialog[open]')) return;
      const dx = e.changedTouches[0].clientX - touch[0], dy = e.changedTouches[0].clientY - touch[1];
      if (Math.abs(dx) > 80 && Math.abs(dx) > Math.abs(dy) * 1.7) go(current + (dx < 0 ? 1 : -1), true);
      touch = null;
    }, { passive: true });
    function hashIndex() {
      try { return pages.findIndex(p => p.id === decodeURIComponent(location.hash.slice(1))); }
      catch { return -1; }
    }
    if (root.hasAttribute('data-nia-url')) window.addEventListener('hashchange', () => {
      const i = hashIndex(); if (i >= 0) go(i, true, false);
    });
    go(root.hasAttribute('data-nia-url') ? Math.max(0, hashIndex()) : 0, false, false);
  }
  function start() { document.querySelectorAll('[data-nia-deck]').forEach(init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
