"""L'Arbre-Mère corrompu (07/12/2026) : chêne noir de 14 blocs qui marche sur ses racines, visage creusé dans le tronc.

Apparaît la nuit dans les forêts (surtout la forêt noire). En arrivant il plante trois racines-pompes autour de lui
(pustules violettes au sol) : tant qu'une pompe la sève, ses blessures se referment. On les arrache (à la hache, ça
va plus vite) : il se déracine et chancelle 12 s. Branches-bras griffues, couronne de feuilles mortes et de pustules.
Unités : pixels (16 px = 1 bloc).
"""
import math, random
from rig import Rig

ECORCE = ("bois_mort", {})
ECORCE_F = ("pierre", {"pal": ["#2a2320", "#342b26", "#3e332c", "#211b18", "#4a3c33"]})
FEUILLES = ("fourrure", {"c": "#3a2a44"})
FEUILLES_M = ("fourrure", {"c": "#4a3a2a"})
PUS = ("uni", {"c": "#c04aff", "bruit": 30, "lueur": True})
CREUX = ("uni", {"c": "#0a0608", "bruit": 4})


def _pustules(R, os_, zone, n, graine, taille=(3, 7)):
    r = random.Random(graine)
    (x0, x1), (y0, y1), z = zone
    for _ in range(n):
        t = taille[0] + r.random() * (taille[1] - taille[0])
        R.boite(os_, (x0 + r.random() * (x1 - x0), y0 + r.random() * (y1 - y0), z), (t, t, t * .6), *PUS)


def arbre():
    R = Rig("arbre", racine=(0, 0, 0))
    T = R.art(None, (0, 40, 0), nom="tronc")
    R.boite(T, (0, 50, 0), (52, 100, 46), *ECORCE)
    R.boite(T, (0, 112, -2), (44, 30, 40), *ECORCE)
    R.boite(T, (0, 6, 0), (60, 14, 54), *ECORCE_F)                                    # empattement
    for s in (-1, 1):
        R.boite(T, (s * 24, 70, 8), (10, 50, 10), *ECORCE_F, r=(0, 0, s * 6))          # contreforts
    # --- visage creusé : orbites profondes, pupilles violettes, gueule
    for s, nom in ((-1, "oeil_g"), (1, "oeil_d")):
        R.boite(T, (s * 11, 78, 23.2), (14, 10, .6), *CREUX, r=(0, 0, s * -12))
        e = R.art(T, (s * 11, 78, 23.6), nom=nom)
        R.boite(e, (0, 0, 0), (4, 4, .4), *PUS)
    R.boite(T, (0, 86, 24), (34, 5, 4), *ECORCE_F)                                    # front plissé
    bouche = R.art(T, (0, 56, 23), nom="bouche")
    R.boite(bouche, (0, -6, 0), (26, 14, .6), *CREUX)
    for x in (-9, -3, 3, 9):
        R.boite(bouche, (x, 0, .5), (3, 5, 1), "uni", {"c": "#5a4a38", "bruit": 10})
        R.boite(bouche, (x + 1.5, -12, .5), (3, 4, 1), "uni", {"c": "#5a4a38", "bruit": 10})
    _pustules(R, T, ((-24, 24), (20, 110), 23.4), 6, 1)
    _pustules(R, T, ((-24, 24), (20, 110), -23.4), 8, 2)

    # --- racines-jambes (6 autour, 2 segments)
    for i in range(6):
        a = i * 60 + 30
        rad = math.radians(a)
        r0 = R.art(T, (22 * math.sin(rad), 6, 20 * math.cos(rad)), (40, a, 0), nom=f"rac{i}")
        R.boite(r0, (0, 0, 16), (14, 12, 34), *ECORCE)
        r1 = R.art(r0, (0, 0, 32), (20, 0, 0), nom=f"rac{i}b")
        R.boite(r1, (0, 0, 14), (9, 8, 30), *ECORCE)
        R.boite(r1, (0, 0, 30), (5, 5, 8), *ECORCE_F)

    # --- branches-bras griffues
    for s, c in ((-1, "g"), (1, "d")):
        b = R.art(T, (s * 24, 110, 0), (0, 0, s * -40), nom="branche_" + c)
        R.boite(b, (s * 26, 0, 0), (54, 14, 14), *ECORCE)
        _pustules(R, b, ((s * 10, s * 44), (6, 8), 0), 3, 5 + s, (3, 5))
        av = R.art(b, (s * 52, 0, 0), (0, 0, s * 60), nom="rameau_" + c)
        R.boite(av, (s * 22, 0, 0), (46, 10, 10), *ECORCE)
        for k, (ry, rz) in enumerate(((-30, 10), (0, -10), (30, 10))):                # griffes
            R.boite(av, (s * 50, 0, (k - 1) * 6), (16, 3, 3), *ECORCE_F, r=(0, ry, rz))
        sac = R.art(b, (s * 36, -8, 0), nom="sac_" + c)                              # sac de spores pendu
        R.boite(sac, (0, -8, 0), (2, 14, 2), *ECORCE_F)
        R.boite(sac, (0, -20, 0), (10, 12, 10), *PUS)

    # --- couronne de feuilles mortes
    cou = R.art(T, (0, 128, -4), nom="couronne")
    r = random.Random(9)
    for x, y, z, l, h, p in ((0, 18, 0, 96, 30, 80), (-30, 40, -8, 50, 28, 52), (28, 38, 6, 56, 30, 50), (0, 52, 0, 60, 26, 56),
                             (-40, 10, 20, 34, 20, 30), (42, 14, -18, 36, 22, 34)):
        R.boite(cou, (x, y, z), (l, h, p), *(FEUILLES if r.random() > .3 else FEUILLES_M))
    _pustules(R, cou, ((-40, 40), (10, 50), 40.4), 7, 3, (4, 8))
    for k in range(10):                                                                  # brindilles mortes
        a = k * 36
        R.boite(cou, (46 * math.sin(math.radians(a)), 30 + (k % 3) * 8, 40 * math.cos(math.radians(a))), (3, 18, 3),
                *ECORCE, r=(0, a, 30))
    return R


