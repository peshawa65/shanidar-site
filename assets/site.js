{ // block scope: keeps these names off the global object (e.g. `top` is a built-in)
  // Theme toggle: respects the system setting until the visitor chooses.
  const root = document.documentElement, btn = document.getElementById('theme');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const label = () => btn.setAttribute('aria-label', isDark() ? 'Switch to light theme' : 'Switch to dark theme');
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
}
