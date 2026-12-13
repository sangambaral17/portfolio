'use strict';
(() => {
  const ideas = {
  "travel": [
    "Take a sunrise walk somewhere unfamiliar and notice three things you normally miss.",
    "Choose a nearby viewpoint, pack a notebook and explore at your own pace.",
    "Spend an afternoon discovering a local heritage street or courtyard."
  ],
  "gaming": [
    "Story mode — an atmospheric single-player adventure with a memorable world.",
    "Fantasy mode — magic, exploration and a satisfying progression system.",
    "Discovery mode — an open world where the journey matters as much as the objective."
  ],
  "ai": [
    "Try a generative design experiment: one idea, three visual directions, one clear evaluation criterion.",
    "Prototype a tiny tool that removes a repetitive step from your everyday workflow.",
    "Compare two prompts for the same creative task; document what changes and why."
  ],
  "film": [
    "Wide establishing shot — let the landscape set the scene, then hold the frame.",
    "Close-up — capture a small natural detail with a simple, uncluttered background.",
    "Slow reveal — frame a foreground detail and gently reveal the landscape behind it."
  ]
};
  const worlds = {travel:'Travel & exploration',gaming:'Gaming & immersive worlds',ai:'AI & emerging technology',film:'Nature & filmmaking'};
  const pool = Object.entries(ideas).flatMap(([key, values]) => values.map(idea => ({key, idea})));
  const pick = document.getElementById('discovery-pick');
  const result = document.getElementById('discovery-result');
  const open = document.getElementById('discovery-open');
  let bag = [];
  function nextDiscovery() {
    if (!bag.length) {
      bag = pool.slice();
      for (let i = bag.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [bag[i], bag[j]] = [bag[j], bag[i]];
      }
    }
    const item = bag.pop();
    result.textContent = worlds[item.key] + ' — ' + item.idea;
    open.href = '#' + item.key;
    open.hidden = false;
  }
  if (pick && result && open) {
    pick.closest('.life-discovery').classList.add('life-ready');
    pick.addEventListener('click', nextDiscovery);
    open.addEventListener('click', () => {
      const card = document.getElementById(open.hash.slice(1));
      if (!card) return;
      card.querySelector('details').open = true;
    });
  }
  document.querySelectorAll('[data-life-next]').forEach(button => {
    const key = button.dataset.lifeNext;
    const target = button.closest('.life-play').querySelector('.life-prompt');
    let current = 0;
    button.addEventListener('click', () => {
      current = (current + 1) % ideas[key].length;
      target.textContent = ideas[key][current];
    });
  });
})();
