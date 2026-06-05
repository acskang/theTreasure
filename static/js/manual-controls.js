(() => {
  const STORAGE_KEY = "manualSidebarCollapsed";

  function getStageFileMap() {
    const script = document.getElementById("manual-stage-file-map");
    if (!script) {
      return {};
    }
    try {
      return JSON.parse(script.textContent);
    } catch {
      return {};
    }
  }

  function syncDocumentOptions(stageSelect, docSelect, fileMap) {
    if (!stageSelect || !docSelect) {
      return;
    }
    const selectedStage = stageSelect.value;
    const selectedDoc = docSelect.dataset.selectedDoc;
    const options = fileMap[selectedStage] || [];
    docSelect.innerHTML = "";
    options.forEach((item) => {
      const option = document.createElement("option");
      option.value = item.value;
      option.textContent = item.label;
      option.selected = item.value === selectedDoc;
      docSelect.appendChild(option);
    });
  }

  function getStoredCollapsed() {
    try {
      return window.localStorage.getItem(STORAGE_KEY) === "true";
    } catch {
      return false;
    }
  }

  function storeCollapsed(collapsed) {
    try {
      window.localStorage.setItem(STORAGE_KEY, collapsed ? "true" : "false");
    } catch {
      return;
    }
  }

  function applySidebarState(layout, toggle, collapsed) {
    if (!layout || !toggle) {
      return;
    }
    layout.classList.toggle("manual-layout--sidebar-collapsed", collapsed);
    toggle.setAttribute("aria-expanded", collapsed ? "false" : "true");
    toggle.textContent = collapsed ? "목록 펼치기" : "목록 접기";
  }

  document.addEventListener("DOMContentLoaded", () => {
    const fileMap = getStageFileMap();
    const stageSelect = document.querySelector("[data-manual-stage-select]");
    const docSelect = document.querySelector("[data-manual-doc-select]");
    syncDocumentOptions(stageSelect, docSelect, fileMap);
    stageSelect?.addEventListener("change", () => {
      if (docSelect) {
        docSelect.dataset.selectedDoc = "";
      }
      syncDocumentOptions(stageSelect, docSelect, fileMap);
    });

    const layout = document.querySelector("[data-manual-layout]");
    const toggle = document.querySelector("[data-manual-sidebar-toggle]");
    applySidebarState(layout, toggle, getStoredCollapsed());
    toggle?.addEventListener("click", () => {
      const collapsed = !layout.classList.contains("manual-layout--sidebar-collapsed");
      applySidebarState(layout, toggle, collapsed);
      storeCollapsed(collapsed);
    });
  });
})();
