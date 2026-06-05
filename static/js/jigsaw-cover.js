(() => {
  const STORAGE_KEY = "jigsawConfirmedPieces";

  function getConfirmedKeys() {
    try {
      return new Set(JSON.parse(window.localStorage.getItem(STORAGE_KEY) || "[]"));
    } catch {
      return new Set();
    }
  }

  function storeConfirmedKeys(keys) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify([...keys]));
    } catch {
      return;
    }
  }

  function syncOpenPieceInputs() {
    const openPieceIds = [...document.querySelectorAll("[data-jigsaw-cover]")]
      .filter((piece) => piece.classList.contains("is-open") || piece.classList.contains("is-confirmed"))
      .map((piece) => piece.dataset.jigsawPieceId)
      .filter(Boolean);
    document.querySelectorAll("[data-jigsaw-open-piece-ids]").forEach((input) => {
      input.value = openPieceIds.join(",");
    });
  }

  function setCoverState(piece, isOpen) {
    const button = piece.querySelector(".jigsaw-cover-button");
    if (!button) {
      return;
    }
    piece.classList.toggle("is-open", isOpen);
    button.textContent = isOpen ? "close" : "Open";
    button.setAttribute("aria-pressed", isOpen ? "true" : "false");
    button.setAttribute(
      "aria-label",
      isOpen ? "조각 다시 가리기" : "조각 열기"
    );
    syncOpenPieceInputs();
  }

  function confirmPiece(piece) {
    piece.classList.add("is-confirmed");
    piece.classList.remove("is-open");
    const key = piece.dataset.jigsawCoverKey;
    if (!key) {
      return;
    }
    const confirmedKeys = getConfirmedKeys();
    confirmedKeys.add(key);
    storeConfirmedKeys(confirmedKeys);
    syncOpenPieceInputs();
  }

  document.addEventListener("DOMContentLoaded", () => {
    const confirmedKeys = getConfirmedKeys();
    document.querySelectorAll("[data-jigsaw-cover]").forEach((piece) => {
      if (piece.dataset.jigsawCoverKey && confirmedKeys.has(piece.dataset.jigsawCoverKey)) {
        piece.classList.add("is-confirmed");
        syncOpenPieceInputs();
        return;
      }
      setCoverState(piece, false);
      piece.querySelector(".jigsaw-cover-button")?.addEventListener("click", () => {
        setCoverState(piece, !piece.classList.contains("is-open"));
      });
      piece.querySelector(".jigsaw-confirm-button")?.addEventListener("click", () => {
        confirmPiece(piece);
      });
    });
    syncOpenPieceInputs();
  });
})();
