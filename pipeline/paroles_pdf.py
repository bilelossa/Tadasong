"""PDF des paroles (A4) aux couleurs Tadasong « Lever de rideau ».

Sert de fichier livré avec la chanson (page cadeau) et d'option « paroles illustrées ». Ce n'est plus une épreuve à
valider : les paroles partent dans le texte de l'email E2 (pipeline/email_resend.py, validation tacite, TADASONG.md §13).
Le texte Suno (paroles.txt) est mis au propre pour la lecture :
  - balises [Verse 1] [Chorus]… -> « Couplet 1 », « Refrain »… ; [Whispered] -> vers en italique ;
    balises purement musicales ([Instrumental], [Break]…) ignorées ;
  - prénoms à tiret remis d'aplomb (A-dam -> Adam) grâce à brief.json ;
  - typographie française (apostrophes courbes, espaces fines avant ! ? ; :, points de suspension).
Langue (brief.json → langue_chant, sinon langue, sinon français ; ou --langue fr|en|es) : titres des strophes
(Verse, Chorus… / Estrofa, Estribillo…), typographie (guillemets “ ”, rien avant ! ?) et mentions du PDF en anglais ou
en espagnol (pipeline/langues.py, pipeline/langues_emails.py). Une langue non prise en charge arrête tout (code 1).
Un refrain identique à un précédent est imprimé en rappel (1er vers + « … ») ; --complet pour tout imprimer.
Mise en page automatique : 1 ou 2 colonnes, taille du texte ajustée pour tenir sur une page ;
au-delà, le PDF passe sur plusieurs pages.

Usage :
  python3 pipeline/paroles_pdf.py commandes/1001              -> commandes/1001/paroles.pdf
  python3 pipeline/paroles_pdf.py commandes/1001 --apercu     -> + paroles_p1.png (aperçu de la page 1)
  Options : --paroles fichier.txt  --titre "…"  --prenom "…"  --illustration image.png  --sortie fichier.pdf
            --exiger-polices (routine cloud : code 1, aucun PDF, si Bodoni Moda ou Figtree manquent)
            --langue fr|en|es (défaut : brief.json → langue_chant, sinon langue, sinon fr)
  Aperçu : Quick Look (qlmanage) sur le Mac, sinon pdftoppm (poppler-utils, cloud).

Dans le dossier : paroles.txt (texte Suno) et brief.json avec au moins
  {"titre": "Adam, capitaine de l'espace", "prenom": "Adam", "prenom_suno": "A-dam",
   "remplacements_pdf": {"Li-na": "Lina"},          # facultatif : autres prénoms à tiret
   "dedicace": "De la part de Papa et Maman",        # facultatif
   "illustration": "clip/images/01.png"}             # facultatif (option « paroles illustrées »)

Prérequis : Playwright pour Python (pip install playwright && python3 -m playwright install chromium).
Polices : Bodoni Moda + Figtree via Google Fonts ; sans Internet, polices du Mac en secours.
"""
import argparse
import base64
import html
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import langues  # noqa: E402
import langues_emails  # noqa: E402

# --------------------------------------------------------------------------
# Lecture des paroles Suno
# --------------------------------------------------------------------------
SECTIONS = [  # (motif de la balise, libellé imprimé, est un refrain)
    (r"(pre[- ]?chorus|pr[ée][- ]?refrain)", "Pré-refrain", False),
    (r"(post[- ]?chorus|post[- ]?refrain)", "Refrain", True),
    (r"(final|last|dernier) (chorus|refrain)", "Dernier refrain", True),
    (r"(chorus|refrain|hook)", "Refrain", True),
    (r"(verse|couplet)", "Couplet", False),
    (r"(bridge|pont)", "Pont", False),
    (r"(outro|final|fin|ending)", "Final", False),
    (r"intro", "Intro", False),
]
VOIX_BASSE = r"(whisper(ed)?|spoken|chuchot[ée]e?|murmur[ée]e?|parl[ée]e?|soft spoken)"
MUSICAL = r"(instrumental|break|interlude|solo|drop|fade ?out|end|beat|build ?up|silence|applause|applaudissements)"


