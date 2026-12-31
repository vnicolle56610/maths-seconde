// Page d'accueil (identique sur les trois sites) : figure animée et question du jour.
(() => {
  const $ = (i) => document.getElementById(i), svg = $("ma-graphe");
  if (!svg) return;
  const point = $("ma-point"), nb = (x) => String(x).replace(".", ",").replace("-", "−");
  const arrondi = (x, n) => Math.round(x * 10 ** n) / 10 ** n;
  const borner = (x, u, v) => Math.max(u, Math.min(v, x));
  const trace = (id, d) => $(id).setAttribute("d", d);
  const poser = (x, y) => [point, $("ma-halo")].forEach((c) => { c.setAttribute("cx", x); c.setAttribute("cy", y); });
  const lire = (texte, valeur) => { $("ma-lecture").textContent = texte; point.setAttribute("aria-valuenow", valeur); point.setAttribute("aria-valuetext", texte); };
  const grille = (xs, ys, x0, y0) => {
    $("ma-grille").innerHTML = xs.map((x) => `<path class="${x === x0 ? "axe" : ""}" d="M${x} 0V270"/>`).join("")
      + ys.map((y) => `<path class="${y === y0 ? "axe" : ""}" d="M0 ${y}H420"/>`).join("");
  };
  const suite = (n, f) => Array.from({ length: n }, (_, i) => f(i));

  // Chaque figure : u et v bornes, pas du clavier, depart ; depuis(x, y) lit la
  // valeur sous le pointeur ; dessiner(valeur) met la figure à jour.
  const figures = {
    tangente() {
      const f = (x) => x ** 3 / 6 - x + 1, d = (x) => x * x / 2 - 1;
      const X = (x) => 210 + 56 * x, Y = (y) => 205 - 56 * y, u = -3.7, v = 3.7, h = (v - u) / 3;
      grille(suite(7, (i) => X(i - 3)), suite(5, (j) => Y(j - 1)), X(0), Y(0));
      // Une fonction du 3e degré est tracée exactement par une courbe de Bézier.
      trace("ma-courbe", `M${X(u)} ${Y(f(u))}C${X(u + h)} ${Y(f(u) + d(u) * h)} ${X(v - h)} ${Y(f(v) - d(v) * h)} ${X(v)} ${Y(f(v))}`);
      return {
        u: -3, v: 3, pas: 0.1, depart: 2, depuis: (x) => (x - 210) / 56,
        dessiner(a) {
          const m = d(a), t = (x) => Y(f(a) + m * (x - a)), r = arrondi(m, 2);
          trace("ma-tangente", `M${X(-4)} ${t(-4)}L${X(4)} ${t(4)}`);
          poser(X(a), Y(f(a)));
          lire(`a = ${nb(a)}   ·   coefficient directeur de la tangente : f ′(a) ${Math.abs(m - r) < 1e-9 ? "=" : "≈"} ${nb(r)}`, a);
        },
      };
    },
    droite() {
      const X = (x) => 154 + 56 * x, Y = (y) => 163 - 56 * y;
      grille(suite(8, (i) => X(i - 3)), suite(5, (j) => Y(j - 2)), X(0), Y(0));
      return {
        // Droite passant par le point de coordonnées (0 ; 1) ; on déplace le point d'abscisse 2.
        u: -1.6, v: 2.6, pas: 0.2, depart: 2, depuis: (x, y) => (163 - y) / 56,
        dessiner(y) {
          const a = arrondi((y - 1) / 2, 1), t = (x) => Y(a * x + 1);
          trace("ma-tangente", `M${X(-3)} ${t(-3)}L${X(5)} ${t(5)}`);
          trace("ma-courbe", `M${X(0)} ${Y(1)}H${X(2)}V${t(2)}`);
          $("ma-courbe").style.strokeWidth = 2.5;
          poser(X(2), t(2));
          const ax = a === 0 ? "1" : `${a === 1 ? "" : a === -1 ? "−" : nb(a)}x + 1`;
          lire(`y = ${ax}   ·   coefficient directeur : ${nb(a)}`, y);
        },
      };
    },
    evolution() {
      const X = (n) => 40 + 34 * n, Y = (c) => 250 - 0.75 * c;
      grille(suite(11, X), suite(4, (j) => Y(100 * j)), X(0), Y(0));
      const taux = (c) => ((c / 100) ** 0.1 - 1) * 100;
      return {
        // On déplace le dernier point ; le taux annuel est arrondi à 0,5 %.
        u: -15, v: 12, pas: 0.5, depart: 5, depuis: (x, y) => taux(Math.max(10, (250 - y) / 0.75)),
        dessiner(t) {
          const q = 1 + t / 100, c = suite(11, (n) => 100 * q ** n);
          trace("ma-courbe", c.map((x, n) => `M${X(n)} ${Y(0)}V${Y(x)}`).join(""));
          $("ma-courbe").style.strokeWidth = 13;
          trace("ma-tangente", `M${X(0)} ${Y(100)}H${X(10)}`);
          $("ma-tangente").style.strokeDasharray = "6 5";
          poser(X(10), Y(c[10]));
          const fin = arrondi(c[10], 0);
          lire(`${t > 0 ? "+" : ""}${nb(t)} % par an   ·   100 € ${t === 0 ? "restent 100" : `deviennent environ ${fin}`} € en 10 ans`, t);
        },
      };
    },
  };
  const fig = figures[svg.dataset.figure]();
  let valeur;
  const placer = (x) => { valeur = arrondi(borner(Math.round(x / fig.pas) * fig.pas, fig.u, fig.v), 2); fig.dessiner(valeur); };
  point.setAttribute("aria-valuemin", fig.u);
  point.setAttribute("aria-valuemax", fig.v);
  point.addEventListener("pointerdown", (e) => { point.setPointerCapture(e.pointerId); e.preventDefault(); point.focus({ preventScroll: true }); });
  point.addEventListener("pointermove", (e) => {
    if (!point.hasPointerCapture(e.pointerId)) return;
    const b = svg.getBoundingClientRect(), k = 420 / b.width;
    placer(fig.depuis((e.clientX - b.left) * k, (e.clientY - b.top) * k));
  });
  point.addEventListener("keydown", (e) => {
    const s = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key];
    if (s) { e.preventDefault(); placer(valeur + s * fig.pas); }
  });
  placer(fig.depart);

  const qs = [...document.querySelectorAll(".ma-q")], j = new Date();
  if (!qs.length) return;
  let i = Math.floor(Date.UTC(j.getFullYear(), j.getMonth(), j.getDate()) / 864e5) % qs.length;
  const montrer = () => qs.forEach((q, k) => { q.hidden = k !== i; q.querySelector("details").open = false; });
  montrer();
  $("ma-date").textContent = j.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" });
  $("ma-autre").addEventListener("click", () => { i = (i + 1) % qs.length; montrer(); });
})();
