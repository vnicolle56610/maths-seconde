(function () {
  "use strict";
  const url = new URL("../assets/fiches-seance.json", document.currentScript.src);
  const racine = new URL("../", document.currentScript.src);
  let donnees;
  function date(iso) {
    return new Intl.DateTimeFormat("fr-FR", {timeZone: "Europe/Paris", dateStyle: "medium"})
      .format(new Date(iso + "T12:00:00Z"));
  }
  function afficher() {
    const accueil = document.querySelector("#en-ce-moment");
    if (!accueil || !donnees || donnees.version !== 1 || !window.mathsCalendrier) return;
    accueil.querySelector(".maths-fiches")?.remove();
    const jour = window.mathsCalendrier.jourParis(new Date());
    const zone = document.createElement("nav");
    zone.className = "maths-fiches";
    zone.setAttribute("aria-label", "Fiches de séance par classe");
    const titre = document.createElement("p");
    titre.className = "maths-now-label";
    titre.textContent = "Ma fiche de séance — choisir ma classe";
    zone.append(titre);
    const grille = document.createElement("div");
    grille.className = "maths-fiches-classes";
    for (const classe of donnees.classes) {
      const fiches = [...classe.fiches].sort((a, b) => a.date.localeCompare(b.date));
      const reference = classe.date_pronote || jour;
      const derniere = classe.date_pronote ? fiches.find(f => f.date === reference) : fiches.filter(f => f.date <= jour).pop();
      const prochaine = fiches.find(f => f.date > reference);
      const principale = derniere || prochaine;
      if (!principale) continue;
      const carte = document.createElement("div");
      carte.className = "maths-fiche-classe";
      function lien(fiche, libelle, principal) {
        if (!/^seances\/[\w/-]+\.pdf\?v=[0-9a-f]+$/.test(fiche.lien)) return;
        const a = document.createElement("a");
        a.href = new URL(fiche.lien, racine).href;
        a.target = "_blank";
        a.rel = "noopener";
        a.className = principal ? "maths-fiche-classe-bouton" : "maths-fiche-prochaine";
        a.textContent = libelle;
        a.setAttribute("aria-label", `${classe.libelle} : fiche du ${date(fiche.date)} — ${fiche.titre}`);
        a.addEventListener("click", () => document.dispatchEvent(new CustomEvent("maths:classe", {detail: classe.id})));
        carte.append(a);
      }
      const qualificatif = classe.date_pronote ? "fiche du " : "fiche prévue du ";
      lien(principale, classe.libelle + " — " + qualificatif + date(principale.date), true);
      if (prochaine && derniere && prochaine.date >= jour) lien(prochaine, "Prochaine fiche prévue : " + date(prochaine.date), false);
      grille.append(carte);
    }
    zone.append(grille);
    accueil.querySelector("h2").after(zone);
    document.dispatchEvent(new CustomEvent("maths:fiches"));
  }
  async function charger() {
    if (!document.querySelector("#en-ce-moment")) return;
    try {
      const response = await fetch(url, {cache: "no-cache"});
      if (response.ok) donnees = await response.json();
    } catch (_) {}
    afficher();
  }
  document.addEventListener("maths:calendrier", afficher);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) charger(); });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", charger);
  else charger();
  window.setInterval(afficher, 60000);
})();
