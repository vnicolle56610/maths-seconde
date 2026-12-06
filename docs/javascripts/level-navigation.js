// Navigation commune entre les espaces Maths Nicolle.
(function () {
  "use strict";
  var levels = [
    ["Seconde", "/maths-seconde/"],
    ["Première spécialité", "/maths-premiere-specialite/"],
    ["Première STMG", "/maths-1stmg/"],
    ["BUT Science des données", "/but-sd-probabilites/"]
  ];
  function mount() {
    var header = document.querySelector(".md-header__inner") || document.querySelector(".level-navigation-host");
    if (!header || header.querySelector(".level-switcher")) return;
    var menu = document.createElement("details");
    menu.className = "level-switcher";
    var summary = document.createElement("summary");
    summary.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg><span class="level-switcher__long">Changer de niveau</span><span class="level-switcher__short">Niveaux</span><span class="level-switcher__chevron" aria-hidden="true">⌄</span>';
    menu.appendChild(summary);
    var nav = document.createElement("nav");
    nav.className = "level-switcher__panel";
    nav.setAttribute("aria-label", "Choisir un niveau de mathématiques");
    var title = document.createElement("p");
    title.textContent = "Les espaces de cours";
    nav.appendChild(title);
    var all = document.createElement("a");
    all.href = "/";
    all.textContent = "Accueil Maths Nicolle";
    all.className = "level-switcher__home";
    nav.appendChild(all);
    levels.forEach(function (level) {
      var link = document.createElement("a");
      link.href = level[1];
      link.textContent = level[0];
      if (window.location.pathname.indexOf(level[1]) === 0) {
        link.setAttribute("aria-current", "page");
        var current = document.createElement("span");
        current.textContent = "Actuel";
        link.appendChild(current);
        summary.setAttribute("title", "Changer de niveau — actuellement : " + level[0]);
      }
      nav.appendChild(link);
    });
    menu.appendChild(nav);
    var search = header.querySelector('[data-md-component="search"]');
    if (search) header.insertBefore(menu, search);
    else header.insertBefore(menu, header.querySelector(".toutatice-header-link"));
    document.addEventListener("click", function (event) {
      if (!menu.contains(event.target)) menu.open = false;
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && menu.open) {
        menu.open = false;
        summary.focus();
      }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount);
  else mount();
  if (typeof document$ !== "undefined") document$.subscribe(mount);
})();