def lire_sections(texte, langue="fr"):
    """Découpe le texte Suno en sections [{label, refrain, vers: [(texte, italique)|None]}].
    langue : titres des strophes (« Couplet 1 » en français, « Verse 1 » en anglais, « Estrofa 1 » en espagnol)."""
    table = SECTIONS if langue == "fr" else langues.SECTIONS_PDF[langue]
    couplet = table[4][1]                       # « Couplet » / « Verse » / « Estrofa »
    sections, cur, n_couplet = [], None, 0
    italique = False

    def nouvelle(label, refrain):
        nonlocal cur, italique
        cur = {"label": label, "refrain": refrain, "vers": []}
        sections.append(cur)
        italique = False

    for brut in texte.splitlines():
        ligne = brut.strip()
        m = re.fullmatch(r"\[([^\]]+)\]", ligne)
        if m:
            tag = re.split(r"[:|]| - ", m.group(1))[0].strip().lower()
            if re.fullmatch(VOIX_BASSE, tag):
                italique = True
                continue
            for motif, label, refrain in table:
                if re.fullmatch(motif + r"\s*\d*", tag):
                    if label == couplet:
                        num = re.search(r"\d+", tag)
                        n_couplet = int(num.group()) if num else n_couplet + 1
                        label = f"{couplet} {n_couplet}"
                    nouvelle(label, refrain)
                    break
            else:
                if not re.fullmatch(MUSICAL + r"\s*\d*", tag):
                    print(f"  (balise ignorée : [{m.group(1)}])", file=sys.stderr)
            continue
        if cur is None:
            if not ligne:
                continue
            nouvelle("", False)
        if not ligne:
            if cur["vers"] and cur["vers"][-1] is not None:
                cur["vers"].append(None)  # saut de strophe
            continue
        cur["vers"].append((ligne, italique))
    for s in sections:
        while s["vers"] and s["vers"][-1] is None:
            s["vers"].pop()
    return [s for s in sections if s["vers"]]


def marquer_reprises(sections):
    """Un refrain (ou pré-refrain) identique à un précédent n'est imprimé qu'en rappel : 1er vers + « … »."""
    vus = set()
    for s in sections:
        cle = (s["refrain"], tuple(v[0] for v in s["vers"] if v))
        s["reprise"] = cle in vus and len(cle[1]) > 1
        vus.add(cle)


def typo(t, remplacements):
    for a, b in sorted(remplacements.items(), key=lambda kv: -len(kv[0])):
        t = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", b, t)
    t = t.replace("(", "").replace(")", "")  # jamais de parenthèses (au cas où)
    t = t.replace("...", "…").replace("'", "’")
    t = re.sub(r"«\s*", "« ", t)
    t = re.sub(r"\s*»", " »", t)
    t = re.sub(r"\s+([!?;:])", " \\1", t)
    t = re.sub(r"(?<=\w)([!?;])", " \\1", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def suspects(textes, remplacements):
    """Mots à tiret qui ressemblent à un prénom découpé (Li-na, Té-o) et non remplacés."""
    vus = set()
    for t in textes:
        for mot in re.findall(r"(?<![\w-])[A-ZÀ-Ý][a-zà-ÿ]{0,3}(?:-[a-zà-ÿ]{1,4})+(?![\w-])", t):
            if mot not in remplacements:
                vus.add(mot)
    return sorted(vus)


# --------------------------------------------------------------------------
# Gabarit HTML
# --------------------------------------------------------------------------
ETOILE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#EDB445" d="M12 0C12.9 6.6 17.4 11.1 24 12'
          'C17.4 12.9 12.9 17.4 12 24C11.1 17.4 6.6 12.9 0 12C6.6 11.1 11.1 6.6 12 0Z"/></svg>')
