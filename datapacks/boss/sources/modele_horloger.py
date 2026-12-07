"""L'Horloger fou (07/12/2026) : grand automate de 8 blocs, tête en cadran d'horloge, redingote, jambes-échasses.

Apparaît la nuit près des villages, annoncé par un tic-tac. Il pose trois pendules autour de lui : tant qu'une seule
balance encore, il remonte le temps (il récupère ses PV). On casse les trois pendules, son cadran s'arrête 12 s.
Rouages dans le dos, clé de remontage géante à droite, balancier à gauche, porte de coucou dans la poitrine.
Unités : pixels (16 px = 1 bloc).
"""
import math
from rig import Rig
from squelettes import humanoide

LAITON = ("metal", {"pal": ["#b08a3a", "#c49c48", "#9a7630", "#d8b45c"], "rivet": "#f0d890", "liseré": "#6e5220"})
LAITON_L = ("metal", {"pal": ["#d8b45c", "#e8c870", "#c49c48", "#f0d890"], "rivet": "#fff0b0", "liseré": "#9a7630"})
REDINGOTE = ("tissu", {"c": "#3b1f2a", "bruit": 12, "ourlet": "#b08a3a"})
GILET = ("tissu", {"c": "#6e2a1e", "bruit": 10})
IVOIRE = ("uni", {"c": "#efe4c6", "bruit": 10})
NOIR = ("uni", {"c": "#16120e", "bruit": 6})
FER = ("metal", {"pal": ["#3c3e44", "#4a4c53", "#2f3136", "#55585f"], "rivet": "#b08a3a", "liseré": "#1e1f22"})


def _rouage(R, parent, p, rayon, ep, nom, r=(0, 0, 0)):
    """Roue dentée dans le plan XY (tourne autour de Z) : moyeu + 2 barres croisées + 8 dents."""
    g = R.art(parent, p, r, nom=nom)
    R.boite(g, (0, 0, 0), (rayon * 1.3, rayon * 1.3, ep), *LAITON)
    R.boite(g, (0, 0, 0), (rayon * 2, rayon * .5, ep - .4), *LAITON, r=(0, 0, 0))
    R.boite(g, (0, 0, 0), (rayon * .5, rayon * 2, ep - .4), *LAITON)
    for k in range(8):
        a = math.radians(k * 45)
        R.boite(g, (rayon * math.sin(a), rayon * math.cos(a), 0), (3, 4, ep), *LAITON_L, r=(0, 0, -k * 45))
    R.boite(g, (0, 0, ep / 2 + .3), (3, 3, .6), *FER)
    return g


