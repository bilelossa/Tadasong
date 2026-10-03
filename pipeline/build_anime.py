"""Dessin animé 3D du Premium : TOUTE la chanson animée (décision du 02/10/2026, TADASONG.md §8.5).

Deux temps, dans le dossier du clip (song.mp3, lyrics.txt avec ses balises [Verse 1]…, transcript.json) :

1) PLAN DE PLANS + ESTIMATION (gratuit, avant toute demande de crédits) :
     python pipeline/build_anime.py --plan <dossier_du_clip> [--refrains-reutilises] [--duree S] [--force]
   → écrit shots.json (v2) : un plan Kling par segment de la chanson, de 0 s jusqu'à la fin du MP3 (intro et
     passages instrumentaux compris), chaque plan avec sa durée Kling à demander (3 à 15 s) ; et affiche (JSON)
     l'estimation des crédits : secondes Kling × 1,5 + plans à refaire (≈ 15 %) + images en qualité basse.
   --refrains-reutilises : les refrains identiques au 1er refrain reprennent ses plans (en miroir) : moins de crédits.
   --force : remplace un shots.json existant (sinon refus, pour ne pas écraser des plans déjà payés).

2) MONTAGE (après génération des plans dans shots/) :
     python pipeline/build_anime.py <dossier_du_clip> [--extrait]
   → clip_anime.mp4 : plans recadrés en 1080×1920, fondus courts, karaoké doré, paillettes, fondu final.
   RÈGLE : le clip dure autant que la chanson (à 1 s près, contrôle refait à la fin). Un "end" plus court que le MP3
   est refusé, sauf --extrait (ou "extrait": true dans shots.json : démos uniquement, jamais une commande).

shots.json v2 : {"v": 2, "end": <s>, "shots": [{"video": "shots/s01.mp4", "debut_s": 0.0, "lignes": [0, 1],
  "duree_kling": 8, "texte": "…", "miroir": false, "depart_s": 0}], "estimation": {…}}
  - "debut_s" (secondes) ou "from_line" (index de ligne chantée, ancien format v1 : début = 1er mot − 0,25 s) ;
  - la même vidéo peut servir à plusieurs plans (refrains réutilisés) ; "miroir": true la retourne gauche-droite ;
    "depart_s" commence plus loin dans la vidéo source ;
  - "line_spans": {"<index ligne>": [début, fin]} corrige le calage d'une ligne mal transcrite (comme build_clip_v2).
Un plan trop court pour son segment est ralenti de 15 % au plus ; au-delà, refus (code 1) avec la durée à refaire.
Rendu en parallèle : TADASONG_PROCESSUS morceaux (cloud : 4 ; Mac : 10 par défaut).
Codes de sortie : 0 fait · 1 données incorrectes (plan trop court, fin trop courte, fichier manquant) · 3 rien à faire.
"""
import json
import math
import os
import re
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))  # build_clip_v2.py et build_clip.py sont dans le même dossier

W, H, FPS = 1080, 1920, 30
XF = 0.35                      # fondu entre deux plans (s)
KLING_MIN, KLING_MAX = 3, 15   # durées acceptées par kling3_0 (s)
CIBLE, PLAN_MAX = 8.0, 12.0    # longueur visée / maximale d'un segment (s)
SEUIL_INSTRU = 4.0             # silence entre deux lignes au-delà duquel le passage instrumental a son propre plan
RALENTI_MAX = 0.15             # un plan peut être ralenti de 15 % au plus
CREDIT_S = 1.5                 # kling3_0, mode std, sound off : crédits par seconde
CREDIT_IMAGE = 0.25            # gpt_image_2_5, quality low, resolution 1k
PART_REFAITS = 0.15            # plans à refaire (≈ 1 sur 6 à 8)
CREDIT_EUR = 0.05
SECTIONS = ("verse", "pre-chorus", "prechorus", "chorus", "final chorus", "post-chorus", "bridge", "outro", "intro",
            "hook", "refrain", "couplet", "pont")
E_OK, E_DONNEES, E_RIEN = 0, 1, 3


class Refus(Exception):
    """Données incorrectes : message clair, code 1."""