SYMBOLE = ('<svg viewBox="4 6 92 92" aria-hidden="true"><path fill="#EDB445" d="M50,32.5C52,46.52 61.5,56.2 83,58C60,61.6 '
           '54.8,68 54.2,77C54.2,83 58.8,88 62,96H38C41.2,88 45.8,83 45.8,77C45.2,68 40,61.6 17,58C38.5,56.2 48,46.52 '
           '50,32.5Z"/><path fill="#45185A" fill-rule="evenodd" d="M8,11Q8,8 11,8H89Q92,8 92,11V21C88.08,29 67.92,29 64,'
           '21C60.08,29 39.92,29 36,21C32.08,29 11.92,29 8,21ZM50,32.5C43.98,32.5 37.96,30.5 36,26.5C32.08,34.5 11.92,'
           '34.5 8,26.5V64C8,71 13,73 13,77C13,82 8,86 8,93Q8,96 11,96H38C41.2,88 45.8,83 45.8,77C45.2,68 40,61.6 17,'
           '58C38.5,56.2 48,46.52 50,32.5ZM50,32.5C56.02,32.5 62.04,30.5 64,26.5C67.92,34.5 88.08,34.5 92,26.5V64C92,'
           '71 87,73 87,77C87,82 92,86 92,93Q92,96 89,96H62C58.8,88 54.2,83 54.2,77C54.8,68 60,61.6 83,58C61.5,56.2 '
           '52,46.52 50,32.5Z"/></svg>')


def lambrequin():
    """Rideau de scène festonné en haut de page (7 festons) avec galon doré."""
    w, top, creux = 840, 30, 50
    n = 7
    pas = w / n
    bord = f"M0,0 H{w} V{top}"
    galon = f"M{w},{top - 7}"
    for i in range(n, 0, -1):
        x1, x0 = i * pas, (i - 1) * pas
        bord += f" Q{x0 + pas / 2:.1f},{top + creux} {x0:.1f},{top}"
        galon += f" Q{x0 + pas / 2:.1f},{top + creux - 14} {x0:.1f},{top - 7}"
    return (f'<svg class="lambrequin" viewBox="0 0 {w} {top + creux // 2 + 2}" preserveAspectRatio="none" aria-hidden="true">'
            '<defs><linearGradient id="velours" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#2E0F3D"/><stop offset=".55" stop-color="#45185A"/>'
            '<stop offset="1" stop-color="#5A1F66"/></linearGradient></defs>'
            f'<path d="{bord} Z" fill="url(#velours)"/>'
            f'<path d="{galon}" fill="none" stroke="#EDB445" stroke-width="2.2" stroke-linecap="round" opacity=".9"/></svg>')