def horloger():
    R = Rig("horloger", racine=(0, 0, 0))
    P = {"torse": REDINGOTE, "tete": IVOIRE, "bras": REDINGOTE, "avbras": REDINGOTE, "jambe": FER, "tibia": LAITON}
    B = humanoide(R, 30, 34, (26, 36, 14), 32, 30, (6, 6, 6), P, ecart=6, larg_j=6, larg_b=7)
    T, H = B["torse"], B["tete"]

    # --- tête : grand cadran posé sur le cou
    R.boite(H, (0, 2, 0), (5, 6, 5), *FER)                                         # cou
    cad = R.art(H, (0, 18, 0), nom="cadran")
    R.boite(cad, (0, 0, 0), (30, 30, 8), *LAITON)
    R.boite(cad, (0, 0, 4.2), (26, 26, .4), *IVOIRE)
    for k in range(12):
        a = math.radians(k * 30)
        R.boite(cad, (10.5 * math.sin(a), 10.5 * math.cos(a), 4.6), (1.4, 2.8 if k % 3 else 4, .4), *NOIR, r=(0, 0, -k * 30))
    for x in (-5, 5):                                                              # yeux rouges derrière le verre
        R.boite(cad, (x, 4, 4.5), (3, 2, .3), "uni", {"c": "#ff3a2a", "lueur": True})
    ah = R.art(cad, (0, 0, 5), nom="aiguille_h")
    R.boite(ah, (0, 4, 0), (1.6, 8, .4), *NOIR)
    am = R.art(cad, (0, 0, 5.4), nom="aiguille_m")
    R.boite(am, (0, 5.5, 0), (1, 11, .4), *NOIR)
    R.boite(cad, (0, 0, 5.8), (2, 2, .4), *LAITON_L)
    chap = R.art(cad, (0, 15, 0), (0, 0, -8), nom="chapeau")                       # haut-de-forme de travers
    R.boite(chap, (0, 1, 0), (24, 2, 14), *NOIR)
    R.boite(chap, (0, 10, 0), (16, 16, 10), *NOIR)
    R.boite(chap, (0, 4, 0), (16.4, 3, 10.4), *LAITON)
    R.boite(chap, (5, 12, 5.4), (5, 5, .4), *LAITON_L)                             # petit engrenage sur le ruban

    # --- buste : gilet, boutons, porte de coucou
    R.boite(T, (0, 20, 7.2), (14, 30, .6), *GILET)
    for y in (10, 16, 22, 28):
        R.boite(T, (0, y, 7.7), (2, 2, .4), *LAITON_L)
    R.boite(T, (0, 36, 0), (30, 4, 16), *LAITON)                                   # col de laiton
    porte = R.art(T, (-5, 22, 7.6), nom="porte")                                   # charnière à gauche
    R.boite(porte, (5, 0, .3), (10, 10, .6), *LAITON_L)
    coucou = R.art(T, (0, 22, 4), nom="coucou")
    R.boite(coucou, (0, 0, 0), (6, 6, 8), "uni", {"c": "#d8d0b8", "bruit": 10})
    R.boite(coucou, (0, 0, 5), (2, 2, 3), "uni", {"c": "#e8a030", "bruit": 10})
    basq = R.art(B["bassin"], (0, 2, -7), nom="basques")                           # pans de la redingote
    R.boite(basq, (0, -22, 0), (26, 44, 2), *REDINGOTE)
    for s in (-1, 1):
        R.boite(basq, (s * 12, -20, 5), (3, 40, 8), *REDINGOTE)

    # --- dos : trois rouages qui tournent
    for i, (p, r_) in enumerate((((-6, 26, -9), 10), ((8, 14, -10), 7), ((4, 34, -11), 6))):
        _rouage(R, T, p, r_, 3, f"rouage{i}")

    # --- bras mécaniques secondaires (dans le dos, minces)
    for s, c in ((-1, "g"), (1, "d")):
        bm = R.art(T, (s * 10, 30, -8), (-30, 0, s * 40), nom="bm_" + c)
        R.boite(bm, (0, -12, 0), (3, 24, 3), *LAITON)
        pi = R.art(bm, (0, -24, 0), (-60, 0, 0), nom="pince_" + c)
        R.boite(pi, (0, -8, 0), (2.4, 16, 2.4), *LAITON)
        R.boite(pi, (0, -17, 0), (6, 3, 3), *LAITON_L)

    # --- main droite : clé de remontage géante (le long de +Z dans le repère de l'avant-bras)
    cle = R.art(B["avbras_d"], (0, -30, 0), nom="cle")
    R.boite(cle, (0, 0, 14), (4, 4, 52), *LAITON)
    R.boite(cle, (0, 0, -14), (22, 6, 4), *LAITON_L)                               # anneau (poignée en T)
    for s in (-1, 1):
        R.boite(cle, (s * 10, 0, -10), (4, 6, 8), *LAITON_L)
    R.boite(cle, (0, 0, 40), (10, 10, 4), *LAITON)
    R.boite(cle, (0, 4, 42), (4, 6, 4), *LAITON_L)
    # --- main gauche : balancier (tige + disque doré)
    bal = R.art(B["avbras_g"], (0, -30, 0), nom="balancier")
    R.boite(bal, (0, -22, 0), (2, 44, 2), *LAITON)
    R.boite(bal, (0, -48, 0), (18, 18, 3), *LAITON_L)
    R.boite(bal, (0, -48, 1.8), (10, 10, .4), "uni", {"c": "#ffe9a0", "lueur": True})

    # --- échasses : pieds pointus
    for c in ("g", "d"):
        R.boite(B["tibia_" + c], (0, -32, 3), (7, 4, 12), *NOIR)
        R.boite(B["cuisse_" + c], (0, -2, 0), (8, 4, 8), *LAITON)                  # rotule
    return R


