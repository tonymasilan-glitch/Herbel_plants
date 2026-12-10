/**
 * Dynamic Search Module — queries SQLite live via GET /api/search?q=<query>.
 */

document.addEventListener("DOMContentLoaded", () => {
  if (document.body.dataset.page !== "search") return;

  const form = document.getElementById("archiveSearchForm");
  const input = document.getElementById("searchInput");
  const clearBtn = document.getElementById("clearSearchBtn");
  const statusText = document.getElementById("searchStatusText");
  const resultsGrid = document.getElementById("searchResultsGrid");

  let debounceTimer = null;

  async function executeSearch(rawQuery) {
    const cleaned = String(rawQuery || "").trim();
    resultsGrid.innerHTML = `<div class="loading-state">Searching SQLite archive...</div>`;

    try {
      const url = `/api/search?q=${encodeURIComponent(cleaned)}`;
      const data = await ArchiveUI.fetchJson(url);

      if (cleaned) {
        statusText.textContent = `Found ${data.count} matching ${
          data.count === 1 ? "plant" : "plants"
        } for "${cleaned}".`;
      } else {
        statusText.textContent = `Showing all ${data.count} medicinal plants in the archive.`;
      }

      if (!data.plants.length) {
        resultsGrid.innerHTML = `
          <div class="empty-state" style="grid-column: 1 / -1;">
            <h3>No Matching Medicinal Plants Found</h3>
            <p>We could not find any records matching "<strong>${ArchiveUI.escapeHtml(
              cleaned
            )}</strong>". Try searching by a common name (Tulsi), scientific name (Curcuma), regional name (Manjal), or benefit (digestion).</p>
            <button type="button" class="btn btn-outline btn-sm" id="inlineResetSearch">Reset Search</button>
          </div>
        `;
        const inlineReset = document.getElementById("inlineResetSearch");
        if (inlineReset) {
          inlineReset.addEventListener("click", () => {
            input.value = "";
            updateUrl("");
            executeSearch("");
          });
        }
        return;
      }

      resultsGrid.innerHTML = data.plants.map(ArchiveUI.renderPlantCard).join("");
    } catch (err) {
      resultsGrid.innerHTML = `<div class="empty-state" style="grid-column: 1 / -1;">${ArchiveUI.escapeHtml(
        err.message
      )}</div>`;
    }
  }

  function updateUrl(query) {
    const url = new URL(window.location.href);
    if (query.trim()) {
      url.searchParams.set("q", query.trim());
    } else {
      url.searchParams.delete("q");
    }
    window.history.replaceState({}, "", url.toString());
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    clearTimeout(debounceTimer);
    updateUrl(input.value);
    executeSearch(input.value);
  });

  input.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      updateUrl(input.value);
      executeSearch(input.value);
    }, 260);
  });

  clearBtn.addEventListener("click", () => {
    input.value = "";
    input.focus();
    updateUrl("");
    executeSearch("");
  });

  // Read initial ?q= parameter if navigated from Home page
  const initialQuery = new URLSearchParams(window.location.search).get("q") || "";
  input.value = initialQuery;
  executeSearch(initialQuery);
});
