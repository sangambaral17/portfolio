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
