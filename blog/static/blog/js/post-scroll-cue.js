const cue = document.querySelector("[data-article-scroll-cue]");
const button = document.querySelector("[data-scroll-to-content]");
const content = document.querySelector("#post-content");
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if (cue && button && content) {
    const icon = cue.querySelector(".article-scroll-cue-icon");

    const hideCue = () => {
        if (cue.hidden) {
            return;
        }

        cue.hidden = true;

        if (!prefersReducedMotion && window.anime) {
            window.anime.remove(icon);
        }
    };

    button.addEventListener("click", () => {
        content.scrollIntoView({
            behavior: prefersReducedMotion ? "auto" : "smooth",
            block: "start",
        });
        hideCue();
    });

    window.addEventListener("scroll", () => {
        if (window.scrollY > 120 || content.getBoundingClientRect().top < window.innerHeight * 0.8) {
            hideCue();
        }
    }, { passive: true });

    if (!prefersReducedMotion && window.anime && icon) {
        window.anime({
            targets: icon,
            translateY: [0, 6],
            opacity: [0.55, 1],
            duration: 900,
            easing: "easeInOutSine",
            direction: "alternate",
            loop: true,
        });
    }
}
