// Incoming links from the earlier portfolio.
if (document.body.dataset.page === 'home') {
  const mode = new URLSearchParams(location.search).get('mode');
  const slugs = {
    armsim: 'so-101', arm: 'so-101', robotics: 'absolute-zero', ftc: 'absolute-zero',
    marschair: 'marschair', hopper: 'hopper', tujora: 'tujora', research: 'vortex',
    neurons: 'lazy-genius', lazygenius: 'lazy-genius', engine: 'lego-vacuum-engine',
    software: 'software', more: 'experiments', silk: 'silk', spareme: 'spareme'
  };
  const route = () => {
    const key = location.hash.slice(1);
    if (mode === 'tour' || mode === 'free' || mode === 'page') {
      location.replace('original.html' + location.search + location.hash);
    } else if (Object.hasOwn(slugs, key)) {
      const slug = slugs[key];
      const study = document.querySelector('main a[href*="work/' + slug + '/"]');
      location.replace(study?.href || document.querySelector('[data-archive]').href + '#' + slug);
    } else if (key === 'guitar') {
      location.replace(document.querySelector('[data-about]').href + '#guitar');
    }
  };
  route();
  window.addEventListener('hashchange', route);
}

// The underlying media links work as direct links without dialog support.
const stage = document.querySelector('#stage');
if (stage?.showModal) {
  const video = stage.querySelector('video');
  for (const link of document.querySelectorAll('[data-film]')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      stage.querySelector('h2').textContent = link.dataset.film;
      stage.querySelector('p').textContent = link.dataset.caption;
      video.src = link.dataset.small && matchMedia('(max-width: 700px)').matches
        ? link.dataset.small : link.href;
      stage.showModal();
      video.play().catch(() => { /* Native controls remain available. */ });
    });
  }
  stage.addEventListener('click', e => { if (e.target === stage) stage.close(); });
  stage.addEventListener('close', () => {
    video.pause();
    video.removeAttribute('src');
    video.load();
  });
}
