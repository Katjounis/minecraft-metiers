"""Le Dragon de cuivre (07/12/2026) : dragon volant de 18 blocs de long, plaques de cuivre et vert-de-gris, cœur de foudre.

Apparaît sur les pics et les montagnes, par temps d'orage (ou appelle l'orage en arrivant). Il charge sa foudre dans
sa poitrine : si un joueur pose un paratonnerre près de lui pendant la charge, l'éclair est détourné, il s'écrase au
sol électrocuté 10 s. Ailes à deux os, long cou en 3 os, queue en 5 os, mâchoire articulée.
Repère : le corps vole à 5 blocs du sol. Unités : pixels (16 px = 1 bloc).
"""
from rig import Rig

CUIVRE = ("metal", {"pal": ["#b8743a", "#c9854a", "#a5652f", "#d89a5c"], "rivet": "#e8c08a", "liseré": "#7a4a22"})
OXYDE = ("metal", {"pal": ["#4f9a80", "#5fb090", "#3f8068", "#73c4a4"], "rivet": "#c9854a", "liseré": "#2e5e4c"})
ROUILLE = ("metal", {"pal": ["#8a5a3a", "#9c6a44", "#7a4a2e", "#b07a4e"], "rivet": "#5fb090", "liseré": "#4a2e1a"})
MEMBRANE = ("peau", {"c": "#3f8068", "bruit": 18, "veines": .6, "cv": "#c9854a"})
FOUDRE = ("cristal", {"pal": ["#9fe8ff", "#e8fbff", "#6fd0ff", "#ffffff"], "lueur": True})


def dragon():
    R = Rig("dragon", racine=(0, 0, 0))
    C = R.art(None, (0, 80, 0), nom="corps")
    R.boite(C, (0, 0, 0), (40, 34, 70), *CUIVRE)
    R.boite(C, (0, -15, 2), (30, 6, 60), *OXYDE)                                      # plaques du ventre
    for z in (-24, -8, 8, 24):
        R.boite(C, (0, 18, z), (6, 8, 8), *OXYDE, r=(30, 0, 0))                       # crête dorsale
    coeur = R.art(C, (0, -4, 34), nom="coeur")                                         # cœur de foudre (poitrail)
    R.boite(coeur, (0, 0, 0), (16, 16, 4), *FOUDRE, r=(0, 0, 45))
    R.boite(C, (0, -4, 35), (22, 22, 1), *ROUILLE)

    # --- cou (3 os) et tête
    o = R.art(C, (0, 8, 34), (-30, 0, 0), nom="cou0")
    for i in range(3):
        R.boite(o, (0, 0, 13), (20 - i * 2, 18 - i * 2, 28), *CUIVRE)
        R.boite(o, (0, 9 - i, 13), (5, 6, 8), *OXYDE, r=(30, 0, 0))
        if i < 2:
            o = R.art(o, (0, 0, 26), (10, 0, 0), nom=f"cou{i + 1}")
    T = R.art(o, (0, 0, 26), (24, 0, 0), nom="tete")
    R.boite(T, (0, 4, 8), (26, 18, 22), *CUIVRE)
    R.boite(T, (0, 2, 26), (18, 10, 20), *CUIVRE)                                    # museau
    R.boite(T, (0, 7.4, 26), (12, 1, 18), *OXYDE)
    for s in (-1, 1):
        R.boite(T, (s * 13.2, 8, 12), (.6, 4, 7), "uni", {"c": "#9fe8ff", "lueur": True})
        R.boite(T, (s * 9, 16, -4), (4, 4, 24), *OXYDE, r=(-25, s * 15, 0))          # cornes
        R.boite(T, (s * 14, 4, 2), (6, 8, 10), *OXYDE, r=(0, s * 20, 0))            # collerette
        R.boite(T, (s * 5, 6, 35), (2, 2, 2), "uni", {"c": "#1a1a1a", "bruit": 4})   # naseaux
    mac = R.art(T, (0, -4, 14), nom="machoire")
    R.boite(mac, (0, -2, 10), (16, 5, 22), *CUIVRE)
    for x in (-6, -2, 2, 6):
        R.boite(mac, (x, 1.5, 18), (1.4, 3, 1.4), "uni", {"c": "#f0ead8", "bruit": 6})
    R.boite(mac, (0, 0, 8), (12, 1, 16), "uni", {"c": "#9fe8ff", "lueur": True})    # gorge électrique

    # --- queue (5 os)
    o = R.art(C, (0, 4, -34), (12, 180, 0), nom="queue0")
    for i in range(5):
        l, w = 30 - i * 3, 22 - i * 4
        R.boite(o, (0, 0, l / 2), (w, w * .8, l + 1), *(CUIVRE if i % 2 == 0 else OXYDE))
        R.boite(o, (0, w * .4 + 2, l / 2), (3, 5, 6), *OXYDE, r=(30, 0, 0))
        if i < 4:
            o = R.art(o, (0, 0, l), (-4, 0, 0), nom=f"queue{i + 1}")
    R.boite(o, (0, 0, l + 8), (16, 3, 14), *OXYDE, r=(0, 45, 0))                    # pointe en losange
    R.boite(o, (0, 0, l + 8), (8, 3.4, 8), *FOUDRE, r=(0, 45, 0))

    # --- ailes : bras (le long de X) + main, membranes fines
    for s, c in ((-1, "g"), (1, "d")):
        a = R.art(C, (s * 18, 14, 14), (0, 0, 0), nom="aile_" + c)
        R.boite(a, (s * 30, 0, 0), (60, 6, 6), *CUIVRE)
        R.boite(a, (s * 30, 0, -26), (58, 1.4, 48), *MEMBRANE)
        m = R.art(a, (s * 60, 0, 0), nom="main_" + c)
        R.boite(m, (s * 26, 0, 0), (52, 5, 5), *CUIVRE)
        R.boite(m, (s * 24, 0, -24), (50, 1.4, 44), *MEMBRANE)
        for k, (ang, lg) in enumerate(((-20, 52), (-50, 48), (-80, 40))):            # doigts (baleines)
            R.boite(m, (s * 10, .8, -lg / 2 + 4), (2.4, 2.4, lg), *ROUILLE, r=(0, s * (ang + 40), 0))
        R.boite(m, (s * 54, 0, 2), (3, 3, 10), *OXYDE, r=(0, s * 30, 0))             # griffe d'aile

    # --- pattes (repliées en vol)
    for s, c, z in ((-1, "g", 22), (1, "d", 22), (-1, "gp", -22), (1, "dp", -22)):
        cu = R.art(C, (s * 16, -12, z), nom="patte_" + c)
        R.boite(cu, (0, -10, 0), (10, 20, 12), *CUIVRE)
        ti = R.art(cu, (0, -20, 0), nom="pied_" + c)
        R.boite(ti, (0, -9, 0), (7, 18, 7), *OXYDE)
        R.boite(ti, (0, -18, 4), (10, 3, 12), *ROUILLE)
    return R


