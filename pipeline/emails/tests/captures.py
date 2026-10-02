"""Captures d'écran des emails (375 px = téléphone, 600 px = ordinateur) + contrôles automatiques de lisibilité.

Usage : python3 pipeline/emails/tests/captures.py <dossier contenant des .html> <dossier de sortie> [--logo fichier.png]

Contrôles, pour chaque email et chaque largeur :
  - tout texte visible fait au moins 15 px ;
  - contraste texte / fond d'au moins 4,5 (fond réel : on remonte les parents jusqu'à une couleur opaque) ;
  - titres h1 / h2 en serif d'au moins 24 px ;
  - aucune requête réseau sortante, à part le logo s'il est configuré (= aucun pixel de suivi, aucune police distante) ;
  - pas de défilement horizontal à 375 px.
Prérequis : Playwright pour Python + Chromium (déjà utilisé par pipeline/paroles_pdf.py).
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

JS_CONTROLES = r"""
() => {
  function rgb(s) { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x)); return {r:p[0], g:p[1], b:p[2], a: p.length > 3 ? p[3] : 1}; }
  function lum(c) { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); }
  function fond(el) { while (el) { const c = rgb(getComputedStyle(el).backgroundColor); if (c && c.a > 0.5) return c; el = el.parentElement; }
    return {r:255, g:255, b:255, a:1}; }
  const pb = [], vus = new Set();
  let minTaille = 99, minContraste = 99;
  const marcheur = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (marcheur.nextNode()) {
    const n = marcheur.currentNode; const t = n.textContent.replace(/[\s‌͏ ﻿]+/g, '');
    if (!t) continue;
    const el = n.parentElement; const st = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0 || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) continue;
    let cache = false, x = el; while (x) { const s = getComputedStyle(x); if (s.display === 'none' || s.maxHeight === '0px') { cache = true; break; } x = x.parentElement; }
    if (cache) continue;
    const taille = parseFloat(st.fontSize); const c = rgb(st.color); const f = fond(el);
    const l1 = lum(c), l2 = lum(f); const contraste = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    minTaille = Math.min(minTaille, taille); minContraste = Math.min(minContraste, contraste);
    const cle = el.tagName + '|' + t.slice(0, 30);
    if (vus.has(cle)) continue; vus.add(cle);
    if (taille < 15) pb.push(`texte ${taille}px < 15 : « ${t.slice(0, 40)} »`);
    if (contraste < 4.5) pb.push(`contraste ${contraste.toFixed(2)} < 4,5 : « ${t.slice(0, 40)} » (${st.color} sur rgb(${f.r},${f.g},${f.b}))`);
  }
  for (const h of document.querySelectorAll('h1, h2')) {
    const st = getComputedStyle(h);
    if (parseFloat(st.fontSize) < 24) pb.push(`titre ${h.tagName} ${st.fontSize} < 24 px`);
    if (!/serif/i.test(st.fontFamily) || /sans-serif/i.test(st.fontFamily)) pb.push(`titre ${h.tagName} pas en serif (${st.fontFamily})`);
  }
  const largeur = document.documentElement.scrollWidth;
  return {problemes: pb, taille_min: minTaille, contraste_min: Math.round(minContraste * 100) / 100,
          largeur_page: largeur, fenetre: window.innerWidth};
}
"""


def main():
    source, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    logo = None
    if "--logo" in sys.argv:
        logo = Path(sys.argv[sys.argv.index("--logo") + 1])
    sortie.mkdir(parents=True, exist_ok=True)
    rapport, ok = {}, True
    with sync_playwright() as p:
        nav = p.chromium.launch()
        for f in sorted(source.glob("*.html")):
            for largeur in (375, 600):
                page = nav.new_page(viewport={"width": largeur, "height": 800}, device_scale_factor=2)
                sorties = []

                def route(r):
                    url = r.request.url
                    if url.startswith("file://"):
                        return r.continue_()
                    if logo and url.endswith("logo-email.png"):
                        sorties.append(("logo", url))
                        return r.fulfill(path=str(logo), content_type="image/png")
                    sorties.append(("BLOQUÉ", url))
                    return r.abort()

                page.route("**/*", route)
                page.goto(f.resolve().as_uri())
                page.wait_for_timeout(150)
                res = page.evaluate(JS_CONTROLES)
                if largeur == 375 and res["largeur_page"] > 375:
                    res["problemes"].append(f"défilement horizontal : page de {res['largeur_page']} px")
                interdites = [u for k, u in sorties if k != "logo"]
                if interdites:
                    res["problemes"].append("requêtes sortantes : " + ", ".join(interdites))
                res["requetes"] = sorties
                png = sortie / f"{f.stem}-{largeur}.png"
                page.screenshot(path=str(png), full_page=True)
                rapport[f"{f.stem} @ {largeur}px"] = res
                ok = ok and not res["problemes"]
                page.close()
        nav.close()
    (sortie / "rapport.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    for k, r in rapport.items():
        etat = "OK" if not r["problemes"] else "À REVOIR"
        print(f"{etat:9} {k:40} texte min {r['taille_min']} px · contraste min {r['contraste_min']} · "
              f"largeur {r['largeur_page']} px · requêtes {len(r['requetes'])}")
        for pbm in r["problemes"]:
            print("          - " + pbm)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
