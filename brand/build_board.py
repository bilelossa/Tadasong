"""Génère brand/planche-identite.html : comparaison des 3 pistes d'identité Tadasong.

Lit brand/directions/<slug>/spec.json et les SVG, les intègre en ligne (ids et classes
préfixés pour éviter les collisions entre logos) et produit une page autonome.
Usage : python3 brand/build_board.py
"""
import html, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIRS = HERE / "directions"
ORDER = ["rideau", "etoile", "boite"]
SCORES = {  # notes du jury (maman Instagram, designer, expert pub)
    "rideau": (8, 8, 7.5),
    "etoile": (6, 6.5, 8),
    "boite": (6.5, 5.5, 5.5),
}


def inline_svg(path, prefix, css_class=""):
    s = path.read_text()
    s = re.sub(r"<\?xml[^>]*\?>", "", s)
    s = re.sub(r"@import[^;]*;", "", s)
    ids = set(re.findall(r'\bid="([^"]+)"', s))
    for i in sorted(ids, key=len, reverse=True):
        s = re.sub(rf'\bid="{re.escape(i)}"', f'id="{prefix}{i}"', s)
        s = s.replace(f"url(#{i})", f"url(#{prefix}{i})").replace(f'href="#{i}"', f'href="#{prefix}{i}"')
        s = re.sub(rf'(aria-labelledby|aria-describedby)="{re.escape(i)}"', rf'\1="{prefix}{i}"', s)
    classes = set()
    for m in re.findall(r'\bclass="([^"]+)"', s):
        classes.update(m.split())
    for c in sorted(classes, key=len, reverse=True):
        s = re.sub(rf"\.{re.escape(c)}(?=[\s,{{:.\[>+~)])", f".{prefix}{c}", s)
    s = re.sub(r'\bclass="([^"]+)"', lambda m: 'class="' + " ".join(prefix + c for c in m.group(1).split()) + '"', s)
    s = re.sub(r"\s(width|height)=\"[\d.]+(px)?\"", "", s, count=2)  # taille pilotée par le CSS
    if css_class:
        s = s.replace("<svg", f'<svg class="{css_class}"', 1)
    return s.strip()


def pal(spec, *roles, default="#888"):
    for r in roles:
        for p in spec["palette"]:
            if p.get("role", "").lower() == r:
                return p["hex"]
    return default


def first_file(d, *names):
    for n in names:
        if (DIRS / d / n).exists():
            return DIRS / d / n
    return None