# ---------------------------------------------------------------- paroles, sections, calage
def lire_paroles(dossier):
    """lyrics.txt → (lignes chantées, sections). Une section = {"type", "nom", "lignes": [index…]}.
    [Whispered] et les balises inconnues ne coupent pas la section en cours."""
    lignes, sections, cur = [], [], None
    for brut in (Path(dossier) / "lyrics.txt").read_text(encoding="utf-8").splitlines():
        s = brut.strip()
        if not s:
            continue
        m = re.fullmatch(r"\[([^\]]+)\]", s)
        if m:
            nom = m.group(1).strip()
            base = re.sub(r"\s*\d+$", "", nom.lower())
            if base in SECTIONS:
                typ = "chorus" if base in ("chorus", "final chorus", "refrain") else base
                cur = {"type": typ, "nom": nom, "lignes": []}
                sections.append(cur)
            continue
        if s.startswith("["):
            continue
        if cur is None:
            cur = {"type": "verse", "nom": "Verse", "lignes": []}
            sections.append(cur)
        cur["lignes"].append(len(lignes))
        lignes.append(s)
    return lignes, [x for x in sections if x["lignes"]]


def calage(dossier, lignes, line_spans=None):
    """Temps mot à mot de chaque ligne (build_clip_v2.word_times) + plages forcées "line_spans"."""
    import build_clip_v2 as v2
    per_line = v2.word_times(lignes, json.loads((Path(dossier) / "transcript.json").read_text(encoding="utf-8")))
    for li, (s0, s1) in (line_spans or {}).items():
        pl = per_line[int(li)]
        pas = (s1 - s0) / len(pl)
        per_line[int(li)] = [(w, s0 + k * pas, s0 + (k + 1) * pas - 0.05) for k, (w, _, _) in enumerate(pl)]
    return per_line


def duree_media(chemin):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(chemin)]))


def duree_kling(segment):
    """Durée à demander à Kling pour couvrir un segment (+ fondu + marge), entière, entre 3 et 15 s."""
    return max(KLING_MIN, min(KLING_MAX, math.ceil(segment + XF + 0.3)))


# ---------------------------------------------------------------- 1) plan de plans de toute la chanson
def blocs_de_la_chanson(lignes, sections, per_line, fin):
    """Découpe 0 → fin en blocs : une ligne chantée (section = son index) ou un passage instrumental (section None)."""
    sec_de = {i: k for k, s in enumerate(sections) for i in s["lignes"]}
    deb = [max(0.0, pl[0][1] - 0.25) for pl in per_line]
    fins = [pl[-1][2] for pl in per_line]
    blocs, t = [], 0.0
    if deb and deb[0] >= SEUIL_INSTRU:
        blocs.append({"debut": 0.0, "fin": deb[0], "lignes": [], "section": None})
        t = deb[0]
    for i in range(len(lignes)):
        suivant = deb[i + 1] if i + 1 < len(lignes) else fin
        sortie = min(suivant, fins[i] + 0.8)
        if suivant - sortie >= SEUIL_INSTRU:
            blocs.append({"debut": t, "fin": sortie, "lignes": [i], "section": sec_de.get(i)})
            blocs.append({"debut": sortie, "fin": suivant, "lignes": [], "section": None})
        else:
            blocs.append({"debut": t, "fin": suivant, "lignes": [i], "section": sec_de.get(i)})
        t = suivant
    if not lignes:
        blocs.append({"debut": 0.0, "fin": fin, "lignes": [], "section": None})
    out = []
    for b in blocs:                                   # blocs trop longs : coupés en parts égales
        long_ = b["fin"] - b["debut"]
        n = max(1, math.ceil(long_ / CIBLE)) if long_ > PLAN_MAX else 1
        for k in range(n):
            out.append(dict(b, debut=b["debut"] + long_ * k / n, fin=b["debut"] + long_ * (k + 1) / n,
                            lignes=b["lignes"] if k == 0 else []))
    return [b for b in out if b["fin"] - b["debut"] > 0.05]


def grouper(blocs):
    """Regroupe des blocs consécutifs d'une même unité : ≈ CIBLE s par plan, jamais plus de PLAN_MAX."""
    groupes, cur = [], []
    for b in blocs:
        long_cur = cur[-1]["fin"] - cur[0]["debut"] if cur else 0.0
        if cur and (long_cur >= CIBLE or long_cur + (b["fin"] - b["debut"]) > PLAN_MAX):
            groupes.append(cur)
            cur = []
        cur.append(b)
    if cur:
        groupes.append(cur)
    return groupes


