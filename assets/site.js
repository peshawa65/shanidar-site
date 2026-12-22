{ // block scope: keeps these names off the global object (e.g. `top` is a built-in)
  // Theme toggle: respects the system setting until the visitor chooses.
  const root = document.documentElement, btn = document.getElementById('theme');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const words = btn.closest('nav').dataset;   // the page's own language
  const label = () => btn.setAttribute('aria-label', isDark() ? words.light : words.dark);
  btn.addEventListener('click', () => {
    root.dataset.theme = isDark() ? 'light' : 'dark';
    try { localStorage.setItem('shanidar-theme', root.dataset.theme); } catch {}
    label();
  });
  label();
  // Header border once the page scrolls.
  const header = document.getElementById('top');
  const onScroll = () => header.classList.toggle('scrolled', scrollY > 4);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // Phone menu (the header links are hidden at 960 px and below). Built from the same links,
  // so every page lists the same pages. Without JavaScript the button never appears.
  const nav = header.querySelector('nav'), links = [...nav.querySelectorAll('a.link, a.nav-cta')];
  if (links.length) {
    const menu = document.createElement('button');
    menu.type = 'button'; menu.className = 'menu-btn'; menu.id = 'menu-btn';
    menu.setAttribute('aria-expanded', 'false'); menu.setAttribute('aria-controls', 'mnav');
    menu.innerHTML = '<svg class="bars" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
      + '<svg class="x" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
    menu.append(words.menu);
    const panel = document.createElement('nav');
    panel.className = 'mnav'; panel.id = 'mnav'; panel.hidden = true; panel.setAttribute('aria-label', words.menu);
    for (const a of links) { const c = a.cloneNode(true); c.className = a.matches('.btn') ? 'btn primary' : ''; panel.append(c); }
    nav.insertBefore(menu, btn);
    header.append(panel);
    const setOpen = (open, focusBtn) => {
      panel.hidden = !open; menu.setAttribute('aria-expanded', String(open));
      if (open) panel.querySelector('a')?.focus();
      else if (focusBtn) menu.focus();
    };
    menu.addEventListener('click', () => setOpen(panel.hidden));
    panel.addEventListener('click', e => { if (e.target.closest('a')) setOpen(false); });   // also for #anchors on the same page
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !panel.hidden) { e.preventDefault(); setOpen(false, true); } });
    document.addEventListener('click', e => { if (!panel.hidden && !panel.contains(e.target) && !menu.contains(e.target)) setOpen(false); });
    panel.addEventListener('focusout', e => { if (!panel.hidden && e.relatedTarget && !panel.contains(e.relatedTarget) && e.relatedTarget !== menu) setOpen(false); });
    matchMedia('(min-width: 961px)').addEventListener('change', e => { if (e.matches) setOpen(false); });
  }

  // "How it works": Simple / Developers. Arrow keys, Home and End move between the two, and the selection follows.
  const list = document.querySelector('#detail [role="tablist"]');
  if (list) {
    const tabs = [...list.querySelectorAll('[role="tab"]')];
    const panels = tabs.map(t => document.querySelector(`[data-tab="${t.id}"]`));
    const select = (i, focus) => tabs.forEach((t, k) => {
      const on = k === i;
      t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1;
      if (on) panels[k].removeAttribute('hidden'); else panels[k].setAttribute('hidden', 'until-found');   // still found by Ctrl+F
      if (on && focus) t.focus();
    });
    panels.forEach((p, i) => {
      p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', tabs[i].id); p.tabIndex = 0;
      p.addEventListener('beforematch', () => select(i));
      tabs[i].addEventListener('click', () => select(i));
    });
    list.addEventListener('keydown', e => {
      const i = tabs.indexOf(document.activeElement), rtl = getComputedStyle(list).direction === 'rtl';
      const to = { ArrowRight: i + (rtl ? -1 : 1), ArrowLeft: i + (rtl ? 1 : -1), Home: 0, End: tabs.length - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault(); select((to + tabs.length) % tabs.length, true);
    });
    const fromHash = () => { const i = panels.findIndex(p => '#' + p.id === location.hash); if (i >= 0) select(i); };
    list.hidden = false; select(0); fromHash(); addEventListener('hashchange', fromHash);
  }
}
