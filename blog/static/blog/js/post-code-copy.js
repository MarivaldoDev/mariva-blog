const copyIcon = `
    <svg aria-hidden="true" viewBox="0 0 24 24">
        <rect x="8" y="8" width="12" height="13" rx="2"></rect>
        <path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"></path>
    </svg>
`;
const successIcon = `
    <svg aria-hidden="true" viewBox="0 0 24 24">
        <path d="m5 12 4 4L19 6"></path>
    </svg>
`;

for (const code of document.querySelectorAll(".post-content pre > code")) {
    const block = code.parentElement;
    if (!(block instanceof HTMLElement)) continue;

    const button = document.createElement("button");
    button.className = "code-copy-button";
    button.type = "button";
    button.setAttribute("aria-label", "Copiar código");
    button.title = "Copiar código";
    button.innerHTML = `${copyIcon}<span class="code-copy-label"></span>`;
    block.append(button);

    const label = button.querySelector(".code-copy-label");
    let resetTimeout;

    button.addEventListener("click", async () => {
        window.clearTimeout(resetTimeout);
        button.disabled = true;

        try {
            if (navigator.clipboard?.writeText) {
                await navigator.clipboard.writeText(code.textContent ?? "");
            } else {
                const temporaryInput = document.createElement("textarea");
                temporaryInput.value = code.textContent ?? "";
                temporaryInput.setAttribute("readonly", "");
                temporaryInput.style.position = "fixed";
                temporaryInput.style.opacity = "0";
                document.body.append(temporaryInput);
                let copied = false;
                try {
                    temporaryInput.select();
                    copied = document.execCommand("copy");
                } finally {
                    temporaryInput.remove();
                }

                if (!copied) throw new Error("O navegador recusou a cópia.");
            }

            button.dataset.state = "copied";
            button.setAttribute("aria-label", "Código copiado");
            label.textContent = "Copiado";
            button.querySelector("svg").outerHTML = successIcon;
        } catch (error) {
            console.error("Não foi possível copiar o bloco de código.", error);
            button.dataset.state = "error";
            button.setAttribute("aria-label", "Não foi possível copiar o código");
            label.textContent = "Falha ao copiar";
        } finally {
            button.disabled = false;
            resetTimeout = window.setTimeout(() => {
                delete button.dataset.state;
                button.setAttribute("aria-label", "Copiar código");
                label.textContent = "";
                button.querySelector("svg").outerHTML = copyIcon;
            }, 2000);
        }
    });
}
