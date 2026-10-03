"""Tests du dessin animé du Premium (toute la chanson) et du contrôle « clip = chanson ». Données FICTIVES.

Lancer :  python3 -m unittest discover -s pipeline/tests_anime -v
Les tests de montage réel (ffmpeg) sont sautés si ffmpeg est absent.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
import build_anime as ba  # noqa: E402
import controle_clip as cc  # noqa: E402

FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")

COUPLET = ["Dans la forêt des lucioles vit le petit Lou", "Il construit des cabanes avec son ami Pompon",
           "Il grimpe aux arbres plus haut que les hiboux", "Et chante le soir une douce chanson"]
REFRAIN = ["Lou, Lou, le roi des lucioles", "Ton sourire éclaire la nuit",
           "Lou, Lou, tu danses et tu t'envoles", "Lou, Lou, notre petit ami"]


def paroles_fictives():
    """Structure d'une chanson complète (comme les autres packs) : 32 vers chantés."""
    blocs = [("[Verse 1]", COUPLET), ("[Pre-Chorus]", COUPLET[:2]), ("[Chorus]", REFRAIN),
             ("[Verse 2]", [l + " encore" for l in COUPLET]), ("[Pre-Chorus]", COUPLET[:2]), ("[Chorus]", REFRAIN),
             ("[Bridge]", ["Quand la lune se lève", "Les lucioles font la fête"]), ("[Final Chorus]", REFRAIN),
             ("[Outro]", ["Bonne nuit Lou, à demain"])]
    return blocs


def ecrire_dossier(d, debut=0.8, par_ligne=4.2, trous=None, sans_tiret=False):
    """lyrics.txt + transcript.json réguliers : chaque ligne dure par_ligne s ; trous = {index ligne: silence avant}."""
    trous = trous or {}
    texte, segs, t, n = [], [], debut, 0
    for balise, vers in paroles_fictives():
        texte.append(balise)
        for v in vers:
            t += trous.get(n, 0.0)
            mots = v.split()
            pas = (par_ligne - 0.6) / len(mots)
            segs.append({"start": t, "end": t + par_ligne - 0.6, "text": " " + v,
                         "words": [[" " + m, round(t + k * pas, 3), round(t + (k + 1) * pas - 0.02, 3)]
                                   for k, m in enumerate(mots)]})
            texte.append(v)
            t += par_ligne
            n += 1
        texte.append("")
    Path(d, "lyrics.txt").write_text("\n".join(texte), encoding="utf-8")
    Path(d, "transcript.json").write_text(json.dumps(segs, ensure_ascii=False), encoding="utf-8")
    return t                                                     # fin du dernier vers


