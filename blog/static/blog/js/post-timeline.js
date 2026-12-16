const content = document.querySelector("#post-content");
const lists = [...document.querySelectorAll("[data-timeline-list]")];
const emptyMessages = [...document.querySelectorAll("[data-timeline-empty]")];

if (content && lists.length && emptyMessages.length) {
    const headings = [...content.querySelectorAll("h2, h3")];
    const slugCounts = new Map();
    const linksById = new Map();

    for (const heading of headings) {
        const baseId = heading.textContent
            .trim()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .toLowerCase()
            .replace(/[^a-z0-9]+/g, "-")
            .replace(/^-|-$/g, "") || "secao";
        const count = slugCounts.get(baseId) ?? 0;
        slugCounts.set(baseId, count + 1);
        heading.id = count === 0 ? baseId : `${baseId}-${count + 1}`;

        const links = [];
        for (const list of lists) {
            const item = document.createElement("li");
            item.dataset.level = heading.tagName === "H3" ? "3" : "2";
            const link = document.createElement("a");
            link.href = `#${heading.id}`;
            link.textContent = heading.textContent.trim();
            item.append(link);
            list.append(item);
            links.push(link);
        }
        linksById.set(heading.id, links);
    }

    for (const emptyMessage of emptyMessages) {
        emptyMessage.hidden = headings.length > 0;
    }

    if ("IntersectionObserver" in window && headings.length > 0) {
        const observer = new IntersectionObserver(
            (entries) => {
                for (const entry of entries) {
                    if (!entry.isIntersecting) continue;

                    for (const links of linksById.values()) {
                        for (const link of links) {
                            link.removeAttribute("aria-current");
                        }
                    }
                    for (const link of linksById.get(entry.target.id) ?? []) {
                        link.setAttribute("aria-current", "location");
                    }
                }
            },
            { rootMargin: "0px 0px -75% 0px" },
        );

        for (const heading of headings) observer.observe(heading);
    }
}
