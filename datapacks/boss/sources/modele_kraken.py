"""Le Kraken des Abysses (07/12/2026) : seiche géante de 7 blocs de haut hors de l'eau, 8 tentacules + 2 bras de chasse.

Apparaît en océan profond, près d'un joueur en bateau ou à la nage. Le manteau reste sous la surface et seuls les
tentacules attaquent : il faut en trancher 4 (chacun a ses PV). Le manteau émerge alors, sonné, 10 s.
Repère : y = 0 à la surface de l'eau. Unités : pixels (16 px = 1 bloc).
"""
import math
from rig import Rig

CHAIR = ("peau", {"c": "#6a2c4e", "bruit": 16, "veines": .5, "cv": "#3e1430"})
CHAIR_C = ("peau", {"c": "#8a3a5e", "bruit": 14, "veines": .2, "cv": "#4e1a3a"})
VENTOUSE = ("uni", {"c": "#e7a9bc", "bruit": 14})
BEC = ("uni", {"c": "#1c1418", "bruit": 6})
OEIL = ("uni", {"c": "#ffd23a", "bruit": 16, "lueur": True})
BIOLUM = ("uni", {"c": "#4ef0e0", "bruit": 20, "lueur": True})

N_T = 8           # tentacules courts (en couronne)
SEG = ((30, 15), (28, 12), (26, 9), (24, 6))           # longueur, largeur
SEG_B = ((32, 13), (30, 11), (30, 9), (28, 8), (26, 6), (22, 9))   # bras de chasse (massue au bout)


def _chaine(R, parent, segs, nom):
    """Tentacule le long de +Z (vers l'extérieur), ventouses dessous. Renvoie les os."""
    out = []
    o = parent
    for i, (l, w) in enumerate(segs):
        os_ = R.art(o, (0, 0, 0) if i == 0 else (0, 0, segs[i - 1][0]), nom=f"{nom}_{i}")
        R.boite(os_, (0, 0, l / 2), (w, w, l + 1), *(CHAIR if i % 2 == 0 else CHAIR_C))
        R.boite(os_, (0, -w / 2 - .3, l / 2), (w * .6, .6, l * .85), *VENTOUSE)
        if i in (1, 3):
            R.boite(os_, (0, w / 2 + .3, l / 2), (2, .6, l * .5), *BIOLUM)
        out.append(os_)
        o = os_
    return out


def kraken():
    R = Rig("kraken", racine=(0, 0, 0))
    M = R.art(None, (0, 6, -10), nom="manteau")
    # tête-manteau : bloc des yeux puis cône vers le haut, penché vers l'arrière
    R.boite(M, (0, 22, 0), (58, 44, 52), *CHAIR)
    sommet = R.art(M, (0, 44, -4), (-16, 0, 0), nom="sommet")
    for y, l, p in ((14, 50, 44), (38, 40, 36), (58, 30, 28), (74, 20, 20), (86, 10, 12)):
        R.boite(sommet, (0, y, 0), (l, 24 if y < 70 else 14, p), *CHAIR if y % 2 == 0 else CHAIR_C)
    for s in (-1, 1):                                                     # nageoires
        R.boite(sommet, (s * 24, 60, 0), (18, 30, 3), *CHAIR_C, r=(0, s * 20, s * -30))
    for k in range(7):                                                    # taches bioluminescentes
        R.boite(sommet, ((k - 3) * 6, 20 + (k % 3) * 18, 18.6 - (k % 3) * 4), (3, 3, .6), *BIOLUM)
    # yeux énormes, pupille fendue
    for s, nom in ((-1, "oeil_g"), (1, "oeil_d")):
        e = R.art(M, (s * 20, 26, 26), (0, s * 20, 0), nom=nom)
        R.boite(e, (0, 0, 0), (16, 16, 2), *OEIL)
        R.boite(e, (0, 0, 1.2), (3, 13, .6), "uni", {"c": "#100808", "bruit": 4})
        R.boite(e, (0, 9, 0), (20, 4, 4), *CHAIR_C)                       # arcade
    # bec sous la tête
    bec = R.art(M, (0, 2, 18), nom="bec")
    R.boite(bec, (0, -4, 4), (14, 8, 10), *BEC)
    R.boite(bec, (0, -8, 9), (6, 4, 4), "uni", {"c": "#3a2a2a", "bruit": 6})

    # couronne de tentacules autour du bec
    for i in range(N_T):
        a = i * 360 / N_T + 22.5
        rad = math.radians(a)
        base = R.art(M, (26 * math.sin(rad), 0, 22 * math.cos(rad)), (8, a, 0), nom=f"t{i}")
        _chaine(R, base, SEG, f"t{i}")
    # bras de chasse, à l'avant
    for s, nom in ((-1, "bg"), (1, "bd")):
        base = R.art(M, (s * 12, 4, 24), (-30, s * 18, 0), nom=nom)
        os_ = _chaine(R, base, SEG_B, nom)
        R.boite(os_[-1], (0, 0, 14), (14, 12, 18), *CHAIR_C)              # massue
        R.boite(os_[-1], (0, -6.4, 14), (10, .6, 14), *VENTOUSE)
    return R


