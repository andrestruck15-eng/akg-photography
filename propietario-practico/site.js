(function sitePP(){
  const q = sel => document.querySelector(sel);
  const all = sel => [...document.querySelectorAll(sel)];
  const menu = q('.menu-toggle');
  const links = q('.navlinks');
  if (menu && links) {
    const open = state => {
      links.classList.toggle('open', state);
      menu.setAttribute('aria-expanded', String(state));
      menu.setAttribute('aria-label', state ? 'Cerrar menú' : 'Abrir menú');
      document.body.classList.toggle('menu-open', state);
    };
    menu.addEventListener('click', () => open(!links.classList.contains('open')));
    links.addEventListener('click', () => open(false));
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && links.classList.contains('open')) {
        open(false);
        menu.focus();
      }
    });
    const bp = matchMedia('(max-width: 980px)');
    bp.addEventListener?.('change', () => open(false));
  }
  all('[data-year]').forEach(x => x.textContent = new Date().getFullYear());
  const article = q('.article-detail');
  if (article) {
    const headings = [...article.querySelectorAll('h2')].filter(el => !el.closest('.related-guides,.cta'));
    if (headings.length > 1) {
      const rail = document.createElement('aside');
      rail.className = 'article-toc';
      const nav = document.createElement('nav');
      nav.setAttribute('aria-label','Índice de la guía');
      const heading = document.createElement('strong');
      heading.textContent = 'En esta guía';
      headings.forEach((h, i) => {
        if (!h.id) h.id = 'seccion-' + (i + 1);
        const a = document.createElement('a');
        a.href = '#' + h.id;
        a.textContent = h.textContent;
        nav.append(a);
      });
      rail.append(heading, nav);
      article.prepend(rail);
    }
    article.querySelector(':scope > p')?.classList.add('article-intro');
  }
  const progress = q('.reading-progress');
  if (progress) {
    const draw = () => {
      const h = document.documentElement.scrollHeight - innerHeight;
      progress.style.width = (h > 0 ? Math.max(0, Math.min(100, scrollY * 100 / h)) : 0) + '%';
    };
    addEventListener('scroll',draw,{passive:true});
    addEventListener('resize',draw);
    draw();
  }
  const search = q('#guide-search');
  if (search) {
    const buttons = all('[data-filter]');
    const cards = all('[data-guide]');
    const empty = q('.empty-state');
    const fold = t => t.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
    let category = 'all';
    function apply() {
      const term = fold(search.value);
      let shown = 0;
      for (const card of cards) {
        const show = (category === 'all' || card.dataset.category === category) && fold(card.textContent).includes(term);
        card.style.display = show ? '' : 'none';
        if (show) shown++;
      }
      if (empty) empty.style.display = shown ? 'none' : 'block';
      for (const b of buttons) {
        const active = b.dataset.filter === category;
        b.classList.toggle('active',active);
        b.setAttribute('aria-pressed',String(active));
      }
    }
    buttons.forEach(b => b.addEventListener('click',() => {category = b.dataset.filter; apply();}));
    search.addEventListener('input',apply);
    apply();
  }
  // No medir vistas previas, visitas de pruebas ni visitas sin consentimiento.
  const key = 'pp-analytics-v1';
  const id = 'G-6RSQYHEC5G';
  const panel = q('#pp-preferencias');
  const settings = q('[data-settings]');
  if (!panel || !settings || location.hostname !== 'propietario-practico.pages.dev' ||
      new URLSearchParams(location.search).get('pp_test') === '1') return;
  let enabled = false;
  function enable() {
    if (enabled) return;
    enabled = true;
    window['ga-disable-' + id] = false;
    window.dataLayer = window.dataLayer || [];
    function track() { window.dataLayer.push(arguments); }
    track('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    track('js',new Date());
    track('config',id,{allow_google_signals:false,allow_ad_personalization_signals:false});
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(script);
    all('a[href^="https://akgfotografia.com/"]').forEach(a => a.addEventListener('click',() => {
      if (enabled) track('event','lead_click',{link_url:a.href,page_path:location.pathname,link_text:a.textContent.trim()});
    }));
  }
  function disable() {
    enabled = false;
    window['ga-disable-' + id] = true;
    for (const c of ['_ga','_ga_'+id.slice(2)]) {
      document.cookie = c + '=; Path=/; Max-Age=0; SameSite=Lax';
      document.cookie = c + '=; Path=/; Domain=' + location.hostname + '; Max-Age=0; SameSite=Lax';
    }
  }
  let saved;
  try {saved = localStorage.getItem(key);} catch {}
  if (saved === 'yes') enable();
  else if (saved === 'no') disable();
  else panel.hidden = false;
  settings.hidden = false;
  settings.addEventListener('click', () => {
    panel.hidden = false;
    panel.querySelector('button').focus({preventScroll:true});
  });
  all('[data-choice]').forEach(b => b.addEventListener('click',() => {
    const value = b.dataset.choice;
    const wasOn = enabled;
    try {localStorage.setItem(key,value);} catch {}
    panel.hidden = true;
    if (value === 'yes') enable();
    else {
      disable();
      if (wasOn) location.reload();
    }
  }));
  addEventListener('storage',e => {
    if ((e.key === key || e.key === null) && e.newValue !== 'yes' && enabled) { disable(); location.reload(); }
  });
})();
