"""La Forge Colossale (07/12/2026) : haut-fourneau vivant de 12 blocs, voûté, aux bras immenses.

Différent du Colosse des Métiers (forgeron humain en armure) : ici le corps EST une forge. Torse en briques de haut
fourneau fendues de magma, ventre = porte de foyer grillagée où brûle le cœur (point faible, qui noircit quand on le
refroidit), deux cheminées dans le dos qui crachent de la fumée, petite tête-creuset sans visage (deux fentes de feu),
bras de fonte cerclés de cuivre, main droite soudée à un marteau-enclume, main gauche en tenaille.
Unités : pixels (16 px = 1 bloc). Repos voûté (torse penché en avant de 18 degrés).
"""
import math
from rig import Rig
from squelettes import humanoide

BRIQUE = ("pierre", {"pal": ["#2a2422", "#332b28", "#3c322e", "#221c1a", "#463a34"], "fissures": .5})
FONTE = ("metal", {"pal": ["#24262b", "#2e3036", "#1c1e22", "#383b42"], "rivet": "#b8743a", "liseré": "#141518"})
CUIVRE = ("metal", {"pal": ["#b8743a", "#c9854a", "#a5652f", "#d89a5c"], "rivet": "#e8c08a", "liseré": "#7a4a22"})
MAGMA = ("lave", {"lueur": True})


def _veines(R, os_, larg, haut, prof, n, graine):
    """Fentes de magma sur la face avant d'un bloc de briques (lueur)."""
    import random
    r = random.Random(graine)
    for _ in range(n):
        x = (r.random() - .5) * (larg - 4)
        y = r.random() * (haut - 6) + 3
        R.boite(os_, (x, y, prof / 2 + .2), (1.2, 3 + r.random() * 7, .4), *MAGMA)


def forge():
    R = Rig("forge", racine=(0, 0, 0))
    P = {"torse": BRIQUE, "tete": FONTE, "bras": FONTE, "avbras": FONTE, "jambe": BRIQUE, "tibia": FONTE}
    # cuisse, tibia, torse (l, h, p), bras, avant-bras, tête
    B = humanoide(R, 34, 30, (66, 70, 44), 44, 40, (22, 18, 22), P, ecart=17, larg_j=24, larg_b=22, pr=0)
    T, H = B["torse"], B["tete"]

    # --- torse : ceintures de cuivre, veines de magma, porte du foyer, cœur
    for y in (6, 64):
        R.boite(T, (0, y, 0), (70, 5, 48), *CUIVRE)
    _veines(R, T, 66, 70, 44, 9, 3)
    R.boite(T, (0, 30, 22.5), (34, 34, 2), *FONTE)                          # cadre de la porte
    C = R.art(T, (0, 30, 22), nom="coeur")
    R.boite(C, (0, 0, 0), (26, 26, 2), *MAGMA)                               # cœur de magma (point faible)
    for k in range(-2, 3):
        R.boite(T, (k * 6, 30, 24), (1.6, 28, 1.6), "uni", {"c": "#121316", "bruit": 4})   # grille
    R.boite(T, (0, 30, 24), (28, 1.6, 1.6), "uni", {"c": "#121316", "bruit": 4})
    # bosse du haut-fourneau sur le dos
    R.boite(T, (0, 52, -18), (52, 30, 22), *BRIQUE)
    # cheminées
    for s, nom in ((-1, "chem_g"), (1, "chem_d")):
        ch = R.art(T, (s * 16, 66, -20), (-12, 0, s * 8), nom=nom)
        R.boite(ch, (0, 18, 0), (12, 36, 12), *FONTE)
        R.boite(ch, (0, 37, 0), (15, 4, 15), *CUIVRE)
        R.boite(ch, (0, 37.5, 0), (9, 3, 9), *MAGMA)                       # braises au sommet

    # --- tête : creuset sans visage, deux fentes de feu, couronne de rivets
    R.boite(H, (0, 9, 0), (26, 4, 26), *CUIVRE)
    for x in (-5, 5):
        R.boite(H, (x, 8, 11.6), (5, 2, .4), "uni", {"c": "#ffb02a", "lueur": True})
    R.boite(H, (0, 20, 0), (18, 3, 18), *MAGMA)                              # creuset ouvert, bouillonnant
    R.boite(H, (0, -2, 4), (30, 8, 26), *FONTE)                              # col bas, la tête s'enfonce dans les épaules

    # --- épaules : énormes épaulières de briques
    for s, c in ((-1, "g"), (1, "d")):
        e = R.art(T, (s * 40, 66, 0), (0, 0, s * -10), nom="epaule_" + c)
        R.boite(e, (0, 0, 0), (30, 20, 34), *BRIQUE)
        R.boite(e, (0, 10.5, 0), (32, 3, 36), *CUIVRE)
        _veines(R, e, 30, 20, 34, 3, 10 + s)
    # cerclages de cuivre sur les bras
    for c in ("g", "d"):
        for y in (-14, -36):
            R.boite(B["bras_" + c], (0, y, 0), (25, 4, 25), *CUIVRE)
        R.boite(B["avbras_" + c], (0, -24, 0), (24, 4, 24), *CUIVRE)
        for y in (-10, -34):
            R.boite(B["avbras_" + c], (0, y, 11.4), (1.2, 8, .4), *MAGMA)

    # --- main droite : marteau-enclume soudé (manche dans le prolongement de l'avant-bras)
    M = R.art(B["avbras_d"], (0, -40, 0), (0, 0, 0), nom="marteau")
    R.boite(M, (0, -9, 0), (8, 18, 8), *FONTE)
    tetem = R.art(M, (0, -26, 0), nom="masse")
    R.boite(tetem, (0, 0, 0), (52, 26, 30), *FONTE)
    R.boite(tetem, (0, 0, 0), (54, 6, 32), *CUIVRE)
    R.boite(tetem, (0, -13.5, 0), (40, 2, 22), *MAGMA)                      # face de frappe chauffée à blanc
    for s in (-1, 1):
        R.boite(tetem, (s * 30, 0, 0), (8, 18, 22), *FONTE)                 # cornes d'enclume
    # --- main gauche : tenaille
    G = R.art(B["avbras_g"], (0, -40, 0), nom="tenaille")
    for s, nom in ((-1, "mors_a"), (1, "mors_b")):
        m = R.art(G, (s * 4, 0, 0), (0, 0, s * 12), nom=nom)
        R.boite(m, (0, -14, 0), (5, 28, 9), *FONTE)
        R.boite(m, (-s * 2, -28, 0), (8, 4, 9), *FONTE)

    # --- jambes : pieds-socles en fonte
    for c in ("g", "d"):
        R.boite(B["tibia_" + c], (0, -28, 5), (30, 8, 38), *FONTE)
        R.boite(B["cuisse_" + c], (0, -16, 12.3), (1.2, 10, .4), *MAGMA)
    return R


