(function () {
  "use strict";

  const siteData = window.SITE_DATA;

  function $(selector) {
    return document.querySelector(selector);
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function setOptions(select, items, mapFn) {
    if (!select) return;
    select.innerHTML = items
      .map((item, index) => {
        const mapped = mapFn(item, index);
        return `<option value="${escapeHtml(mapped.value)}">${escapeHtml(mapped.label)}</option>`;
      })
      .join("");
  }

  function buildTable(rows) {
    if (!rows || !rows.length) {
      return `<div class="empty-state">No rows available for this dataset.</div>`;
    }

    const columns = Object.keys(rows[0]);
    return `
      <table>
        <thead>
          <tr>${columns.map((column) => `<th>${escapeHtml(column)}</th>`).join("")}</tr>
        </thead>
        <tbody>
          ${rows
            .map(
              (row) => `
                <tr>
                  ${columns.map((column) => `<td>${escapeHtml(row[column])}</td>`).join("")}
                </tr>
              `,
            )
            .join("")}
        </tbody>
      </table>
    `;
  }

  function buildDownloadCards(items) {
    if (!items || !items.length) {
      return '<div class="empty-state">No downloadable datasets available.</div>';
    }

    return items
      .map(
        (item) => `
          <a class="download-card" href="${escapeHtml(item.relativePath)}" target="_blank" rel="noopener noreferrer">
            <p class="eyebrow">Dataset</p>
            <h4>${escapeHtml(item.file)}</h4>
            <p>Open or download the CSV file.</p>
          </a>
        `,
      )
      .join("");
  }

  function renderHeroStats() {
    const target = $("#hero-stats");
    if (!target || !siteData) return;

    const stats = [
      { label: "Data Facts", value: siteData.facts.all.length },
      { label: "Generated Stories", value: siteData.stories.all.length },
      { label: "Metric Views", value: siteData.metrics.sections.length },
      { label: "Code Notebooks", value: siteData.code.notebooks.length },
    ];

    target.innerHTML = stats
      .map(
        (stat) => `
          <article class="metric-chip">
            <strong>${escapeHtml(stat.value)}</strong>
            <span>${escapeHtml(stat.label)}</span>
          </article>
        `,
      )
      .join("");
  }

  function renderFactsPage() {
    const topicSelect = $("#facts-topic-select");
    const summary = $("#facts-summary");
    const list = $("#facts-list");
    const downloads = $("#facts-downloads");
    if (!topicSelect || !summary || !list) return;

    setOptions(
      topicSelect,
      [{ topic: "all", count: siteData.facts.all.length }, ...siteData.facts.topics],
      (item) => ({
        value: item.topic,
        label: item.topic === "all" ? `All topics (${item.count})` : `${item.topic} (${item.count})`,
      }),
    );

    function renderFacts() {
      const selectedTopic = topicSelect.value;
      const topicGroup =
        selectedTopic === "all"
          ? { topic: "All topics", count: siteData.facts.all.length, items: siteData.facts.all }
          : siteData.facts.topics.find((item) => item.topic === selectedTopic);

      summary.textContent = `${topicGroup.count} facts available in ${topicGroup.topic}.`;
      list.innerHTML = topicGroup.items
        .map(
          (fact) => `
            <article class="fact-card">
              <div class="fact-meta">
                <span class="pill">${escapeHtml(fact.fact_id)}</span>
                <span>${escapeHtml(fact.district)}</span>
                <span>${escapeHtml(fact.year)}</span>
              </div>
              <h4>${escapeHtml(fact.topic)}</h4>
              <p>${escapeHtml(fact.fact_text)}</p>
            </article>
          `,
        )
        .join("");
    }

    topicSelect.addEventListener("change", renderFacts);
    renderFacts();
    if (downloads) {
      downloads.innerHTML = buildDownloadCards(siteData.downloads.facts);
    }
  }

  function renderStoriesPage() {
    const conditionSelect = $("#stories-condition-select");
    const itemSelect = $("#stories-item-select");
    const meta = $("#stories-meta");
    const card = $("#story-card");
    const downloads = $("#stories-downloads");
    if (!conditionSelect || !itemSelect || !meta || !card) return;

    setOptions(conditionSelect, siteData.stories.conditions, (item) => ({
      value: item.condition,
      label: `${item.condition} (${item.count})`,
    }));

    function syncItemOptions() {
      const selectedCondition = conditionSelect.value;
      const conditionBlock = siteData.stories.conditions.find((item) => item.condition === selectedCondition);
      setOptions(itemSelect, conditionBlock.items, (item) => ({
        value: item.fact_id,
        label: `${item.fact_id} · ${item.topic} · ${item.district}`,
      }));
    }

    function renderStory() {
      const selectedCondition = conditionSelect.value;
      const selectedFactId = itemSelect.value;
      const conditionBlock = siteData.stories.conditions.find((item) => item.condition === selectedCondition);
      const story = conditionBlock.items.find((item) => item.fact_id === selectedFactId) ?? conditionBlock.items[0];

      meta.textContent = `${conditionBlock.count} generated stories available for the ${selectedCondition} profile.`;
      card.innerHTML = `
        <div class="story-meta">
          <span class="pill">${escapeHtml(story.fact_id)}</span>
          <span>${escapeHtml(story.topic)}</span>
          <span>${escapeHtml(story.district)}</span>
          <span>${escapeHtml(story.year)}</span>
        </div>
        <h4>Reference fact</h4>
        <p>${escapeHtml(story.fact_text)}</p>
        <h4>Generated story</h4>
        <p class="story-text">${escapeHtml(story.story)}</p>
      `;
    }

    conditionSelect.addEventListener("change", () => {
      syncItemOptions();
      renderStory();
    });
    itemSelect.addEventListener("change", renderStory);

    syncItemOptions();
    renderStory();
    if (downloads) {
      downloads.innerHTML = buildDownloadCards(siteData.downloads.stories);
    }
  }

  function renderMetricsPage() {
    const sectionSelect = $("#metrics-section-select");
    const meta = $("#metrics-meta");
    const wrap = $("#metrics-table-wrap");
    const downloads = $("#metrics-downloads");
    if (!sectionSelect || !meta || !wrap) return;

    setOptions(sectionSelect, siteData.metrics.sections, (item) => ({
      value: item.id,
      label: item.title,
    }));

    function renderMetrics() {
      const selectedId = sectionSelect.value;
      const section = siteData.metrics.sections.find((item) => item.id === selectedId);
      meta.textContent = section.description;
      wrap.innerHTML = buildTable(section.rows);
    }

    sectionSelect.addEventListener("change", renderMetrics);
    renderMetrics();
    if (downloads) {
      downloads.innerHTML = buildDownloadCards(siteData.downloads.metrics);
    }
  }

  function renderCodePage() {
    const meta = $("#code-meta");
    const cells = $("#code-cells");
    if (!meta || !cells) return;

    meta.textContent = `Open the copied notebooks directly from the supplementary code folder.`;
    cells.innerHTML = siteData.code.notebooks
      .map(
        (notebook) => `
          <a class="code-link-card" href="${escapeHtml(notebook.relativePath)}" target="_blank" rel="noopener noreferrer">
            <p class="eyebrow">Notebook File</p>
            <h4>${escapeHtml(notebook.title)}</h4>
            <p>${escapeHtml(notebook.file)}</p>
          </a>
        `,
      )
      .join("");
  }

  function init() {
    if (!siteData) {
      document.body.innerHTML =
        '<main class="main-content"><div class="empty-state">Unable to load the supplementary website data.</div></main>';
      return;
    }

    renderHeroStats();
    renderFactsPage();
    renderStoriesPage();
    renderMetricsPage();
    renderCodePage();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
