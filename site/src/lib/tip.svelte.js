export const tip = $state({ term: null, x: 0, y: 0 });

export function showTip(term, el) {
  if (!term || !el) return;
  const r = el.getBoundingClientRect();
  const w = Math.min(320, window.innerWidth - 24);
  tip.term = term;
  tip.x = Math.max(12, Math.min(r.left, window.innerWidth - w - 12));
  const below = r.bottom + 10;
  tip.y = below > window.innerHeight - 220 ? Math.max(12, r.top - 200) : below;
}

export function hideTip() {
  tip.term = null;
}
