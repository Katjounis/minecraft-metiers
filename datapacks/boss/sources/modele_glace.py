"""La Reine des Glaces (07/12/2026) : souveraine de givre de 9 blocs, longue robe en gradins de glace, couronne de pics.

Apparaît la nuit dans les biomes de neige. Trois éclats de glace tournent autour d'elle et la rendent intouchable :
on les brise à l'arc (un tir chacun), elle se fige alors 12 s. Sceptre à la main droite, cape de glace dans le dos.
Unités : pixels (16 px = 1 bloc).
"""
from rig import Rig
from squelettes import humanoide

PEAU = ("peau", {"c": "#cfe6f2", "bruit": 10, "veines": .3, "cv": "#8fb8d4"})
GLACE = ("cristal", {"pal": ["#9fd8f0", "#c8ecfa", "#7cc0e0", "#e8f8ff"]})
GLACE_F = ("cristal", {"pal": ["#5e9cc8", "#78b4dc", "#4a86b4", "#9ccbe8"]})       # glace profonde (robe)
NEIGE = ("uni", {"c": "#eef6fb", "bruit": 8})
LUEUR = ("cristal", {"pal": ["#bff4ff", "#e6fcff", "#8fe4ff", "#ffffff"], "lueur": True})
ARGENT = ("metal", {"pal": ["#b9c6d2", "#cfd9e2", "#a3b2c0", "#dfe7ee"], "rivet": "#7fe0ff", "liseré": "#8293a4"})


def glace():
    R = Rig("glace", racine=(0, 0, 0))
    P = {"torse": GLACE_F, "tete": PEAU, "bras": GLACE, "avbras": PEAU, "jambe": GLACE_F}
    B = humanoide(R, 36, 34, (30, 40, 20), 34, 32, (18, 20, 18), P, ecart=7, larg_j=10, larg_b=8)
    T, H = B["torse"], B["tete"]

    # --- robe en gradins (os à part pour qu'elle ondule)
    robe = R.art(B["bassin"], (0, 0, 0), nom="robe")
    for y, l, h, p in ((-6, 34, 12, 24), (-19, 42, 14, 30), (-34, 52, 16, 38), (-51, 62, 18, 46), (-64, 70, 8, 52)):
        R.boite(robe, (0, y, 0), (l, h, p), *GLACE_F)
        R.boite(robe, (0, y + h / 2 - 1, 0), (l + 2, 2, p + 2), *GLACE)            # liseré clair de chaque gradin
    for k in range(10):                                                            # pics de glace au bas de la robe
        import math
        a = k * 36
        x, z = 34 * math.sin(math.radians(a)), 25 * math.cos(math.radians(a))
        R.boite(robe, (x, -62, z), (5, 14, 5), *LUEUR, r=(0, a, 18))

    # --- buste : corset d'argent, col montant, cape
    R.boite(T, (0, 6, 0), (32, 6, 22), *ARGENT)
    R.boite(T, (0, 26, 10.6), (6, 22, .6), *LUEUR)                                 # cœur de givre
    for s in (-1, 1):
        R.boite(T, (s * 20, 40, 0), (14, 6, 18), *GLACE, r=(0, 0, s * -18))        # épaulettes
        R.boite(T, (s * 24, 46, -2), (4, 14, 4), *LUEUR, r=(0, 0, s * -30))        # pointes d'épaule
    R.boite(T, (0, 44, -4), (26, 12, 6), *GLACE)                                   # col montant dans la nuque
    cape = R.art(T, (0, 40, -11), nom="cape")
    R.boite(cape, (0, -50, -2), (40, 100, 3), *GLACE_F)
    R.boite(cape, (0, -99, -2), (42, 4, 4), *NEIGE)

    # --- tête : visage pâle, yeux de givre, couronne de pics
    for x in (-4, 4):
        R.boite(H, (x, 11, 9.2), (3, 2, .4), "uni", {"c": "#8fefff", "lueur": True})
    R.boite(H, (0, 22, 0), (20, 4, 20), *ARGENT)                                   # diadème
    couronne = R.art(H, (0, 24, 0), nom="couronne")
    for x, h, rz in ((0, 26, 0), (-6, 18, 12), (6, 18, -12), (-10, 12, 24), (10, 12, -24)):
        R.boite(couronne, (x, h / 2, 2), (4, h, 4), *LUEUR, r=(0, 0, rz))
    R.boite(H, (0, 6, -6), (20, 26, 10), *NEIGE)                                   # chevelure de neige

    # --- sceptre (main droite), pointé vers l'avant dans le repère de l'avant-bras
    sc = R.art(B["avbras_d"], (0, -32, 0), nom="sceptre")
    R.boite(sc, (0, 0, 20), (3, 3, 76), *ARGENT)
    R.boite(sc, (0, 0, 62), (12, 12, 12), *LUEUR, r=(45, 45, 0))
    R.boite(sc, (0, 0, 54), (8, 8, 3), *ARGENT)

    # --- les trois éclats gardiens (le point faible du combat)
    orb = R.art(None, (0, 92, 0), nom="orbite")
    for k in range(3):
        import math
        a = math.radians(k * 120)
        e = R.art(orb, (44 * math.sin(a), 0, 44 * math.cos(a)), (0, k * 120, 0), nom=f"eclat{k}")
        R.boite(e, (0, 0, 0), (10, 22, 10), *LUEUR, r=(0, 45, 0))
        R.boite(e, (0, 0, 0), (14, 4, 14), *GLACE, r=(0, 45, 0))
    return R