def _rien(noms):
    return {n: {"s": 0.001} for n in noms}


VOUTE = {"torse": {"r": (18, 0, 0)}, "tete": {"r": (-14, 0, 0)}, "bras_g": {"r": (-10, 0, 8)}, "bras_d": {"r": (-10, 0, -8)},
         "avbras_g": {"r": (-20, 0, 0)}, "avbras_d": {"r": (-20, 0, 0)}}


def _p(**extra):
    """Pose voûtée de base + modifications."""
    p = {k: dict(v) for k, v in VOUTE.items()}
    for k, v in extra.items():
        p[k] = v
    return p


FORGE_ANIM = {
    # respiration lourde : la bosse se soulève, le cœur pulse, les cheminées tremblent
    "repos": {"boucle": True, "cles": [
        (24, _p(coeur={"s": 1.08}, chem_g={"r": (-2, 0, 0)}, chem_d={"r": (2, 0, 0)}, bassin={"t": (0, 1, 0)})),
        (24, _p(coeur={"s": 0.95}, chem_g={"r": (2, 0, 0)}, chem_d={"r": (-2, 0, 0)}, bassin={"t": (0, -1, 0)}))]},
    "marche": {"boucle": True, "cles": [
        (14, _p(cuisse_g={"r": (-20, 0, 0)}, cuisse_d={"r": (16, 0, 0)}, tibia_d={"r": (14, 0, 0)},
                torse={"r": (18, 6, -4)}, bras_g={"r": (8, 0, 8)}, bras_d={"r": (-24, 0, -8)}, bassin={"t": (0, 2, 0)})),
        (6, _p(bassin={"t": (0, -3, 0)})),
        (14, _p(cuisse_g={"r": (16, 0, 0)}, cuisse_d={"r": (-20, 0, 0)}, tibia_g={"r": (14, 0, 0)},
                torse={"r": (18, -6, 4)}, bras_g={"r": (-24, 0, 8)}, bras_d={"r": (8, 0, -8)}, bassin={"t": (0, 2, 0)})),
        (6, _p(bassin={"t": (0, -3, 0)}))]},
    # marteau sismique : il lève le marteau au-dessus de la tête à deux mains, se cambre, puis frappe le sol
    "marteau": {"boucle": False, "cles": [
        (16, _p(torse={"r": (-16, 0, 0)}, tete={"r": (-20, 0, 0)}, bras_d={"r": (-185, 0, 10)}, avbras_d={"r": (-10, 0, 0)},
                bras_g={"r": (-170, 0, -20)}, avbras_g={"r": (-30, 0, 0)}, bassin={"t": (0, 3, 0)})),
        (8, _p(torse={"r": (-20, 0, 0)}, bras_d={"r": (-192, 0, 10)}, bras_g={"r": (-176, 0, -20)}, coeur={"s": 1.2})),
        (4, _p(torse={"r": (42, 0, 0)}, tete={"r": (10, 0, 0)}, bras_d={"r": (-60, 0, 0)}, avbras_d={"r": (-4, 0, 0)},
               bras_g={"r": (-50, 0, 0)}, bassin={"t": (0, -10, 4)}, cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (-30, 0, 0)},
               tibia_g={"r": (40, 0, 0)}, tibia_d={"r": (40, 0, 0)})),
        (14, _p(torse={"r": (42, 0, 0)}, bras_d={"r": (-60, 0, 0)}, bassin={"t": (0, -10, 4)}, cuisse_g={"r": (-30, 0, 0)},
                cuisse_d={"r": (-30, 0, 0)}, tibia_g={"r": (40, 0, 0)}, tibia_d={"r": (40, 0, 0)})),
        (12, {})]},
    # coulée de lave : il agrippe un creuset invisible de la tenaille, le renverse d'un grand geste
    "coulee": {"boucle": False, "cles": [
        (12, _p(bras_g={"r": (-90, -30, -30)}, avbras_g={"r": (-30, 0, 0)}, mors_a={"r": (0, 0, -30)}, mors_b={"r": (0, 0, 30)},
                torse={"r": (14, 20, 0)})),
        (6, _p(bras_g={"r": (-80, -30, -30)}, mors_a={"r": (0, 0, 0)}, mors_b={"r": (0, 0, 0)}, torse={"r": (14, 22, 0)})),
        (10, _p(bras_g={"r": (-110, 50, -60)}, avbras_g={"r": (-10, 0, 0)}, torse={"r": (20, -25, 0)})),
        (12, {})]},
    # pluie d'étincelles : il se redresse, les cheminées crachent, le cœur flambe
    "etincelles": {"boucle": False, "cles": [
        (10, _p(torse={"r": (-8, 0, 0)}, tete={"r": (-30, 0, 0)}, chem_g={"r": (-20, 0, -10), "s": 1.15},
                chem_d={"r": (-20, 0, 10), "s": 1.15}, coeur={"s": 1.25}, bras_g={"r": (-20, 0, 40)}, bras_d={"r": (-20, 0, -40)})),
        (6, _p(torse={"r": (-12, 0, 0)}, chem_g={"r": (-24, 0, -12), "s": 1.25}, chem_d={"r": (-24, 0, 12), "s": 1.25},
               coeur={"s": 1.3}, bras_g={"r": (-24, 0, 44)}, bras_d={"r": (-24, 0, -44)})),
        (12, {})]},
    # forgerons de fer : il frappe le marteau sur sa paume-tenaille, trois coups
    "forger": {"boucle": False, "cles": sum([[
        (6, _p(bras_d={"r": (-120, 0, -10)}, avbras_d={"r": (-40, 0, 0)}, bras_g={"r": (-60, 0, 30)}, avbras_g={"r": (-70, 0, 0)})),
        (3, _p(bras_d={"r": (-55, 0, -25)}, avbras_d={"r": (-50, 0, 0)}, bras_g={"r": (-60, 0, 30)}, avbras_g={"r": (-70, 0, 0)}))]
        for _ in range(3)], []) + [(10, {})]},
    # refroidi : le cœur noircit, il tombe à genoux, la tête basse (fenêtre pour frapper)
    "refroidi": {"boucle": False, "cles": [
        (10, _p(torse={"r": (34, 0, 0)}, tete={"r": (20, 0, 0)}, coeur={"s": 0.8}, bassin={"t": (0, -26, 6)},
                cuisse_g={"r": (-80, 0, 0)}, cuisse_d={"r": (-80, 0, 0)}, tibia_g={"r": (80, 0, 0)}, tibia_d={"r": (80, 0, 0)},
                bras_g={"r": (10, 0, 12)}, bras_d={"r": (10, 0, -12)}, avbras_g={"r": (-30, 0, 0)}, avbras_d={"r": (-30, 0, 0)}))]},
    # rugissement (phase) : il se dresse de toute sa hauteur, bras ouverts
    "rugit": {"boucle": False, "cles": [
        (10, _p(torse={"r": (-14, 0, 0)}, tete={"r": (-30, 0, 0)}, bras_g={"r": (-40, 0, 70)}, bras_d={"r": (-40, 0, -70)},
                coeur={"s": 1.35}, chem_g={"s": 1.2}, chem_d={"s": 1.2})),
        (24, _p(torse={"r": (-16, 0, 0)}, tete={"r": (-34, 0, 0)}, bras_g={"r": (-44, 0, 76)}, bras_d={"r": (-44, 0, -76)},
                coeur={"s": 1.4}, chem_g={"s": 1.25}, chem_d={"s": 1.25}, bassin={"t": (0, 4, 0)})),
        (12, {})]},
}
