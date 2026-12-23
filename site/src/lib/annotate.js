// Auto-link glossary terms inside plain text. Returns HTML with .gterm spans.
function escRe(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function makeAnnotator(terms) {
  const usable = (terms || [])
    .filter((t) => t.label && !t.label.includes(",") && t.label.length >= 3)
    .sort((a, b) => b.label.length - a.label.length);
  const map = new Map(usable.map((t) => [t.label.toLowerCase(), t.id]));
  if (!usable.length) return (s) => String(s ?? "");
  const re = new RegExp("\\b(" + usable.map((t) => escRe(t.label)).join("|") + ")\\b", "gi");
  return (text) => {
    const html = String(text ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
    return html.replace(re, (m) => {
      const id = map.get(m.toLowerCase());
      return id ? `<span class="gterm" tabindex="0" data-id="${id}">${m}</span>` : m;
    });
  };
}
