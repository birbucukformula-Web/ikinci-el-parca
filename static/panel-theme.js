const panelRoot = document.documentElement;
panelRoot.dataset.theme = localStorage.getItem("tema") === "koyu" ? "dark" : "light";
document.addEventListener("DOMContentLoaded", () => {
    document.querySelector(".theme-toggle")?.addEventListener("click", () => {
        const dark = panelRoot.dataset.theme !== "dark";
        panelRoot.dataset.theme = dark ? "dark" : "light";
        localStorage.setItem("tema", dark ? "koyu" : "acik");
    });
});