def plan_de_plans(lignes, sections, per_line, fin, reutiliser=False):
    """Liste des plans couvrant 0 → fin. Chaque plan : debut_s, fin_s, lignes, video, miroir, section."""
    blocs = blocs_de_la_chanson(lignes, sections, per_line, fin)
    unites = []                                       # blocs consécutifs d'une même section (ou d'un même instrumental)
    for b in blocs:
        cle = ("s", b["section"]) if b["section"] is not None else ("i", None)
        if unites and unites[-1][0] == cle and cle[0] == "s":
            unites[-1][1].append(b)
        else:
            unites.append((cle, [b]))
    norme = lambda i: re.sub(r"\W+", " ", lignes[i].lower()).strip()
    gabarit, occurrence, plans, n_video = None, 0, [], 0
    for (genre, k), bl in unites:
        sec = sections[k] if genre == "s" else None
        groupes = None
        complet = bool(sec) and sorted(i for b in bl for i in b["lignes"]) == sec["lignes"]
        if reutiliser and complet and sec["type"] == "chorus":
            textes = [norme(i) for i in sec["lignes"]]
            if gabarit is None:
                gabarit = {"textes": textes, "groupes": None, "videos": None}
            elif textes[:len(gabarit["textes"])] == gabarit["textes"] and len(bl) >= len(gabarit["textes"]):
                occurrence += 1
                groupes, pos = [], 0
                for taille in gabarit["groupes"]:
                    groupes.append(bl[pos:pos + taille])
                    pos += taille
                reste = grouper(bl[pos:])
                for j, g in enumerate(groupes):
                    plans.append({"blocs": g, "video": gabarit["videos"][j], "miroir": occurrence % 2 == 1})
                for g in reste:
                    n_video += 1
                    plans.append({"blocs": g, "video": f"shots/s{n_video:02d}.mp4", "miroir": False})
                continue
        groupes = grouper(bl)
        debut_plans = len(plans)
        for g in groupes:
            n_video += 1
            plans.append({"blocs": g, "video": f"shots/s{n_video:02d}.mp4", "miroir": False})
        if gabarit is not None and gabarit["groupes"] is None and complet and sec["type"] == "chorus":
            gabarit["groupes"] = [len(g) for g in groupes]
            gabarit["videos"] = [p["video"] for p in plans[debut_plans:]]
    # plans minuscules (< 1,5 s) fusionnés avec le précédent (ou le suivant)
    k = 0
    while k < len(plans) and len(plans) > 1:
        p = plans[k]
        if p["blocs"][-1]["fin"] - p["blocs"][0]["debut"] < 1.5:
            j = k - 1 if k > 0 else k + 1
            plans[j]["blocs"] = sorted(plans[j]["blocs"] + p["blocs"], key=lambda b: b["debut"])
            del plans[k]
            continue
        k += 1
    sortie = []
    for p in plans:
        lg = [i for b in p["blocs"] for i in b["lignes"]]
        sortie.append({"video": p["video"], "debut_s": round(p["blocs"][0]["debut"], 2),
                       "fin_s": round(p["blocs"][-1]["fin"], 2), "lignes": lg, "miroir": p["miroir"],
                       "texte": " / ".join(lignes[i] for i in lg)[:160] or "(instrumental)"})
    return sortie


def completer_durees(plans):
    """Durée Kling de chaque vidéo = le plus long segment qu'elle couvre (+ depart_s), entre 3 et 15 s."""
    besoin = {}
    for k, p in enumerate(plans):
        seg = p["fin_s"] - p["debut_s"] + (XF if k < len(plans) - 1 else 0)
        besoin[p["video"]] = max(besoin.get(p["video"], 0.0), seg + p.get("depart_s", 0))
    for p in plans:
        p["duree_kling"] = duree_kling(besoin[p["video"]] - XF)
    trop = [p["video"] for p in plans if besoin[p["video"]] > KLING_MAX]
    if trop:
        raise Refus(f"segment trop long pour Kling (> {KLING_MAX} s) : {', '.join(sorted(set(trop)))}")
    return plans


