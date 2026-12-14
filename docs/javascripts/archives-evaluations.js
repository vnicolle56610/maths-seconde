/* Les liens historiques restent utilisables avec les archives repliées. */
(function () {
  'use strict';
  function ouvrirCible() {
    if (!window.location.hash) return;
    var identifiant;
    try { identifiant = decodeURIComponent(window.location.hash.slice(1)); }
    catch (e) { return; }
    var cible = document.getElementById(identifiant);
    var archive = cible && cible.closest('details.evaluation-archive');
    if (!archive) return;
    archive.open = true;
    requestAnimationFrame(function () {
      cible.scrollIntoView({ block: 'start' });
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ouvrirCible);
  } else {
    ouvrirCible();
  }
  window.addEventListener('hashchange', ouvrirCible);
  document.addEventListener('maths:calendrier', ouvrirCible);
  if (typeof document$ !== 'undefined') document$.subscribe(ouvrirCible);
  var repliees = [];
  window.addEventListener('beforeprint', function () {
    repliees = Array.from(document.querySelectorAll('details.evaluation-archive:not([open])'));
    repliees.forEach(function (archive) { archive.open = true; });
  });
  window.addEventListener('afterprint', function () {
    repliees.forEach(function (archive) { archive.open = false; });
    repliees = [];
  });
})();
