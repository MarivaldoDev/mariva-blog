const content = document.querySelector("#post-content");
const list = document.querySelector("[data-timeline-list]");
const emptyMessage = document.querySelector("[data-timeline-empty]");

if (content && list && emptyMessage) {
    const headings = [...content.querySelectorAll("h2, h3")];
    const slugCounts = new Map();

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

        const item = document.createElement("li");
        item.dataset.level = heading.tagName === "H3" ? "3" : "2";
        const link = document.createElement("a");
        link.href = `#${heading.id}`;
        link.textContent = heading.textContent.trim();
        item.append(link);
        list.append(item);
    }

    emptyMessage.hidden = headings.length > 0;

    if ("IntersectionObserver" in window && headings.length > 0) {
        const links = new Map(
            [...list.querySelectorAll("a")].map((link) => [link.hash.slice(1), link]),
        );
        const observer = new IntersectionObserver(
            (entries) => {
                for (const entry of entries) {
                    if (!entry.isIntersecting) continue;

                    for (const link of links.values()) {
                        link.removeAttribute("aria-current");
                    }
                    links.get(entry.target.id)?.setAttribute("aria-current", "location");
                }
            },
            { rootMargin: "0px 0px -75% 0px" },
        );

        for (const heading of headings) observer.observe(heading);
    }
}