def _rien(noms):
    return {n: {"s": 0.001} for n in noms}


TENUE = {"bras_g": {"r": (-8, 0, 10)}, "avbras_g": {"r": (-30, 0, 0)}, "bras_d": {"r": (-20, 0, -8)}, "avbras_d": {"r": (-50, 0, 0)}}


def _p(**extra):
    p = {k: dict(v) for k, v in TENUE.items()}
    p.update(extra)
    return p


ORBITE = [(1, {"orbite": {"r": (0, 0, 0)}}), (40, {"orbite": {"r": (0, 120, 0)}})]


def _avec_orbite(cles):
    return cles


GLACE_ANIM = {
    # elle flotte à peine, la robe ondule, les éclats tournent (tour complet par paliers de 120 degrés)
    "repos": {"boucle": True, "cles": [
        (1, _p(orbite={"r": (0, 0, 0)}, bassin={"t": (0, 1, 0)}, robe={"r": (2, 0, 0)}, cape={"r": (4, 0, 0)})),
        (40, _p(orbite={"r": (0, 120, 0), "t": (0, 4, 0)}, bassin={"t": (0, 3, 0)}, robe={"r": (-2, 0, 0)}, cape={"r": (8, 0, 0)}))]},
    "marche": {"boucle": True, "cles": [
        (1, _p(orbite={"r": (0, 0, 0)}, robe={"r": (-6, 0, 2)}, cape={"r": (14, 0, 0)}, torse={"r": (4, 4, 0)})),
        (20, _p(orbite={"r": (0, 60, 0)}, robe={"r": (-6, 0, -2)}, cape={"r": (18, 0, 0)}, torse={"r": (4, -4, 0)}, bassin={"t": (0, 2, 0)})),
        (20, _p(orbite={"r": (0, 120, 0)}, robe={"r": (-6, 0, 2)}, cape={"r": (14, 0, 0)}, torse={"r": (4, 4, 0)}))]},
    # blizzard : bras levés, elle tourne sur elle-même, les éclats s'écartent
    "blizzard": {"boucle": False, "cles": [
        (10, _p(bras_g={"r": (-160, 0, 20)}, bras_d={"r": (-160, 0, -20)}, avbras_d={"r": (-10, 0, 0)}, avbras_g={"r": (-10, 0, 0)},
                tete={"r": (-20, 0, 0)}, orbite={"r": (0, 40, 0), "s": 1.3})),
        (14, _p(bras_g={"r": (-90, 0, 80)}, bras_d={"r": (-90, 0, -80)}, torse={"r": (0, 120, 0)}, robe={"r": (0, 60, 0)},
                cape={"r": (40, 0, 0)}, orbite={"r": (0, 200, 0), "s": 1.6})),
        (14, _p(bras_g={"r": (-90, 0, 80)}, bras_d={"r": (-90, 0, -80)}, torse={"r": (0, 240, 0)}, robe={"r": (0, 120, 0)},
                cape={"r": (40, 0, 0)}, orbite={"r": (0, 360, 0), "s": 1.6})),
        (10, _p(torse={"r": (0, 360, 0)}, robe={"r": (0, 360, 0)}, orbite={"r": (0, 360, 0)}))]},
    # lances de glace : elle lève le sceptre puis le plante devant elle
    "lances": {"boucle": False, "cles": [
        (12, _p(bras_d={"r": (-170, 0, -10)}, avbras_d={"r": (-20, 0, 0)}, torse={"r": (-10, 0, 0)}, tete={"r": (-14, 0, 0)})),
        (4, _p(bras_d={"r": (-40, 0, -6)}, avbras_d={"r": (-60, 0, 0)}, torse={"r": (24, 0, 0)}, robe={"r": (6, 0, 0)},
               bassin={"t": (0, -6, 4)})),
        (14, _p(bras_d={"r": (-40, 0, -6)}, avbras_d={"r": (-60, 0, 0)}, torse={"r": (24, 0, 0)}, bassin={"t": (0, -6, 4)})),
        (10, {})]},
    # prison de glace : main gauche tendue vers un joueur, doigts serrés
    "prison": {"boucle": False, "cles": [
        (10, _p(bras_g={"r": (-90, 20, 0)}, avbras_g={"r": (0, 0, 0)}, torse={"r": (0, -20, 0)}, tete={"r": (6, -10, 0)})),
        (18, _p(bras_g={"r": (-96, 20, 0)}, avbras_g={"r": (-30, 0, 0)}, torse={"r": (4, -24, 0)})),
        (10, {})]},
    # sentinelles : bras grands ouverts vers le sol, elle appelle ses vagabonds
    "sentinelles": {"boucle": False, "cles": [
        (12, _p(bras_g={"r": (-30, 0, 60)}, bras_d={"r": (-30, 0, -60)}, avbras_g={"r": (-10, 0, 0)}, tete={"r": (-24, 0, 0)},
                bassin={"t": (0, 8, 0)})),
        (20, _p(bras_g={"r": (-20, 0, 70)}, bras_d={"r": (-20, 0, -70)}, tete={"r": (-28, 0, 0)}, bassin={"t": (0, 10, 0)})),
        (10, {})]},
    # brisée : les trois éclats ont volé en morceaux, elle se fige à genoux (fenêtre de 12 s)
    "figee": {"boucle": False, "cles": [
        (10, _p(orbite={"s": 0.001}, torse={"r": (30, 0, 0)}, tete={"r": (24, 0, 0)}, bassin={"t": (0, -22, 0)},
                robe={"r": (-10, 0, 0), "s": 0.85}, bras_g={"r": (10, 0, 20)}, bras_d={"r": (10, 0, -20)},
                avbras_d={"r": (-20, 0, 0)}, cape={"r": (-20, 0, 0)}))]},
    "rugit": {"boucle": False, "cles": [
        (10, _p(bras_g={"r": (-150, 0, 40)}, bras_d={"r": (-150, 0, -40)}, tete={"r": (-34, 0, 0)}, couronne={"s": 1.3},
                orbite={"s": 1.4, "t": (0, 20, 0)}, bassin={"t": (0, 12, 0)})),
        (24, _p(bras_g={"r": (-156, 0, 44)}, bras_d={"r": (-156, 0, -44)}, tete={"r": (-36, 0, 0)}, couronne={"s": 1.35},
                orbite={"s": 1.5, "t": (0, 22, 0)}, bassin={"t": (0, 14, 0)}, cape={"r": (30, 0, 0)})),
        (12, {})]},
}