# ------------------------------------------------------------------------------------------ animations
ROUAGES = lambda a: {"rouage0": {"r": (0, 0, a)}, "rouage1": {"r": (0, 0, -a * 1.4)}, "rouage2": {"r": (0, 0, a * 1.7)}}
TENUE = {"bras_d": {"r": (-20, 0, -6)}, "avbras_d": {"r": (-40, 0, 0)}, "bras_g": {"r": (-6, 0, 8)}, "avbras_g": {"r": (-10, 0, 0)},
         "torse": {"r": (8, 0, 0)}, "cadran": {"r": (0, 0, 8)}}


def _p(a=0, **extra):
    p = {k: dict(v) for k, v in TENUE.items()}
    p.update(ROUAGES(a))
    p.update(extra)
    return p


HORLOGER_ANIM = {
    # le tic-tac : la grande aiguille avance par à-coups, le cadran penche d'un côté puis de l'autre
    "repos": {"boucle": True, "cles": [
        (1, _p(0, aiguille_m={"r": (0, 0, 0)}, aiguille_h={"r": (0, 0, -60)}, balancier={"r": (0, 0, 14)})),
        (10, _p(22.5, aiguille_m={"r": (0, 0, -30)}, aiguille_h={"r": (0, 0, -62)}, cadran={"r": (0, 0, -6)}, balancier={"r": (0, 0, -14)})),
        (10, _p(45, aiguille_m={"r": (0, 0, -60)}, aiguille_h={"r": (0, 0, -64)}, cadran={"r": (0, 0, 8)}, balancier={"r": (0, 0, 14)}))]},
    # marche saccadée sur échasses
    "marche": {"boucle": True, "cles": [
        (1, _p(0, cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (20, 0, 0)}, tibia_d={"r": (30, 0, 0)}, torse={"r": (10, 6, 0)})),
        (4, _p(11, cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (20, 0, 0)}, tibia_d={"r": (30, 0, 0)}, torse={"r": (10, 6, 0)}, bassin={"t": (0, 2, 0)})),
        (6, _p(22, cuisse_g={"r": (20, 0, 0)}, cuisse_d={"r": (-30, 0, 0)}, tibia_g={"r": (30, 0, 0)}, torse={"r": (10, -6, 0)}, cadran={"r": (0, 0, -10)})),
        (4, _p(33, cuisse_g={"r": (20, 0, 0)}, cuisse_d={"r": (-30, 0, 0)}, tibia_g={"r": (30, 0, 0)}, torse={"r": (10, -6, 0)}, bassin={"t": (0, 2, 0)})),
        (6, _p(45, cuisse_g={"r": (-30, 0, 0)}, cuisse_d={"r": (20, 0, 0)}, tibia_d={"r": (30, 0, 0)}, torse={"r": (10, 6, 0)}))]},
    # ralenti : il plante sa clé dans sa poitrine et la tourne, tout le monde ralentit autour
    "ralenti": {"boucle": False, "cles": [
        (10, _p(0, bras_d={"r": (-70, 40, 0)}, avbras_d={"r": (-80, 0, 0)}, cle={"r": (0, 180, 0)}, tete={"r": (14, 0, 0)})),
        (12, _p(0, bras_d={"r": (-70, 40, 0)}, avbras_d={"r": (-80, 0, 0)}, cle={"r": (0, 180, 180)}, tete={"r": (14, 0, 0)})),
        (12, _p(0, bras_d={"r": (-70, 40, 0)}, avbras_d={"r": (-80, 0, 0)}, cle={"r": (0, 180, 360)}, tete={"r": (14, 0, 0)})),
        (10, _p(0))]},
    # retour en arrière : les aiguilles tournent à l'envers à toute vitesse, il se cambre
    "retour": {"boucle": False, "cles": [
        (6, _p(0, aiguille_m={"r": (0, 0, 180)}, aiguille_h={"r": (0, 0, 60)}, torse={"r": (-14, 0, 0)}, cadran={"r": (-10, 0, 0)},
               bras_g={"r": (-40, 0, 60)}, bras_d={"r": (-40, 0, -60)})),
        (6, _p(-45, aiguille_m={"r": (0, 0, 360)}, aiguille_h={"r": (0, 0, 120)}, torse={"r": (-18, 0, 0)}, cadran={"r": (-14, 0, 0)},
               bras_g={"r": (-50, 0, 70)}, bras_d={"r": (-50, 0, -70)})),
        (6, _p(-90, aiguille_m={"r": (0, 0, 540)}, aiguille_h={"r": (0, 0, 180)}, torse={"r": (-18, 0, 0)}, cadran={"r": (-14, 0, 0)},
               bras_g={"r": (-50, 0, 70)}, bras_d={"r": (-50, 0, -70)})),
        (10, _p(-90, aiguille_m={"r": (0, 0, 720)}, aiguille_h={"r": (0, 0, 240)}))]},
    # coucou : la porte de la poitrine s'ouvre, l'oiseau-mécanique jaillit (il lâche des coucous explosifs)
    "coucou": {"boucle": False, "cles": [
        (6, _p(0, porte={"r": (0, -110, 0)})),
        (4, _p(0, porte={"r": (0, -110, 0)}, coucou={"t": (0, 0, 10)}, cadran={"r": (-10, 0, 0)})),
        (4, _p(0, porte={"r": (0, -110, 0)}, coucou={"t": (0, 0, 4)})),
        (4, _p(0, porte={"r": (0, -110, 0)}, coucou={"t": (0, 0, 10)}, cadran={"r": (-10, 0, 0)})),
        (8, _p(0, porte={"r": (0, 0, 0)}))]},
    # balancier : grand coup circulaire du pendule
    "balancier": {"boucle": False, "cles": [
        (10, _p(0, bras_g={"r": (-90, 0, 70)}, avbras_g={"r": (0, 0, 0)}, torse={"r": (8, 30, 0)}, balancier={"r": (0, 0, 40)})),
        (6, _p(0, bras_g={"r": (-90, 0, -40)}, avbras_g={"r": (0, 0, 0)}, torse={"r": (8, -40, 0)}, balancier={"r": (0, 0, -70)})),
        (10, _p(0, bras_g={"r": (-80, 0, -40)}, torse={"r": (8, -40, 0)}, balancier={"r": (0, 0, -40)})),
        (10, _p(0))]},
    # arrêté : les trois pendules sont cassées, le cadran se fige, il s'affaisse comme un automate sans ressort
    "arrete": {"boucle": False, "cles": [
        (12, _p(0, torse={"r": (40, 0, 0)}, cadran={"r": (30, 0, -24)}, bras_g={"r": (20, 0, 4)}, bras_d={"r": (20, 0, -4)},
                avbras_d={"r": (0, 0, 0)}, avbras_g={"r": (0, 0, 0)}, bassin={"t": (0, -20, 0)}, cuisse_g={"r": (-60, 0, 0)},
                cuisse_d={"r": (-60, 0, 0)}, tibia_g={"r": (70, 0, 0)}, tibia_d={"r": (70, 0, 0)}, bm_g={"r": (40, 0, 0)},
                bm_d={"r": (40, 0, 0)}, chapeau={"r": (0, 0, -30), "t": (-4, -2, 0)}))]},
    "rugit": {"boucle": False, "cles": [
        (8, _p(0, bras_g={"r": (-150, 0, 30)}, bras_d={"r": (-150, 0, -30)}, cadran={"r": (-20, 0, 0), "s": 1.2},
               bm_g={"r": (-80, 0, 0)}, bm_d={"r": (-80, 0, 0)}, porte={"r": (0, -110, 0)}, coucou={"t": (0, 0, 10)})),
        (24, _p(90, bras_g={"r": (-156, 0, 34)}, bras_d={"r": (-156, 0, -34)}, cadran={"r": (-22, 0, 0), "s": 1.25},
                aiguille_m={"r": (0, 0, -720)}, bm_g={"r": (-84, 0, 0)}, bm_d={"r": (-84, 0, 0)}, porte={"r": (0, -110, 0)},
                coucou={"t": (0, 0, 10)})),
        (10, _p(90))]},
}
