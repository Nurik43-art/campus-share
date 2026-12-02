// Shared rendering helpers. All user-provided text goes through esc() before
// it is placed into HTML, so item titles or reviews cannot inject markup.

export function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export const CATEGORIES = {
  textbooks: "Textbooks",
  electronics: "Electronics",
  calculators: "Calculators",
  musical_instruments: "Musical instruments",
  sports: "Sports",
};

export const CONDITIONS = {
  new: "New",
  like_new: "Like new",
  good: "Good",
  fair: "Fair",
};

export const STATUSES = {
  pending: "Pending",
  approved: "Approved",
  rejected: "Rejected",
  returned: "Returned",
  cancelled: "Cancelled",
};

export function options(map, selected) {
  return Object.entries(map)
    .map(([value, label]) => `<option value="${value}"${value === selected ? " selected" : ""}>${esc(label)}</option>`)
    .join("");
}

const money = new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 });
export function formatKzt(value) {
  const amount = Number(value) || 0;
  return amount === 0 ? "No deposit" : `${money.format(amount)} ₸ deposit`;
}

const dateFmt = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });
export function formatDate(iso) {
  const [y, m, d] = String(iso).split("-").map(Number);
  return dateFmt.format(new Date(y, m - 1, d));
}

export function isoDate(date) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

export function addDays(iso, days) {
  const [y, m, d] = iso.split("-").map(Number);
  return isoDate(new Date(y, m - 1, d + days));
}

export function stamp(status) {
  return `<span class="stamp stamp--${esc(status)}">${esc(STATUSES[status] || status)}</span>`;
}

export function stars(rating, count) {
  if (!count) return `<span class="muted">No reviews yet</span>`;
  return `<span class="rating" aria-label="Rated ${rating} out of 5">★ ${Number(rating).toFixed(1)}</span> <span class="muted">(${count})</span>`;
}

// ---- toasts ----
export function toast(message, kind = "info") {
  const host = document.getElementById("toasts");
  if (!host) return;
  const el = document.createElement("div");
  el.className = `toast toast--${kind}`;
  el.setAttribute("role", kind === "error" ? "alert" : "status");
  el.textContent = message;
  host.appendChild(el);
  while (host.children.length > 3) host.firstElementChild.remove();
  setTimeout(() => {
    el.classList.add("toast--leaving");
    setTimeout(() => el.remove(), 300);
  }, kind === "error" ? 6000 : 3500);
}

// ---- forms ----
export function formData(form) {
  const data = {};
  new FormData(form).forEach((value, key) => {
    data[key] = typeof value === "string" ? value.trim() : value;
  });
  return data;
}

export function clearErrors(form) {
  form.querySelectorAll(".field-error").forEach((el) => el.remove());
  form.querySelectorAll("[aria-invalid]").forEach((el) => el.removeAttribute("aria-invalid"));
  const box = form.querySelector(".form-error");
  if (box) { box.textContent = ""; box.hidden = true; }
}

// Remove a field's error as soon as the user edits it.
function clearFieldOnInput(event) {
  const input = event.target;
  if (input.getAttribute("aria-invalid") !== "true") return;
  input.removeAttribute("aria-invalid");
  input.closest(".field")?.querySelector(".field-error")?.remove();
}

export function showError(form, error) {
  clearErrors(form);
  if (!form.dataset.liveClear) {
    form.addEventListener("input", clearFieldOnInput);
    form.dataset.liveClear = "1";
  }
  const entries = Object.entries((error && error.fields) || {});
  // Show the general message when there are no field errors or one can't be placed.
  let needsSummary = entries.length === 0;
  entries.forEach(([name, msg]) => {
    const input = form.querySelector(`[name="${name}"]`);
    if (!input) { needsSummary = true; return; }
    input.setAttribute("aria-invalid", "true");
    const note = document.createElement("p");
    note.className = "field-error";
    note.textContent = msg;
    (input.closest(".field") || input.parentElement).appendChild(note);
  });
  if (!needsSummary) {
    form.querySelector('[aria-invalid="true"]')?.focus();
    return;
  }
  const message = (error && error.message) || "Something went wrong.";
  const box = form.querySelector(".form-error");
  if (box) {
    box.textContent = message;
    box.hidden = false;
  } else {
    toast(message, "error");
  }
}

export async function withBusy(button, busyLabel, task) {
  const label = button.textContent;
  button.disabled = true;
  button.textContent = busyLabel;
  try {
    return await task();
  } finally {
    button.disabled = false;
    button.textContent = label;
  }
}

export function loadingBlock(text = "Loading…") {
  return `<div class="loading" role="status"><span class="spinner" aria-hidden="true"></span>${esc(text)}</div>`;
}

export function errorBlock(error, retryHref) {
  const retry = retryHref ? `<a class="btn btn--ghost" href="${retryHref}">Try again</a>` : "";
  return `<div class="empty empty--error"><p>${esc(error.message || "Something went wrong.")}</p>${retry}</div>`;
}