def estimer(plans):
    """Crédits Higgsfield d'un Premium : plans Kling + plans à refaire + images (qualité basse) ; arrondi au-dessus."""
    videos = {}
    for p in plans:
        videos.setdefault(p["video"], p["duree_kling"])
    secondes = sum(videos.values())
    kling = secondes * CREDIT_S
    refaits = math.ceil(kling * PART_REFAITS)
    images = (1 + len(videos) + 2) * CREDIT_IMAGE        # avatar + 1 image clé par plan + 2 de secours
    total = math.ceil(kling + refaits + images)
    return {"plans": len(plans), "videos_a_generer": len(videos), "secondes_kling": secondes,
            "credits_kling": round(kling, 2), "credits_plans_refaits": refaits, "credits_images": round(images, 2),
            "credits_total": total, "euros": round(total * CREDIT_EUR, 2),
            "regles": "kling3_0 std, sound off, 9:16, 1,5 crédit/s ; gpt_image_2_5 quality low 1k, 0,25 crédit ; "
                      "≈ 15 % de plans refaits"}


def cmd_plan(dossier, reutiliser=False, duree=None, force=False):
    d = Path(dossier)
    cible = d / "shots.json"
    if cible.exists() and not force:
        raise Refus(f"{cible} existe déjà (plans peut-être payés) : --force pour le remplacer")
    lignes, sections = lire_paroles(d)
    if not lignes:
        raise Refus("lyrics.txt ne contient aucune ligne chantée")
    fin = float(duree) if duree else duree_media(d / "song.mp3")
    per_line = calage(d, lignes)
    choisi = completer_durees(plan_de_plans(lignes, sections, per_line, fin, reutiliser))
    est = estimer(choisi)
    est["refrains_reutilises"] = reutiliser
    try:   # l'autre option n'est qu'une information : si elle est impossible, le plan choisi reste valable
        autre = completer_durees(plan_de_plans(lignes, sections, per_line, fin, not reutiliser))
        est["autre_option"] = {"refrains_reutilises": not reutiliser, "credits_total": estimer(autre)["credits_total"]}
    except Refus as e:
        est["autre_option"] = None
        est["autre_option_impossible"] = f"{'refrains réutilisés' if not reutiliser else 'plans tous différents'} : {e}"
    est["duree_chanson_s"] = round(fin, 2)
    shots = [{k: p[k] for k in ("video", "debut_s", "fin_s", "lignes", "duree_kling", "miroir", "texte")}
             for p in choisi]
    cible.write_text(json.dumps({"v": 2, "end": round(fin, 2), "shots": shots, "estimation": est},
                                ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(est, ensure_ascii=False, indent=1))
    print(f"shots.json écrit : {len(shots)} plans, {est['videos_a_generer']} vidéos Kling à générer, "
          f"≈ {est['credits_total']} crédits (≈ {est['euros']:.2f} €).")
    return E_OK


# ---------------------------------------------------------------- 2) montage
def debuts_des_plans(shots, per_line):
    """Début de chaque plan : "debut_s", sinon "from_line" (1er mot − 0,25 s). Le 1er plan commence toujours à 0."""
    debuts = []
    for k, sh in enumerate(shots):
        if k == 0:
            debuts.append(0.0)
        elif sh.get("debut_s") is not None:
            debuts.append(float(sh["debut_s"]))
        elif sh.get("from_line") is not None:
            debuts.append(per_line[int(sh["from_line"])][0][1] - 0.25)
        else:
            raise Refus(f"plan {k + 1} : ni « debut_s » ni « from_line »")
    if any(b <= a for a, b in zip(debuts, debuts[1:])):
        raise Refus("shots.json : les plans doivent se suivre dans l'ordre (débuts croissants)")
    return debuts


def preparer_montage(dossier, extrait=False):
    """Lit et contrôle tout AVANT le moindre rendu. Renvoie le plan de montage."""
    d = Path(dossier)
    cfg = json.loads((d / "shots.json").read_text(encoding="utf-8"))
    shots = cfg.get("shots") or []
    if not shots:
        raise Refus("shots.json : aucun plan")
    lignes, sections = lire_paroles(d)
    per_line = calage(d, lignes, cfg.get("line_spans"))
    chanson = duree_media(d / "song.mp3")
    extrait = extrait or bool(cfg.get("extrait"))
    fin = float(cfg.get("end") or chanson)
    if not extrait:
        if fin < chanson - 1.0:
            raise Refus(f"le dessin animé doit couvrir TOUTE la chanson : end = {fin:.1f} s mais la chanson dure "
                        f"{chanson:.1f} s (refaites le plan : --plan --force ; --extrait seulement pour une démo)")
        fin = chanson
    fin = min(fin, chanson)
    debuts = debuts_des_plans(shots, per_line)
    if debuts[-1] >= fin - 0.5:
        raise Refus(f"le dernier plan commence après la fin ({debuts[-1]:.1f} s ≥ {fin:.1f} s)")
    fins = debuts[1:] + [fin]
    manquants = [sh["video"] for sh in shots if not (d / sh["video"]).is_file()]
    if manquants:
        raise Refus("vidéos absentes : " + ", ".join(sorted(set(manquants))))
    parts, courts = [], []
    for k, (sh, s, e) in enumerate(zip(shots, debuts, fins)):
        besoin = e - s + (XF if k < len(shots) - 1 else 0)
        depart = float(sh.get("depart_s") or 0)
        dispo = duree_media(d / sh["video"]) - depart
        vitesse = min(1.0, dispo / besoin)
        if vitesse < 1 - RALENTI_MAX:
            remede = (f"la refaire à {duree_kling(besoin - XF)} s" if besoin + 0.3 <= KLING_MAX
                      else f"segment de plus de {KLING_MAX} s : le couper en deux plans (--plan --force)")
            courts.append(f"plan {k + 1} ({sh['video']}) : il faut {besoin:.1f} s, la vidéo n'en a que {dispo:.1f} : "
                          + remede)
        parts.append({"video": d / sh["video"], "besoin": besoin, "vitesse": vitesse, "depart": depart,
                      "miroir": bool(sh.get("miroir"))})
    if courts:
        raise Refus("plans trop courts (ralenti de plus de 15 %) :\n  " + "\n  ".join(courts))
    debut_section = {s["lignes"][0] for s in sections}
    gerbes = [s for sh, s in zip(shots[1:], debuts[1:])
              if "lignes" not in sh or (sh["lignes"] and sh["lignes"][0] in debut_section)]
    textes = []
    for i, pl in enumerate(per_line):
        s = pl[0][1] - 0.3
        if s >= fin:
            continue
        nxt = per_line[i + 1][0][1] - 0.35 if i + 1 < len(per_line) else fin
        textes.append(dict(kind="line", text=lignes[i], s=s, e=min(max(pl[-1][2] + 1.2, s + 1.2), nxt, fin),
                           size=68, words=pl))
    return {"dossier": d, "fin": fin, "chanson": chanson, "extrait": extrait, "parts": parts, "debuts": debuts,
            "gerbes": gerbes, "textes": textes}


def processus():
    v = os.environ.get("TADASONG_PROCESSUS", "").strip()
    if not v:
        return 10
    if not v.isdigit() or not 1 <= int(v) <= 64:
        raise Refus(f"TADASONG_PROCESSUS : nombre entier de 1 à 64 attendu (reçu « {v[:10]} »)")
    return int(v)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, args)], check=True)


