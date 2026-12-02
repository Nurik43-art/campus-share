import { api } from "../api.js";
import { session } from "../session.js";
import {
  CATEGORIES, CONDITIONS, errorBlock, esc, formatKzt, loadingBlock, options, stars, toast,
} from "../ui.js";

export function itemCard(item, { showOwner = true } = {}) {
  const availability = item.is_available
    ? `<span class="pill pill--ok">Available</span>`
    : `<span class="pill pill--busy">On loan</span>`;
  return `
    <a class="item-card cat--${esc(item.category)}" href="#/items/${item.id}">
      <span class="item-card__spine" aria-hidden="true"></span>
      <span class="item-card__body">
        <span class="item-card__category">${esc(CATEGORIES[item.category])}</span>
        <span class="item-card__title">${esc(item.title)}</span>
        <span class="item-card__meta">${esc(CONDITIONS[item.condition])} condition, ${esc(formatKzt(item.deposit_kzt))}</span>
        <span class="item-card__foot">
          ${showOwner ? `<span class="owner"><span class="owner__name">${esc(item.owner_name)}</span><span>${stars(item.owner_rating, item.owner_reviews_count)}</span></span>` : "<span></span>"}
          ${availability}
        </span>
      </span>
    </a>`;
}

// Decorative shelf of book spines in the category colours (deterministic, no randomness).
function shelf() {
  const colors = ["var(--cat-textbooks)", "var(--marker)", "var(--cat-electronics)", "var(--sky)",
    "var(--cat-musical_instruments)", "var(--ink)", "var(--cat-calculators)", "var(--cat-sports)"];
  const spines = [];
  for (let i = 0; i < 110; i += 1) {
    const h = 18 + ((i * 37) % 22);
    const w = 8 + ((i * 13) % 9);
    const lean = i === 11 || i === 38 ? ' class="lean"' : "";
    spines.push(`<i${lean} style="--h:${h}px;--w:${w}px;--c:${colors[(i * 5) % colors.length]};--i:${i}"></i>`);
  }
  return `<div class="shelf" aria-hidden="true">${spines.join("")}</div>`;
}

export async function catalogView(root, ctx) {
  const q = ctx.query;
  const filters = {
    search: q.get("search") || "",
    category: q.get("category") || "",
    max_deposit: q.get("max_deposit") || "",
    available_only: q.get("available_only") === "true",
  };
  const user = session.user;

  root.innerHTML = `
    <section class="hero">
      ${shelf()}
      <div>
        <h1>Borrow it from someone on campus</h1>
        <p>Textbooks, calculators, instruments and gear, lent by students for up to 14 days.</p>
      </div>
      ${user ? `<a class="btn btn--primary" href="#/items/new">List an item</a>` : `<a class="btn btn--primary" href="#/register">Join to borrow</a>`}
    </section>
    <div class="catalog">
      <form class="filters panel" id="filters" role="search">
        <div class="field">
          <label for="f-search">Search</label>
          <input id="f-search" name="search" type="search" placeholder="Title or description" value="${esc(filters.search)}">
        </div>
        <div class="field">
          <label for="f-category">Category</label>
          <select id="f-category" name="category"><option value="">All categories</option>${options(CATEGORIES, filters.category)}</select>
        </div>
        <div class="field">
          <label for="f-deposit">Deposit up to, ₸</label>
          <input id="f-deposit" name="max_deposit" type="number" min="0" step="500" value="${esc(filters.max_deposit)}" placeholder="Any">
        </div>
        <label class="check"><input type="checkbox" name="available_only" ${filters.available_only ? "checked" : ""}> Available now</label>
        <button type="reset" class="btn btn--ghost btn--small">Clear filters</button>
      </form>
      <div>
        <p class="results-count" id="results-count" aria-live="polite"></p>
        <div id="results">${loadingBlock("Loading items…")}</div>
      </div>
    </div>`;

  const form = root.querySelector("#filters");
  const results = root.querySelector("#results");
  const count = root.querySelector("#results-count");

  async function load() {
    const params = {
      search: form.search.value.trim(),
      category: form.category.value,
      max_deposit: form.max_deposit.value,
      available_only: form.available_only.checked,
    };
    // Keep filters in the URL so the page can be shared or refreshed.
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => { if (v) qs.set(k, String(v)); });
    history.replaceState(null, "", `#/${qs.toString() ? `?${qs}` : ""}`);

    results.innerHTML = loadingBlock("Loading items…");
    try {
      const items = await api.listItems(params);
      if (!ctx.isCurrent()) return;
      count.textContent = `${items.length} ${items.length === 1 ? "item" : "items"}`;
      results.innerHTML = items.length
        ? `<div class="grid">${items.map((i) => itemCard(i)).join("")}</div>`
        : `<div class="empty"><p>Nothing matches these filters.</p>${user ? `<a class="btn btn--ghost" href="#/items/new">List the first one</a>` : ""}</div>`;
    } catch (error) {
      count.textContent = "";
      results.innerHTML = errorBlock(error);
    }
  }

  let timer;
  form.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(load, 300); });
  form.addEventListener("submit", (e) => { e.preventDefault(); load(); });
  form.addEventListener("reset", () => setTimeout(load, 0));
  await load();
}

export async function myItemsView(root, ctx) {
  const user = session.user;
  root.innerHTML = `
    <header class="page-head">
      <h1>My items</h1>
      <a class="btn btn--primary" href="#/items/new">List an item</a>
    </header>
    <div id="mine">${loadingBlock()}</div>`;
  const box = root.querySelector("#mine");
  try {
    const items = await api.listItems({ owner_id: user.id });
    if (!ctx.isCurrent()) return;
    box.innerHTML = items.length
      ? `<div class="grid">${items.map((i) => itemCard(i, { showOwner: false })).join("")}</div>`
      : `<div class="empty"><p>You haven't listed anything yet. Items you lend show up here.</p><a class="btn btn--primary" href="#/items/new">List an item</a></div>`;
  } catch (error) {
    box.innerHTML = errorBlock(error);
    toast(error.message, "error");
  }
}
