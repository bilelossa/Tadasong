"""Pochette titrée : cover.png (image générée, sans texte) -> cover_titled.png.

Titre « Le roi des dinos » en haut (dégradé jaune, contour bleu nuit, ombre douce)
et bandeau « Chanson personnalisée pour Théo » en bas.
Usage : python make_cover.py [layout] [sortie]   (layout = top | split, défaut split ; TITLE et SUB ci-dessous,
        cover.png à côté du script : l'ancienne façon, copie du script modifiée, marche toujours)
Sans copie ni modification (recommandé, langue de la chanson comprise) :
  python3 pipeline/make_cover.py --dossier commandes/1001
      titre = brief.json → titre ; sous-titre selon la langue de la chanson (brief.json → langue_chant, sinon langue) :
      « Chanson personnalisée pour Théo » · « A personalized song for Emma » · « Una canción personalizada para Ana » ;
      image <dossier>/cover.png → <dossier>/cover_titled.png
  Options : --titre « … » --prenom « … » --langue fr|en|es --sous-titre « … » (texte imposé) --image F --sortie F --layout
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
POLICE_MAC = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
POLICES_LIBRES = ("Nunito-Black.ttf", "Nunito-ExtraBold.ttf", "VarelaRound-Regular.ttf")   # pipeline/polices/ (OFL)


def choisir_police():
    """Même ordre que build_clip.py : TADASONG_POLICE, sinon la police du Mac, sinon pipeline/polices/ (cloud)."""
    import os
    v = os.environ.get("TADASONG_POLICE", "").strip()
    if v:
        if not Path(v).is_file():
            raise SystemExit(f"TADASONG_POLICE : fichier introuvable ({v})")
        return v
    if Path(POLICE_MAC).is_file():
        return POLICE_MAC
    for nom in POLICES_LIBRES:
        p = Path(__file__).resolve().parent / "polices" / nom
        if p.is_file():
            return str(p)
    raise SystemExit("Aucune police : ni TADASONG_POLICE, ni la police du Mac, ni pipeline/polices/ "
                     "(" + ", ".join(POLICES_LIBRES) + ") : voir pipeline/polices/LISEZMOI.md")


FONT = choisir_police()
TITLE = "Le roi des dinos"
SUB = "Chanson personnalisée pour Théo"
NAVY = (27, 52, 125)
SS = 2  # sur-échantillonnage du texte


def fit_font(text, max_w, size):
    while True:
        f = ImageFont.truetype(FONT, size)
        if f.getlength(text) <= max_w or size < 20:
            return f
        size -= 2


def gradient(w, h, top, bottom):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        k = y / max(h - 1, 1)
        g.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
    return g.resize((w, h))


def shadowed_text(size_wh, xy, text, font, fill, stroke, stroke_w, shadow_off, shadow_blur, shadow_alpha):
    """Renvoie un calque RGBA (taille size_wh) avec texte + contour + ombre douce."""
    W, H = size_wh
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # ombre
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).text((xy[0] + shadow_off[0], xy[1] + shadow_off[1]), text, font=font, fill=255,
                            stroke_width=stroke_w, stroke_fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur)).point(lambda v: int(v * shadow_alpha))
    layer.paste(Image.new("RGBA", (W, H), (10, 20, 50, 255)), (0, 0), sh)
    # contour
    st = Image.new("L", (W, H), 0)
    ImageDraw.Draw(st).text(xy, text, font=font, fill=255, stroke_width=stroke_w, stroke_fill=255)
    layer.paste(Image.new("RGBA", (W, H), stroke + (255,)), (0, 0), st)
    # remplissage (couleur unie ou dégradé)
    fm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fm).text(xy, text, font=font, fill=255)
    if isinstance(fill, Image.Image):
        layer.paste(fill.convert("RGBA"), (0, 0), fm)
    else:
        layer.paste(Image.new("RGBA", (W, H), fill + (255,)), (0, 0), fm)
    return layer


def build(layout="split", titre=None, sous_titre=None, image=None):
    TITLE = titre or globals()["TITLE"]
    SUB = sous_titre or globals()["SUB"]
    base = Image.open(image or (ROOT / "cover.png")).convert("RGBA")
    W0, H0 = base.size
    W, H = W0 * SS, H0 * SS
    img = base.resize((W, H), Image.LANCZOS)

    # léger voile en haut pour la lisibilité du titre
    veil = Image.new("L", (1, H), 0)
    for y in range(H):
        k = max(0.0, 1 - y / (H * 0.24))
        veil.putpixel((0, y), int(70 * k * k))
    veil = veil.resize((W, H))
    img.paste(Image.new("RGBA", (W, H), NAVY + (255,)), (0, 0), veil)

    # titre
    tf = fit_font(TITLE, W * 0.86, int(112 * SS))
    tw = tf.getlength(TITLE)
    asc, desc = tf.getmetrics()
    tx, ty = (W - tw) / 2, 26 * SS
    grad = gradient(W, H, (255, 236, 110), (255, 172, 30))
    # dégradé aligné sur la hauteur du titre
    grad = Image.new("RGB", (W, H), (255, 190, 40))
    grad.paste(gradient(W, asc + desc, (255, 240, 120), (255, 165, 25)), (0, int(ty)))
    title = shadowed_text((W, H), (tx, ty), TITLE, tf, grad, NAVY, 9 * SS, (0, 7 * SS), 7 * SS, 0.75)
    img.alpha_composite(title)

    sf = ImageFont.truetype(FONT, int(40 * SS))
    sw = sf.getlength(SUB)
    if layout == "top":
        sy = ty + asc + desc + 8 * SS
        sub = shadowed_text((W, H), ((W - sw) / 2, sy), SUB, sf, (255, 255, 255), NAVY, 5 * SS,
                            (0, 4 * SS), 5 * SS, 0.7)
        img.alpha_composite(sub)
    else:
        # bandeau bas : dégradé bleu nuit + texte blanc
        band = Image.new("L", (1, H), 0)
        for y in range(H):
            k = (y - H * 0.84) / (H * 0.16)
            band.putpixel((0, y), int(215 * min(1, max(0, k)) ** 1.3))
        band = band.resize((W, H))
        img.paste(Image.new("RGBA", (W, H), (20, 36, 92, 255)), (0, 0), band)
        sy = H - 66 * SS
        sub = shadowed_text((W, H), ((W - sw) / 2, sy), SUB, sf, (255, 255, 255), NAVY, 3 * SS,
                            (0, 3 * SS), 4 * SS, 0.6)
        img.alpha_composite(sub)

    out = img.resize((W0, H0), Image.LANCZOS).convert("RGB")
    return out


def sous_titre_pour(prenom, langue="fr"):
    """« Chanson personnalisée pour Théo » (fr, inchangé) · « A personalized song for Emma » · « Una canción
    personalizada para Ana »."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import langues_emails
    return langues_emails.texte("pochette_sous_titre", langue, prenom=prenom)


