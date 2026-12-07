"""Le Pharaon maudit (07/12/2026) : momie royale de 8 blocs qui flotte, masque d'or, coiffe némès rayée or et lapis.

Apparaît la nuit dans le désert, souvent près d'une pyramide. Ses bandelettes le protègent : il faut l'enflammer
(flèches enflammées, Aura de feu, briquet) pour qu'elles brûlent ; tant qu'il brûle (8 s), il prend les coups.
Crosse et fléau croisés sur la poitrine, bandelettes qui traînent. Unités : pixels (16 px = 1 bloc).
"""
import random
from rig import Rig
from squelettes import humanoide

BANDE = ("tissu", {"c": "#c4b08a", "bruit": 16, "ourlet": "#8a7656"})
BANDE_S = ("tissu", {"c": "#9c8a66", "bruit": 16})
OR = ("metal", {"pal": ["#d8a82a", "#e8bc3a", "#c4941e", "#f4d060"], "rivet": "#fff0a0", "liseré": "#8a6410"})
LAPIS = ("uni", {"c": "#1f3a9a", "bruit": 14})
TURQ = ("uni", {"c": "#2ab0a0", "bruit": 12})
NOIR = ("uni", {"c": "#120e0a", "bruit": 6})


def _rayures(R, os_, centre, taille, axe, n):
    """Bandes alternées or / lapis le long d'un axe (0 = x, 1 = y)."""
    cx, cy, cz = centre
    for k in range(n):
        t = list(taille)
        t[axe] = taille[axe] / n
        c = [cx, cy, cz]
        c[axe] = centre[axe] - taille[axe] / 2 + t[axe] * (k + .5)
        R.boite(os_, tuple(c), tuple(t), *(OR if k % 2 == 0 else LAPIS))


def pharaon():
    R = Rig("pharaon", racine=(0, 0, 0))
    P = {"torse": BANDE, "tete": OR, "bras": BANDE, "avbras": BANDE_S, "jambe": BANDE, "tibia": BANDE_S}
    B = humanoide(R, 34, 34, (30, 40, 18), 34, 32, (20, 22, 20), P, ecart=7, larg_j=11, larg_b=9)
    T, H = B["torse"], B["tete"]

    # --- masque d'or, yeux verts, barbe postiche, uraeus
    R.boite(H, (0, 11, 10.3), (16, 18, .6), *OR)
    for x in (-4, 4):
        R.boite(H, (x, 13, 10.8), (4, 2, .4), "uni", {"c": "#4dff8a", "lueur": True})
        R.boite(H, (x, 15.2, 10.8), (5, 1, .4), *NOIR)
    barbe = R.art(H, (0, 1, 8), nom="barbe")
    R.boite(barbe, (0, -5, 0), (4, 12, 4), *LAPIS)
    for y in (-2, -6, -10):
        R.boite(barbe, (0, y, 0), (4.4, 1, 4.4), *OR)
    R.boite(H, (0, 24, 10), (3, 6, 3), *OR)                                          # cobra
    R.boite(H, (0, 27, 11.5), (4, 3, 3), *TURQ)
    # --- némès : coiffe rayée, pans devant les épaules, queue dans le dos
    nemes = R.art(H, (0, 0, 0), nom="nemes")
    R.boite(nemes, (0, 22, -1), (24, 4, 22), *OR)
    _rayures(R, nemes, (0, 14, -4), (26, 16, 18), 1, 5)
    for s in (-1, 1):
        _rayures(R, nemes, (s * 13, 2, 4), (6, 22, 10), 1, 6)
    _rayures(R, nemes, (0, 0, -12), (18, 22, 4), 1, 6)

    # --- collier ousekh en gradins, pagne d'or
    for k, (l, col) in enumerate(((36, OR), (34, TURQ), (32, LAPIS), (28, OR))):
        R.boite(T, (0, 39 - k * 3, 1), (l, 3, 20), *col)
    pagne = R.art(B["bassin"], (0, 0, 0), nom="pagne")
    R.boite(pagne, (0, -4, 0), (32, 8, 20), *OR)
    _rayures(R, pagne, (0, -18, 10.3), (12, 22, .6), 1, 6)
    R.boite(pagne, (0, 2, 0), (33, 4, 21), *LAPIS)

    # --- bandelettes défaites qui pendent (os à part, elles ondulent)
    r = random.Random(4)
    for i, (os_, y, x) in enumerate(((B["bassin"], -2, 12), (B["bassin"], -4, -13), (T, 6, 10), (B["tibia_g"], -10, 5),
                                     (B["bras_d"], -12, 4))):
        b = R.art(os_, (x, y, 0), (0, 0, r.choice((-20, 20))), nom=f"bande{i}")
        R.boite(b, (0, -12, 0), (3, 24, .8), *BANDE)
        b2 = R.art(b, (0, -24, 0), nom=f"bande{i}b")
        R.boite(b2, (0, -9, 0), (2.6, 18, .8), *BANDE_S)

    # --- crosse (main droite) et fléau (main gauche), dans le repère de l'avant-bras
    cr = R.art(B["avbras_d"], (0, -32, 0), nom="crosse")
    _rayures(R, cr, (0, 0, 10), (3, 3, 44), 1, 1)
    for k in range(7):
        R.boite(cr, (0, 0, -10 + k * 6), (3.4, 3.4, 3), *(OR if k % 2 else LAPIS))
    R.boite(cr, (0, 5, 32), (3, 10, 3), *OR)
    R.boite(cr, (0, 9, 28), (3, 3, 8), *OR)
    fl = R.art(B["avbras_g"], (0, -32, 0), nom="fleau")
    for k in range(5):
        R.boite(fl, (0, 0, -6 + k * 6), (3.4, 3.4, 6), *(OR if k % 2 else LAPIS))
    for x in (-3, 0, 3):
        f = R.art(fl, (x, 0, 22), (40, 0, x * 4), nom=None)
        for k in range(4):
            R.boite(f, (0, 0, 3 + k * 4), (2.4, 2.4, 3.4), *(LAPIS if k % 2 else OR))
    # --- scarabée d'or sur la poitrine (lueur verte)
    R.boite(T, (0, 22, 9.4), (8, 8, .8), *OR)
    R.boite(T, (0, 22, 9.9), (4, 4, .4), "uni", {"c": "#4dff8a", "lueur": True})
    return R


