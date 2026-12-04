const dialog = document.querySelector("[data-image-zoom-dialog]");
const zoomedImage = dialog?.querySelector("[data-image-zoom-target]");
const closeButton = dialog?.querySelector("[data-image-zoom-close]");

if (
    dialog instanceof HTMLDialogElement
    && zoomedImage instanceof HTMLImageElement
    && closeButton instanceof HTMLButtonElement
) {
    let activeImage = null;

    const openZoom = (image) => {
        const zoomUrl = image.dataset.zoom;
        if (!zoomUrl || dialog.open) return;

        activeImage = image;
        zoomedImage.src = zoomUrl;
        zoomedImage.alt = image.alt;
        dialog.showModal();
    };

    document.addEventListener("click", (event) => {
        if (!(event.target instanceof Element)) return;

        const image = event.target.closest(".post-content img[data-zoom]");
        if (image instanceof HTMLImageElement) {
            openZoom(image);
        }
    });

    document.addEventListener("keydown", (event) => {
        if (event.key !== "Enter" && event.key !== " ") return;

        const image = event.target;
        if (
            !(image instanceof HTMLImageElement)
            || !image.matches(".post-content img[data-zoom]")
        ) {
            return;
        }

        event.preventDefault();
        openZoom(image);
    });

    closeButton.addEventListener("click", () => dialog.close());

    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) dialog.close();
    });

    dialog.addEventListener("close", () => {
        zoomedImage.removeAttribute("src");
        activeImage?.focus({ preventScroll: true });
        activeImage = null;
    });
}