# ------------------------------------------------------------------------------------------ animations
def _vague(phase, amp=10, lev=8, mul=1.0):
    """Pose des 8 tentacules : ondulation en vague qui tourne autour du manteau."""
    p = {}
    for i in range(N_T):
        ph = phase + i * 0.8
        p[f"t{i}_0"] = {"r": (lev + amp * math.sin(ph) * mul, 0, 0)}
        for k in range(1, 4):
            p[f"t{i}_{k}"] = {"r": (-12 - amp * math.sin(ph + k * .9) * mul, 6 * math.cos(ph + k), 0)}
    return p


def _bras(rx, courbe, ry=0):
    p = {}
    for nom in ("bg", "bd"):
        p[nom + "_0"] = {"r": (rx, ry if nom == "bd" else -ry, 0)}
        for k in range(1, 6):
            p[f"{nom}_{k}"] = {"r": (courbe, 0, 0)}
    return p


def _m(*poses, **extra):
    out = {}
    for q in poses:
        out.update(q)
    out.update(extra)
    return out


KRAKEN_ANIM = {
    "repos": {"boucle": True, "cles": [
        (16, _m(_vague(0), _bras(0, -10), manteau={"t": (0, 0, 0)}, sommet={"r": (-2, 0, 0)})),
        (16, _m(_vague(2.1), _bras(-6, -14), manteau={"t": (0, -3, 0)}, sommet={"r": (2, 0, 0)})),
        (16, _m(_vague(4.2), _bras(0, -8), manteau={"t": (0, 1, 0)}, sommet={"r": (-1, 0, 0)}))]},
    # étreinte : un bras de chasse jaillit, attrape, puis se replie en spirale
    "etreinte": {"boucle": False, "cles": [
        (8, _m(_vague(0, 6), {"bd_0": {"r": (-50, 10, 0)}}, {f"bd_{k}": {"r": (8, 0, 0)} for k in range(1, 6)},
               sommet={"r": (-6, 0, 0)})),
        (5, _m(_vague(0, 6), {"bd_0": {"r": (-10, 0, 0)}}, {f"bd_{k}": {"r": (2, 0, 0)} for k in range(1, 6)})),
        (12, _m(_vague(1, 6), {"bd_0": {"r": (-40, 30, 0)}}, {f"bd_{k}": {"r": (-48, 0, 10)} for k in range(1, 6)})),
        (10, {})]},
    # nuage d'encre : le manteau se contracte et se gonfle, tentacules relevés
    "encre": {"boucle": False, "cles": [
        (10, _m(_vague(0, 4, -30), _bras(-40, -20), manteau={"s": 1.12, "t": (0, 6, 0)}, sommet={"r": (-10, 0, 0)})),
        (5, _m(_vague(0, 4, 10), _bras(10, 0), manteau={"s": 0.9, "t": (0, -4, 0)}, sommet={"r": (6, 0, 0)}, bec={"t": (0, -2, 2)})),
        (12, {})]},
    # tourbillon : tout le corps tourne, les tentacules balaient à plat
    "tourbillon": {"boucle": False, "cles": [
        (12, _m(_vague(0, 2, 20, .2), _bras(10, 0, 40), manteau={"r": (0, 120, 0), "t": (0, -8, 0)})),
        (12, _m(_vague(1, 2, 20, .2), _bras(10, 0, 40), manteau={"r": (0, 240, 0), "t": (0, -8, 0)})),
        (12, _m(_vague(2, 2, 20, .2), _bras(10, 0, 40), manteau={"r": (0, 360, 0), "t": (0, -8, 0)})),
        (1, _m(manteau={"r": (0, 0, 0)}))]},
    # coup de fouet : les deux bras se dressent très haut et s'abattent
    "fouet": {"boucle": False, "cles": [
        (12, _m(_vague(0, 6), _bras(-80, 6), sommet={"r": (-12, 0, 0)}, manteau={"t": (0, 8, 0)})),
        (4, _m(_vague(0, 6, 20), _bras(30, 2), sommet={"r": (10, 0, 0)}, manteau={"t": (0, -4, 6)})),
        (14, _m(_vague(1, 6, 20), _bras(30, 2), manteau={"t": (0, -4, 6)})),
        (10, {})]},
    # sonné : quatre tentacules tranchés, le manteau émerge et s'affaisse sur l'eau (fenêtre de 10 s)
    "sonne": {"boucle": False, "cles": [
        (14, _m(_vague(0, 2, 30, .3), _bras(30, 4), {f"t{i}_0": {"s": 0.001} for i in (0, 2, 5, 7)},
                manteau={"t": (0, 18, 10)}, sommet={"r": (34, 0, 0)}, oeil_g={"s": 0.7}, oeil_d={"s": 0.7}))]},
    "rugit": {"boucle": False, "cles": [
        (10, _m(_vague(0, 4, -50, .3), _bras(-100, 10), manteau={"t": (0, 14, 0)}, sommet={"r": (-16, 0, 0)},
                bec={"t": (0, -3, 3)})),
        (24, _m(_vague(1, 4, -55, .3), _bras(-110, 12), manteau={"t": (0, 16, 0)}, sommet={"r": (-18, 0, 0)},
                bec={"t": (0, -3, 3)}, oeil_g={"s": 1.2}, oeil_d={"s": 1.2})),
        (12, {})]},
}
