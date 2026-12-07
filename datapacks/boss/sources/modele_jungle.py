"""Le Golem de la Jungle (07/12/2026) : colosse de temple, pierre taillée moussue, 9 blocs, posture de gorille.

Apparaît dans la jungle. Il charge en ligne droite : s'il percute un tronc ou un mur, il reste sonné 8 s et son
noyau d'émeraude (dans la poitrine) peut être frappé. Le reste du temps, la pierre encaisse presque tout.
Lianes pendantes, fleurs sur les épaules, poings-blocs gravés. Unités : pixels (16 px = 1 bloc).
"""
import random
from rig import Rig
from squelettes import humanoide

PIERRE = ("pierre", {"pal": ["#5f6a58", "#6e7864", "#545e4e", "#7b8470", "#48513f"], "fissures": .4})
TAILLE = ("pierre", {"pal": ["#857c62", "#958c70", "#776e56", "#a39a7c", "#6a624c"], "fissures": .3})
MOUSSE = ("fourrure", {"c": "#4f7a2a"})
LIANE = ("uni", {"c": "#3c6a22", "bruit": 16})
EMERAUDE = ("cristal", {"pal": ["#3cf08a", "#7affb4", "#1fc86a", "#c8ffe0"], "lueur": True})


def _lianes(R, os_, zone, n, graine, lmax=26):
    r = random.Random(graine)
    (x0, x1), y, z = zone
    for _ in range(n):
        l = 8 + r.random() * lmax
        x = x0 + r.random() * (x1 - x0)
        R.boite(os_, (x, y - l / 2, z), (1.6, l, 1.6), *LIANE)
        if r.random() > .5:
            R.boite(os_, (x, y - l + 1, z), (3, 3, 3), "uni", {"c": r.choice(["#e84a8a", "#f0d040", "#ff7a2a"]), "bruit": 10})


def golem():
    R = Rig("jungle", racine=(0, 0, 0))
    P = {"torse": PIERRE, "tete": TAILLE, "bras": PIERRE, "avbras": TAILLE, "jambe": PIERRE}
    B = humanoide(R, 24, 22, (70, 52, 46), 46, 44, (30, 26, 28), P, ecart=18, larg_j=24, larg_b=26)
    T, H = B["torse"], B["tete"]

    # --- poitrine : dalle gravée, noyau d'émeraude
    R.boite(T, (0, 28, 23.4), (40, 30, 1), *TAILLE)
    noy = R.art(T, (0, 28, 24), nom="noyau")
    R.boite(noy, (0, 0, 0), (14, 14, 4), *EMERAUDE, r=(0, 0, 45))
    for x, y, l, h in ((-14, 28, 2, 22), (14, 28, 2, 22), (0, 40, 22, 2), (0, 16, 22, 2)):
        R.boite(T, (x, y, 24.1), (l, h, .4), "uni", {"c": "#2fd07a", "lueur": True})   # glyphes lumineux
    # --- dos et épaules : mousse, fleurs, lianes
    R.boite(T, (0, 50, -4), (74, 8, 50), *MOUSSE)
    for s, c in ((-1, "g"), (1, "d")):
        e = R.art(T, (s * 42, 50, 0), nom="epaule_" + c)
        R.boite(e, (0, 0, 0), (30, 18, 32), *TAILLE)
        R.boite(e, (0, 10, 0), (32, 6, 34), *MOUSSE)
        for k, col in enumerate(("#e84a8a", "#f0d040", "#ff7a2a")):
            R.boite(e, (-8 + k * 8, 15, -6 + k * 6), (4, 4, 4), "uni", {"c": col, "bruit": 12})
        _lianes(R, e, ((-12, 12), -8, 16.4), 4, 3 + s)
    _lianes(R, T, ((-32, 32), 2, 23.6), 7, 11, 20)
    _lianes(R, T, ((-30, 30), 2, -23.6), 6, 12, 30)
    # --- tête : visage de temple, front massif, yeux d'émeraude
    R.boite(H, (0, 20, 3), (34, 8, 26), *PIERRE)                                    # arcade
    for x in (-7, 7):
        R.boite(H, (x, 13, 14.2), (6, 4, .4), *EMERAUDE)
    R.boite(H, (0, 5, 14.2), (16, 3, .4), "uni", {"c": "#1e2418", "bruit": 4})      # bouche gravée
    R.boite(H, (0, 27, -2), (28, 6, 24), *MOUSSE)
    R.boite(H, (-8, 31, 2), (6, 6, 6), "uni", {"c": "#c23a3a", "bruit": 10})       # champignon
    R.boite(H, (-8, 28, 2), (2, 4, 2), "uni", {"c": "#e8dcc0", "bruit": 6})
    # --- poings-blocs
    for c in ("g", "d"):
        po = R.art(B["avbras_" + c], (0, -44, 0), nom="poing_" + c)
        R.boite(po, (0, -10, 0), (34, 22, 32), *TAILLE)
        R.boite(po, (0, -10, 16.2), (20, 4, .4), "uni", {"c": "#2fd07a", "lueur": True})
        R.boite(B["bras_" + c], (0, -6, 0), (29, 10, 29), *MOUSSE)
        _lianes(R, B["avbras_" + c], ((-10, 10), -6, 13.4), 3, 20 + len(c))
    for c in ("g", "d"):
        R.boite(B["tibia_" + c], (0, -18, 3), (28, 8, 32), *TAILLE)
    # --- rocher (n'apparaît que pendant le lancer)
    roc = R.art(B["torse"], (0, 110, 10), nom="rocher")
    R.boite(roc, (0, 0, 0), (40, 34, 38), *PIERRE)
    R.boite(roc, (0, 18, 0), (30, 4, 28), *MOUSSE)
    return R


