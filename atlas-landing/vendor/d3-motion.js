/* d3-motion.js — one-line motion for any HTML page (GSAP 3 + ScrollTrigger + Lenis). Arabic-safe: text splits by WORD, never by letter.
   Load after gsap.min.js, ScrollTrigger.min.js, lenis.min.js. Mark elements:
   data-reveal            fade + rise when it scrolls in        (data-reveal="left|right|scale|up")
   data-words             headline words rise one by one        (works for Arabic, Hebrew, English)
   data-count="1200"      number counts up when seen            (data-prefix="₪" data-suffix="+" data-decimals="0")
   data-stagger           its children reveal one after another
   data-parallax="0.2"    drifts slower/faster than the scroll
   data-pin               stays pinned while its section scrolls (use rarely)
   Everything is skipped when the visitor asked for reduced motion. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('a11y-noanim');
  const fmt = (v, d) => Number(v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  const boot = () => {
    const G = window.gsap, ST = window.ScrollTrigger;
    // final values first, so the page is complete without JS motion
    document.querySelectorAll('[data-count]').forEach(el => el.textContent = (el.dataset.prefix || '') + fmt(el.dataset.count, +el.dataset.decimals || 0) + (el.dataset.suffix || ''));
    if (reduce || !G || !ST) return;
    G.registerPlugin(ST);
    if (window.Lenis && !document.documentElement.hasAttribute('data-no-smooth')) {
      const lenis = new Lenis({ autoRaf: false, lerp: 0.1 });
      lenis.on('scroll', ST.update);
      G.ticker.add(t => lenis.raf(t * 1000));
      G.ticker.lagSmoothing(0);
      window.d3lenis = lenis;
    }
    const at = el => ({ trigger: el, start: 'top 85%', once: true });
    document.querySelectorAll('[data-reveal]').forEach(el => {
      const k = el.dataset.reveal || 'up', from = { opacity: 0, duration: 0.8, ease: 'power3.out', scrollTrigger: at(el) };
      if (k === 'left') from.x = -40; else if (k === 'right') from.x = 40; else if (k === 'scale') from.scale = 0.94; else from.y = 32;
      G.from(el, from);
    });
    document.querySelectorAll('[data-words]').forEach(el => {
      // wrap each word, keep spaces; inline-block keeps Arabic letter joins inside each word intact
      const walk = n => [...n.childNodes].forEach(c => {
        if (c.nodeType === 3 && c.textContent.trim()) {
          const f = document.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(p => { if (!p) return; if (/^\s+$/.test(p)) f.append(p); else { const s = document.createElement('span'); s.className = 'd3w'; s.style.display = 'inline-block'; s.textContent = p; f.append(s); } });
          c.replaceWith(f);
        } else if (c.nodeType === 1) walk(c);
      });
      walk(el);
      G.from(el.querySelectorAll('.d3w'), { opacity: 0, y: '0.5em', filter: 'blur(6px)', duration: 0.7, ease: 'power3.out', stagger: 0.07, scrollTrigger: at(el) });
    });
    document.querySelectorAll('[data-count]').forEach(el => {
      const o = { v: 0 }, d = +el.dataset.decimals || 0, end = +el.dataset.count;
      G.to(o, { v: end, duration: 1.6, ease: 'power2.out', scrollTrigger: at(el), onUpdate: () => el.textContent = (el.dataset.prefix || '') + fmt(o.v, d) + (el.dataset.suffix || '') });
    });
    document.querySelectorAll('[data-stagger]').forEach(el => G.from(el.children, { opacity: 0, y: 28, duration: 0.7, ease: 'power3.out', stagger: 0.1, scrollTrigger: at(el) }));
    document.querySelectorAll('[data-parallax]').forEach(el => G.to(el, { yPercent: -100 * (+el.dataset.parallax || 0.2), ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true } }));
    document.querySelectorAll('[data-pin]').forEach(el => ST.create({ trigger: el, pin: true, start: 'top top', end: '+=' + (el.dataset.pin || 600) }));
  };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', boot) : boot();
})();
