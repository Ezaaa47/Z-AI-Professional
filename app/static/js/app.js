document.addEventListener("click", async (event) => {
  const copyButton = event.target.closest("[data-copy-result]");
  if (copyButton) {
    const text = document.querySelector(".result-text")?.innerText || "";
    try {
      await navigator.clipboard.writeText(text);
      copyButton.textContent = "Copied ✓";
    } catch {
      copyButton.textContent = "Copy unavailable";
    }
  }
});