class TestPlan(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="anime_"))
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def plan(self, fin, reutiliser=False):
        lignes, sections = ba.lire_paroles(self.d)
        per_line = ba.calage(self.d, lignes)
        return lignes, ba.completer_durees(ba.plan_de_plans(lignes, sections, per_line, fin, reutiliser))

    def test_sections_et_lignes(self):
        ecrire_dossier(self.d)
        lignes, sections = ba.lire_paroles(self.d)
        self.assertEqual(len(lignes), 27)
        self.assertEqual([s["type"] for s in sections],
                         ["verse", "pre-chorus", "chorus", "verse", "pre-chorus", "chorus", "bridge", "chorus", "outro"])

    def test_plan_couvre_toute_la_chanson(self):
        fin_chant = ecrire_dossier(self.d)
        fin = fin_chant + 3.0
        lignes, plans = self.plan(fin)
        self.assertEqual(plans[0]["debut_s"], 0.0)
        self.assertAlmostEqual(plans[-1]["fin_s"], fin, places=1)
        for a, b in zip(plans, plans[1:]):
            self.assertAlmostEqual(a["fin_s"], b["debut_s"], places=2)   # aucun trou, aucun chevauchement
        vues = [i for p in plans for i in p["lignes"]]
        self.assertEqual(vues, list(range(len(lignes))))                  # chaque vers dans un seul plan, dans l'ordre
        for p in plans:
            self.assertTrue(ba.KLING_MIN <= p["duree_kling"] <= ba.KLING_MAX, p)
            self.assertLessEqual(p["fin_s"] - p["debut_s"], ba.PLAN_MAX + 1.5, p)
            self.assertGreaterEqual(p["duree_kling"], p["fin_s"] - p["debut_s"])

    def test_estimation_premium_entier(self):
        ecrire_dossier(self.d, par_ligne=4.6)                             # ≈ 2 min 25
        _, plans = self.plan(150.0)
        e = ba.estimer(plans)
        self.assertEqual(e["videos_a_generer"], len(plans))
        self.assertTrue(240 <= e["credits_total"] <= 330, e)              # ≈ 300 crédits (décision du 02/10/2026)
        self.assertEqual(e["credits_images"], (1 + len(plans) + 2) * 0.25)  # images en qualité basse
        self.assertAlmostEqual(e["euros"], e["credits_total"] * 0.05)
        self.assertGreaterEqual(e["secondes_kling"], 150)

    def test_intro_pont_et_fin_instrumentaux(self):
        fin_chant = ecrire_dossier(self.d, debut=9.0, trous={22: 12.0})  # intro de 9 s, pont instrumental de 12 s
        lignes, plans = self.plan(fin_chant + 10.0)
        self.assertEqual(plans[0]["lignes"], [])
        self.assertEqual(plans[0]["texte"], "(instrumental)")
        self.assertEqual(plans[1]["lignes"][0], 0)
        instru = [p for p in plans[1:-1] if not p["lignes"]]
        self.assertTrue(instru, "le pont instrumental doit avoir son propre plan")
        self.assertEqual(plans[-1]["lignes"], [])                         # fin instrumentale animée aussi
        self.assertAlmostEqual(plans[-1]["fin_s"], fin_chant + 10.0, places=1)

    def test_refrains_reutilises(self):
        fin = ecrire_dossier(self.d) + 2.0
        _, normal = self.plan(fin)
        _, eco = self.plan(fin, reutiliser=True)
        self.assertEqual(len(eco), len(normal))
        videos = [p["video"] for p in eco]
        self.assertLess(len(set(videos)), len(videos))
        self.assertLess(ba.estimer(eco)["credits_total"], ba.estimer(normal)["credits_total"])
        repris = [p for p in eco if videos.count(p["video"]) > 1]
        self.assertTrue(any(p["miroir"] for p in repris))
        for v in {p["video"] for p in repris}:                            # même durée Kling partout (la plus longue)
            self.assertEqual(len({p["duree_kling"] for p in eco if p["video"] == v}), 1)

    def test_cmd_plan_ecrit_shots_json_et_ne_remplace_pas(self):
        fin = ecrire_dossier(self.d) + 2.0
        with mock.patch("sys.stdout"):
            self.assertEqual(ba.cmd_plan(self.d, duree=fin), 0)
        s = json.loads((self.d / "shots.json").read_text(encoding="utf-8"))
        self.assertEqual(s["v"], 2)
        self.assertAlmostEqual(s["end"], fin, places=1)
        self.assertIn("credits_total", s["estimation"])
        self.assertIn("autre_option", s["estimation"])
        with self.assertRaises(ba.Refus):
            ba.cmd_plan(self.d, duree=fin)                                # plans peut-être déjà payés
        with mock.patch("sys.stdout"):
            self.assertEqual(ba.cmd_plan(self.d, duree=fin, force=True), 0)

    def test_autre_option_impossible_ne_bloque_pas_le_plan(self):
        """Refrains réutilisés trop longs pour Kling (dernier refrain ralenti) : le plan normal reste écrit."""
        fin = ecrire_dossier(self.d) + 2.0
        vrai = ba.completer_durees

        def refuse_si_reutilise(plans):
            videos = [p["video"] for p in plans]
            if len(set(videos)) < len(videos):
                raise ba.Refus("segment trop long pour Kling (> 15 s) : shots/s05.mp4")
            return vrai(plans)
        with mock.patch.object(ba, "completer_durees", side_effect=refuse_si_reutilise), mock.patch("sys.stdout"):
            self.assertEqual(ba.cmd_plan(self.d, duree=fin), 0)
        e = json.loads((self.d / "shots.json").read_text(encoding="utf-8"))["estimation"]
        self.assertIsNone(e["autre_option"])
        self.assertIn("refrains réutilisés", e["autre_option_impossible"])
        self.assertGreater(e["credits_total"], 0)


