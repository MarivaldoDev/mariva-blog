import { EditorView, basicSetup } from "codemirror";
import { markdown } from "@codemirror/lang-markdown";

import { python } from "@codemirror/lang-python";
import { javascript } from "@codemirror/lang-javascript";

import {
    HighlightStyle,
    StreamLanguage,
    syntaxHighlighting,
} from "@codemirror/language";
import { csharp } from "@codemirror/legacy-modes/mode/clike";
import { shell } from "@codemirror/legacy-modes/mode/shell";
import { tags } from "@lezer/highlight";


import "../css/markdown-editor.css";

const shellLanguage = StreamLanguage.define(shell);
const csharpLanguage = StreamLanguage.define(csharp);

const editorHighlighting = syntaxHighlighting(
    HighlightStyle.define([
        { tag: tags.keyword, color: "#ff7ab2", fontWeight: "700" },
        { tag: tags.operator, color: "#f78c6c" },
        { tag: tags.string, color: "#c3e88d" },
        { tag: tags.number, color: "#f78c6c" },
        { tag: tags.bool, color: "#ff9cac", fontWeight: "700" },
        { tag: tags.function(tags.variableName), color: "#82aaff" },
        { tag: tags.variableName, color: "#f8f8f2" },
        { tag: [tags.typeName, tags.className], color: "#80cbc4" },
        { tag: tags.comment, color: "#8fa1b3", fontStyle: "italic" },
        { tag: tags.heading, color: "#ffd166", fontWeight: "700" },
        { tag: tags.link, color: "#7dd3fc", textDecoration: "underline" },
    ])
);

const codeLanguages = (info) => {
    const language = info.trim().toLowerCase();

    const languages = {
        python: python().language,
        py: python().language,
        bash: shellLanguage,
        sh: shellLanguage,
        shell: shellLanguage,
        javascript: javascript().language,
        js: javascript().language,
        csharp: csharpLanguage,
        cs: csharpLanguage,
        "c#": csharpLanguage,
    };

    return languages[language] ?? null;
};

function updateMarkdownPreview(content) {
    const preview = document.querySelector(".markdown-preview");
    const previewUrl = window.MARKDOWN_PREVIEW_URL;

    if (!preview || !previewUrl) {
        return;
    }

    const csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');

    fetch(previewUrl, {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            "X-CSRFToken": csrfInput?.value ?? "",
        },
        body: new URLSearchParams({ content }),
    })
        .then((response) => {
            if (!response.ok) {
                throw new Error("Não foi possível gerar a prévia.");
            }

            return response.json();
        })
        .then((data) => {
            preview.innerHTML = data.html || '<p class="markdown-preview-empty">A prévia aparecerá aqui enquanto você escreve.</p>';
        })
        .catch((error) => {
            preview.innerHTML = `<p class="markdown-preview-empty markdown-preview-error">${error.message}</p>`;
        });
}

function setupMarkdownPreview(textarea, editor) {
    const workbench = document.querySelector(".markdown-workbench");
    const modeButtons = document.querySelectorAll("[data-editor-mode]");

    modeButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const mode = button.dataset.editorMode;
            workbench.dataset.mode = mode;
            modeButtons.forEach((item) => {
                const isActive = item === button;
                item.classList.toggle("active", isActive);
                item.setAttribute("aria-pressed", String(isActive));
            });
            editor.requestMeasure();

            if (mode === "preview") {
                updateMarkdownPreview(editor.state.doc.toString());
            }
        });
    });

    textarea.form?.addEventListener("submit", () => {
        textarea.value = editor.state.doc.toString();
    });
}

function updateUploadStatus(status, message, state) {
    status.textContent = message;
    status.classList.remove("upload-feedback-success", "upload-feedback-error");
    status.classList.add(`upload-feedback-${state}`);
    status.setAttribute("role", state === "error" ? "alert" : "status");
}

function setupMarkdownImport(editor) {
    const uploadButton = document.querySelector("[data-upload-markdown]");
    const fileInput = document.querySelector("[data-markdown-file]");
    const status = document.querySelector("[data-markdown-upload-status]");

    if (
        !uploadButton
        || !(fileInput instanceof HTMLInputElement)
        || !(status instanceof HTMLElement)
    ) {
        return;
    }

    uploadButton.addEventListener("click", () => fileInput.click());

    fileInput.addEventListener("change", async () => {
        const file = fileInput.files?.[0];
        if (!file) {
            return;
        }

        try {
            if (!/\.(md|markdown)$/i.test(file.name)) {
                throw new Error("Selecione um arquivo .md ou .markdown.");
            }

            const content = await file.text();
            editor.dispatch({
                changes: {
                    from: 0,
                    to: editor.state.doc.length,
                    insert: content,
                },
            });

            document.querySelector('[data-editor-mode="edit"]')?.click();
            editor.focus();
            updateUploadStatus(status, `Arquivo "${file.name}" importado.`, "success");
        } catch (error) {
            updateUploadStatus(
                status,
                error instanceof Error
                    ? error.message
                    : "Não foi possível ler o arquivo Markdown.",
                "error"
            );
        } finally {
            fileInput.value = "";
        }
    });
}