def section(slug, idx):
    spec = json.loads((DIRS / slug / "spec.json").read_text())
    p = f"{slug}-"
    primary = pal(spec, "primary")
    secondary = pal(spec, "secondary")
    accent = pal(spec, "accent")
    bg = pal(spec, "background")
    surface = pal(spec, "surface")
    text = pal(spec, "text")
    muted = pal(spec, "text-muted", "text")
    dark = pal(spec, "dark-background", "background-dark")
    logo = first_file(slug, "logo-horizontal.svg")
    logo_dark = first_file(slug, "logo-mono-white.svg", "logo-horizontal-fond-sombre.svg", "logo-horizontal-nuit.svg")
    stacked = first_file(slug, "logo-stacked.svg")
    icon = first_file(slug, "app-icon.svg")
    symbol = first_file(slug, "favicon.svg", "symbol.svg")
    s = SCORES.get(slug, (0, 0, 0))
    swatches = "".join(
        f'<li><span class="sw" style="background:{html.escape(c["hex"])}"></span>'
        f'<span class="swl">{html.escape(c.get("name") or c.get("role", ""))}</span>'
        f'<code>{html.escape(c["hex"].upper())}</code></li>'
        for c in spec["palette"][:8]
    )
    fonts = spec["fonts"]
    disp = fonts["display"].split("—")[0].split("(")[0].split(" ")[0].strip()
    body = fonts["body"].split("—")[0].split("(")[0].split(" ")[0].strip()
    return f"""
<section class="dir" id="{slug}" style="--d-primary:{primary};--d-secondary:{secondary};--d-accent:{accent};--d-bg:{bg};--d-surface:{surface};--d-text:{text};--d-muted:{muted};--d-dark:{dark};--d-display:'{disp}';--d-body:'{body}'">
  <header class="dir-head">
    <p class="eyebrow">Piste {idx}</p>
    <h2>{html.escape(spec["name"])}</h2>
    <p class="tagline">{html.escape(spec["tagline"])}</p>
    <p class="concept">{html.escape(spec["concept"])}</p>
    <dl class="scores">
      <div><dt>Maman Instagram</dt><dd>{s[0]:g}<small>/10</small></dd></div>
      <div><dt>Designer</dt><dd>{s[1]:g}<small>/10</small></dd></div>
      <div><dt>Expert pub</dt><dd>{s[2]:g}<small>/10</small></dd></div>
    </dl>
  </header>

  <div class="stage">
    <div class="plate light">{inline_svg(logo, p + "lh-", "logo-h") if logo else ""}</div>
    <div class="plate dark">{inline_svg(logo_dark, p + "ld-", "logo-h") if logo_dark else ""}</div>
    <div class="plate light small">{inline_svg(stacked, p + "st-", "logo-st") if stacked else ""}</div>
    <div class="plate icons">
      {inline_svg(icon, p + "ic-", "icon-lg") if icon else ""}
      <div class="favs">
        {"".join(inline_svg(symbol, f"{p}fv{n}-", f"fav fav{n}") for n in (64, 32, 16)) if symbol else ""}
        <p>favicon 64 / 32 / 16 px</p>
      </div>
    </div>
  </div>

  <div class="mock">
    <div class="phone">
      <div class="ph-top">{inline_svg(logo, p + "ph-", "ph-logo") if logo else ""}</div>
      <p class="ph-eyebrow">Chanson personnalisée</p>
      <h3 class="ph-h1">Ta-da&nbsp;! Une chanson où votre enfant est le héros.</h3>
      <p class="ph-body">Racontez-nous ce qu'il aime. Nous écrivons sa chanson et son clip, livrés en 48&nbsp;h.</p>
      <a class="ph-btn" href="#{slug}">Créer sa chanson</a>
      <div class="ph-card">
        <p class="ph-card-t">Clip illustré animé</p>
        <p class="ph-card-p">54,90&nbsp;€</p>
        <p class="ph-card-d">Chanson + clip livre de contes, paroles karaoké</p>
      </div>
    </div>
    <div class="spec">
      <h4>Couleurs</h4>
      <ul class="swatches">{swatches}</ul>
      <h4>Typographies</h4>
      <p class="type-disp">{html.escape(disp)} <span>Aa Ta-da&nbsp;!</span></p>
      <p class="type-body">{html.escape(body)} · Le texte courant, les boutons et le formulaire.</p>
      <h4>Mouvement</h4>
      <p class="motion">{html.escape(spec["motion"])}</p>
    </div>
  </div>
</section>"""


