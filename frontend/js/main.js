/**
 * Shared UI helpers, HTML escaping (XSS protection), mobile nav, and card renderers.
 * Pure Vanilla JavaScript (ES6+) — no external libraries.
 */

const ArchiveUI = (() => {
  function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function truncate(text, maxLength = 125) {
    const clean = String(text || "").trim();
    if (clean.length <= maxLength) return clean;
    return clean.slice(0, maxLength).trimEnd() + "...";
  }

  async function fetchJson(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const error = new Error(data.message || `Request failed (${response.status})`);
      error.status = response.status;
      error.details = data.errors || null;
      throw error;
    }
    return data;
  }

  function renderPlantCard(plant) {
    const categories = Array.isArray(plant.categories) ? plant.categories : [];
    const badgesHtml = categories
      .slice(0, 3)
      .map(
        (cat) =>
          `<a class="badge" href="categories.html?category_id=${encodeURIComponent(
            cat.category_id
          )}">${escapeHtml(cat.category_name)}</a>`
      )
      .join("");

    return `
      <article class="plant-card">
        <div class="plant-card-media">
          <img
            src="${escapeHtml(plant.image_path)}"
            alt="${escapeHtml(plant.plant_name)} (${escapeHtml(plant.scientific_name)})"
            loading="lazy"
          >
        </div>
        <div class="plant-card-body">
          <h3 class="plant-card-title">${escapeHtml(plant.plant_name)}</h3>
          <div class="plant-scientific">${escapeHtml(plant.scientific_name)}</div>
          <p class="plant-excerpt">${escapeHtml(truncate(plant.description, 120))}</p>
          <div class="badge-row">${badgesHtml}</div>
          <div>
            <a class="btn btn-primary btn-sm" href="plant-details.html?id=${encodeURIComponent(
              plant.plant_id
            )}">View Details &rarr;</a>
          </div>
        </div>
      </article>
    `;
  }

  function renderCategoryCard(category, isActive = false, asLink = false) {
    const countLabel = `${category.plant_count} ${
      category.plant_count === 1 ? "plant" : "plants"
    }`;
    const inner = `
      <div class="category-card-top">
        <h3 style="margin-bottom:0;">${escapeHtml(category.category_name)}</h3>
        <span class="category-count">${escapeHtml(countLabel)}</span>
      </div>
      <p>${escapeHtml(category.description)}</p>
    `;

    if (asLink) {
      return `
        <a class="category-card" href="categories.html?category_id=${encodeURIComponent(
          category.category_id
        )}">
          ${inner}
        </a>
      `;
    }

    return `
      <button
        type="button"
        class="category-card ${isActive ? "active" : ""}"
        data-category-id="${escapeHtml(category.category_id)}"
        aria-pressed="${isActive ? "true" : "false"}"
      >
        ${inner}
      </button>
    `;
  }

  function initMobileNav() {
    const toggle = document.getElementById("navToggle");
    const navLinks = document.getElementById("navLinks");
    if (!toggle || !navLinks) return;

    toggle.addEventListener("click", () => {
      const isOpen = navLinks.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  return {
    escapeHtml,
    truncate,
    fetchJson,
    renderPlantCard,
    renderCategoryCard,
    initMobileNav,
  };
})();

document.addEventListener("DOMContentLoaded", () => {
  ArchiveUI.initMobileNav();
});