function setupImageUpload(editor) {
    const uploadButton = document.querySelector("[data-upload-image]");
    const fileInput = document.querySelector("[data-image-file]");
    const status = document.querySelector("[data-image-upload-status]");

    if (
        !uploadButton
        || !(fileInput instanceof HTMLInputElement)
        || !(status instanceof HTMLElement)
    ) {
        return;
    }

    let savedSelection = null;

    uploadButton.addEventListener("click", () => {
        // Guarda a posição do cursor antes de abrir o seletor.
        savedSelection = editor.state.selection.main;
        fileInput.click();
    });

    fileInput.addEventListener("change", async () => {
        const file = fileInput.files?.[0];

        if (!file) {
            savedSelection = null;
            return;
        }

        const previousEditable = editor.contentDOM.getAttribute("contenteditable");

        try {
            if (!file.type.startsWith("image/")) {
                throw new Error("Selecione um arquivo de imagem.");
            }

            const uploadUrl = window.MARKDOWN_IMAGE_UPLOAD_URL;

            if (!uploadUrl) {
                throw new Error("URL de upload não configurada.");
            }

            const csrfInput = document.querySelector(
                'input[name="csrfmiddlewaretoken"]'
            );

            if (!csrfInput?.value) {
                throw new Error("Token CSRF não encontrado.");
            }

            // Impede alterações no documento durante o upload.
            editor.contentDOM.setAttribute("contenteditable", "false");

            const formData = new FormData();
            formData.append("image", file);

            const response = await fetch(uploadUrl, {
                method: "POST",
                headers: {
                    "X-CSRFToken": csrfInput.value,
                },
                body: formData,
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Não foi possível enviar a imagem."
                );
            }

            if (typeof data.uuid !== "string" || !data.uuid) {
                throw new Error("O servidor não retornou a URL da imagem.");
            }

            // Insere a sintaxe Markdown na posição salva.
            const markdown = `![Imagem](image:${data.uuid})`;
            const from = savedSelection?.from ?? editor.state.selection.main.from;
            const to = savedSelection?.to ?? editor.state.selection.main.to;

            editor.dispatch({
                changes: {
                    from,
                    to,
                    insert: markdown,
                },
                selection: {
                    anchor: from + markdown.length,
                },
            });

            editor.focus();
            updateUploadStatus(status, "Imagem inserida no conteúdo.", "success");

        } catch (error) {
            updateUploadStatus(
                status,
                error instanceof Error
                    ? error.message
                    : "Ocorreu um erro ao enviar a imagem.",
                "error"
            );

        } finally {
            // Restaura a edição do CodeMirror.
            if (previousEditable === null) {
                editor.contentDOM.removeAttribute("contenteditable");
            } else {
                editor.contentDOM.setAttribute(
                    "contenteditable",
                    previousEditable
                );
            }

            fileInput.value = "";
            savedSelection = null;
        }
    });
}


function initializeMarkdownEditor() {
    const textarea = document.querySelector(
        'textarea[name="content"]'
    );

    if (!textarea || textarea.dataset.codemirrorInitialized) {
        return;
    }

    const container = document.createElement("div");
    container.className = "markdown-editor";

    textarea.parentNode.insertBefore(container, textarea);

    const editor = new EditorView({
        doc: textarea.value,
        extensions: [
            basicSetup,
            markdown({codeLanguages,}),
            editorHighlighting,
            EditorView.lineWrapping,
            EditorView.updateListener.of((update) => {
                if (update.docChanged) {
                    textarea.value = update.state.doc.toString();
                }
            }),
        ],
        parent: container,
    });

    setupMarkdownPreview(textarea, editor);
    setupMarkdownImport(editor);
    setupImageUpload(editor);

    textarea.dataset.codemirrorInitialized = "true";
    textarea.style.display = "none";
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        initializeMarkdownEditor
    );
} else {
    initializeMarkdownEditor();
}
