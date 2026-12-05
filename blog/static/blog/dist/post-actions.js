document.addEventListener("click", async (event) => {
    const shareButton = event.target.closest("[data-share-preview-link]");
    if (shareButton) {
        const dialog = document.getElementById("dashboard-share-dialog");
        const linkInput = document.getElementById("dashboard-share-link");
        const status = dialog.querySelector("[data-share-status]");

        linkInput.value = shareButton.dataset.sharePreviewLink;
        status.textContent = "";
        dialog.showModal();
        return;
    }

    const copyButton = event.target.closest("[data-copy-share-link]");
    if (copyButton) {
        const dialog = copyButton.closest(".dashboard-share-dialog");
        const linkInput = dialog.querySelector(".dashboard-share-link-input");
        const status = dialog.querySelector("[data-share-status]");

        try {
            await navigator.clipboard.writeText(linkInput.value);
            status.textContent = "Link copiado.";
        } catch {
            linkInput.focus();
            linkInput.select();
            status.textContent = "Não foi possível copiar automaticamente. O link foi selecionado para cópia manual.";
        }
        return;
    }

    if (event.target.matches(".dashboard-share-dialog")) {
        event.target.close();
    }
});
