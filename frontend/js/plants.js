/**
 * Handles Home page dynamic sections, All Plants directory, and Plant Details monograph.
 */

async function initHomePage() {
  const featuredGrid = document.getElementById("featuredPlantsGrid");
  const categoriesGrid = document.getElementById("homeCategoriesGrid");
  const recentGrid = document.getElementById("recentPlantsGrid");
  const statPlantCount = document.getElementById("statPlantCount");
  const statCategoryCount = document.getElementById("statCategoryCount");

  try {
    const [allPlantsData, featuredData, recentData, categoriesData] = await Promise.all([
      ArchiveUI.fetchJson("/api/plants"),
      ArchiveUI.fetchJson("/api/plants?featured=true"),
      ArchiveUI.fetchJson("/api/plants?recent=6"),
      ArchiveUI.fetchJson("/api/categories"),
    ]);

    if (statPlantCount) statPlantCount.textContent = String(allPlantsData.count);
    if (statCategoryCount) statCategoryCount.textContent = String(categoriesData.count);

    if (featuredGrid) {
      featuredGrid.innerHTML = featuredData.plants.map(ArchiveUI.renderPlantCard).join("");
    }

    if (categoriesGrid) {
      categoriesGrid.innerHTML = categoriesData.categories
        .map((cat) => ArchiveUI.renderCategoryCard(cat, false, true))
        .join("");
    }

    if (recentGrid) {
      recentGrid.innerHTML = recentData.plants.map(ArchiveUI.renderPlantCard).join("");
    }
  } catch (err) {
    const errorHtml = `<div class="empty-state">Unable to load archive data. Please verify the Python server is running.</div>`;
    if (featuredGrid) featuredGrid.innerHTML = errorHtml;
    if (categoriesGrid) categoriesGrid.innerHTML = errorHtml;
    if (recentGrid) recentGrid.innerHTML = errorHtml;
  }
}

async function initAllPlantsPage() {
  const grid = document.getElementById("allPlantsGrid");
  const heading = document.getElementById("plantsCountHeading");
  if (!grid) return;

  try {
    const data = await ArchiveUI.fetchJson("/api/plants");
    if (heading) {
      heading.textContent = `${data.count} Documented Medicinal Plants`;
    }
    if (!data.plants.length) {
      grid.innerHTML = `<div class="empty-state">No medicinal plants found in the database.</div>`;
      return;
    }
    grid.innerHTML = data.plants.map(ArchiveUI.renderPlantCard).join("");
  } catch (err) {
    grid.innerHTML = `<div class="empty-state">${ArchiveUI.escapeHtml(err.message)}</div>`;
  }
}

async function initPlantDetailPage() {
  const container = document.getElementById("plantDetailContainer");
  if (!container) return;

  const params = new URLSearchParams(window.location.search);
  const rawId = params.get("id");

  if (!rawId || !/^\d+$/.test(rawId)) {
    container.innerHTML = `
      <div class="empty-state">
        <h2>Invalid Plant Reference</h2>
        <p>The requested plant ID is missing or invalid.</p>
        <a href="plants.html" class="btn btn-primary">Return to Plant Directory</a>
      </div>
    `;
    return;
  }

  try {
    const data = await ArchiveUI.fetchJson(`/api/plants/${encodeURIComponent(rawId)}`);
    const p = data.plant;
    document.title = `${p.plant_name} (${p.scientific_name}) — Digital Archive`;

    const categoryBadges = (p.categories || [])
      .map(
        (cat) =>
          `<a class="badge" href="categories.html?category_id=${encodeURIComponent(
            cat.category_id
          )}">${ArchiveUI.escapeHtml(cat.category_name)}</a>`
      )
      .join("");

    container.innerHTML = `
      <div class="detail-layout">
        <div>
          <div class="detail-image-frame">
            <img src="${ArchiveUI.escapeHtml(p.image_path)}" alt="${ArchiveUI.escapeHtml(
      p.plant_name
    )} botanical specimen">
            <ul class="detail-meta-list">
              <li><strong>Plant ID:</strong> #${ArchiveUI.escapeHtml(p.plant_id)}</li>
              <li><strong>Scientific Name:</strong> <em>${ArchiveUI.escapeHtml(
                p.scientific_name
              )}</em></li>
              <li><strong>Regional / Local Names:</strong> ${ArchiveUI.escapeHtml(
                p.local_names
              )}</li>
              <li><strong>Categories:</strong> <div class="badge-row" style="margin:0.4rem 0 0;">${categoryBadges}</div></li>
            </ul>
          </div>
        </div>

        <div>
          <span class="eyebrow">Botanical Monograph</span>
          <h1 style="margin-bottom:0.25rem;">${ArchiveUI.escapeHtml(p.plant_name)}</h1>
          <p class="plant-scientific" style="font-size:1.15rem; margin-bottom:1.5rem;">${ArchiveUI.escapeHtml(
            p.scientific_name
          )}</p>

          <div class="info-panel">
            <h2>Plant Description</h2>
            <p style="margin-bottom:0;">${ArchiveUI.escapeHtml(p.description)}</p>
          </div>

          <div class="info-panel">
            <h2>Medicinal Uses</h2>
            <p style="margin-bottom:0;">${ArchiveUI.escapeHtml(p.medicinal_uses)}</p>
          </div>

          <div class="info-panel">
            <h2>Traditional Applications</h2>
            <p style="margin-bottom:0;">${ArchiveUI.escapeHtml(p.traditional_applications)}</p>
          </div>

          <div class="info-panel">
            <h2>Health Benefits &amp; Scientific Context</h2>
            <p style="margin-bottom:0;">${ArchiveUI.escapeHtml(p.health_benefits)}</p>
          </div>

          <div class="info-panel precaution-panel">
            <h2>Precautions &amp; Safety Guidance</h2>
            <p style="margin-bottom:0;">${ArchiveUI.escapeHtml(p.precautions)}</p>
          </div>

          ${
            p.source_reference
              ? `<div class="info-panel">
                   <h2>Information Source / Reference</h2>
                   <p style="margin-bottom:0; color: var(--color-text-muted);">${ArchiveUI.escapeHtml(
                     p.source_reference
                   )}</p>
                 </div>`
              : ""
          }

          <div class="disclaimer-box">
            <strong>Educational Notice:</strong> This profile is for educational reference only and is not a substitute for professional medical advice, diagnosis, or treatment.
          </div>
        </div>
      </div>
    `;
  } catch (err) {
    container.innerHTML = `
      <div class="empty-state">
        <h2>Plant Not Found</h2>
        <p>${ArchiveUI.escapeHtml(err.message)}</p>
        <a href="plants.html" class="btn btn-primary">Browse All Plants</a>
      </div>
    `;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const page = document.body.dataset.page;
  if (page === "home") initHomePage();
  if (page === "plants") initAllPlantsPage();
  if (page === "plant-details") initPlantDetailPage();
});
