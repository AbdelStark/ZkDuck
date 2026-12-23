const $ = (query, from = document) => from.querySelector(query);
const all = (query, from = document) => [...from.querySelectorAll(query)];
const base = document.body.dataset.base.replace(/\/?$/, "/");

// Wide tables scroll inside their frame; code gets a copy button.
for (const table of all(".prose table")) {
  const frame = Object.assign(document.createElement("div"), { className: "table", tabIndex: 0 });
  frame.setAttribute("role", "region");
  frame.setAttribute("aria-label", "Table");
  table.replaceWith(frame);
  frame.append(table);
}
for (const block of all(".codehilite")) {
  const button = Object.assign(document.createElement("button"), { type: "button", className: "copy", textContent: "Copy" });
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText($("pre", block).innerText.trimEnd());
      button.textContent = "Copied";
    } catch {
      button.textContent = "Select and copy";
    }
    setTimeout(() => (button.textContent = "Copy"), 1800);
  };
  block.append(button);
}

const menu = $(".menu-open");
menu?.addEventListener("click", () => menu.setAttribute("aria-expanded", $("#side").classList.toggle("open")));

const toc = new Map(all(".toc a").map((a) => [decodeURIComponent(a.hash.slice(1)), a]));
if (toc.size) {
  const heads = all(".prose h2, .prose h3").filter((h) => toc.has(h.id));
  const mark = () => {
    const now = heads.findLast((h) => h.getBoundingClientRect().top < 130) ?? heads[0];
    for (const [id, a] of toc) a.classList.toggle("here", id === now?.id);
  };
  addEventListener("scroll", mark, { passive: true });
  mark();
}

// Search: every word must appear; a hit in the title counts most, then the guides come before the specs and notes.
const search = $(".search");
const openSearch = $(".search-open");
let index;
let pages;
openSearch.hidden = false;
async function open() {
  if (search.open) return;
  search.showModal();
  if (index) return;
  try {
    index = (await (await fetch(`${base}search/search_index.json`)).json()).docs.filter((d) => d.text);
    pages = new Map(index.filter((d) => !d.location.includes("#")).map((d) => [d.location, d.title]));
    find();
  } catch {
    $(".search-note").textContent = "The search index didn't load. Reload the page to try again.";
  }
}
function find() {
  const words = $("input", search).value.toLowerCase().split(/\s+/).filter(Boolean);
  const list = $("ul", search);
  list.replaceChildren();
  if (!words.length || !index) return void ($(".search-note").textContent = "Type a word to search every page.");
  const hits = index
    .map((d) => {
      const title = d.title.toLowerCase();
      const text = d.text.toLowerCase();
      const found = words.every((w) => title.includes(w) || text.includes(w));
      return { d, score: found && (/^[a-z-]+\/(#|$)/.test(d.location) && !/^(adr|spikes)/.test(d.location) ? 4 : 1) + words.filter((w) => title.includes(w)).length * 5, at: text.indexOf(words[0]) };
    })
    .filter((h) => h.score)
    .sort((a, b) => b.score - a.score);
  $(".search-note").textContent = hits.length ? `${hits.length} ${hits.length === 1 ? "place" : "places"} found` : "Nothing found. Try one shorter word.";
  for (const { d, at } of hits.slice(0, 12)) {
    const link = Object.assign(document.createElement("a"), { href: base + d.location });
    const page = pages.get(d.location.split("#")[0]);
    const from = Math.max(0, at - 50);
    link.append(
      Object.assign(document.createElement("strong"), { textContent: page && page !== d.title ? `${page}: ${d.title}` : d.title }),
      Object.assign(document.createElement("span"), { textContent: (from ? "…" : "") + d.text.slice(from, from + 150) + "…" }),
    );
    link.onclick = () => search.close();
    const item = document.createElement("li");
    item.append(link);
    list.append(item);
  }
}
openSearch.onclick = open;
$("input", search).oninput = find;
$("input", search).onkeydown = (event) => {
  if (event.key !== "Enter") return;
  event.preventDefault();
  $("li a", search)?.click();
};
$("button", search).onclick = () => search.close();
search.onclick = (event) => {
  if (event.target === search) search.close(); // no return value: false would cancel the click on a link
};
addEventListener("keydown", (event) => {
  if (event.key !== "/" || event.metaKey || event.ctrlKey || /input|textarea/i.test(event.target.tagName)) return;
  event.preventDefault();
  open();
});

// The two cards: a replay of evidence/2026-12-23-first-run/run.log, first round, with the check's real duration.
const RUNS = {
  a: {
    id: "af702d590565ffae",
    seconds: 6.89,
    state: "yes",
    say: "Yes! Time to dance",
    log: `[replay] PASSED (an unlisted verifier key: not shown sound until Lean keeps it, the safeguard on trust, without Lean, without the proved verifier, tokens, seed and limit as given, one by one)
YES in 6.89 s. Plan: TURN_LEFT, DANCE (the duck's own, since this proof's text holds no order)`,
  },
  b: {
    id: "08dda10942082806",
    seconds: 6.34,
    state: "no",
    say: "No. That's not what was proved",
    log: `[replay] NO: of proof the verifier says NO: line 17074 (input, ), request 8: request 8 does not lead to the batch's root (an unlisted verifier key: not shown sound until Lean keeps it) (without the proved verifier)
NO in 6.34 s: the proof isn't valid`,
  },
};
const stage = $(".stage");
if (stage) {
  const cards = all(".qr-card", stage);
  const skip = $(".skip-wait", stage);
  const show = (state, say) => {
    stage.dataset.state = state;
    $(".readout-say", stage).textContent = say;
  };
  for (const card of cards) {
    card.disabled = false;
    card.onclick = () => {
      const run = RUNS[card.dataset.card];
      const log = $(".readout-log", stage);
      const time = $(".readout-time", stage);
      for (const c of cards) {
        c.disabled = true;
        c.classList.toggle("shown", c === card);
      }
      show("checking", "Checking the proof");
      log.textContent = `card ${run.id}: checking its proof here, on the duck`;
      skip.hidden = false;
      const start = performance.now();
      const tick = setInterval(() => {
        const seconds = (performance.now() - start) / 1000;
        if (seconds >= run.seconds) return end();
        time.textContent = `${seconds.toFixed(1)} s`;
      }, 100);
      const end = () => {
        clearInterval(tick);
        const hadFocus = document.activeElement === skip;
        skip.hidden = true;
        time.textContent = `${run.seconds} s`;
        show(run.state, run.say);
        log.textContent += `\n${run.log}`;
        for (const c of cards) c.disabled = false;
        if (hadFocus) card.focus();
      };
      skip.onclick = end;
    };
  }
}