# bras croisés sur la poitrine (pose du sarcophage), il flotte un peu au-dessus du sol
CROISE = {"bras_d": {"r": (-14, 0, -4)}, "avbras_d": {"r": (-104, -62, 0)}, "bras_g": {"r": (-14, 0, 4)}, "avbras_g": {"r": (-104, 62, 0)},
          "crosse": {"r": (14, 10, 0)}, "fleau": {"r": (14, -10, 0)}, "cuisse_g": {"r": (6, 0, 0)}, "cuisse_d": {"r": (10, 0, 0)},
          "tibia_g": {"r": (10, 0, 0)}, "tibia_d": {"r": (12, 0, 0)}}
BANDES = lambda a: {f"bande{i}": {"r": (a * (1 if i % 2 else -1), 0, a * .6)} for i in range(5)}
BANDES.__doc__ = "ondulation des bandelettes"


LIBRE = {"bras_d": {"r": (-20, 0, -10)}, "avbras_d": {"r": (-30, 0, 0)}, "bras_g": {"r": (-20, 0, 10)}, "avbras_g": {"r": (-30, 0, 0)}}


def _p(a=0, croise=True, **extra):
    src = CROISE if croise is True else LIBRE if croise == "libre" else {}
    p = {k: dict(v) for k, v in src.items()}
    p.update(BANDES(a))
    p.update({f"bande{i}b": {"r": (a * .8, 0, 0)} for i in range(5)})
    p.setdefault("bassin", {"t": (0, 10, 0)})
    p.update(extra)
    return p


