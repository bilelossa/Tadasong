#!/usr/bin/env python3
"""Alertes de crédits Higgsfield pour la routine (récap et demandes de l'Atelier). Python 3 standard, aucune clé.

Les crédits Higgsfield sont PARTAGÉS avec un autre projet de la personne (TADASONG.md §4) : le solde peut baisser entre
deux passages sans que la routine ait rien dépensé (autre projet, ou passage sur le Mac : on ne peut pas les distinguer). Claude ne dépense jamais pour recharger : c'est la personne qui
achète une recharge sur higgsfield.ai.

  python3 pipeline/credits_higgsfield.py bilan commandes/_passage/credits.json
      → JSON {chiffres, alertes, renouvellement, hors_routine, manque, ...} : lignes à recopier dans recap.json.
  python3 pipeline/credits_higgsfield.py demande-premium commandes/_passage/credits.json --cout 298 --prenom Adam \
      --commande 1043 [--eco 225]
      → texte de la demande « credits_premium » (≤ 300 signes) ; code 0 = le solde suffit, 4 = recharge d'abord.

credits.json (écrit par Claude avec les outils du connecteur Higgsfield ; rien de privé) :
  {"solde_debut": 87.75, "solde_fin": 80.0, "depense_passage": 7.75,
   "transactions": [<items de l'outil « transactions », tels quels : display_name, credits, action, created_at>],
   "precedent": {"solde": 92.0, "le": "2026-10-02T19:40:00+02:00"} ou null  (tadasong.passage → higgsfield),
   "besoins": [{"commande": "1043", "prenom": "Adam", "pack": "premium", "credits": 298}],
   "maintenant": "…" (facultatif, pour les tests)}
Codes : 0 fait · 1 données incorrectes · 4 (demande-premium) recharge nécessaire avant le Oui.
"""
import argparse
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
RESERVE = 30            # sous ce solde : plus aucune dépense automatique (SKILL cloud §5)
JOUR_RENOUVELLEMENT = 29  # dernier ajout « Subscription Credits » vu le 29/09/2026 : ≈ le 29 de chaque mois, à confirmer
MENSUEL = 1200          # plan Plus depuis le 03/10/2026 : 1 200 crédits par mois (ajout du 03/10, crédits non utilisés remis à zéro)
RECHARGES = ((500, 26), (1000, 49), (2000, 95), (4000, 190))   # crédits, € (relevé du 02/10/2026)
SEUIL_HORS_ROUTINE = 0.5
MAX_DEMANDE = 300


class Refus(Exception):
    pass


def lire_date(texte):
    d = datetime.fromisoformat(str(texte).replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=PARIS)


def jj_mm(d):
    return d.astimezone(PARIS).strftime("%d/%m")


def nombre(x):
    """87.75 → « 87,75 » ; 298.0 → « 298 »."""
    x = round(float(x), 2)
    return (f"{x:.2f}".rstrip("0").rstrip(".") if x != int(x) else str(int(x))).replace(".", ",")


def euros(credits):
    return f"{credits * 0.05:.2f} €".replace(".", ",")


def de(prenom):
    """« d’Adam », « de Lou »."""
    return ("d’" if prenom[:1].lower() in "aeiouyhàâéèêëîïôöûüœ" else "de ") + prenom


def mois_suivant(d):
    m, a = (1, d.year + 1) if d.month == 12 else (d.month + 1, d.year)
    jour = min(d.day, 28 if m == 2 else 30 if m in (4, 6, 9, 11) else 31)
    return d.replace(year=a, month=m, day=jour)


def renouvellement(transactions, maintenant):
    """Prochain ajout mensuel : dernier « Subscription » reçu + 1 mois ; sinon le 29 (supposé). Renvoie (date, sûr)."""
    vus = [lire_date(t["created_at"]) for t in transactions
           if t.get("action") == "grant" and "subscription" in str(t.get("display_name", "")).lower()]
    if vus:
        d = mois_suivant(max(vus))
        while d < maintenant:
            d = mois_suivant(d)
        return d, True
    d = maintenant.astimezone(PARIS).replace(hour=12, minute=0, second=0, microsecond=0)
    d = d.replace(day=min(JOUR_RENOUVELLEMENT, 28)) if d.month == 2 else d.replace(day=JOUR_RENOUVELLEMENT)
    if d < maintenant:
        d = mois_suivant(d)
    return d, False