def main():
    slugs = [s for s in ORDER if (DIRS / s / "spec.json").exists()]
    sections = "\n".join(section(s, i + 1) for i, s in enumerate(slugs))
    nav = "".join(f'<a href="#{s}">{html.escape(json.loads((DIRS / s / "spec.json").read_text())["name"])}</a>' for s in slugs)
    page = TEMPLATE.replace("{{SECTIONS}}", sections).replace("{{NAV}}", nav)
    out = HERE / "planche-identite.html"
    out.write_text(page)
    print(out, len(page) // 1024, "Ko")


TEMPLATE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Tadasong, trois pistes</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT,WONK@0,9..144,400..700,0..100,0..1;1,9..144,400..700,0..100,0..1&family=Figtree:wght@400;500;600;700;800&family=Caveat:wght@600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Planche neutre : la page s'efface, chaque piste porte ses propres couleurs dans son bloc. */
:root {
  color-scheme: light;
  --ink: #1f1b24;
  --ink-soft: #5d5766;
  --paper: #f6f4f2;
  --panel: #ffffff;
  --line: #e4e0e6;
  --focus: #6a48b0;
  --f-ui: 'Figtree', system-ui, -apple-system, 'Segoe UI', sans-serif;
  --f-disp: 'Fraunces', Georgia, 'Times New Roman', serif;
  --f-mono: 'IBM Plex Mono', ui-monospace, Menlo, monospace;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --ink: #f1edf3; --ink-soft: #b0a8b8; --paper: #151219; --panel: #1f1b25; --line: #332d3b; --focus: #cbb8f5;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --ink: #f1edf3; --ink-soft: #b0a8b8; --paper: #151219; --panel: #1f1b25; --line: #332d3b; --focus: #cbb8f5;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 400 16px/1.6 var(--f-ui); padding-inline: 16px; }
main { max-width: 1180px; margin-inline: auto; padding-block: 40px 80px; display: grid; gap: 56px; }
a:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
.intro { display: grid; gap: 10px; max-width: 68ch; }
.intro h1 { font: 600 clamp(2rem, 4vw, 3rem)/1.05 var(--f-disp); font-variation-settings: 'SOFT' 100; margin: 0; text-wrap: balance; letter-spacing: -0.02em; }
.intro p { margin: 0; color: var(--ink-soft); }
.nav { display: flex; flex-wrap: wrap; gap: 8px; }
.nav a { color: var(--ink); text-decoration: none; border: 1px solid var(--line); border-radius: 999px; padding: 6px 14px; font-weight: 600; font-size: 14px; background: var(--panel); }
.dir { display: grid; gap: 24px; padding-top: 24px; border-top: 1px solid var(--line); }
.dir-head { display: grid; gap: 8px; max-width: 72ch; }
.eyebrow { margin: 0; font: 500 12px/1 var(--f-mono); letter-spacing: .12em; text-transform: uppercase; color: var(--ink-soft); }
.dir-head h2 { margin: 0; font: 600 clamp(1.8rem, 3.4vw, 2.6rem)/1.05 var(--f-disp); letter-spacing: -0.015em; text-wrap: balance; }
.tagline { margin: 0; font: italic 500 1.25rem/1.3 var(--f-disp); color: var(--ink); }
.concept { margin: 0; color: var(--ink-soft); }
.scores { display: flex; flex-wrap: wrap; gap: 8px 20px; margin: 6px 0 0; }
.scores div { display: flex; align-items: baseline; gap: 8px; }
.scores dt { font-size: 13px; color: var(--ink-soft); }
.scores dd { margin: 0; font: 600 1.2rem/1 var(--f-mono); font-variant-numeric: tabular-nums; }
.scores small { font-size: .7em; color: var(--ink-soft); }
.stage { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.plate { border-radius: 14px; padding: 28px; display: grid; place-items: center; min-height: 170px; }
.plate.light { background: var(--d-bg); border: 1px solid color-mix(in srgb, var(--d-primary) 12%, transparent); }
.plate.dark { background: var(--d-dark); }
.plate.icons { background: var(--panel); border: 1px solid var(--line); grid-template-columns: auto auto; gap: 28px; justify-content: center; }
.logo-h { width: min(100%, 420px); height: auto; }
.logo-st { width: min(100%, 220px); height: auto; max-height: 150px; }
.icon-lg { width: 120px; height: 120px; }
.favs { display: flex; align-items: flex-end; gap: 14px; flex-wrap: wrap; }
.favs p { flex-basis: 100%; margin: 0; font: 400 12px/1 var(--f-mono); color: var(--ink-soft); }
.fav64 { width: 64px; height: 64px; } .fav32 { width: 32px; height: 32px; } .fav16 { width: 16px; height: 16px; }
.mock { display: grid; grid-template-columns: minmax(0, 340px) minmax(0, 1fr); gap: 20px; align-items: start; }
.phone { background: var(--d-bg); color: var(--d-text); border-radius: 28px; padding: 22px 20px 24px; display: grid; gap: 12px; border: 1px solid color-mix(in srgb, var(--d-primary) 15%, transparent); box-shadow: 0 20px 40px -24px color-mix(in srgb, var(--d-primary) 45%, transparent); }
.ph-top { padding-bottom: 6px; }
.ph-logo { height: 30px; width: auto; max-width: 100%; }
.ph-eyebrow { margin: 0; font: 600 11px/1 var(--d-body), var(--f-ui); letter-spacing: .14em; text-transform: uppercase; color: var(--d-muted); }
.ph-h1 { margin: 0; font: 600 1.7rem/1.1 var(--d-display), var(--f-disp); font-variation-settings: 'SOFT' 100; letter-spacing: -0.015em; text-wrap: balance; color: var(--d-text); }
.ph-body { margin: 0; font: 400 15px/1.55 var(--d-body), var(--f-ui); color: var(--d-muted); }
.ph-btn { justify-self: start; background: var(--d-primary); color: #fff; text-decoration: none; font: 600 15px/1 var(--d-body), var(--f-ui); padding: 14px 20px; border-radius: 999px; }
.ph-card { background: var(--d-surface); border-radius: 16px; padding: 14px 16px; display: grid; gap: 2px; border: 1px solid color-mix(in srgb, var(--d-primary) 10%, transparent); }
.ph-card-t { margin: 0; font: 600 15px/1.3 var(--d-body), var(--f-ui); color: var(--d-text); }
.ph-card-p { margin: 0; font: 600 1.3rem/1.2 var(--d-display), var(--f-disp); color: var(--d-primary); }
.ph-card-d { margin: 0; font-size: 13px; color: var(--d-muted); }
.spec { background: var(--panel); border: 1px solid var(--line); border-radius: 16px; padding: 20px; display: grid; gap: 10px; }
.spec h4 { margin: 8px 0 0; font: 500 12px/1 var(--f-mono); letter-spacing: .12em; text-transform: uppercase; color: var(--ink-soft); }
.swatches { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); gap: 10px; }
.swatches li { display: grid; gap: 4px; font-size: 13px; }
.sw { height: 40px; border-radius: 10px; border: 1px solid var(--line); }
.swl { color: var(--ink); line-height: 1.2; }
.swatches code { font: 400 12px/1 var(--f-mono); color: var(--ink-soft); }
.type-disp { margin: 0; font: 600 1.6rem/1.2 var(--d-display), var(--f-disp); font-variation-settings: 'SOFT' 100; }
.type-disp span { color: var(--ink-soft); font-style: italic; font-weight: 500; }
.type-body { margin: 0; font-family: var(--d-body), var(--f-ui); color: var(--ink-soft); }
.motion { margin: 0; color: var(--ink-soft); font-size: 15px; }
.foot { color: var(--ink-soft); font-size: 14px; max-width: 70ch; }
@media (max-width: 760px) {
  .stage, .mock { grid-template-columns: 1fr; }
  .plate.icons { grid-template-columns: 1fr; justify-items: center; }
}
@media (prefers-reduced-motion: reduce) { * { scroll-behavior: auto; } }
</style>
</head>
<body>
<main>
  <header class="intro">
    <p class="eyebrow">Identité visuelle</p>
    <h1>Tadasong, trois pistes</h1>
    <p>Chaque piste a son logo, sa palette, ses typographies et un exemple d'écran mobile. Les notes viennent d'un jury de trois profils : une maman sur Instagram, un designer produit et un expert en publicité.</p>
    <nav class="nav" aria-label="Pistes">
{{NAV}}
    </nav>
  </header>
{{SECTIONS}}
  <p class="foot">Toutes les polices sont gratuites pour un usage commercial (Google Fonts). Les fichiers sources (SVG) sont dans le dossier brand/directions du projet.</p>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    main()