class TestPreparerMontage(unittest.TestCase):
    """Contrôles faits AVANT le rendu (durées simulées : pas besoin de ffmpeg)."""

    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="anime_"))
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        self.fin = ecrire_dossier(self.d) + 2.0
        (self.d / "shots").mkdir()
        self.durees = {"song.mp3": self.fin}

    def duree(self, chemin):
        return self.durees.get(Path(chemin).name, 15.0)

    def shots(self, contenu):
        (self.d / "shots.json").write_text(json.dumps(contenu), encoding="utf-8")
        for sh in contenu["shots"]:
            (self.d / sh["video"]).touch()

    def preparer(self, **k):
        with mock.patch.object(ba, "duree_media", self.duree):
            return ba.preparer_montage(self.d, **k)

    def test_ancien_end_court_refuse_sauf_extrait(self):
        self.shots({"end": 40.0, "shots": [{"video": "shots/s1.mp4", "from_line": 0},
                                           {"video": "shots/s2.mp4", "from_line": 2}]})
        self.durees.update({"s1.mp4": 40.0, "s2.mp4": 40.0})          # démo : plans longs, chanson tronquée
        with self.assertRaises(ba.Refus) as e:
            self.preparer()
        self.assertIn("TOUTE la chanson", str(e.exception))
        m = self.preparer(extrait=True)                                   # démo : accepté
        self.assertEqual(m["fin"], 40.0)
        self.assertEqual(m["debuts"][1], ba.calage(self.d, ba.lire_paroles(self.d)[0])[2][0][1] - 0.25)

    def test_plan_v2_fin_egale_chanson_et_plans_trop_courts(self):
        with mock.patch("sys.stdout"):
            ba.cmd_plan(self.d, duree=self.fin)
        plan = json.loads((self.d / "shots.json").read_text(encoding="utf-8"))
        for sh in plan["shots"]:
            (self.d / sh["video"]).touch()
            self.durees[Path(sh["video"]).name] = sh["duree_kling"]
        m = self.preparer()
        self.assertAlmostEqual(m["fin"], self.fin)
        self.assertTrue(all(p["vitesse"] == 1.0 for p in m["parts"]))
        self.durees["s02.mp4"] = 3.0                                      # plan raté trop court
        with self.assertRaises(ba.Refus) as e:
            self.preparer()
        self.assertIn("s02.mp4", str(e.exception))
        self.assertIn("la refaire à", str(e.exception))

    def test_video_absente(self):
        self.shots({"v": 2, "shots": [{"video": "shots/s1.mp4", "debut_s": 0},
                                      {"video": "shots/s2.mp4", "debut_s": 9.0}]})
        (self.d / "shots" / "s2.mp4").unlink()
        with self.assertRaises(ba.Refus) as e:
            self.preparer()
        self.assertIn("shots/s2.mp4", str(e.exception))

    def test_ordre_des_plans(self):
        self.shots({"v": 2, "shots": [{"video": "shots/s1.mp4", "debut_s": 0},
                                      {"video": "shots/s2.mp4", "debut_s": 20.0},
                                      {"video": "shots/s3.mp4", "debut_s": 12.0}]})
        with self.assertRaises(ba.Refus):
            self.preparer()


def lavfi(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, args)], check=True)


