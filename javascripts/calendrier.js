/* Calendrier public : aucune connexion à PRONOTE, aucune publication de fichier. */
(function (root) {
  "use strict";
  function jourParis(instant) {
    const parts = new Intl.DateTimeFormat("fr-FR", {
      timeZone: "Europe/Paris", year: "numeric", month: "2-digit", day: "2-digit"
    }).formatToParts(instant);
    const value = type => parts.find(part => part.type === type).value;
    return `${value("year")}-${value("month")}-${value("day")}`;
  }
  function choisir(versions, jour) {
    return versions.filter(v => v.a_partir_du <= jour)
      .sort((a, b) => a.a_partir_du.localeCompare(b.a_partir_du)).pop();
  }
  if (typeof module !== "undefined") module.exports = {jourParis, choisir};
  if (typeof document === "undefined") return;
  const script = document.currentScript;
  const url = new URL("../assets/calendrier.json", script.src);
  let calendrier, applique;

  function actualiser() {
    if (!calendrier) return;
    const version = choisir(calendrier.versions, jourParis(new Date()));
    if (!version || applique === version.a_partir_du) return;
    const accueil = document.querySelector("#en-ce-moment");
    if (accueil) {
      accueil.outerHTML = version.accueil;
      const carte = document.querySelector(".maths-card-next");
      if (carte) carte.outerHTML = version.carte;
      document.dispatchEvent(new CustomEvent("maths:calendrier"));
    }
    const preparation = document.querySelector("#calendrier-evaluations");
    if (preparation) {
      preparation.innerHTML = version.preparation;
      document.dispatchEvent(new CustomEvent("maths:calendrier"));
    }
    applique = version.a_partir_du;
  }

  async function charger() {
    if (!document.querySelector("#en-ce-moment, #calendrier-evaluations")) return;
    try {
      const response = await fetch(url, {cache: "no-cache"});
      if (!response.ok) return;
      const data = await response.json();
      if (data.version !== 1 || !Array.isArray(data.versions)) return;
      calendrier = data;
      actualiser();
    } catch (_) { /* Le contenu statique reste utilisable sans réseau. */ }
  }
  root.mathsCalendrier = {jourParis, choisir};
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", charger);
  else charger();
  document.addEventListener("visibilitychange", () => { if (!document.hidden) charger(); });
  root.addEventListener("pageshow", charger);
  root.setInterval(actualiser, 60000);
})(typeof window === "undefined" ? globalThis : window);