CSS = """
@page { size: A4; margin: 0; }
:root {
  --prune: #45185A; --velours: #8E2A58; --framboise: #B53A6E; --or: #EDB445;
  --creme: #FBF5EC; --lin: #FFFCF7; --encre: #241330; --fumee: #655470; --lilas: #D8CCF0; --brume: #EFEAFB;
  --display: "Bodoni Moda", "Bodoni 72", "Didot", "Libre Bodoni", Georgia, serif;
  --texte: "Figtree", "Avenir Next", "Avenir", "Helvetica Neue", Arial, sans-serif;
  --fs: 15px; --cols: 1; --titre: 44px;
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: var(--creme); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: var(--texte); color: var(--encre); font-kerning: normal; }
.page {
  position: relative; width: 210mm; height: 297mm; overflow: hidden;
  display: flex; flex-direction: column; padding: 27mm 17mm 11mm;
  background:
    radial-gradient(70% 22% at 50% 0%, rgba(216, 204, 240, .55), rgba(216, 204, 240, 0) 100%),
    radial-gradient(60% 30% at 100% 100%, rgba(239, 234, 251, .9), rgba(239, 234, 251, 0) 100%),
    var(--creme);
}
.lambrequin { position: absolute; top: 0; left: 0; width: 100%; height: 15mm; display: block; }
header { flex: none; text-align: center; }
.illus { width: 46mm; height: 58mm; margin: 0 auto 5mm; border-radius: 23mm 23mm 4mm 4mm; overflow: hidden;
  box-shadow: 0 0 0 1.5px var(--or), 0 0 0 5px var(--creme), 0 0 0 6px var(--lilas); }
.illus img { width: 100%; height: 100%; object-fit: cover; display: block; }
.surtitre { display: inline-flex; align-items: center; gap: 10px; margin: 0;
  font: 600 9px/1 var(--texte); letter-spacing: .24em; text-transform: uppercase; color: var(--velours); }
.surtitre::before, .surtitre::after { content: ""; width: 24px; height: 1px; background: currentColor; opacity: .55; }
h1 { margin: 4.5mm auto 0; max-width: 168mm; font-family: var(--display); font-weight: 600;
  font-size: var(--titre); line-height: 1.06; letter-spacing: -.01em; color: var(--prune);
  font-optical-sizing: auto; text-wrap: balance; }
h1 .insecable { white-space: nowrap; }
h1 .tiret { font-family: var(--texte); font-weight: 700; font-size: .5em; position: relative; top: -.16em; margin: 0 .06em; }
.sous-titre { margin: 3.2mm 0 0; font: 500 13.5px/1.35 var(--texte); color: var(--fumee); letter-spacing: .01em; }
.sous-titre strong { font-weight: 700; color: var(--prune); }
.dedicace { margin: 1.4mm 0 0; font: italic 400 12px/1.4 var(--texte); color: var(--fumee); }
.ornement { display: flex; align-items: center; justify-content: center; gap: 9px; margin: 5mm auto 0; }
.ornement i { display: block; width: 30mm; height: 1px; background: linear-gradient(90deg, rgba(237, 180, 69, 0), var(--or)); }
.ornement i + svg + i { background: linear-gradient(90deg, var(--or), rgba(237, 180, 69, 0)); }
.ornement svg { width: 13px; height: 13px; flex: none; }
.scene { flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column; }
.vide { flex: 0 0 0; }
main { flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column; justify-content: flex-start; padding: 7mm 0 5mm; }
.pose main { flex: none; }
.pose .vide-haut { flex: 1 1 0; } .pose .vide-bas { flex: 1.5 1 0; }
.paroles { column-count: var(--cols); column-gap: 11mm; column-rule: 1px solid rgba(216, 204, 240, .85);
  font-size: var(--fs); line-height: 1.52; text-align: center; margin: 0 auto; width: 100%; }
.cols-1 .paroles { max-width: 150mm; }
.cols-2 .paroles { text-align: left; }
.cols-2 .vers { padding-left: 1.2em; text-indent: -1.2em; }
.cols-2 .etiquette { justify-content: flex-start; }
.cols-2 .bloc:not(.refrain) { padding-left: 1em; }
.bloc { break-inside: avoid; page-break-inside: avoid; margin: 0 0 1.15em; padding: .15em 0; }
.bloc:last-child { margin-bottom: 0; }
.bloc.refrain { background: rgba(239, 234, 251, .95); border-radius: 12px; padding: .8em 1em .85em;
  box-shadow: inset 0 0 0 1px rgba(216, 204, 240, .9); }
.etiquette { display: flex; align-items: center; justify-content: center; gap: .5em; margin: 0 0 .55em;
  font: 700 .64em/1 var(--texte); letter-spacing: .2em; text-transform: uppercase; color: var(--velours); }
.refrain .etiquette { color: var(--prune); }
.refrain .etiquette::before, .refrain .etiquette::after { content: ""; width: .55em; height: .55em; flex: none;
  background: var(--or); clip-path: polygon(50% 0, 61% 39%, 100% 50%, 61% 61%, 50% 100%, 39% 61%, 0 50%, 39% 39%); }
.vers { margin: 0; text-wrap: pretty; }
.refrain .vers { color: var(--prune); font-weight: 500; }
.vers.douce { font-style: italic; color: var(--fumee); }
.blanc { height: .55em; }
.bloc.reprise { padding-top: .45em; padding-bottom: .5em; }
.vers.rappel { font-style: italic; opacity: .8; }
.cols-1 .bloc.reprise.refrain { width: fit-content; min-width: 60%; margin-inline: auto; padding-inline: 2.4em; }
footer { flex: none; display: flex; align-items: center; justify-content: center; gap: 7px;
  padding-top: 3.5mm; border-top: 1px solid rgba(216, 204, 240, .9);
  font: 600 8.5px/1 var(--texte); letter-spacing: .16em; color: var(--fumee); }
footer svg { width: 12px; height: 12px; }
/* Plusieurs pages (paroles très longues) */
body.flux .page { height: auto; min-height: 297mm; overflow: visible; padding-bottom: 24mm;
  -webkit-box-decoration-break: clone; box-decoration-break: clone; }
body.flux .scene, body.flux main { display: block; }
body.flux .vide { display: none; }
body.flux footer { position: fixed; left: 17mm; right: 17mm; bottom: 9mm; background: transparent; }
"""