def main(argv=None):
    import argparse
    import json
    ap = argparse.ArgumentParser(description="Pochette titrée : cover.png -> cover_titled.png")
    ap.add_argument("layout_pos", nargs="?", choices=("top", "split"), help="mise en page (ancienne façon)")
    ap.add_argument("sortie_pos", nargs="?", help="fichier de sortie (ancienne façon)")
    ap.add_argument("--dossier", help="dossier de la chanson : brief.json, cover.png -> cover_titled.png")
    ap.add_argument("--titre"), ap.add_argument("--prenom"), ap.add_argument("--sous-titre")
    ap.add_argument("--langue", help="fr | en | es (défaut : brief.json → langue_chant, sinon langue, sinon fr)")
    ap.add_argument("--image"), ap.add_argument("--sortie")
    ap.add_argument("--layout", choices=("top", "split"))
    a = ap.parse_args(argv)
    layout = a.layout or a.layout_pos or "split"
    brief, dossier = {}, Path(a.dossier).resolve() if a.dossier else None
    if dossier:
        try:
            brief = json.loads((dossier / "brief.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise SystemExit(f"brief.json illisible dans {dossier} ({e})")
    titre = a.titre or brief.get("titre")
    sous_titre = a.sous_titre
    if not sous_titre and (a.prenom or brief.get("prenom")):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import langues
        import langues_emails
        langue = langues.langue_ou_none(a.langue) if a.langue else langues_emails.langue_chanson(brief)
        if langue is None:
            raise SystemExit(f"Langue non prise en charge ({a.langue or brief.get('langue_chant') or brief.get('langue')}) : "
                             "fr, en ou es. Aucune pochette écrite.")
        sous_titre = sous_titre_pour(a.prenom or brief.get("prenom"), langue)
    if dossier and not (titre and sous_titre):
        raise SystemExit("Il manque le titre ou le prénom (brief.json : « titre », « prenom » — ou --titre / --prenom)")
    image = a.image or (str(dossier / "cover.png") if dossier else None)
    dest = a.sortie or a.sortie_pos or (str(dossier / "cover_titled.png") if dossier else str(ROOT / "cover_titled.png"))
    build(layout, titre, sous_titre, image).save(dest)
    print("->", dest)


if __name__ == "__main__":
    main()
