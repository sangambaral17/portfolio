/* Calm, progressive enhancement. All content and normal navigation work without JS. */
(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let minimal = false;
  try { minimal = localStorage.getItem('fluid-motion') === 'minimal'; } catch {}
  const motion = $('[data-motion-toggle]');
  const updateMotion = () => {
    const isMinimal = minimal || reduced.matches;
    root.dataset.motion = isMinimal ? 'minimal' : 'calm';
    if (motion) {
      motion.setAttribute('aria-pressed', String(isMinimal));
      motion.textContent = isMinimal ? 'Motion off' : 'Motion on';
      motion.setAttribute('aria-label', reduced.matches ? 'Motion reduced by system preference' : 'Reduce website motion');
      motion.disabled = reduced.matches;
    }
    if (isMinimal) document.getAnimations?.().forEach(a => a.cancel());
  };
  motion?.addEventListener('click', () => {
    minimal = !minimal;
    try { localStorage.setItem('fluid-motion', minimal ? 'minimal' : 'calm'); } catch {}
    updateMotion();
  });
  reduced.addEventListener?.('change', updateMotion);
  updateMotion();
  // Native compositor scrolling remains entirely under browser control.
  // Only headings receive a one-time, short entrance after the first viewport.
  // No wheel/touch listeners, no scroll loops, no layout-driven animation.
  if ('IntersectionObserver' in window && !reduced.matches && !minimal) {
    const observer = new IntersectionObserver(entries => {
      for (const {target, isIntersecting} of entries) {
        if (!isIntersecting) continue;
        observer.unobserve(target);
        if (root.dataset.motion === 'calm' && typeof target.animate === 'function') {
          target.animate([
            {opacity: .98, transform: 'translateY(4px)'},
            {opacity: 1, transform: 'translateY(0)'}
          ], {duration: 360, easing: 'cubic-bezier(.2,.65,.3,1)'});
        }
      }
    }, {threshold: .18});
    $$('.fluid-section-heading, .founder-section-heading, .life-heading, .fluid-reflection-copy')
      .filter(el => el.getBoundingClientRect().top > innerHeight)
      .forEach(el => observer.observe(el));
  }
  const products = {
    energy: ['Public screening tools','Energy','Energy intelligence, geographic context, plant engineering and electricity infrastructure. Preliminary studies, not certified designs or operational control.','https://urjaos.com/'],
    data: ['Public data platform','AllData','A starting point for exploring Nepal’s public data and national indicators. Coverage varies with available sources.','https://alldata.urjaos.com/'],
    civic: ['Public citizen tools','JanataOS','Citizen-oriented digital utilities and publicly available information for Nepal.','https://janata.urjaos.com/'],
    stock: ['Financial research tools','Stock','Research and market information; educational context rather than investment advice.','https://stock.urjaos.com/']
  };
  const stages = {
    source: ['Start with reliable inputs.','Capture data together with its units, origin and timestamp. Clear provenance makes the next decision traceable.'],
    validate: ['Check before trusting.','Verify formats, ranges, missing values and consistent units. Surface uncertain or invalid input instead of silently accepting it.'],
    model: ['Turn inputs into a useful model.','Transform validated inputs using documented assumptions and reproducible calculations. Keep uncertainty visible.'],
    report: ['Communicate the result clearly.','Show the output, assumptions and limitations together so a reader can make an informed decision.']
  };
  const select = (buttons, active) => buttons.forEach(btn => btn.setAttribute('aria-pressed', String(btn === active)));
  const nodes = $$('[data-ecosystem]');
  nodes.forEach(btn => btn.addEventListener('click', () => {
    const [status,name,description,link] = products[btn.dataset.ecosystem];
    select(nodes, btn);
    $('#ecosystem-status').textContent = status;
    $('#ecosystem-name').textContent = name;
    $('#ecosystem-description').textContent = description;
    const a = $('#ecosystem-link'); a.href = link; a.textContent = 'Explore ' + name;
  }));
  const pipeline = $$('[data-stage]');
  pipeline.forEach(btn => btn.addEventListener('click', () => {
    select(pipeline, btn);
    const [name,description] = stages[btn.dataset.stage];
    $('#stage-title').textContent = name; $('#stage-description').textContent = description;
  }));
  const filters = $$('[data-fluid-filter]');
  filters.forEach(btn => btn.addEventListener('click', () => {
    select(filters, btn);
    const group = btn.dataset.fluidFilter;
    let visible = 0;
    $$('[data-fluid-project]').forEach(card => { card.hidden = group !== 'all' && card.dataset.fluidProject !== group; if (!card.hidden) visible++; });
    const status = $('#fluid-filter-status'); if (status) status.textContent = visible + ' selected projects';
  }));
  const reading = $('.fluid-reading');
  reading?.addEventListener('click', () => {
    const active = reading.getAttribute('aria-pressed') !== 'true';
    reading.setAttribute('aria-pressed', String(active));
    document.body.dataset.reading = active ? 'true' : 'false';
    reading.textContent = active ? 'Exit reading mode' : 'Reading mode';
  });
  const search = $('#fluid-search');
  const input = $('#fluid-search-input');
  const results = $('.fluid-search-results');
  const entries = [
    ['Overview','Introduction and professional credentials','/'],
    ['Selected ventures','UrjaOS, energy, citizen tools, AllData, stock','/#work'],
    ['Engineering projects','Energy, software, product and AI','/#engineering'],
    ['UrjaOS ecosystem','Four independent initiatives','/#universe'],
    ['Professional profile','Career, employment, education, skills and consulting','/professional/'],
    ['Career journey','ShadowFlux, Narrative Ads, Light & Wonder, independent consulting','/professional/#experience'],
    ['Engineering playground','Illustrative data pipeline and systems thinking','/#lab'],
    ['Engineering journal','Notes on building useful products','/#journal'],
    ['Life outside the code','Travel, gaming, AI, film and photography','/personal/'],
    ['Contact','Email, LinkedIn, GitHub and collaboration','/#contact']
  ];
  let returnFocus;
  function draw() {
    if (!input || !results) return;
    const terms = input.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const matches = entries.filter(e => terms.every(t => e.join(' ').toLowerCase().includes(t)));
    results.replaceChildren();
    for (const [name,description,href] of matches) {
      const li = document.createElement('li'), a = document.createElement('a'), title = document.createElement('strong'), detail = document.createElement('small');
      a.href=href; title.textContent=name; detail.textContent=description; a.append(title,detail); li.append(a); results.append(li);
      a.addEventListener('click', () => search.close());
    }
    $('.fluid-search-status').textContent = matches.length ? matches.length + ' matching destinations' : 'No matches. Try another topic.';
  }
  function openSearch() {
    if (!search || search.open || !search.showModal) return;
    returnFocus = document.activeElement; input.value=''; draw(); search.showModal(); input.focus();
  }
  $('[data-search-open]')?.addEventListener('click', openSearch);
  $('[data-search-close]')?.addEventListener('click', () => search.close());
  search?.addEventListener('keydown', event => {
    if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); search.close(); }
  });
  search?.addEventListener('close', () => returnFocus?.focus());
  input?.addEventListener('input', draw);
  document.addEventListener('keydown', event => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') { event.preventDefault(); openSearch(); }
  });
})();