def rendre_morceau(args):
    """Un morceau du karaoké (images f0 → f1), rendu dans son propre processus."""
    import build_clip_v2 as v2
    from PIL import Image
    idx, f0, f1, base, sortie, textes, gerbes, fin = args
    paillettes = v2.Sparkles()
    paillettes.ambient = paillettes.ambient[:25]          # plus discret sur de la vraie animation
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{f0 / FPS:.4f}", "-i", base, "-frames:v", str(f1 - f0),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                            "-pix_fmt", "yuv420p", sortie], stdin=subprocess.PIPE)
    f = f0
    while f < f1:
        brut = dec.stdout.read(W * H * 3)
        if len(brut) < W * H * 3:
            break
        t = f / FPS
        image = Image.frombytes("RGB", (W, H), brut)
        paillettes.draw(image, t, gerbes)
        for txt in textes:
            if txt["s"] <= t <= txt["e"]:
                v2.draw_text(image, txt, t)
        if t > fin - 1.2:                                  # fondu au noir final
            image = Image.blend(image, Image.new("RGB", (W, H)), min(1, (t - (fin - 1.2)) / 1.2))
        enc.stdin.write(image.tobytes())
        f += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    return sortie


def monter(dossier, extrait=False):
    import controle_clip
    m = preparer_montage(dossier, extrait)
    d, fin, parts = m["dossier"], m["fin"], m["parts"]
    build = d / "build"
    build.mkdir(exist_ok=True)
    # 1. chaque plan recadré en 1080×1920, retourné si « miroir », ajusté à la durée de son segment
    fichiers = []
    for k, p in enumerate(parts):
        filtre = (f"setpts=PTS/{p['vitesse']:.4f},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
                  f"crop={W}:{H}" + (",hflip" if p["miroir"] else "") + ",format=yuv420p")
        out = build / f"part_{k:02d}.mp4"
        ffmpeg("-ss", f"{p['depart']:.3f}", "-i", p["video"], "-vf", filtre, "-t", f"{p['besoin']:.3f}", "-an",
               "-c:v", "libx264", "-crf", "18", "-preset", "fast", out)
        fichiers.append((out, p["besoin"]))
    # 2. enchaînement en fondus courts
    entrees, filtres, dernier, decal = [], [], "0:v", 0.0
    for f, _ in fichiers:
        entrees += ["-i", f]
    for i in range(1, len(fichiers)):
        decal += fichiers[i - 1][1] - XF
        filtres.append(f"[{dernier}][{i}:v]xfade=transition=fade:duration={XF}:offset={decal:.3f}[v{i}]")
        dernier = f"v{i}"
    base = build / "base.mp4"
    carte = ["-filter_complex", ";".join(filtres), "-map", f"[{dernier}]"] if filtres else ["-map", "0:v"]
    ffmpeg(*entrees, *carte, "-t", f"{fin:.3f}", "-r", FPS, "-c:v", "libx264", "-crf", "18", "-preset", "fast", base)
    # 3. karaoké + paillettes, en parallèle par morceaux
    total = int(round(fin * FPS))
    n = max(1, min(processus(), total // FPS or 1))
    pas = math.ceil(total / n)
    travaux = [(i, i * pas, min(total, (i + 1) * pas), str(base), str(build / f"morceau_{i:02d}.mp4"),
                m["textes"], m["gerbes"], fin) for i in range(n) if i * pas < total]
    if len(travaux) == 1:
        morceaux = [rendre_morceau(travaux[0])]
    else:
        with Pool(len(travaux)) as pool:
            morceaux = pool.map(rendre_morceau, travaux)
    liste = build / "morceaux.txt"
    liste.write_text("".join(f"file '{Path(x).name}'\n" for x in morceaux), encoding="utf-8")
    son = ["-af", f"afade=t=out:st={max(0.0, fin - 1.5):.2f}:d=1.5"] if m["extrait"] else []
    sortie = d / "clip_anime.mp4"
    ffmpeg("-f", "concat", "-safe", "0", "-i", liste, "-i", d / "song.mp3", "-map", "0:v", "-map", "1:a",
           "-t", f"{fin:.3f}", *son, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sortie)
    for txt in m["textes"]:
        print(f"{txt['s']:7.2f}-{txt['e']:7.2f}  {txt['text']}")
    # 4. contrôle : clip = chanson (à 1 s près), son présent, 1080×1920
    r = controle_clip.controler(sortie, d / "song.mp3", extrait=m["extrait"])
    print(json.dumps(r, ensure_ascii=False))
    return E_OK if r["verdict"] == "ok" else E_DONNEES


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="Dessin animé 3D du Premium (toute la chanson).")
    p.add_argument("dossier", nargs="?", default=".", help="dossier du clip (song.mp3, lyrics.txt, transcript.json)")
    p.add_argument("--plan", action="store_true", help="écrit shots.json (plan de plans) et affiche l'estimation")
    p.add_argument("--refrains-reutilises", action="store_true", help="avec --plan : refrains repris du 1er refrain")
    p.add_argument("--duree", type=float, help="avec --plan : durée de la chanson (sinon lue dans song.mp3)")
    p.add_argument("--force", action="store_true", help="avec --plan : remplace shots.json")
    p.add_argument("--extrait", action="store_true", help="démo seulement : accepte un clip plus court que la chanson")
    a = p.parse_args(argv)
    try:
        if a.plan:
            return cmd_plan(a.dossier, a.refrains_reutilises, a.duree, a.force)
        return monter(a.dossier, a.extrait)
    except Refus as e:
        print(f"REFUS : {e}", file=sys.stderr)
        return E_DONNEES
    except FileNotFoundError as e:
        print(f"REFUS : fichier introuvable ({e.filename})", file=sys.stderr)
        return E_DONNEES


if __name__ == "__main__":
    sys.exit(main())