def construire_html(titre, prenom, sections, dedicace="", illustration=None, langue="fr"):
    e = html.escape
    surtitre, sous_titre = langues_emails.texte("pdf_surtitre", langue), langues_emails.texte("pdf_sous_titre", langue)
    blocs = []
    for s in sections:
        lignes = []
        if s.get("reprise"):
            premier = next(v for v in s["vers"] if v)
            lab = f'<p class="etiquette">{e(s["label"])}</p>' if s["label"] else ""
            blocs.append(f'<section class="bloc reprise{" refrain" if s["refrain"] else ""}">{lab}'
                         f'<p class="vers rappel">{e(premier[0].rstrip(" ,;.!?…" + chr(0x202f)))}…</p></section>')
            continue
        for v in s["vers"]:
            if v is None:
                lignes.append('<div class="blanc"></div>')
            else:
                lignes.append(f'<p class="vers{" douce" if v[1] else ""}">{e(v[0])}</p>')
        etiquette = f'<p class="etiquette">{e(s["label"])}</p>' if s["label"] else ""
        blocs.append(f'<section class="bloc{" refrain" if s["refrain"] else ""}">{etiquette}{"".join(lignes)}</section>')
    illus = ""
    if illustration:
        mime = mimetypes.guess_type(str(illustration))[0] or "image/png"
        data = base64.b64encode(Path(illustration).read_bytes()).decode()
        illus = f'<div class="illus"><img src="data:{mime};base64,{data}" alt=""></div>'
    ded = f'<p class="dedicace">{e(dedicace)}</p>' if dedicace else ""
    # Les traits d'union de la Bodoni sont des filets presque invisibles en grand : on les dessine en Figtree.
    titre_html = " ".join(
        f'<span class="insecable">{"<span class=tiret>-</span>".join(e(x) for x in mot.split("-"))}</span>' if "-" in mot else e(mot)
        for mot in titre.split(" "))
    return f"""<!doctype html><html lang="{langue}"><head><meta charset="utf-8"><title>{e(titre)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..700;1,6..96,400..700&family=Figtree:ital,wght@0,400..800;1,400..800&display=block">
<style>{CSS}</style></head><body class="cols-1"><div class="page">
{lambrequin()}
<div class="scene"><div class="vide vide-haut"></div>
<header>{illus}<p class="surtitre">{e(surtitre)}</p>
<h1>{titre_html}</h1>
<p class="sous-titre">{e(sous_titre)} <strong>{e(prenom)}</strong></p>{ded}
<div class="ornement"><i></i>{ETOILE}<i></i></div></header>
<main><div class="paroles">{"".join(blocs)}</div></main>
<div class="vide vide-bas"></div></div>
<footer>{SYMBOLE}<span>tadasong.com</span></footer>
</div></body></html>"""


# Ajustement : titre sur 2 lignes max, puis la mise en page au plus grand texte qui tient sur la page.
AJUSTE_JS = """() => {
  const body = document.body, root = document.documentElement, main = document.querySelector('main');
  const zone = document.querySelector('.paroles'), h1 = document.querySelector('h1');
  // titre : 2 lignes maximum, jamais sous 28 px (Bodoni lisible)
  for (let t = 46; t >= 28; t -= 2) {
    root.style.setProperty('--titre', t + 'px');
    if (h1.getBoundingClientRect().height <= t * 1.06 * 2 + 2) break;
  }
  const vers = [...document.querySelectorAll('.vers')];
  function essai(c, fs) {
    body.className = 'cols-' + c;
    root.style.setProperty('--cols', c); root.style.setProperty('--fs', fs + 'px');
    const cs = getComputedStyle(main);
    const dispo = main.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    const tient = zone.scrollHeight <= dispo - 4 && zone.scrollWidth <= zone.clientWidth + 1;
    const lh = fs * 1.52;
    const coupes = vers.filter(v => v.getBoundingClientRect().height > lh * 1.5).length;
    return {tient, coupes};
  }
  // Toutes les mises en page sont mesurées ; on garde le plus grand texte qui tient sur la page.
  // Une colonne : aucun vers coupé. Deux colonnes : au plus 15 % de vers sur 2 lignes (retrait).
  const essais = [];
  for (let fs = 20; fs >= 12; fs -= 0.5) essais.push([1, fs]);
  for (let fs = 14; fs >= 10.5; fs -= 0.5) essais.push([2, fs]);
  const max2 = Math.max(1, Math.floor(vers.length * 0.15));
  let best = null, secours = null;
  for (const [c, fs] of essais) {
    const r = essai(c, fs);
    if (!r.tient) continue;
    const score = fs + (c === 1 ? 0.75 : 0) - 0.15 * r.coupes;
    const ok = c === 1 ? r.coupes === 0 : r.coupes <= max2;
    if (ok && (!best || score > best.score)) best = {cols: c, fs, coupes: r.coupes, score};
    if (!secours || fs > secours.fs) secours = {cols: c, fs, coupes: r.coupes, score};
  }
  const choix = best || secours;
  if (choix) {
    essai(choix.cols, choix.fs);
    body.className += ' pose';
    return {cols: choix.cols, fs: choix.fs, pages: 1, coupes: choix.coupes};
  }
  body.className = 'cols-2 flux';
  root.style.setProperty('--cols', 2); root.style.setProperty('--fs', '12px');
  return {cols: 2, fs: 12, pages: 0, coupes: 0};
}"""