VOL = {"patte_g": {"r": (60, 0, 0)}, "patte_d": {"r": (60, 0, 0)}, "patte_gp": {"r": (70, 0, 0)}, "patte_dp": {"r": (70, 0, 0)},
       "pied_g": {"r": (-80, 0, 0)}, "pied_d": {"r": (-80, 0, 0)}, "pied_gp": {"r": (-90, 0, 0)}, "pied_dp": {"r": (-90, 0, 0)}}


def ailes(a, m):
    """a : angle du bras (positif = vers le haut), m : pli de la main."""
    return {"aile_g": {"r": (0, 0, -a)}, "aile_d": {"r": (0, 0, a)}, "main_g": {"r": (0, 0, -m)}, "main_d": {"r": (0, 0, m)}}


def queue(a, b=0):
    return {f"queue{i}": {"r": (b, a, 0)} for i in range(5)}


def _p(a=0, m=0, q=0, **extra):
    p = {k: dict(v) for k, v in VOL.items()}
    p.update(ailes(a, m))
    p.update(queue(q))
    p.update(extra)
    return p


DRAGON_ANIM = {
    # vol stationnaire : grands battements
    "vol": {"boucle": True, "cles": [
        (12, _p(40, 20, 8, corps={"t": (0, -6, 0), "r": (-4, 0, 0)}, cou0={"r": (4, 0, 0)}, tete={"r": (-4, 0, 0)})),
        (12, _p(-30, -10, -8, corps={"t": (0, 6, 0), "r": (2, 0, 0)}, cou0={"r": (-4, 0, 0)}, tete={"r": (4, 0, 0)}))]},
    # souffle d'étincelles : le cou se tend en arrière, gueule grande ouverte, le cœur flambe
    "souffle": {"boucle": False, "cles": [
        (12, _p(20, 10, 0, cou0={"r": (-20, 0, 0)}, cou1={"r": (-10, 0, 0)}, tete={"r": (-20, 0, 0)}, coeur={"s": 1.3},
                corps={"r": (-8, 0, 0)})),
        (20, _p(0, 0, 0, cou0={"r": (24, 0, 0)}, cou1={"r": (10, 0, 0)}, tete={"r": (6, 0, 0)}, machoire={"r": (40, 0, 0)},
                coeur={"s": 1.4}, corps={"r": (6, 0, 0)})),
        (10, _p(10, 0, 0))]},
    # piqué : ailes repliées, il plonge
    "pique": {"boucle": False, "cles": [
        (8, _p(60, 30, 0, corps={"t": (0, 16, 0), "r": (-10, 0, 0)})),
        (10, _p(-10, -80, 0, corps={"t": (0, -40, 30), "r": (40, 0, 0)}, cou0={"r": (10, 0, 0)}, tete={"r": (-30, 0, 0)},
                machoire={"r": (30, 0, 0)})),
        (10, _p(50, 20, 0, corps={"t": (0, -10, 20), "r": (-20, 0, 0)})),
        (10, _p(0, 0, 0))]},
    # bourrasque : il se cabre et donne un énorme coup d'ailes vers l'avant
    "bourrasque": {"boucle": False, "cles": [
        (10, _p(70, 40, 0, corps={"r": (-40, 0, 0), "t": (0, 8, 0)}, cou0={"r": (20, 0, 0)})),
        (5, _p(-60, -30, 0, corps={"r": (-40, 0, 0), "t": (0, 8, 0)}, cou0={"r": (20, 0, 0)})),
        (5, _p(70, 40, 0, corps={"r": (-40, 0, 0), "t": (0, 12, 0)})),
        (5, _p(-60, -30, 0, corps={"r": (-40, 0, 0), "t": (0, 12, 0)})),
        (10, _p(0, 0, 0))]},
    # orage : tête au ciel, le cœur se charge (c'est le moment de poser le paratonnerre)
    "orage": {"boucle": False, "cles": [
        (10, _p(50, 30, 0, cou0={"r": (-50, 0, 0)}, cou1={"r": (-20, 0, 0)}, tete={"r": (-30, 0, 0)}, machoire={"r": (30, 0, 0)},
                coeur={"s": 1.5}, corps={"r": (-14, 0, 0)})),
        (30, _p(40, 30, 0, cou0={"r": (-54, 0, 0)}, cou1={"r": (-22, 0, 0)}, tete={"r": (-30, 0, 0)}, machoire={"r": (34, 0, 0)},
                coeur={"s": 1.8}, corps={"r": (-14, 0, 0)})),
        (10, _p(0, 0, 0))]},
    # foudroyé : l'éclair détourné l'a abattu, il s'écrase au sol, ailes à plat, cœur éteint (fenêtre de 10 s)
    "foudroye": {"boucle": False, "cles": [
        (14, {"corps": {"t": (0, -58, 0), "r": (0, 0, 10)}, "coeur": {"s": 0.6}, "cou0": {"r": (30, 20, 0)}, "cou1": {"r": (10, 10, 0)},
              "tete": {"r": (10, 0, -20)}, "machoire": {"r": (20, 0, 0)}, **ailes(-10, 10), **queue(14, 6),
              "patte_g": {"r": (0, 0, -30)}, "patte_d": {"r": (0, 0, 30)}, "patte_gp": {"r": (0, 0, -30)}, "patte_dp": {"r": (0, 0, 30)}})]},
    "rugit": {"boucle": False, "cles": [
        (10, _p(80, 50, 0, cou0={"r": (-40, 0, 0)}, tete={"r": (-20, 0, 0)}, machoire={"r": (45, 0, 0)}, corps={"r": (-20, 0, 0), "t": (0, 10, 0)})),
        (24, _p(84, 56, 10, cou0={"r": (-44, 0, 0)}, tete={"r": (-22, 0, 0)}, machoire={"r": (48, 0, 0)}, coeur={"s": 1.4},
                corps={"r": (-22, 0, 0), "t": (0, 12, 0)})),
        (12, _p(0, 0, 0))]},
}
