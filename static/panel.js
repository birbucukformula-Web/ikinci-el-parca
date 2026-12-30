const rail = document.querySelector("#rail");
const filters = document.getElementById("changelist-filter");
if (filters) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "filter-toggle";
    button.textContent = filters.querySelector("#changelist-filter-extra-actions h3 a:not(.hidelink,.viewlink)") ? "Etkin filtreler" : "Filtreler";
    button.setAttribute("aria-expanded", "false");
    button.onclick = () => button.setAttribute("aria-expanded", String(filters.classList.toggle("expanded")));
    filters.prepend(button);
}
if (rail) {
    const trigger = document.querySelector("[aria-controls=rail]");
    const profile = document.querySelector("#profile-menu");
    function toggleRail(open) {
        document.body.classList.toggle("rail-open", open);
        trigger.setAttribute("aria-expanded", String(open));
        rail.inert = !open && mobile.matches;
        document.querySelector("#main").inert = open;
        if (open) rail.querySelector(".rail-toggle").focus();
        else trigger.focus();
    }
    const mobile = matchMedia("(max-width: 960px)");
    rail.inert = mobile.matches;
    mobile.addEventListener("change", () => toggleRail(false));
    trigger.onclick = () => toggleRail(true);
    rail.querySelector(".rail-toggle").onclick = document.querySelector("#shade").onclick = () => toggleRail(false);
    document.addEventListener("keydown", e => {
        if (e.key === "Escape") {
            if (document.body.classList.contains("rail-open")) toggleRail(false);
            profile.open = false;
        }
    });
    document.addEventListener("click", e => { if (!profile.contains(e.target)) profile.open = false; });
}