def recharge_conseillee(manque):
    for credits, euros in RECHARGES:
        if credits >= manque:
            return credits, euros
    n = math.ceil(manque / 500)
    return n * 500, n * 26


def charger(chemin):
    try:
        c = json.loads(Path(chemin).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Refus(f"credits.json illisible : {e}")
    if not isinstance(c, dict) or not isinstance(c.get("solde_fin", c.get("solde_debut")), (int, float)):
        raise Refus("credits.json : « solde_fin » (ou « solde_debut ») manquant")
    c.setdefault("solde_fin", c.get("solde_debut"))
    c["transactions"] = [t for t in (c.get("transactions") or []) if isinstance(t, dict) and t.get("created_at")]
    c["besoins"] = [b for b in (c.get("besoins") or []) if isinstance(b, dict) and isinstance(b.get("credits"), (int, float))]
    c["maintenant"] = lire_date(c["maintenant"]) if c.get("maintenant") else datetime.now(timezone.utc)
    return c


def texte_renouvellement(d, sur):
    return f"renouvellement ≈ {jj_mm(d)} (+≈ {MENSUEL}{'' if sur else ', date à confirmer'})"


def bilan(c):
    solde, maintenant = float(c["solde_fin"]), c["maintenant"]
    d_ren, sur = renouvellement(c["transactions"], maintenant)
    chiffres = [f"Higgsfield : {nombre(c.get('depense_passage') or 0)} crédits ce passage (solde {nombre(solde)}) · "
                + texte_renouvellement(d_ren, sur)]
    alertes, hors = [], None
    p = c.get("precedent")
    if isinstance(p, dict) and isinstance(p.get("solde"), (int, float)) and p.get("le") and \
            isinstance(c.get("solde_debut"), (int, float)):
        depuis = lire_date(p["le"])
        ajouts = sum(float(t.get("credits") or 0) for t in c["transactions"]
                     if t.get("action") in ("grant", "refund") and lire_date(t["created_at"]) > depuis)
        hors = round(float(p["solde"]) + ajouts - float(c["solde_debut"]), 2)
        if hors > SEUIL_HORS_ROUTINE:
            quand = depuis.astimezone(PARIS).strftime("%d/%m à %H h %M").replace(" 0", " ")
            alertes.append(f"⚠️ Higgsfield : ≈ {nombre(hors)} crédits dépensés hors de la routine cloud depuis le passage "
                           f"du {quand} (Mac, autre projet ou passage interrompu : les crédits sont partagés)")
        chiffres.append(f"Higgsfield hors routine cloud (Mac, autre projet…) depuis le dernier passage : "
                        f"≈ {nombre(max(hors, 0))} crédits")
    else:
        chiffres.append("Higgsfield hors routine : inconnu (pas de solde noté au passage précédent)")
    total = sum(float(b["credits"]) for b in c["besoins"])
    manque = max(0.0, total - (solde - RESERVE)) if total else 0.0   # sans besoin : seule l'alerte « sous 30 » compte
    if manque > 0:
        n, e = recharge_conseillee(manque)
        qui = ", ".join(f"#{b.get('commande', '?')} {b.get('prenom', '?')} ({b.get('pack', '?')}, ≈ {nombre(b['credits'])})"
                        for b in c["besoins"])
        alertes.append(f"⚠️ Crédits Higgsfield insuffisants : il manque ≈ {math.ceil(manque)} crédits pour {qui}. "
                       f"Recharge à acheter toi-même sur higgsfield.ai (ex. {n} crédits ≈ {e} €) ; Claude n’achète jamais")
    elif total:
        chiffres.append(f"Higgsfield : ≈ {nombre(total)} crédits prévus pour les commandes en cours, le solde suffit")
    if solde < RESERVE:
        alertes.append(f"⚠️ Solde Higgsfield sous {RESERVE} crédits ({nombre(solde)}) : plus aucune dépense automatique "
                       f"(Clip, pochette) jusqu’à une recharge ou au renouvellement du {jj_mm(d_ren)}")
    jours = (d_ren - maintenant).total_seconds() / 86400
    if 0 <= jours <= 3 and solde > RESERVE:
        chiffres.append(f"Renouvellement dans {max(1, math.ceil(jours))} jour(s) : ≈ {nombre(solde)} crédits encore là "
                        f"(report au mois suivant non vérifié : à utiliser seulement avec ton Oui)")
    return {"solde": solde, "renouvellement": d_ren.astimezone(PARIS).date().isoformat(), "renouvellement_sur": sur,
            "hors_routine": hors, "besoin_total": round(total, 2), "manque": math.ceil(manque),
            "chiffres": chiffres, "alertes": alertes}


def demande_premium(c, cout, prenom, commande, eco=None):
    """Texte de la demande credits_premium (≤ 300 signes) et code : 0 = solde suffisant, 4 = recharge d'abord.

    Rien d'utile n'est retiré en silence : si le texte complet dépasse 300 signes, chaque partie passe à sa forme
    courte, l'une après l'autre (option « refrains réutilisés », crédits partagés, recharge, présentation)."""
    solde = float(c["solde_fin"])
    d_ren, sur = renouvellement(c["transactions"], c["maintenant"])
    autres = sum(float(b["credits"]) for b in c["besoins"] if str(b.get("commande")) != str(commande))
    manque = math.ceil(max(0.0, cout + autres + RESERVE - solde))

    def textes(qui):
        intro = (f"Dessin animé 3D {de(qui)} (#{commande}), toute la chanson : ≈ {nombre(cout)} crédits "
                 f"(≈ {euros(cout)}).",
                 f"Dessin animé 3D {de(qui)} (#{commande}), chanson entière : ≈ {nombre(cout)} crédits.")
        solde_txt = f"Solde {nombre(solde)}, renouvellement ≈ {jj_mm(d_ren)}" + ("." if sur else " (à confirmer).")
        if manque:
            n, e = recharge_conseillee(manque)
            action = (f"Recharge d’abord : il manque ≈ {manque} crédits (ex. {n} ≈ {e} €, achat par toi), puis Oui.",
                      f"Recharge d’abord (manque ≈ {manque} ; ex. {n} ≈ {e} €, achat par toi), puis Oui.")
        else:
            action = ("Oui = je lance.", "Oui = je lance.")
        partage = ("Crédits partagés avec ton autre projet.", "Crédits partagés (autre projet).")
        option = ((f"Refrains réutilisés : ≈ {nombre(eco)} (note « refrains réutilisés »).",
                   f"Moins cher : ≈ {nombre(eco)} (note « refrains réutilisés »)."), ) if eco else ()
        # ordre des raccourcis : option, partage, recharge, présentation
        parties = [intro, (solde_txt, solde_txt), action, partage] + list(option)
        ordre = ([4] if eco else []) + [3, 2, 0]
        courts = set()
        for k in [None] + ordre:
            if k is not None:
                courts.add(k)
            yield " ".join(x[1 if i in courts else 0] for i, x in enumerate(parties))

    for qui in (prenom, prenom[:24].rstrip(" ,-") + "…"):
        for texte in textes(qui):
            if len(texte) <= MAX_DEMANDE:
                return texte, (4 if manque else 0)
    raise Refus("texte de la demande trop long même raccourci (prénoms ?)")


def main(argv=None):
    p = argparse.ArgumentParser(description="Alertes de crédits Higgsfield (récap, demandes de l'Atelier).")
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("bilan")
    s.add_argument("credits")
    s = sp.add_parser("demande-premium")
    s.add_argument("credits")
    s.add_argument("--cout", type=float, required=True)
    s.add_argument("--prenom", required=True)
    s.add_argument("--commande", required=True)
    s.add_argument("--eco", type=float)
    a = p.parse_args(argv)
    try:
        c = charger(a.credits)
        if a.cmd == "bilan":
            print(json.dumps(bilan(c), ensure_ascii=False, indent=1))
            return 0
        texte, code = demande_premium(c, a.cout, a.prenom, str(a.commande).lstrip("#"), a.eco)
        print(texte)
        return code
    except Refus as e:
        print(f"REFUS : {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