# Vraies polices chargées ? document.fonts.check() répond « vrai » quand AUCUNE police de ce nom n'est déclarée
# (feuille Google Fonts bloquée) : on demande donc le chargement, et on exige au moins une police réellement chargée.
POLICES_JS = """async () => {
  for (const voulue of ['600 40px "Bodoni Moda"', '400 14px Figtree']) {
    let faces;
    try { faces = await document.fonts.load(voulue); } catch (e) { return false; }
    if (!faces || !faces.length || faces.some(f => f.status !== 'loaded')) return false;
  }
  return true;
}"""


def rendre_pdf(page_html, sortie, exiger_polices=False):
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
    with sync_playwright() as p:
        nav = p.chromium.launch()
        page = nav.new_page(viewport={"width": 794, "height": 1123})
        page.emulate_media(media="print")
        try:
            page.set_content(page_html, wait_until="networkidle", timeout=20000)
        except PWTimeout:
            print("  ! Google Fonts trop lent : polices de secours utilisées", file=sys.stderr)
        page.evaluate("document.fonts.ready.then(() => true)")
        ok = page.evaluate(POLICES_JS) is True
        if not ok and exiger_polices:      # routine cloud : jamais de PDF livré avec des polices de secours
            nav.close()
            raise SystemExit("Bodoni Moda / Figtree non chargées (fonts.googleapis.com / fonts.gstatic.com joignables ?) : "
                             "aucun PDF écrit (--exiger-polices)")
        if not ok:
            print("  ! Bodoni Moda / Figtree non chargées (hors ligne ?) : polices du Mac utilisées", file=sys.stderr)
        mise = page.evaluate(AJUSTE_JS)
        page.pdf(path=str(sortie), print_background=True, prefer_css_page_size=True)
        nav.close()
    return mise


