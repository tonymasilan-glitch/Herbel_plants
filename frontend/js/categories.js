/**
 * Category Module — loads health categories with plant counts and filters via API.
 */

document.addEventListener("DOMContentLoaded", async () => {
  if (document.body.dataset.page !== "categories") return;

  const categoriesList = document.getElementById("categoriesList");
  const plantsGrid = document.getElementById("categoryPlantsGrid");
  const titleEl = document.getElementById("selectedCategoryTitle");
  const descEl = document.getElementById("selectedCategoryDesc");
  const showAllBtn = document.getElementById("showAllCategoriesBtn");

  let categories = [];
  let activeCategoryId = null;

  function renderCategories() {
    categoriesList.innerHTML = categories
      .map((cat) =>
        ArchiveUI.renderCategoryCard(cat, Number(cat.category_id) === Number(activeCategoryId), false)
      )
      .join("");

    categoriesList.querySelectorAll("[data-category-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const catId = Number(btn.getAttribute("data-category-id"));
        selectCategory(catId);
      });
    });
  }

  async function showAllPlants() {
    activeCategoryId = null;
    renderCategories();
    const url = new URL(window.location.href);
    url.searchParams.delete("category_id");
    window.history.replaceState({}, "", url.toString());

    titleEl.textContent = "All Medicinal Plants";
    descEl.textContent = "Showing every plant across all health categories.";
    plantsGrid.innerHTML = `<div class="loading-state">Loading all plants...</div>`;

    try {
      const data = await ArchiveUI.fetchJson("/api/plants");
      plantsGrid.innerHTML = data.plants.map(ArchiveUI.renderPlantCard).join("");
    } catch (err) {
      plantsGrid.innerHTML = `<div class="empty-state">${ArchiveUI.escapeHtml(err.message)}</div>`;
    }
  }

  async function selectCategory(categoryId) {
    activeCategoryId = categoryId;
    renderCategories();

    const url = new URL(window.location.href);
    url.searchParams.set("category_id", String(categoryId));
    window.history.replaceState({}, "", url.toString());

    plantsGrid.innerHTML = `<div class="loading-state">Filtering medicinal plants...</div>`;

    try {
      const data = await ArchiveUI.fetchJson(
        `/api/categories/${encodeURIComponent(categoryId)}/plants`
      );
      titleEl.textContent = `${data.category.category_name} (${data.count})`;
      descEl.textContent = data.category.description;

      if (!data.plants.length) {
        plantsGrid.innerHTML = `<div class="empty-state">No medicinal plants are currently linked to this category.</div>`;
        return;
      }
      plantsGrid.innerHTML = data.plants.map(ArchiveUI.renderPlantCard).join("");
    } catch (err) {
      titleEl.textContent = "Category Unavailable";
      descEl.textContent = "";
      plantsGrid.innerHTML = `<div class="empty-state">${ArchiveUI.escapeHtml(err.message)}</div>`;
    }
  }

  showAllBtn.addEventListener("click", showAllPlants);

  try {
    const data = await ArchiveUI.fetchJson("/api/categories");
    categories = data.categories || [];
    renderCategories();

    const initialCatId = new URLSearchParams(window.location.search).get("category_id");
    if (initialCatId && /^\d+$/.test(initialCatId)) {
      await selectCategory(Number(initialCatId));
    } else if (categories.length) {
      await selectCategory(categories[0].category_id);
    } else {
      await showAllPlants();
    }
  } catch (err) {
    categoriesList.innerHTML = `<div class="empty-state">${ArchiveUI.escapeHtml(err.message)}</div>`;
  }
});