def _rac(a, b=0, sel=range(6)):
    return {f"rac{i}": {"r": (a if i in sel else 0, 0, 0)} for i in range(6)} | {f"rac{i}b": {"r": (b if i in sel else 0, 0, 0)} for i in range(6)}


def _p(**extra):
    p = {}
    p.update(extra)
    return p


ARBRE_ANIM = {
    "repos": {"boucle": True, "cles": [
        (30, _p(couronne={"r": (2, 0, 3)}, sac_g={"r": (0, 0, 8)}, sac_d={"r": (0, 0, -8)}, oeil_g={"s": 1.2}, oeil_d={"s": 1.2},
                branche_g={"r": (0, 0, 4)}, branche_d={"r": (0, 0, -4)})),
        (30, _p(couronne={"r": (-2, 0, -3)}, sac_g={"r": (0, 0, -8)}, sac_d={"r": (0, 0, 8)}, oeil_g={"s": 0.8}, oeil_d={"s": 0.8},
                tronc={"t": (0, 1, 0)}))]},
    # il avance en soulevant ses racines trois par trois
    "marche": {"boucle": True, "cles": [
        (12, _p(**_rac(-30, -10, (0, 2, 4)), tronc={"t": (0, 4, 2), "r": (4, 0, 3)}, couronne={"r": (-3, 0, -3)})),
        (12, _p(**_rac(-30, -10, (1, 3, 5)), tronc={"t": (0, 4, 4), "r": (4, 0, -3)}, couronne={"r": (-3, 0, 3)}))]},
    # ronces : il plonge les deux bras dans le sol, les racines jaillissent sous les joueurs
    "ronces": {"boucle": False, "cles": [
        (12, _p(branche_g={"r": (0, 0, -50)}, branche_d={"r": (0, 0, 50)}, rameau_g={"r": (0, 0, -40)}, rameau_d={"r": (0, 0, 40)},
                tronc={"r": (-6, 0, 0)}, bouche={"t": (0, -3, 0)})),
        (6, _p(branche_g={"r": (30, 0, 50)}, branche_d={"r": (30, 0, -50)}, rameau_g={"r": (0, 0, 30)}, rameau_d={"r": (0, 0, -30)},
               tronc={"r": (16, 0, 0), "t": (0, -6, 0)})),
        (18, _p(branche_g={"r": (30, 0, 50)}, branche_d={"r": (30, 0, -50)}, rameau_g={"r": (0, 0, 30)}, rameau_d={"r": (0, 0, -30)},
                tronc={"r": (16, 0, 0), "t": (0, -6, 0)}, **_rac(-10))),
        (12, {})]},
    # spores : la couronne tremble, les sacs gonflent et crèvent
    "spores": {"boucle": False, "cles": sum([[
        (3, _p(couronne={"r": (6, 0, 6), "s": 1.05}, sac_g={"s": 1.3}, sac_d={"s": 1.3}, tronc={"r": (0, 0, 2)})),
        (3, _p(couronne={"r": (-6, 0, -6), "s": 1.08}, sac_g={"s": 1.45}, sac_d={"s": 1.45}, tronc={"r": (0, 0, -2)}))] for _ in range(4)], [])
        + [(4, _p(sac_g={"s": 0.001}, sac_d={"s": 0.001})), (20, _p(sac_g={"s": 0.001}, sac_d={"s": 0.001})), (10, {})]},
    # chute de bois mort : bras au ciel, il secoue tout le corps
    "chute": {"boucle": False, "cles": [
        (10, _p(branche_g={"r": (0, 0, 60)}, branche_d={"r": (0, 0, -60)}, rameau_g={"r": (0, 0, -30)}, rameau_d={"r": (0, 0, 30)},
                tronc={"r": (-8, 0, 0)}, bouche={"t": (0, -4, 0)})),
        (5, _p(branche_g={"r": (0, 20, 50)}, branche_d={"r": (0, -20, -50)}, tronc={"r": (-8, 0, 6)}, couronne={"r": (0, 0, 10)})),
        (5, _p(branche_g={"r": (0, -20, 50)}, branche_d={"r": (0, 20, -50)}, tronc={"r": (-8, 0, -6)}, couronne={"r": (0, 0, -10)})),
        (5, _p(branche_g={"r": (0, 20, 50)}, branche_d={"r": (0, -20, -50)}, tronc={"r": (-8, 0, 6)}, couronne={"r": (0, 0, 10)})),
        (10, {})]},
    # rejetons : il se penche, la gueule s'ouvre et crache ses rejetons d'écorce
    "rejetons": {"boucle": False, "cles": [
        (10, _p(tronc={"r": (20, 0, 0)}, bouche={"t": (0, -6, 2)}, branche_g={"r": (-20, 0, -20)}, branche_d={"r": (-20, 0, 20)})),
        (20, _p(tronc={"r": (24, 0, 0), "t": (0, -4, 4)}, bouche={"t": (0, -8, 3)}, branche_g={"r": (-30, 0, -24)}, branche_d={"r": (-30, 0, 24)},
                oeil_g={"s": 1.6}, oeil_d={"s": 1.6})),
        (10, {})]},
    # déraciné : les trois pompes sont arrachées, il bascule, racines en l'air, prêt à tomber (fenêtre de 12 s)
    "deracine": {"boucle": True, "cles": [
        (16, _p(tronc={"r": (-18, 0, 10), "t": (0, -10, -10)}, **_rac(-50, -30, (0, 1, 5)), couronne={"r": (-10, 0, 8)},
                branche_g={"r": (0, 0, -60)}, branche_d={"r": (0, 0, 20)}, oeil_g={"s": 0.4}, oeil_d={"s": 0.4})),
        (16, _p(tronc={"r": (-14, 0, 14), "t": (0, -10, -10)}, **_rac(-46, -26, (0, 1, 5)), couronne={"r": (-6, 0, 12)},
                branche_g={"r": (0, 0, -56)}, branche_d={"r": (0, 0, 26)}, oeil_g={"s": 0.4}, oeil_d={"s": 0.4}))]},
    "rugit": {"boucle": False, "cles": [
        (12, _p(tronc={"r": (-12, 0, 0)}, branche_g={"r": (0, 0, 70)}, branche_d={"r": (0, 0, -70)}, rameau_g={"r": (0, 0, -20)},
                rameau_d={"r": (0, 0, 20)}, bouche={"t": (0, -8, 2)}, oeil_g={"s": 1.8}, oeil_d={"s": 1.8}, couronne={"s": 1.08})),
        (24, _p(tronc={"r": (-14, 0, 0)}, branche_g={"r": (0, 0, 74)}, branche_d={"r": (0, 0, -74)}, bouche={"t": (0, -9, 2)},
                oeil_g={"s": 2}, oeil_d={"s": 2}, couronne={"s": 1.1, "r": (4, 0, 0)})),
        (12, {})]},
}