@unittest.skipUnless(FFMPEG, "ffmpeg absent")
class TestMontageReel(unittest.TestCase):
    """Petit montage réel (9 s, 2 vers) : clip = chanson, son présent, 1080×1920, plan réutilisé en miroir."""

    def test_montage_et_controle(self):
        d = Path(tempfile.mkdtemp(prefix="anime_reel_"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "lyrics.txt").write_text("[Verse 1]\nLou danse avec les lucioles\n[Chorus]\nLou, Lou, le roi des lucioles\n",
                                      encoding="utf-8")
        segs = [{"start": 0.5, "end": 3.5, "text": " Lou danse avec les lucioles",
                 "words": [[" Lou", 0.5, 1.0], [" danse", 1.0, 1.6], [" avec", 1.6, 2.0], [" les", 2.0, 2.3],
                           [" lucioles", 2.3, 3.4]]},
                {"start": 4.5, "end": 7.5, "text": " Lou, Lou, le roi des lucioles",
                 "words": [[" Lou,", 4.5, 4.9], [" Lou,", 4.9, 5.3], [" le", 5.3, 5.6], [" roi", 5.6, 6.0],
                           [" des", 6.0, 6.3], [" lucioles", 6.3, 7.4]]}]
        (d / "transcript.json").write_text(json.dumps(segs), encoding="utf-8")
        lavfi("-f", "lavfi", "-i", "sine=frequency=440:duration=9", "-c:a", "libmp3lame", d / "song.mp3")
        (d / "shots").mkdir()
        lavfi("-f", "lavfi", "-i", "testsrc=size=540x960:rate=24:duration=6", "-c:v", "libx264", d / "shots/s01.mp4")
        (d / "shots.json").write_text(json.dumps({"v": 2, "shots": [
            {"video": "shots/s01.mp4", "debut_s": 0.0, "lignes": [0]},
            {"video": "shots/s01.mp4", "debut_s": 4.25, "lignes": [1], "miroir": True}]}), encoding="utf-8")
        with mock.patch.dict(os.environ, {"TADASONG_PROCESSUS": "2"}), mock.patch("sys.stdout"):
            code = ba.main([str(d)])
        self.assertEqual(code, 0)
        r = cc.controler(d / "clip_anime.mp4", d / "song.mp3")
        self.assertEqual(r["verdict"], "ok", r)
        self.assertTrue(r["audio"])
        self.assertEqual(r["video"], "1080x1920")
        self.assertLessEqual(abs(r["ecart"]), 1.0)


@unittest.skipUnless(FFMPEG, "ffmpeg absent")
class TestControleClip(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="controle_clip_"))
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        lavfi("-f", "lavfi", "-i", "sine=duration=6", "-c:a", "libmp3lame", self.d / "song.mp3")

    def clip(self, nom, duree, son=True, taille="1080x1920"):
        args = ["-f", "lavfi", "-i", f"color=c=black:s={taille}:r=10:d={duree}"]
        if son:
            args += ["-f", "lavfi", "-i", f"sine=duration={duree}", "-c:a", "aac"]
        lavfi(*args, "-c:v", "libx264", "-shortest", self.d / nom)
        return self.d / nom

    def test_regle_clip_egal_chanson(self):
        self.assertEqual(cc.controler(self.clip("ok.mp4", 6), self.d / "song.mp3")["verdict"], "ok")
        court = cc.controler(self.clip("court.mp4", 3), self.d / "song.mp3")
        self.assertEqual(court["verdict"], "a_refaire")
        self.assertIn("toute la chanson", court["problemes"][0])
        self.assertEqual(cc.controler(self.d / "court.mp4", self.d / "song.mp3", extrait=True)["verdict"], "ok")

    def test_son_et_format(self):
        r = cc.controler(self.clip("muet.mp4", 6, son=False, taille="1920x1080"), self.d / "song.mp3")
        self.assertEqual(r["verdict"], "a_refaire")
        self.assertEqual(len(r["problemes"]), 2)
        with mock.patch("sys.stdout"):
            self.assertEqual(cc.main([str(self.d / "muet.mp4"), str(self.d / "song.mp3")]), 1)
            self.assertEqual(cc.main([str(self.d / "absent.mp4"), str(self.d / "song.mp3")]), 1)


if __name__ == "__main__":
    unittest.main()