PHARAON_ANIM = {
    "repos": {"boucle": True, "cles": [
        (24, _p(10, bassin={"t": (0, 10, 0)})),
        (24, _p(-10, bassin={"t": (0, 15, 0)}, tete={"r": (-4, 0, 0)}))]},
    "marche": {"boucle": True, "cles": [
        (16, _p(20, torse={"r": (10, 0, 0)}, cuisse_g={"r": (20, 0, 0)}, cuisse_d={"r": (24, 0, 0)}, bassin={"t": (0, 12, 0)})),
        (16, _p(-10, torse={"r": (10, 0, 0)}, cuisse_g={"r": (20, 0, 0)}, cuisse_d={"r": (24, 0, 0)}, bassin={"t": (0, 16, 0)}))]},
    # tempête de sable : il ouvre les bras en croix et tourne sur lui-même
    "tempete": {"boucle": False, "cles": [
        (10, _p(20, False, bras_g={"r": (-90, 0, 80)}, bras_d={"r": (-90, 0, -80)}, tete={"r": (-20, 0, 0)}, bassin={"t": (0, 18, 0)})),
        (12, _p(-20, False, bras_g={"r": (-90, 0, 80)}, bras_d={"r": (-90, 0, -80)}, torse={"r": (0, 180, 0)}, bassin={"t": (0, 22, 0)})),
        (12, _p(20, False, bras_g={"r": (-90, 0, 80)}, bras_d={"r": (-90, 0, -80)}, torse={"r": (0, 360, 0)}, bassin={"t": (0, 22, 0)})),
        (1, _p(0))]},
    # nuée de scarabées : il lève le fléau au ciel
    "scarabees": {"boucle": False, "cles": [
        (10, _p(10, 'libre', bras_g={"r": (-170, 0, 10)}, avbras_g={"r": (-10, 0, 0)}, fleau={"r": (-40, 0, 0)}, tete={"r": (-24, 0, 0)})),
        (18, _p(-10, 'libre', bras_g={"r": (-176, 0, 14)}, avbras_g={"r": (-6, 0, 0)}, fleau={"r": (-30, 0, 0)}, tete={"r": (-28, 0, 0)})),
        (10, _p(0))]},
    # malédiction : crosse tendue vers un joueur, il se penche, les yeux flambent
    "malediction": {"boucle": False, "cles": [
        (8, _p(10, 'libre', bras_d={"r": (-90, -10, 0)}, avbras_d={"r": (0, 0, 0)}, crosse={"r": (90, 0, 0)}, torse={"r": (16, 20, 0)},
               tete={"r": (10, -10, 0)})),
        (20, _p(-10, 'libre', bras_d={"r": (-96, -10, 0)}, avbras_d={"r": (0, 0, 0)}, crosse={"r": (90, 0, 0)}, torse={"r": (20, 22, 0)},
                tete={"r": (12, -10, 0)}, bassin={"t": (0, 14, 6)})),
        (10, _p(0))]},
    # sables mouvants : il plaque les deux mains vers le sol et descend
    "sables": {"boucle": False, "cles": [
        (10, _p(10, False, bras_g={"r": (-40, 0, 50)}, bras_d={"r": (-40, 0, -50)}, avbras_g={"r": (-20, 0, 0)}, avbras_d={"r": (-20, 0, 0)},
                torse={"r": (30, 0, 0)}, bassin={"t": (0, 2, 0)})),
        (20, _p(-10, False, bras_g={"r": (-30, 0, 40)}, bras_d={"r": (-30, 0, -40)}, avbras_g={"r": (-20, 0, 0)}, avbras_d={"r": (-20, 0, 0)},
                torse={"r": (36, 0, 0)}, bassin={"t": (0, -2, 0)})),
        (10, _p(0))]},
    # il brûle : les bandelettes flambent, il se tord, bras ballants (fenêtre de 8 s)
    "brule": {"boucle": True, "cles": [
        (8, _p(40, False, torse={"r": (24, 20, 10)}, tete={"r": (20, 20, 0)}, bras_g={"r": (-60, 0, 60)}, bras_d={"r": (10, 0, -20)},
               avbras_g={"r": (-40, 0, 0)}, bassin={"t": (0, 4, 0)}, nemes={"r": (6, 0, 0)})),
        (8, _p(-40, False, torse={"r": (24, -20, -10)}, tete={"r": (20, -20, 0)}, bras_g={"r": (10, 0, 20)}, bras_d={"r": (-60, 0, -60)},
               avbras_d={"r": (-40, 0, 0)}, bassin={"t": (0, 2, 0)}, nemes={"r": (6, 0, 0)}))]},
    "rugit": {"boucle": False, "cles": [
        (10, _p(30, False, bras_g={"r": (-150, 0, 40)}, bras_d={"r": (-150, 0, -40)}, tete={"r": (-34, 0, 0)}, barbe={"r": (-20, 0, 0)},
                bassin={"t": (0, 24, 0)})),
        (24, _p(-30, False, bras_g={"r": (-156, 0, 44)}, bras_d={"r": (-156, 0, -44)}, tete={"r": (-36, 0, 0)}, barbe={"r": (-24, 0, 0)},
                bassin={"t": (0, 26, 0)})),
        (10, _p(0))]},
}