BASE = {"torse": {"r": (28, 0, 0)}, "tete": {"r": (-26, 0, 0)}, "bras_g": {"r": (-26, 0, 10)}, "bras_d": {"r": (-26, 0, -10)},
        "avbras_g": {"r": (6, 0, 0)}, "avbras_d": {"r": (6, 0, 0)}, "rocher": {"s": 0.001}, "bassin": {"t": (0, 0, 0)}}


def _p(**extra):
    p = {k: dict(v) for k, v in BASE.items()}
    p.update(extra)
    return p


JUNGLE_ANIM = {
    "repos": {"boucle": True, "cles": [
        (24, _p(torse={"r": (26, 0, 0)}, noyau={"s": 1.1}, bassin={"t": (0, 1, 0)})),
        (24, _p(torse={"r": (30, 0, 0)}, noyau={"s": 0.92}))]},
    # marche sur les poings, comme un gorille
    "marche": {"boucle": True, "cles": [
        (10, _p(bras_g={"r": (-50, 0, 10)}, bras_d={"r": (-6, 0, -10)}, cuisse_g={"r": (16, 0, 0)}, cuisse_d={"r": (-18, 0, 0)},
                torse={"r": (30, 8, 0)}, bassin={"t": (0, 2, 0)})),
        (10, _p(bras_g={"r": (-6, 0, 10)}, bras_d={"r": (-50, 0, -10)}, cuisse_g={"r": (-18, 0, 0)}, cuisse_d={"r": (16, 0, 0)},
                torse={"r": (30, -8, 0)}, bassin={"t": (0, 2, 0)}))]},
    # charge : il baisse la tête, bras en arrière, et fonce
    "charge": {"boucle": False, "cles": [
        (10, _p(torse={"r": (52, 0, 0)}, tete={"r": (-50, 0, 0)}, bras_g={"r": (40, 0, 20)}, bras_d={"r": (40, 0, -20)},
                bassin={"t": (0, -6, -6)}, cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (20, 0, 0)}, tibia_d={"r": (30, 0, 0)})),
        (6, _p(torse={"r": (56, 0, 0)}, tete={"r": (-54, 0, 0)}, bras_g={"r": (44, 0, 20)}, bras_d={"r": (44, 0, -20)},
               bassin={"t": (0, 0, 20)}, cuisse_g={"r": (20, 0, 0)}, cuisse_d={"r": (-30, 0, 0)}, tibia_g={"r": (30, 0, 0)})),
        (6, _p(torse={"r": (56, 0, 0)}, tete={"r": (-54, 0, 0)}, bras_g={"r": (44, 0, 20)}, bras_d={"r": (44, 0, -20)},
               bassin={"t": (0, 0, 40)}, cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (20, 0, 0)}, tibia_d={"r": (30, 0, 0)})),
        (12, _p())]},
    # frappe des poings : les deux poings au-dessus de la tête puis au sol
    "poings": {"boucle": False, "cles": [
        (12, _p(torse={"r": (-10, 0, 0)}, tete={"r": (-10, 0, 0)}, bras_g={"r": (-170, 0, -10)}, bras_d={"r": (-170, 0, 10)},
                avbras_g={"r": (-30, 0, 0)}, avbras_d={"r": (-30, 0, 0)}, bassin={"t": (0, 4, 0)})),
        (4, _p(torse={"r": (50, 0, 0)}, bras_g={"r": (-60, 0, -6)}, bras_d={"r": (-60, 0, 6)}, bassin={"t": (0, -8, 0)},
               cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (-30, 0, 0)}, tibia_g={"r": (30, 0, 0)}, tibia_d={"r": (30, 0, 0)})),
        (14, _p(torse={"r": (50, 0, 0)}, bras_g={"r": (-60, 0, -6)}, bras_d={"r": (-60, 0, 6)}, bassin={"t": (0, -8, 0)},
                cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (-30, 0, 0)}, tibia_g={"r": (30, 0, 0)}, tibia_d={"r": (30, 0, 0)})),
        (10, _p())]},
    # épines : il plonge un bras dans le sol, les lianes jaillissent sous les joueurs
    "epines": {"boucle": False, "cles": [
        (10, _p(torse={"r": (50, -20, 0)}, bras_d={"r": (-40, 0, -10)}, avbras_d={"r": (20, 0, 0)}, bassin={"t": (0, -6, 0)})),
        (20, _p(torse={"r": (56, -20, 0)}, bras_d={"r": (-30, 0, -10)}, avbras_d={"r": (30, 0, 0)}, bassin={"t": (0, -10, 0)},
                noyau={"s": 1.3})),
        (10, _p())]},
    # lancer de rocher : il arrache un rocher du sol, le soulève, le jette
    "rocher": {"boucle": False, "cles": [
        (10, _p(torse={"r": (60, 0, 0)}, bras_g={"r": (-70, 0, 0)}, bras_d={"r": (-70, 0, 0)}, bassin={"t": (0, -8, 0)},
                rocher={"s": 0.001})),
        (12, _p(torse={"r": (-6, 0, 0)}, tete={"r": (-10, 0, 0)}, bras_g={"r": (-170, 0, -14)}, bras_d={"r": (-170, 0, 14)},
                avbras_g={"r": (-10, 0, 0)}, avbras_d={"r": (-10, 0, 0)}, rocher={"s": 1})),
        (4, _p(torse={"r": (40, 0, 0)}, bras_g={"r": (-80, 0, -10)}, bras_d={"r": (-80, 0, 10)}, rocher={"s": 1, "t": (0, -40, 90)})),
        (10, _p())]},
    # sonné : il a percuté un tronc, assis en arrière, la tête qui tourne, noyau exposé (fenêtre de 8 s)
    "sonne": {"boucle": True, "cles": [
        (14, _p(torse={"r": (-8, 10, 6)}, tete={"r": (6, 20, 14)}, bassin={"t": (0, -20, -4)}, cuisse_g={"r": (-80, 0, 20)},
                cuisse_d={"r": (-80, 0, -20)}, tibia_g={"r": (40, 0, 0)}, tibia_d={"r": (40, 0, 0)}, bras_g={"r": (10, 0, 30)},
                bras_d={"r": (10, 0, -30)}, noyau={"s": 1.4})),
        (14, _p(torse={"r": (-8, -10, -6)}, tete={"r": (6, -20, -14)}, bassin={"t": (0, -20, -4)}, cuisse_g={"r": (-80, 0, 20)},
                cuisse_d={"r": (-80, 0, -20)}, tibia_g={"r": (40, 0, 0)}, tibia_d={"r": (40, 0, 0)}, bras_g={"r": (10, 0, 30)},
                bras_d={"r": (10, 0, -30)}, noyau={"s": 1.2}))]},
    # rugissement : il se dresse et se frappe la poitrine
    "rugit": {"boucle": False, "cles": sum([[
        (5, _p(torse={"r": (-8, 0, 0)}, tete={"r": (-30, 0, 0)}, bras_g={"r": (-80, 50, 0)}, bras_d={"r": (-80, -50, 0)},
               avbras_g={"r": (-80, 0, 0)}, avbras_d={"r": (-80, 0, 0)}, noyau={"s": 1.3})),
        (4, _p(torse={"r": (-8, 0, 0)}, tete={"r": (-30, 0, 0)}, bras_g={"r": (-60, 30, 0)}, bras_d={"r": (-60, -30, 0)},
               avbras_g={"r": (-100, 0, 0)}, avbras_d={"r": (-100, 0, 0)}, noyau={"s": 1.5}))] for _ in range(3)], []) + [(12, _p())]},
}
