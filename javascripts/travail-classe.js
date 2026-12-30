/* Travail collectif relevé dans PRONOTE ; les dates et le groupe restent explicites. */
(function () {
  "use strict";
  const url = new URL("../assets/travail-classe.json", document.currentScript.src);
  const racine = new URL("../", document.currentScript.src);
  const cle = location.pathname.split("/").filter(Boolean)[0] + ":groupe";
  let donnees;
  let groupe = "";
  try { groupe = localStorage.getItem(cle) || ""; } catch (_) {}
  const date = valeur => new Intl.DateTimeFormat("fr-FR", {
    timeZone: "Europe/Paris", dateStyle: "full"
  }).format(new Date(valeur + "T12:00:00Z"));
  function element(tag, texte, classe) {
    const node = document.createElement(tag);
    if (texte) node.textContent = texte;
    if (classe) node.className = classe;
    return node;
  }
  function afficher() {
    const accueil = document.querySelector("#en-ce-moment");
    if (!accueil || !donnees || donnees.version !== 1) return;
    accueil.querySelector(".maths-travail")?.remove();
    const zone = element("div", "", "maths-travail");
    const choix = element("div", "", "maths-travail-choix");
    const label = element("label", "Ma classe");
    label.htmlFor = "groupe-travail";
    const select = element("select");
    select.id = "groupe-travail";
    const vide = element("option", "Choisir ma classe");
    vide.value = "";
    select.append(vide);
    for (const info of donnees.groupes) {
      const option = element("option", info.libelle);
      option.value = info.id;
      select.append(option);
    }
    // Une seule classe sur le site : pas de choix à faire.
    if (donnees.groupes.length === 1) groupe = donnees.groupes[0].id;
    select.value = donnees.groupes.some(g => g.id === groupe) ? groupe : "";
    select.addEventListener("change", () => {
      groupe = select.value;
      try { localStorage.setItem(cle, groupe); } catch (_) {}
      afficher();
      document.querySelector("#groupe-travail").focus();
    });
    choix.append(label, select);
    // 17/12/2026 : le choix restait masqué quand les fiches de séance étaient affichées ; on ne savait pas
    // de quelle classe était le travail. La classe affichée est désormais toujours visible (et modifiable).
    choix.hidden = donnees.groupes.length < 2;
    zone.append(choix);
    const lecture = donnees.lectures[select.value];
    if (select.value && !lecture) {
      zone.append(element("p", "Le cahier de textes de cette classe n’est pas encore repris ici. Consultez PRONOTE pour le travail en cours."));
    } else if (lecture) {
      const jour = window.mathsCalendrier.jourParis(new Date());
      const age = (new Date(jour + "T12:00:00Z") - new Date(lecture.date + "T12:00:00Z")) / 86400000;
      const grille = element("div", "", "maths-travail-grid");
      const cours = element("section");
      cours.append(element("h3", age > 7 ? "Dernière séance relevée" : "En classe actuellement"));
      cours.append(element("p", lecture.titre, "maths-travail-titre"));
      cours.append(element("p", "Séance du " + date(lecture.date), "maths-now-meta"));
      const liens = element("div", "", "maths-now-resources");
      for (const ressource of lecture.ressources) {
        if (!/^(notions|automatismes)\//.test(ressource.lien)) continue;
        const lien = element("a", ressource.libelle);
        lien.href = new URL(ressource.lien, racine).href;
        liens.append(lien);
      }
      cours.append(liens);
      const travail = element("section");
      travail.append(element("h3", "Pour la prochaine séance"));
      const devoirs = lecture.devoirs.filter(d => d.date >= jour).sort((a, b) => a.date.localeCompare(b.date));
      if (devoirs.length) {
        const prochaine = devoirs[0].date;
        travail.append(element("p", "Pour le " + date(prochaine), "maths-travail-titre"));
        for (const devoir of devoirs.filter(d => d.date === prochaine)) travail.append(element("p", devoir.texte));
      } else {
        travail.append(element("p", "Consultez PRONOTE pour vérifier le travail de la prochaine séance."));
      }
      grille.append(cours, travail);
      zone.append(grille);
      const consultation = new Intl.DateTimeFormat("fr-FR", {
        timeZone: "Europe/Paris", dateStyle: "short", timeStyle: "short"
      }).format(new Date(lecture.releve_le));
      zone.append(element("p", "D’après le cahier de textes PRONOTE, consulté le " + consultation + ".", "maths-travail-source"));
    }
    accueil.querySelector("h2").after(zone);
  }
  async function charger() {
    if (!document.querySelector("#en-ce-moment")) return;
    try {
      const reponse = await fetch(url, {cache: "no-cache"});
      if (reponse.ok) donnees = await reponse.json();
    } catch (_) {}
    afficher();
  }
  document.addEventListener("maths:calendrier", afficher);
  document.addEventListener("maths:fiches", afficher);
  document.addEventListener("maths:classe", event => {
    groupe = event.detail;
    try { localStorage.setItem(cle, groupe); } catch (_) {}
    afficher();
  });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) charger(); });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", charger);
  else charger();
  window.setInterval(afficher, 60000);
})();
