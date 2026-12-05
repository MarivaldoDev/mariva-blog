document.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-copy-preview-link]");
    if (!button) return;

    try {
        await navigator.clipboard.writeText(button.dataset.copyPreviewLink);
        button.title = "Link copiado!";
    } catch {
        window.prompt(
            "Não foi possível copiar automaticamente. Copie o link:",
            button.dataset.copyPreviewLink
        );
    }
});