def apercu_png(pdf, png):
    """Image PNG de la page 1 du PDF, 1400 px : Quick Look (qlmanage) sur le Mac, sinon pdftoppm (poppler-utils, cloud)."""
    if not shutil.which("qlmanage"):
        if not shutil.which("pdftoppm"):
            raise SystemExit("Aperçu PNG impossible : ni qlmanage (Mac) ni pdftoppm (apt-get install poppler-utils)")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "apercu"
            subprocess.run(["pdftoppm", "-png", "-f", "1", "-l", "1", "-scale-to", "1400", "-singlefile", str(pdf), str(base)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            rendu = base.with_suffix(".png")
            if not rendu.exists():
                raise SystemExit("Aperçu PNG impossible (pdftoppm)")
            shutil.move(str(rendu), str(png))
        return
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["qlmanage", "-t", "-s", "1400", "-o", tmp, str(pdf)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        rendu = Path(tmp) / (Path(pdf).name + ".png")
        if not rendu.exists():
            raise SystemExit("Aperçu PNG impossible (qlmanage)")
        shutil.move(str(rendu), str(png))


def main():
    ap = argparse.ArgumentParser(description="PDF des paroles aux couleurs Tadasong")
    ap.add_argument("dossier", nargs="?", default=".", help="dossier de la commande (brief.json + paroles.txt)")
    ap.add_argument("--paroles", help="fichier de paroles (défaut : <dossier>/paroles.txt)")
    ap.add_argument("--titre")
    ap.add_argument("--prenom")
    ap.add_argument("--dedicace")
    ap.add_argument("--illustration", help="image facultative en tête de page (option paroles illustrées)")
    ap.add_argument("--sortie", help="PDF de sortie (défaut : <dossier>/paroles.pdf)")
    ap.add_argument("--apercu", action="store_true", help="écrit aussi paroles_p1.png (aperçu de la page 1)")
    ap.add_argument("--complet", action="store_true", help="imprime chaque refrain en entier (sinon rappel du 1er vers)")
    ap.add_argument("--exiger-polices", action="store_true",
                    help="code 1 et aucun PDF si Bodoni Moda ou Figtree ne sont pas chargées (routine cloud)")
    ap.add_argument("--langue", help="fr | en | es (défaut : brief.json → langue_chant, sinon langue, sinon fr)")
    a = ap.parse_args()

    dossier = Path(a.dossier).resolve()
    brief_path = dossier / "brief.json"
    brief = json.loads(brief_path.read_text(encoding="utf-8")) if brief_path.exists() else {}
    paroles_path = Path(a.paroles) if a.paroles else dossier / "paroles.txt"
    if not paroles_path.exists():
        raise SystemExit(f"Paroles introuvables : {paroles_path}")
    langue = langues.langue_ou_none(a.langue) if a.langue else langues_emails.langue_chanson(brief)
    if langue is None:
        raise SystemExit(f"Langue non prise en charge ({a.langue or brief.get('langue_chant') or brief.get('langue')}) : "
                         "fr, en ou es. Aucun PDF écrit.")

    def typo_l(t, rem):
        return typo(t, rem) if langue == "fr" else langues.typo(t, rem, langue)

    prenom = a.prenom or brief.get("prenom")
    titre = a.titre or brief.get("titre")
    if not prenom or not titre:
        raise SystemExit("Il manque le prénom ou le titre (brief.json : \"prenom\", \"titre\" — ou --prenom / --titre)")

    remplacements = dict(brief.get("remplacements_pdf") or {})
    if brief.get("prenom_suno") and brief["prenom_suno"] != prenom:
        remplacements.setdefault(brief["prenom_suno"], prenom)
    sections = lire_sections(paroles_path.read_text(encoding="utf-8"), langue)
    if not sections:
        raise SystemExit("Aucune parole lue dans " + str(paroles_path))
    textes = [titre] + [v[0] for s in sections for v in s["vers"] if v]
    for mot in suspects(textes, remplacements):
        print(f"  ! « {mot} » : si c'est un prénom écrit avec tiret pour Suno, ajoute-le à remplacements_pdf dans brief.json", file=sys.stderr)
    for s in sections:
        s["vers"] = [None if v is None else (typo_l(v[0], remplacements), v[1]) for v in s["vers"]]
    if not (a.complet or brief.get("pdf_complet")):
        marquer_reprises(sections)

    illustration = a.illustration or brief.get("illustration")
    if illustration:
        illustration = Path(illustration)
        if not illustration.is_absolute():
            illustration = (dossier / illustration) if (dossier / illustration).exists() else illustration.resolve()
        if not illustration.exists():
            raise SystemExit(f"Illustration introuvable : {illustration}")

    sortie = Path(a.sortie) if a.sortie else dossier / "paroles.pdf"
    page_html = construire_html(typo_l(titre, remplacements), prenom, sections,
                                typo_l(a.dedicace or brief.get("dedicace", ""), {}), illustration, langue)
    mise = rendre_pdf(page_html, sortie, exiger_polices=a.exiger_polices)
    pages = "1 page" if mise["pages"] == 1 else "plusieurs pages (paroles très longues)"
    coupes = f", {mise['coupes']} vers sur 2 lignes" if mise.get("coupes") else ""
    print(f"PDF -> {sortie}  ({mise['cols']} colonne(s), texte {mise['fs']} px{coupes}, {pages})")
    if a.apercu:
        png = sortie.with_name(sortie.stem + "_p1.png")
        apercu_png(sortie, png)
        print(f"Aperçu -> {png}")


if __name__ == "__main__":
    main()
