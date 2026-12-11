# -*- coding: utf-8 -*-
"""Ville façon Las Vegas autour du casino géant (dimension casino:casino). Voir SPEC_VILLE.md.

construire(M) remplit la grille partagée (monde.Monde) : fondation, sol, lac des fontaines (spectacle d'eau dans M.ANIM),
esplanade d'arrivée et kiosque de sortie, promenade, le Strip (boulevard, voitures, feux, panneau Welcome), avenues,
hôtels-casinos de façade (pyramide noire, tour Stratosphère, château, hôtel vénitien et campanile, tour dorée courbe,
Paris avec tour Eiffel et Arc, tours de verre courbes), horizon de tours en bordure, palmiers, mobilier, PNJ d'ambiance.
La zone du casino (x -64..63, z -150..-52) n'est jamais touchée.

Lancé seul (python ville.py), il construit la ville dans une grille vide et rend des aperçus dans le scratchpad.
"""
import math
import random

import numpy as np

try:
    from monde import Monde, X0, X1, Z0, Z1, Y0, Y1
except ImportError:  # lancé depuis un autre dossier
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from monde import Monde, X0, X1, Z0, Z1, Y0, Y1

SOL = 64                       # dessus du sol
CAS = (-64, 63, -150, -52)     # zone du casino (x1, x2, z1, z2), interdite
LAC = (-56, 55, -46, -10)
ARRIVEE = (0, -4)
MAXY = Y1 - 2


def dans_casino(x, z):
    return CAS[0] <= x <= CAS[1] and CAS[2] <= z <= CAS[3]


def hsh(*v):
    h = 2166136261
    for a in v:
        h = ((h ^ (int(a) & 0xffffffff)) * 16777619) & 0xffffffff
    return h % 1000


# ============================================================================ texte, entités, PNJ
def comp(txt, col, gras=True, ital=False):
    return f'{{text:"{txt}",color:"{col}",bold:{"true" if gras else "false"},italic:{"true" if ital else "false"}}}'


def neon(M, x, y, z, texte, yaw=0, echelle=4.0, fond=0, largeur=400, tags=()):
    """Texte lumineux (text_display plein éclairage). texte : composant SNBT ou liste."""
    t = ",".join(['"casino.e"', '"casino.ville"'] + [f'"{g}"' for g in tags])
    M.DEC.append((int(math.floor(x)), int(math.floor(z)),
                  f"summon minecraft:text_display {x} {y} {z} {{Tags:[{t}],billboard:\"fixed\",Rotation:[{yaw}f,0f],"
                  f"background:{fond},brightness:{{block:15,sky:15}},line_width:{largeur},shadow:1b,"
                  f"transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],"
                  f"scale:[{echelle}f,{echelle}f,{echelle}f]}},text:{texte}}}"))


def pnj(M, x, z, yaw, role, nom):
    M.PNJ.append((x + 0.5, SOL + 1, z + 0.5, yaw, role, nom))


# ============================================================================ outils de base
def P(M, x, y, z, b):
    if not dans_casino(x, z):
        M.P(x, y, z, b)


def BX(M, x1, y1, z1, x2, y2, z2, b):
    M.BX(x1, y1, z1, x2, y2, z2, b)


def lampadaire(M, x, z, h=5, tete="sea_lantern", y0=SOL + 1):
    for y in range(y0, y0 + h - 1):
        P(M, x, y, z, "polished_blackstone_wall[up=true]")
    P(M, x, y0 + h - 1, z, tete)
    P(M, x, y0 + h, z, "polished_blackstone_slab[type=bottom]")


def lampadaire_double(M, x, z, axe="x", h=6):
    """Mât avec deux lanternes suspendues de part et d'autre."""
    for y in range(SOL + 1, SOL + h + 1):
        P(M, x, y, z, "polished_blackstone_wall[up=true]")
    dx, dz = (1, 0) if axe == "x" else (0, 1)
    for s in (-1, 1):
        P(M, x + s * dx, SOL + h, z + s * dz, "polished_blackstone_slab[type=top]")
        P(M, x + s * dx, SOL + h - 1, z + s * dz, "lantern[hanging=true]")
    P(M, x, SOL + h + 1, z, "end_rod[facing=up]")


def palmier(M, x, z, rng, h=None, y0=SOL + 1, socle=True):
    h = h or rng.randint(7, 12)
    dx, dz = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
    cx, cz = x, z
    if socle:
        P(M, x, y0 - 1, z, "moss_block")
    for k in range(h):
        if k in (h // 2, (3 * h) // 4) and rng.random() < 0.7:
            cx, cz = cx + dx, cz + dz
        P(M, cx, y0 + k, cz, "jungle_log[axis=y]" if k % 3 else "stripped_jungle_log[axis=y]")
    ty = y0 + h
    F = "jungle_leaves[persistent=true]"
    P(M, cx, ty, cz, F); P(M, cx, ty + 1, cz, F)
    for ddx, ddz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        L = rng.randint(3, 5) if ddx and ddz else rng.randint(4, 6)
        for k in range(1, L + 1):
            yy = ty + (1 if k <= 1 else 0) - (1 if k >= L - 1 else 0) - (1 if k == L else 0)
            P(M, cx + ddx * k, yy, cz + ddz * k, F)
    if rng.random() < 0.6:
        P(M, cx + 1, ty - 1, cz, "cocoa[age=2,facing=west]")


def banc(M, x, z, facing, n=3, axe="x"):
    for k in range(n):
        xx, zz = (x + k, z) if axe == "x" else (x, z + k)
        P(M, xx, SOL + 1, zz, f"dark_oak_stairs[facing={facing}]")


def poubelle(M, x, z):
    P(M, x, SOL + 1, z, "polished_blackstone_wall[up=true]")
    P(M, x, SOL + 2, z, "black_carpet")


def jardiniere(M, x1, z1, x2, z2, rng, fleurs=True):
    BX(M, x1, SOL, z1, x2, SOL, z2, "grass_block")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                P(M, x, SOL + 1, z, "smooth_stone_slab[type=bottom]")
            elif fleurs and rng.random() < 0.55:
                P(M, x, SOL + 1, z, rng.choice(["red_tulip", "orange_tulip", "pink_tulip", "white_tulip", "allium",
                                                "azure_bluet", "oxeye_daisy", "cornflower", "short_grass", "fern"]))


def voiture(M, x, z, axe, rng):
    col = rng.choice(["red", "white", "black", "yellow", "light_blue", "lime", "pink", "orange", "gray", "blue"])
    corps = f"{col}_concrete"
    L = 5 if rng.random() < 0.3 else 4
    cells = [(x + k, z, k) for k in range(L)] if axe == "x" else [(x, z + k, k) for k in range(L)]
    cells2 = [(cx + (0 if axe == "x" else 1), cz + (1 if axe == "x" else 0), k) for cx, cz, k in cells]
    for cx, cz, k in cells + cells2:
        P(M, cx, SOL + 1, cz, corps)
        if k == 0:
            P(M, cx, SOL + 1, cz, "redstone_block")
        elif k == L - 1:
            P(M, cx, SOL + 1, cz, "ochre_froglight")
        if 1 <= k <= L - 2:
            P(M, cx, SOL + 2, cz, "black_stained_glass")
    # toit
    for cx, cz, k in cells + cells2:
        if 1 <= k <= L - 2 and L == 5 and k == 2:
            P(M, cx, SOL + 3, cz, f"{col}_carpet")


def feu_tricolore(M, x, z, vers, long=4):
    """Feu tricolore : mât, potence au-dessus de la chaussée (vers = (dx, dz))."""
    for y in range(SOL + 1, SOL + 8):
        P(M, x, y, z, "polished_blackstone_wall[up=true]")
    dx, dz = vers
    for k in range(1, long + 1):
        P(M, x + dx * k, SOL + 7, z + dz * k, "polished_blackstone_slab[type=top]")
    hx, hz = x + dx * long, z + dz * long
    P(M, hx, SOL + 6, hz, "verdant_froglight")
    P(M, hx, SOL + 5, hz, "ochre_froglight")
    P(M, hx, SOL + 4, hz, "redstone_block")


def statue_or(M, x, z, rng):
    """Statue dorée sur socle de quartz (un joueur stylisé, bras levé)."""
    BX(M, x - 1, SOL + 1, z - 1, x + 1, SOL + 2, z + 1, "smooth_quartz")
    P(M, x - 1, SOL + 3, z - 1, "quartz_slab[type=bottom]"); P(M, x + 1, SOL + 3, z + 1, "quartz_slab[type=bottom]")
    P(M, x + 1, SOL + 3, z - 1, "quartz_slab[type=bottom]"); P(M, x - 1, SOL + 3, z + 1, "quartz_slab[type=bottom]")
    y = SOL + 3
    P(M, x, y, z, "gold_block"); P(M, x, y + 1, z, "gold_block")      # jambes
    BX(M, x, y + 2, z, x, y + 4, z, "gold_block")                       # tronc
    P(M, x - 1, y + 4, z, "gold_block"); P(M, x + 1, y + 4, z, "gold_block"); P(M, x + 1, y + 5, z, "gold_block")
    P(M, x + 1, y + 6, z, "gold_block")
    P(M, x, y + 5, z, "raw_gold_block")
    P(M, x + 1, y + 7, z, "end_rod[facing=up]")
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        P(M, x + dx, SOL + 1, z + dz, "lantern")


def fontaine_ronde(M, cx, cz, r, rng, anim_id=None):
    for x in range(cx - r, cx + r + 1):
        for z in range(cz - r, cz + r + 1):
            d = math.hypot(x - cx, z - cz)
            if d <= r - 0.6:
                P(M, x, SOL - 1, z, "prismarine_bricks"); P(M, x, SOL, z, "water")
                if (x + z) % 3 == 0:
                    P(M, x, SOL - 1, z, "sea_lantern")
            elif d <= r + 0.5:
                P(M, x, SOL, z, "smooth_quartz"); P(M, x, SOL + 1, z, "smooth_quartz_slab[type=bottom]")
    BX(M, cx, SOL - 1, cz, cx, SOL + 2, cz, "quartz_pillar[axis=y]")
    P(M, cx, SOL + 3, cz, "smooth_quartz_slab[type=bottom]")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        P(M, cx + dx, SOL + 2, cz + dz, "quartz_stairs[facing=%s,half=top]" % {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[(dx, dz)])
    M.ANIM.append(f"particle minecraft:splash {cx + 0.5} {SOL + 3.6} {cz + 0.5} 0.6 0.4 0.6 0 30 force")
    M.ANIM.append(f"particle minecraft:dust{{color:[0.7f,0.9f,1f],scale:1.5f}} {cx + 0.5} {SOL + 4.5} {cz + 0.5} 0.15 1.2 0.15 0 25 force")


# ============================================================================ tours (générateur par masque)
STYLES = {
    "verre_bleu": dict(mur="light_gray_concrete", pil="white_concrete", vitre="light_blue_stained_glass",
                       lum=["sea_lantern", "pearlescent_froglight"], taux=0.28, couronne="sea_lantern", toit="smooth_stone", etage=4, trame=3),
    "verre_noir": dict(mur="black_concrete", pil="polished_blackstone", vitre="black_stained_glass",
                       lum=["ochre_froglight", "shroomlight"], taux=0.22, couronne="ochre_froglight", toit="polished_blackstone", etage=4, trame=2),
    "or": dict(mur="smooth_sandstone", pil="gold_block", vitre="yellow_stained_glass",
               lum=["ochre_froglight", "glowstone"], taux=0.35, couronne="ochre_froglight", toit="smooth_sandstone", etage=3, trame=3),
    "blanc": dict(mur="smooth_quartz", pil="quartz_pillar[axis=y]", vitre="cyan_stained_glass",
                  lum=["sea_lantern", "ochre_froglight"], taux=0.3, couronne="pearlescent_froglight", toit="smooth_quartz", etage=4, trame=3),
    "rose": dict(mur="pink_terracotta", pil="white_terracotta", vitre="magenta_stained_glass",
                 lum=["pearlescent_froglight", "shroomlight"], taux=0.3, couronne="pearlescent_froglight", toit="white_terracotta", etage=3, trame=2),
    "cuivre": dict(mur="waxed_cut_copper", pil="waxed_copper_block", vitre="orange_stained_glass",
                   lum=["ochre_froglight", "shroomlight"], taux=0.3, couronne="shroomlight", toit="waxed_cut_copper", etage=4, trame=3),
    "vert": dict(mur="gray_concrete", pil="light_gray_concrete", vitre="green_stained_glass",
                 lum=["verdant_froglight", "sea_lantern"], taux=0.25, couronne="verdant_froglight", toit="gray_concrete", etage=4, trame=4),
    "sable": dict(mur="smooth_sandstone", pil="cut_sandstone", vitre="orange_stained_glass",
                  lum=["ochre_froglight", "shroomlight"], taux=0.3, couronne="ochre_froglight", toit="smooth_sandstone", etage=3, trame=3),
    "violet": dict(mur="purple_concrete", pil="black_concrete", vitre="purple_stained_glass",
                   lum=["pearlescent_froglight", "sea_lantern"], taux=0.3, couronne="pearlescent_froglight", toit="black_concrete", etage=4, trame=2),
    "calcaire": dict(mur="calcite", pil="smooth_quartz", vitre="light_gray_stained_glass",
                     lum=["ochre_froglight", "pearlescent_froglight"], taux=0.32, couronne="ochre_froglight", toit="deepslate_tiles", etage=3, trame=3),
}
MOTIFS = ["hasard", "bandes", "damier", "diagonale", "colonnes", "hasard"]


def allume(motif, t, et, x, y, z, taux):
    r = hsh(x, y, z) / 1000.0
    if motif == "bandes":
        return (et % 5 in (0, 1)) or r < taux * 0.4
    if motif == "damier":
        return ((t // 3 + et) % 2 == 0) and r < 0.85
    if motif == "diagonale":
        return ((t + et * 2) % 9 < 3) or r < taux * 0.3
    if motif == "colonnes":
        return (t % 8 < 2) or r < taux * 0.35
    return r < taux


def tour(M, x0, z0, w, d, h, style, forme=None, lobby=6, couronne=4, flèche=0, motif=None, rng=None, corniches=24,
         auvent_sud=True, auvent_nord=False, y0=SOL + 1, pres=None):
    """Tour creuse : façades détaillées sur le contour du masque à chaque hauteur.
    forme(ry) -> masque booléen (w, d) ; par défaut rectangle plein."""
    S = STYLES[style] if isinstance(style, str) else style
    rng = rng or random.Random(x0 * 31 + z0)
    motif = motif or rng.choice(MOTIFS)
    RX, RZ = np.meshgrid(np.arange(w), np.arange(d), indexing="ij")
    plein = np.ones((w, d), bool)
    prev = None
    cache = {}
    for ry in range(h):
        y = y0 + ry
        if y > MAXY:
            break
        m = forme(ry) if forme else plein
        key = m.tobytes()
        if key not in cache:
            inner = np.zeros_like(m)
            inner[1:-1, 1:-1] = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
            per = m & ~inner
            pts = []
            for i, j in zip(*np.nonzero(per)):
                ns = (j == 0 or not m[i, j - 1]) or (j == d - 1 or not m[i, j + 1])
                ew = (i == 0 or not m[i - 1, j]) or (i == w - 1 or not m[i + 1, j])
                coin = ns and ew
                t = i if ns and not ew else j if ew and not ns else i + j
                pts.append((i, j, t, coin))
            cache[key] = (pts, inner)
        pts, inner = cache[key]
        # terrasses quand le masque rétrécit
        if prev is not None and not np.array_equal(prev, m):
            ter = prev & ~m
            for i, j in zip(*np.nonzero(ter)):
                P(M, x0 + i, y - 1, z0 + j, S["toit"])
                if hsh(i, j, ry) < 120:
                    P(M, x0 + i, y, z0 + j, rng.choice(S["lum"]))
        prev = m
        et = ry // S["etage"]
        fe = ry % S["etage"]
        for i, j, t, coin in pts:
            x, z = x0 + i, z0 + j
            if ry < lobby - 1:
                b = S["pil"] if coin or t % 4 == 0 else ("glass" if ry < lobby - 2 else S["mur"])
            elif ry == lobby - 1:
                b = S["pil"] if coin else S["mur"]
            elif ry >= h - couronne:
                k = ry - (h - couronne)
                b = S["pil"] if k == 0 or k == couronne - 1 else (S["couronne"] if (t % 2 == 0 or k == 1) else S["mur"])
            elif corniches and ry % corniches == 0:
                b = S["pil"]
            elif coin:
                b = S["pil"]
            elif fe == 0:
                b = S["mur"]
            elif t % S["trame"] == 0:
                b = S["pil"]
            else:
                b = rng.choice(S["lum"]) if allume(motif, t, et, x, y, z, S["taux"]) else S["vitre"]
            P(M, x, y, z, b)
        # sol du hall, plafond lumineux du hall, toit
        if ry == 0 or ry == lobby - 1 or ry == h - 2 or (y == MAXY):
            for i, j in zip(*np.nonzero(inner)):
                if ry == 0:
                    P(M, x0 + i, y - 1, z0 + j, "polished_diorite" if (i + j) % 2 else "smooth_quartz")
                elif ry == lobby - 1:
                    P(M, x0 + i, y, z0 + j, "sea_lantern" if (i % 4 == 2 and j % 4 == 2) else "smooth_quartz")
                else:
                    P(M, x0 + i, y, z0 + j, S["toit"])
    # flèche ou antenne
    top = min(y0 + h, MAXY)
    if flèche:
        m = forme(h - 1) if forme else plein
        ii, jj = np.nonzero(m)
        cx, cz = x0 + int(round(ii.mean())), z0 + int(round(jj.mean()))
        for k in range(flèche):
            if top + k > MAXY:
                break
            P(M, cx, top + k, cz, S["pil"] if k < flèche - 3 else "end_rod[facing=up]")
        P(M, cx, min(top + flèche, MAXY), cz, "end_rod[facing=up]")
    # auvents d'entrée
    for cote, ok in (("sud", auvent_sud), ("nord", auvent_nord)):
        if not ok:
            continue
        zz = z0 + d if cote == "sud" else z0 - 1
        zz2 = zz + 1 if cote == "sud" else zz - 1
        cx = x0 + w // 2
        ln = max(4, min(14, w // 3))
        for x in range(cx - ln, cx + ln + 1):
            P(M, x, y0 + lobby - 2, zz, "polished_blackstone_slab[type=top]")
            P(M, x, y0 + lobby - 2, zz2, "polished_blackstone_slab[type=top]")
            if (x - cx) % 3 == 0:
                P(M, x, y0 + lobby - 3, zz2, "end_rod[facing=down]")
        for x in (cx - ln, cx + ln):
            for y in range(y0, y0 + lobby - 2):
                P(M, x, y, zz2, "quartz_pillar[axis=y]")


def masque_cercle(w, d, rx=None, rz=None):
    rx = rx or (w - 1) / 2; rz = rz or (d - 1) / 2
    cx, cz = (w - 1) / 2, (d - 1) / 2
    RX, RZ = np.meshgrid(np.arange(w), np.arange(d), indexing="ij")
    return ((RX - cx) / max(rx, 0.5)) ** 2 + ((RZ - cz) / max(rz, 0.5)) ** 2 <= 1.0


def masque_coins(w, d, r):
    m = np.ones((w, d), bool)
    for i in range(w):
        for j in range(d):
            ci = min(i, w - 1 - i); cj = min(j, d - 1 - j)
            if ci < r and cj < r and math.hypot(r - ci - 0.5, r - cj - 0.5) > r:
                m[i, j] = False
    return m


def gradins(w, d, paliers, coins=0):
    """paliers : liste (hauteur de début, retrait)."""
    cache = {}

    def f(ry):
        ret = 0
        for hy, r in paliers:
            if ry >= hy:
                ret = r
        if ret not in cache:
            m = np.zeros((w, d), bool)
            if w - 2 * ret > 2 and d - 2 * ret > 2:
                sub = masque_coins(w - 2 * ret, d - 2 * ret, coins) if coins else np.ones((w - 2 * ret, d - 2 * ret), bool)
                m[ret:w - ret, ret:d - ret] = sub
            cache[ret] = m
        return cache[ret]
    return f


# ============================================================================ sol, fondation, voirie
def sol_de_base(M, rng):
    # fondation pleine et sol de dalles partout, sauf le casino
    for (x1, x2, z1, z2) in ((X0, X1, Z0, CAS[2] - 1), (X0, X1, CAS[3] + 1, Z1), (X0, CAS[0] - 1, CAS[2], CAS[3]), (CAS[1] + 1, X1, CAS[2], CAS[3])):
        BX(M, x1, 58, z1, x2, SOL - 1, z2, "stone")
        BX(M, x1, SOL, z1, x2, SOL, z2, "polished_andesite")
    # quadrillage de dalles claires
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if (x % 8 == 0 or z % 8 == 0) and not dans_casino(x, z):
                M.P(x, SOL, z, "smooth_stone")


def chaussee(M, x1, z1, x2, z2, axe, voies=(), tirets=()):
    BX(M, x1, SOL, z1, x2, SOL, z2, "black_concrete")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if hsh(x, z, 7) < 90:
                P(M, x, SOL, z, "gray_concrete")
    for c in tirets:
        if axe == "x":
            for x in range(x1, x2 + 1):
                if x % 6 < 3:
                    P(M, x, SOL, c, "white_concrete")
        else:
            for z in range(z1, z2 + 1):
                if z % 6 < 3:
                    P(M, c, SOL, z, "white_concrete")


def passage_pieton(M, cx, z1, z2, axe="z", larg=5):
    for z in range(z1, z2 + 1):
        for x in range(cx - larg // 2, cx + larg // 2 + 1):
            if axe == "z" and z % 2 == 0:
                P(M, x, SOL, z, "white_concrete")


def le_strip(M, rng):
    # trottoirs
    BX(M, X0, SOL, 6, X1, SOL, 9, "smooth_stone"); BX(M, X0, SOL, 37, X1, SOL, 40, "smooth_stone")
    for x in range(X0, X1 + 1):
        if x % 4 == 0:
            P(M, x, SOL, 7, "polished_diorite"); P(M, x, SOL, 38, "polished_diorite")
        P(M, x, SOL, 9, "polished_andesite"); P(M, x, SOL, 37, "polished_andesite")
    chaussee(M, X0, 10, X1, 21, "x", tirets=(14, 18))
    chaussee(M, X0, 25, X1, 36, "x", tirets=(29, 33))
    for x in range(X0, X1 + 1):
        P(M, x, SOL, 10, "yellow_concrete") if x % 2 == 0 else None
        P(M, x, SOL, 36, "yellow_concrete") if x % 2 == 0 else None
    # terre-plein central
    BX(M, X0, SOL, 22, X1, SOL, 24, "grass_block")
    for x in range(X0, X1 + 1):
        P(M, x, SOL + 1, 22, "smooth_stone_slab[type=bottom]"); P(M, x, SOL + 1, 24, "smooth_stone_slab[type=bottom]")
        if rng.random() < 0.35:
            P(M, x, SOL + 1, 23, rng.choice(["red_tulip", "orange_tulip", "allium", "short_grass", "fern", "pink_tulip"]))
    for x in range(X0 + 6, X1 - 4, 11):
        if -10 <= x <= 10:
            continue
        palmier(M, x, 23, rng, socle=False)
    for x in range(X0 + 11, X1 - 4, 22):
        lampadaire_double(M, x, 23, axe="z", h=8)
    # passages piétons, feux
    for cx in (-72, 0, 72):
        for z in range(10, 37):
            for x in range(cx - 3, cx + 4):
                if z in (22, 23, 24):
                    continue
                if (x - cx) % 2 == 0:
                    P(M, x, SOL, z, "white_concrete")
        BX(M, cx - 3, SOL, 22, cx + 3, SOL, 24, "smooth_stone")
        for x in range(cx - 3, cx + 4):
            M.P(x, SOL + 1, 22, None); M.P(x, SOL + 1, 24, None); M.P(x, SOL + 1, 23, None)
        feu_tricolore(M, cx - 5, 8, (0, 1), 4)
        feu_tricolore(M, cx + 5, 38, (0, -1), 4)
    # trottoirs : palmiers et lampadaires
    for x in range(X0 + 4, X1 - 2, 12):
        if not -12 <= x <= 12:
            palmier(M, x, 8, rng, h=rng.randint(8, 11))
        palmier(M, x + 6, 39, rng, h=rng.randint(8, 11))
        lampadaire(M, x + 3, 9, 6, "pearlescent_froglight")
        lampadaire(M, x + 9, 37, 6, "pearlescent_froglight")
    # voitures
    for k in range(34):
        voie = rng.choice([11, 15, 19, 26, 30, 34])
        x = rng.randint(X0 + 4, X1 - 8)
        if any(abs(x - cx) < 8 for cx in (-72, 0, 72)):
            continue
        if M.get(x, SOL + 1, voie) is None and M.get(x + 5, SOL + 1, voie) is None:
            voiture(M, x, voie, "x", rng)
    # enseignes du Strip
    neon(M, 0.5, SOL + 22, 23.5, comp("THE STRIP", "light_purple"), yaw=0, echelle=6.0)
    neon(M, 0.5, SOL + 22, 23.5, comp("THE STRIP", "light_purple"), yaw=180, echelle=6.0)
    # portique lumineux au-dessus du boulevard, au centre
    for z in range(8, 39):
        P(M, -12, SOL + 18, z, "gold_block" if z % 3 else "ochre_froglight")
        P(M, 12, SOL + 18, z, "gold_block" if z % 3 else "ochre_froglight")
    for x in range(-12, 13):
        P(M, x, SOL + 19, 8, "pearlescent_froglight" if x % 2 else "gold_block")
        P(M, x, SOL + 19, 38, "pearlescent_froglight" if x % 2 else "gold_block")
    for x, z in ((-12, 8), (12, 8), (-12, 38), (12, 38)):
        BX(M, x, SOL + 1, z, x, SOL + 18, z, "quartz_pillar[axis=y]")
        P(M, x, SOL + 19, z, "gold_block"); P(M, x, SOL + 20, z, "end_rod[facing=up]")


def panneau_welcome(M, cx, rng):
    """Le panneau « Welcome to Fabulous Les Couillons » sur le terre-plein, face aux deux sens."""
    for z in (22, 24):
        BX(M, cx, SOL + 1, z, cx, SOL + 9, z, "white_concrete")
    yc, zc, R = SOL + 16, 23, 9
    for y in range(yc - 7, yc + 8):
        for z in range(zc - R - 4, zc + R + 5):
            dy, dz = abs(y - yc), abs(z - zc)
            if dz / (R + 4) + dy / 7.5 <= 1.0:
                bord = dz / (R + 4) + dy / 7.5 > 0.86
                b = ("ochre_froglight" if (y + z) % 2 else "yellow_concrete") if bord else "white_concrete"
                P(M, cx, y, z, b)
    # étoile au sommet
    for y in range(yc + 8, yc + 12):
        P(M, cx, y, zc, "red_concrete")
    for dz, dy in ((1, 10), (-1, 10), (2, 10), (-2, 10), (1, 9), (-1, 9), (1, 11), (-1, 11)):
        P(M, cx, yc + dy, zc + dz, "red_concrete")
    P(M, cx, yc + 12, zc, "end_rod[facing=up]")
    let = [("W", "red"), ("E", "blue"), ("L", "yellow"), ("C", "green"), ("O", "red"), ("M", "blue"), ("E", "gold")]
    w_ = "[" + ",".join(['{text:""}'] + [comp(c, col) for c, col in let]) + "]"
    for x, yaw in ((cx + 0.55, -90), (cx - 0.55, 90)):
        neon(M, x, yc + 3.2, zc + 0.5, w_, yaw=yaw, echelle=2.6)
        neon(M, x, yc + 1.4, zc + 0.5, comp("to fabulous", "black", gras=False, ital=True), yaw=yaw, echelle=1.6)
        neon(M, x, yc - 1.6, zc + 0.5, comp("LES COUILLONS", "red"), yaw=yaw, echelle=2.4)
        neon(M, x, yc - 4.2, zc + 0.5, comp("CASINO · NEVADA", "blue"), yaw=yaw, echelle=1.2)
    pnj(M, cx + 2, 23, -90, "showgirl", "Lola")
    pnj(M, cx - 2, 23, 90, "showgirl", "Chérie")


def avenues(M, rng):
    for cx in (-72, 72):
        x1, x2 = cx - 4, cx + 4
        for (z1, z2) in ((Z0, 5), (41, Z1)):
            BX(M, x1 - 2, SOL, z1, x1 - 1, SOL, z2, "smooth_stone"); BX(M, x2 + 1, SOL, z1, x2 + 2, SOL, z2, "smooth_stone")
            chaussee(M, x1, z1, x2, z2, "z", tirets=(cx,))
            for z in range(z1 + 6, z2 - 2, 14):
                lampadaire(M, x1 - 2, z, 6, "pearlescent_froglight")
                lampadaire(M, x2 + 2, z + 7, 6, "pearlescent_froglight")
        for k in range(10):
            z = rng.randint(Z0 + 5, Z1 - 8)
            if 0 <= z <= 46:
                continue
            xv = rng.choice([cx - 3, cx + 2])
            if M.get(xv, SOL + 1, z) is None and M.get(xv, SOL + 1, z + 5) is None:
                voiture(M, xv, z, "z", rng)


# ============================================================================ lac des fontaines, promenade, esplanade
JETS = []


def lac(M, rng):
    x1, x2, z1, z2 = LAC
    r = 7
    cx1, cx2 = x1 + r, x2 - r
    cz1, cz2 = z1 + r, z2 - r

    def dedans(x, z):
        xx = min(max(x, cx1), cx2); zz = min(max(z, cz1), cz2)
        return math.hypot(x - xx, z - zz) <= r

    for x in range(x1 - 2, x2 + 3):
        for z in range(z1 - 2, z2 + 3):
            if dedans(x, z):
                BX(M, x, 58, z, x, 58, z, "stone")
                P(M, x, 59, z, "sea_lantern" if (x % 6 == 0 and z % 6 == 0) else ("dark_prismarine" if (x + z) % 2 else "prismarine_bricks"))
                BX(M, x, 60, z, x, SOL - 1, z, "water")
                M.P(x, SOL, z, None)
            elif any(dedans(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                BX(M, x, 59, z, x, SOL, z, "smooth_quartz")
                P(M, x, SOL + 1, z, "quartz_pillar[axis=y]" if hsh(x, z) < 160 or (x + z) % 7 == 0 else "diorite_wall[up=false]")
            elif any(dedans(x + a, z + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)):
                P(M, x, SOL, z, "smooth_quartz" if (x + z) % 2 else "polished_diorite")
    # lanternes sur les piliers de la balustrade
    for x in range(x1 - 2, x2 + 3):
        for z in range(z1 - 2, z2 + 3):
            if M.get(x, SOL + 1, z) == "minecraft:quartz_pillar[axis=y]":
                P(M, x, SOL + 2, z, "lantern")
    # pont-allée central x -4..3
    for z in range(z1 - 1, z2 + 2):
        for x in range(-4, 4):
            P(M, x, SOL, z, "smooth_quartz" if x in (-4, 3) else ("gold_block" if x in (-1, 0) and z % 4 == 0 else "polished_diorite"))
            M.P(x, SOL + 1, z, None)
        P(M, -4, SOL + 1, z, "diorite_wall[up=false]"); P(M, 3, SOL + 1, z, "diorite_wall[up=false]")
        if z % 6 == 0:
            for x in (-4, 3):
                BX(M, x, 59, z, x, SOL, z, "quartz_pillar[axis=y]")
                BX(M, x, SOL + 1, z, x, SOL + 3, z, "quartz_pillar[axis=y]")
                P(M, x, SOL + 4, z, "sea_lantern"); P(M, x, SOL + 5, z, "smooth_quartz_slab[type=bottom]")
    # jets : rangées (lightning_rod immergé = buse) et lumière sous l'eau
    global JETS
    JETS = []
    zc = (z1 + z2) // 2
    for x in range(x1 + 4, x2 - 3, 4):
        if -6 <= x <= 5:
            continue
        JETS.append((x, zc, "centre"))
    for x in range(x1 + 6, x2 - 5, 6):
        if -8 <= x <= 7:
            continue
        JETS.append((x, z1 + 4, "nord")); JETS.append((x, z2 - 4, "sud"))
    for k in range(18):
        a = math.pi * k / 17
        for cxa, s in ((-28, 1), (27, -1)):
            x = int(round(cxa + 14 * math.cos(a))); z = int(round(zc + 11 * math.sin(a) * s))
            if dedans(x, z) and not -6 <= x <= 5:
                JETS.append((x, z, "arc"))
    for x, z, g in JETS:
        P(M, x, SOL - 1, z, "lightning_rod[facing=up,waterlogged=true]")
        P(M, x, 59, z, "sea_lantern")
    spectacle(M)


def spectacle(M):
    """Spectacle d'eau : toutes les 30 s, 15 s de jets en vagues, final en feu d'artifice."""
    A = M.ANIM
    A.append("scoreboard players add #fontaine ca.t 1")
    A.append("execute if score #fontaine ca.t matches 30.. run scoreboard players set #fontaine ca.t 0")
    zc = (LAC[2] + LAC[3]) // 2
    son = "playsound minecraft:entity.generic.splash ambient @a[x=0,y=65,z=-28,distance=..140] 0 66 -28 3 %s"
    for s in range(15):
        cmds = []
        for x, z, g in JETS:
            haut = 0
            if g == "centre":
                vague = (x - LAC[0]) // 8
                if s < 6 and vague <= s * 2:
                    haut = 8 + (vague % 3) * 3
                elif 6 <= s < 10 and (vague + s) % 2 == 0:
                    haut = 16
                elif s >= 10:
                    haut = 22
            elif g in ("nord", "sud"):
                if 3 <= s < 13 and ((x // 6) + s + (g == "sud")) % 3 == 0:
                    haut = 10
                elif s >= 11:
                    haut = 14
            elif g == "arc":
                if 5 <= s < 13 and (x + z + s) % 4 < 2:
                    haut = 9
                elif s >= 12:
                    haut = 12
            if haut:
                yc = SOL + haut / 2
                n = 18 + haut * 4
                cmds.append(f"particle minecraft:dust{{color:[0.82f,0.93f,1.0f],scale:2.2f}} {x + 0.5} {yc:.1f} {z + 0.5} 0.12 {haut / 4:.1f} 0.12 0 {n} force")
                cmds.append(f"particle minecraft:cloud {x + 0.5} {SOL + haut:.1f} {z + 0.5} 0.5 0.4 0.5 0.01 6 force")
                cmds.append(f"particle minecraft:splash {x + 0.5} {SOL + 0.6} {z + 0.5} 0.4 0.1 0.4 0 12 force")
        cmds.append(son % ("0.6" if s < 10 else "0.9"))
        if s == 0:
            cmds.append("playsound minecraft:block.note_block.chime ambient @a[x=0,y=65,z=-28,distance=..140] 0 66 -28 2 1")
        if s >= 13:
            for k, x in enumerate(range(-48, 49, 16)):
                cols = ["16766720,16711680", "4251856,16777215", "16711935,65535", "16776960,16753920"][k % 4]
                cmds.append(f'summon minecraft:firework_rocket {x + 0.5} {SOL + 1} {zc + 0.5} {{LifeTime:{18 + (k % 3) * 6},'
                            f'FireworksItem:{{id:"minecraft:firework_rocket",count:1,components:{{"minecraft:fireworks":'
                            f'{{flight_duration:2,explosions:[{{shape:"large_ball",colors:[I;{cols}],has_twinkle:true,has_trail:true}}]}}}}}}}}')
        for c in cmds:
            A.append(f"execute if score #fontaine ca.t matches {s} run {c}")


def promenade_esplanade(M, rng):
    # promenade devant le casino (z -51..-47)
    for x in range(-64, 64):
        for z in range(-51, -46):
            P(M, x, SOL, z, "smooth_quartz" if (x + z) % 4 else "polished_diorite")
            if z == -51 and x % 2 == 0:
                P(M, x, SOL, z, "gold_block") if x % 8 == 0 else None
    for x in list(range(-60, -8, 8)) + list(range(10, 61, 8)):
        palmier(M, x, -49, rng, h=rng.randint(9, 12))
        lampadaire(M, x + 4, -49, 6, "pearlescent_froglight")
    # esplanade d'arrivée (z -9..5)
    for x in range(-64, 64):
        for z in range(-9, 6):
            d = math.hypot(x - ARRIVEE[0], z - ARRIVEE[1])
            if d < 7:
                b = "gold_block" if abs(d - 5) < 0.5 else ("polished_diorite" if d < 2 else "smooth_quartz")
            else:
                b = "polished_andesite" if (x // 3 + z // 3) % 2 else "smooth_quartz"
            P(M, x, SOL, z, b)
            M.P(x, SOL + 1, z, None)
    # bancs face au lac, jardinières, palmiers, statues
    for x in (-50, -38, -26, 22, 34, 46):
        banc(M, x, -8, "south", 4)
    for x in (-60, -44, 40, 56):
        jardiniere(M, x - 2, -5, x + 2, 3, rng)
        palmier(M, x, -1, rng, h=11, socle=False)
    for x in (-18, 18):
        statue_or(M, x, -1, rng)
    neon(M, -17.5, SOL + 11, -0.5, comp("Le Couillon d'or", "gold"), yaw=0, echelle=1.0)
    neon(M, 18.5, SOL + 11, -0.5, comp("Le Couillon d'or", "gold"), yaw=0, echelle=1.0)
    for x in (-30, -6, 6, 30):
        lampadaire_double(M, x, 4, axe="x", h=7)
    fontaine_ronde(M, -36, 1, 3, rng)
    fontaine_ronde(M, 36, 1, 3, rng)
    # kiosque « Sortie »
    kx, kz = 10, -3
    BX(M, kx - 1, SOL, kz - 1, kx + 1, SOL, kz + 1, "black_concrete")
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        BX(M, kx + dx, SOL + 1, kz + dz, kx + dx, SOL + 3, kz + dz, "quartz_pillar[axis=y]")
    BX(M, kx - 2, SOL + 4, kz - 2, kx + 2, SOL + 4, kz + 2, "gold_block")
    BX(M, kx - 1, SOL + 5, kz - 1, kx + 1, SOL + 5, kz + 1, "gold_block")
    P(M, kx, SOL + 6, kz, "end_rod[facing=up]")
    P(M, kx, SOL + 3, kz, "lantern[hanging=true]")
    P(M, kx, SOL, kz, "ochre_froglight")
    M.DEC.append((kx, kz, f'summon minecraft:interaction {kx + 0.5} {SOL + 1} {kz + 0.5} {{Tags:["casino.e","casino.i","casino.g9"],width:2.6f,height:3.2f,response:1b}}'))
    neon(M, kx + 0.5, SOL + 7.2, kz + 0.5, comp("SORTIE", "white"), yaw=0, echelle=1.6, fond=1342177280)
    neon(M, kx + 0.5, SOL + 7.2, kz + 0.5, comp("SORTIE", "white"), yaw=180, echelle=1.6, fond=1342177280)
    neon(M, kx + 0.5, SOL + 6.6, kz + 0.5, comp("clic : retour chez toi", "gray", gras=False), yaw=0, echelle=0.7, fond=1342177280)
    # grands néons d'accueil au-dessus du lac
    neon(M, 0.5, SOL + 26, -7.6, comp("LES COUILLONS", "light_purple"), yaw=0, echelle=7.0)
    neon(M, 0.5, SOL + 22, -7.6, comp("★ LAS VEGAS DES COUILLONS ★", "gold"), yaw=0, echelle=2.4)
    for x in (-9, 9):
        BX(M, x, SOL + 1, -8, x, SOL + 21, -8, "quartz_pillar[axis=y]")
        P(M, x, SOL + 22, -8, "gold_block"); P(M, x, SOL + 23, -8, "end_rod[facing=up]")
        for y in range(SOL + 3, SOL + 21, 4):
            P(M, x, y, -8, "pearlescent_froglight")


# ============================================================================ monuments
def stratosphere(M, cx, cz, rng):
    # socle de casino rond
    w = 34
    tour(M, cx - 17, cz - 17, w, w, 14, "violet", forme=lambda ry: masque_cercle(w, w), lobby=6, couronne=3, rng=rng, corniches=0)
    H = 128
    y0 = SOL + 15
    for y in range(y0, SOL + H):
        ry = y - y0
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                d = math.hypot(x - cx, z - cz)
                if 2.6 <= d <= 3.6:
                    P(M, x, y, z, "sea_lantern" if (ry % 6 == 0) else ("white_concrete" if (x + z + ry) % 5 else "light_blue_stained_glass"))
        for k, a in enumerate((90, 210, 330)):
            for r in range(3, 8 if ry < 50 else 6 if ry < 90 else 5):
                x = cx + int(round(r * math.cos(math.radians(a)))); z = cz + int(round(r * math.sin(math.radians(a))))
                P(M, x, y, z, "light_gray_concrete" if (ry + r) % 10 else "pearlescent_froglight")
    # soucoupe
    ys = SOL + H
    disques = [(0, 7, "smooth_quartz"), (1, 10, "white_concrete"), (2, 12, "verre"), (3, 12, "verre"), (4, 13, "bande"),
               (5, 12, "verre"), (6, 11, "verre"), (7, 11, "white_concrete"), (8, 9, "verre"), (9, 8, "white_concrete"), (10, 6, "smooth_quartz"), (11, 4, "smooth_quartz")]
    for k, r, mat in disques:
        y = ys + k
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                d = math.hypot(x - cx, z - cz)
                if d > r + 0.4:
                    continue
                bord = d > r - 1.2
                if mat == "verre":
                    b = ("cyan_stained_glass" if hsh(x, y, z) > 250 else "sea_lantern") if bord else None
                elif mat == "bande":
                    b = ("magenta_concrete" if (x + z) % 2 else "pearlescent_froglight") if bord else "white_concrete"
                else:
                    b = mat
                if b:
                    P(M, x, y, z, b)
    # flèche
    for y in range(ys + 12, min(ys + 30, MAXY)):
        P(M, cx, y, cz, "white_concrete" if y % 4 else "redstone_block")
    P(M, cx, min(ys + 30, MAXY), cz, "end_rod[facing=up]")
    neon(M, cx + 0.5, SOL + 18, cz + 17.6, comp("STRATOSPHÈRE", "aqua"), yaw=0, echelle=3.5)
    pnj(M, cx, cz + 19, 0, "voiturier", "Marcel")


def cone(M, cx, cz, y0, r, h, mat):
    for k in range(h):
        rr = r * (1 - k / h)
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                d = math.hypot(x - cx, z - cz)
                if rr - 1.2 < d <= rr + 0.3:
                    P(M, x, y0 + k, z, mat)
    P(M, cx, y0 + h, cz, "gold_block"); P(M, cx, y0 + h + 1, cz, "end_rod[facing=up]")


def tour_ronde(M, cx, cz, r, h, mat="calcite", y0=SOL + 1):
    for y in range(y0, y0 + h):
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                d = math.hypot(x - cx, z - cz)
                if r - 1 < d <= r + 0.4:
                    ry = y - y0
                    if ry % 6 in (3, 4) and (x + z) % 3 == 0:
                        P(M, x, y, z, "ochre_froglight")
                    else:
                        P(M, x, y, z, mat if hsh(x, y, z) > 150 else "smooth_quartz")
    # créneaux
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            d = math.hypot(x - cx, z - cz)
            if r - 0.5 < d <= r + 1.4:
                P(M, x, y0 + h, z, "smooth_quartz")
                if (x + z) % 2 == 0:
                    P(M, x, y0 + h + 1, z, "smooth_quartz")


def excalibur(M, x0, z0, rng):
    w, d = 64, 44
    S = dict(STYLES["calcaire"]); S["couronne"] = "ochre_froglight"
    tour(M, x0 + 6, z0 + 6, w - 12, d - 12, 26, S, lobby=7, couronne=2, rng=rng, corniches=0, motif="bandes")
    # créneaux sur le mur
    for x in range(x0 + 6, x0 + w - 6):
        for z in (z0 + 6, z0 + d - 7):
            if x % 2 == 0:
                P(M, x, SOL + 27, z, "smooth_quartz")
    for z in range(z0 + 6, z0 + d - 6):
        for x in (x0 + 6, x0 + w - 7):
            if z % 2 == 0:
                P(M, x, SOL + 27, z, "smooth_quartz")
    couleurs = ["red_concrete", "blue_concrete", "yellow_concrete", "red_concrete", "blue_concrete"]
    coins = [(x0 + 6, z0 + 6), (x0 + w - 7, z0 + 6), (x0 + 6, z0 + d - 7), (x0 + w - 7, z0 + d - 7)]
    for k, (cx, cz) in enumerate(coins):
        tour_ronde(M, cx, cz, 5, 34)
        cone(M, cx, cz, SOL + 37, 6, 14, couleurs[k])
    # donjons centraux
    for k, (cx, cz, r, h) in enumerate(((x0 + 22, z0 + 18, 5, 48), (x0 + 42, z0 + 18, 5, 48), (x0 + 32, z0 + 14, 6, 58),
                                         (x0 + 16, z0 + 30, 4, 40), (x0 + 48, z0 + 30, 4, 40))):
        tour_ronde(M, cx, cz, r, h)
        cone(M, cx, cz, SOL + h + 3, r + 1, 12 + r, couleurs[(k + 2) % 5])
    # porche et pont-levis
    cx = x0 + w // 2
    for y in range(SOL + 1, SOL + 13):
        for x in range(cx - 7, cx + 8):
            arc = math.hypot(x - cx, max(0, y - SOL - 6)) <= 5
            P(M, x, y, z0 + d - 6, "air" if arc and y < SOL + 12 else "smooth_quartz")
    for z in range(z0 + d - 5, z0 + d + 2):
        for x in range(cx - 4, cx + 5):
            P(M, x, SOL, z, "dark_oak_planks" if x % 2 else "spruce_planks")
    for x in range(x0, x0 + w):
        for z in (z0 + d - 4, z0 + d - 3):
            if not cx - 4 <= x <= cx + 4:
                P(M, x, SOL, z, "water"); P(M, x, SOL - 1, z, "prismarine_bricks")
    neon(M, cx + 0.5, SOL + 31, z0 + d - 5.4, comp("EXCALIBUR", "gold"), yaw=0, echelle=5.0)
    for k in range(4):
        pnj(M, cx - 6 + k * 4, z0 + d + 3, 0, "vigile" if k % 2 else "touriste", ["Arthur", "Lancelot", "Perceval", "Guenièvre"][k])


def venitien(M, x0, z0, rng):
    # grand hôtel
    tour(M, x0, z0, 66, 22, 66, "sable", forme=gradins(66, 22, [(40, 3), (56, 6)]), lobby=7, rng=rng, corniches=12, motif="bandes")
    tour(M, x0 + 10, z0 + 22, 46, 8, 20, "sable", lobby=7, rng=rng, corniches=0, couronne=2, motif="colonnes")
    # canal
    zc1, zc2 = z0 + 36, z0 + 41
    for x in range(x0 - 4, x0 + 64):
        for z in range(zc1 - 1, zc2 + 2):
            if z in (zc1 - 1, zc2 + 1):
                P(M, x, SOL, z, "smooth_sandstone")
                P(M, x, SOL + 1, z, "sandstone_wall[up=false]") if (x % 5) else P(M, x, SOL + 1, z, "lantern")
            else:
                BX(M, x, 59, z, x, 59, z, "prismarine_bricks")
                BX(M, x, 60, z, x, SOL - 1, z, "water")
                M.P(x, SOL, z, "water")
    # pont du Rialto
    bx = x0 + 30
    for z in range(zc1 - 2, zc2 + 3):
        hauteur = int(3 - abs(z - (zc1 + zc2) / 2) * 0.7)
        for x in range(bx, bx + 7):
            P(M, x, SOL + max(hauteur, 0), z, "smooth_quartz")
            if x in (bx, bx + 6):
                P(M, x, SOL + max(hauteur, 0) + 1, z, "quartz_slab[type=bottom]")
    # gondoles
    for gx in (x0 + 8, x0 + 50):
        for k in range(6):
            P(M, gx + k, SOL, zc1 + 2, "black_concrete" if 0 < k < 5 else "black_wool")
        P(M, gx, SOL + 1, zc1 + 2, "black_concrete"); P(M, gx + 5, SOL + 1, zc1 + 2, "black_concrete")
    # campanile
    cx, cz = x0 + 8, z0 + 50
    for y in range(SOL + 1, SOL + 62):
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                if max(abs(x - cx), abs(z - cz)) == 3:
                    coin = abs(x - cx) == 3 and abs(z - cz) == 3
                    b = "smooth_sandstone" if coin else ("bricks" if (y - SOL) % 12 else "smooth_sandstone")
                    if (y - SOL) % 12 in (5, 6, 7) and not coin and (x == cx or z == cz):
                        b = "ochre_froglight"
                    P(M, x, y, z, b)
    for y in range(SOL + 62, SOL + 70):
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                if abs(x - cx) == 3 and abs(z - cz) == 3:
                    P(M, x, y, z, "quartz_pillar[axis=y]")
                elif y == SOL + 62 or y == SOL + 69:
                    P(M, x, y, z, "smooth_quartz")
    P(M, cx, SOL + 66, cz, "gold_block")
    for k in range(10):
        r = 4 - k * 0.42
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                if max(abs(x - cx), abs(z - cz)) <= r and max(abs(x - cx), abs(z - cz)) > r - 1.1:
                    P(M, x, SOL + 70 + k, z, "waxed_oxidized_copper")
    P(M, cx, SOL + 80, cz, "gold_block"); P(M, cx, SOL + 81, cz, "end_rod[facing=up]")
    # palais des Doges (façade rose à arcades)
    px, pz = x0 + 22, z0 + 48
    for y in range(SOL + 1, SOL + 24):
        for x in range(px, px + 40):
            for z in (pz, pz + 12):
                ry = y - SOL
                if ry <= 7:
                    b = "quartz_pillar[axis=y]" if x % 4 == 0 else ("air" if ry < 6 else "smooth_quartz")
                    if ry == 6 and x % 4 != 0:
                        b = "quartz_stairs[facing=east,half=top]" if x % 4 == 1 else ("quartz_stairs[facing=west,half=top]" if x % 4 == 3 else "smooth_quartz")
                elif ry <= 9:
                    b = "smooth_quartz" if ry == 8 else ("quartz_pillar[axis=y]" if x % 2 else "ochre_froglight")
                else:
                    b = "pink_terracotta" if (x + y) % 2 else "white_terracotta"
                    if ry % 6 == 2 and x % 6 == 3:
                        b = "pearlescent_froglight"
                P(M, x, y, z, b)
        for z in range(pz, pz + 13):
            for x in (px, px + 39):
                P(M, x, y, z, "pink_terracotta" if (z + y) % 2 else "white_terracotta")
    BX(M, px, SOL + 24, pz, px + 39, SOL + 24, pz + 12, "smooth_quartz")
    for x in range(px, px + 40, 2):
        P(M, x, SOL + 25, pz, "quartz_slab[type=bottom]"); P(M, x, SOL + 25, pz + 12, "quartz_slab[type=bottom]")
    neon(M, x0 + 33.5, SOL + 22, z0 + 30.6, comp("THE VENETIAN", "gold"), yaw=0, echelle=4.0)
    for k in range(3):
        pnj(M, x0 + 24 + k * 6, z0 + 33, 0, "voiturier" if k == 1 else "touriste", ["Giulia", "Paolo", "Marco"][k])


def tour_doree(M, x0, z0, rng):
    w, d = 60, 40
    cxc, czc, R1, R2 = w / 2, d + 48, 54, 63

    def forme(ry):
        RX, RZ = np.meshgrid(np.arange(w), np.arange(d), indexing="ij")
        dist = np.hypot(RX - cxc, RZ - czc)
        r2 = R2 - (4 if ry > 100 else 0)
        return (dist >= R1) & (dist <= r2) & (np.abs(RX - cxc) <= 28 - (3 if ry > 110 else 0))
    tour(M, x0, z0, w, d, 128, "or", forme=forme, lobby=8, couronne=6, rng=rng, corniches=16, motif="bandes", auvent_sud=False)
    tour(M, x0 + 6, z0 + d - 6, w - 12, 12, 16, "or", lobby=7, couronne=3, rng=rng, corniches=0)
    neon(M, x0 + w / 2 + 0.5, SOL + 118, z0 + 16, comp("Le Doré", "gold", ital=True), yaw=0, echelle=9.0)
    neon(M, x0 + w / 2 + 0.5, SOL + 12, z0 + d + 6.6, comp("LE DORÉ · HÔTEL & CASINO", "gold"), yaw=0, echelle=2.2)
    pnj(M, x0 + w // 2, z0 + d + 8, 0, "voiturier", "Gaston")
    pnj(M, x0 + w // 2 + 3, z0 + d + 8, 0, "vigile", "Bruno")


def luxor(M, cx, cz, rng):
    N = 30
    for L in range(N + 1):
        half = N - L
        y = SOL + 1 + L
        for x in range(cx - half, cx + half + 1):
            for z in (cz - half, cz + half):
                luxor_bloc(M, x, y, z, half, cx, cz, L)
        for z in range(cz - half + 1, cz + half):
            for x in (cx - half, cx + half):
                luxor_bloc(M, x, y, z, half, cx, cz, L)
    # sommet : balise (faisceau bleu)
    BX(M, cx - 1, SOL + N - 1, cz - 1, cx + 1, SOL + N - 1, cz + 1, "iron_block")
    P(M, cx, SOL + N, cz, "beacon"); P(M, cx, SOL + N + 1, cz, "light_blue_stained_glass")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        P(M, cx + dx, SOL + N, cz + dz, "black_stained_glass")
    # entrée côté Strip (nord) : obélisques, sphinx, allée
    for z in range(41, cz - N):
        for x in range(cx - 4, cx + 5):
            P(M, x, SOL, z, "smooth_sandstone" if (x + z) % 3 else "cut_sandstone")
    for ox in (cx - 9, cx + 9):
        BX(M, ox, SOL + 1, 46, ox + 1, SOL + 22, 47, "smooth_sandstone")
        for k in range(3):
            BX(M, ox, SOL + 23 + k, 46, ox + 1, SOL + 23 + k, 47, "gold_block") if k < 2 else P(M, ox, SOL + 25, 46, "gold_block")
        P(M, ox, SOL + 26, 46, "end_rod[facing=up]")
    sphinx(M, cx, 51)
    neon(M, cx + 0.5, SOL + 14, cz - N + 6.5, comp("LUXOR", "gold"), yaw=180, echelle=7.0)
    pnj(M, cx - 3, 44, 180, "vigile", "Ramsès")
    pnj(M, cx + 3, 44, 180, "touriste", "Cléo")


def luxor_bloc(M, x, y, z, half, cx, cz, L):
    arete = abs(x - cx) == abs(z - cz) == half
    if arete:
        b = "gold_block" if L % 2 else "ochre_froglight"
    elif L % 6 == 3 and hsh(x, y, z) < 450:
        b = "ochre_froglight"
    elif hsh(x, z, y) < 40:
        b = "shroomlight"
    else:
        b = "black_stained_glass" if (x + z + L) % 3 else "black_concrete"
    P(M, x, y, z, b)


def sphinx(M, cx, z0):
    S = "smooth_sandstone"
    BX(M, cx - 4, SOL + 1, z0, cx + 4, SOL + 2, z0 + 12, "cut_sandstone")
    BX(M, cx - 3, SOL + 3, z0 + 4, cx + 3, SOL + 6, z0 + 12, S)
    for dx in (-3, 2):
        BX(M, cx + dx, SOL + 3, z0, cx + dx + 1, SOL + 3, z0 + 4, S)
    BX(M, cx - 2, SOL + 6, z0 + 1, cx + 2, SOL + 10, z0 + 4, S)
    for y in range(SOL + 7, SOL + 12):
        for dx in (-3, 3):
            P(M, cx + dx, y, z0 + 3, "blue_concrete" if y % 2 else "gold_block")
    BX(M, cx - 2, SOL + 11, z0 + 1, cx + 2, SOL + 11, z0 + 4, "gold_block")
    P(M, cx - 1, SOL + 9, z0 + 1, "black_concrete"); P(M, cx + 1, SOL + 9, z0 + 1, "black_concrete")
    P(M, cx, SOL + 6, z0, "blue_concrete")


def paris(M, rng):
    # tour Eiffel
    cx, cz = 0, 108
    H = 112
    for y in range(SOL + 1, SOL + H):
        ry = y - SOL
        if ry < 40:
            half = 22 - ry * 0.36
            jambe = max(2, 5 - ry // 12)
        elif ry < 70:
            half = 7.6 - (ry - 40) * 0.13
            jambe = 2
        else:
            half = 3.6 - (ry - 70) * 0.07
            jambe = 1
        h = int(round(half))
        for sx in (-1, 1):
            for sz in (-1, 1):
                for a in range(jambe):
                    for b in range(jambe):
                        x = cx + sx * (h - a); z = cz + sz * (h - b)
                        bord = a in (0, jambe - 1) or b in (0, jambe - 1)
                        if bord and ((a + b + ry) % 3 != 1 or jambe <= 2):
                            P(M, x, y, z, "ochre_froglight" if (ry + a + b) % 9 == 0 else "brown_terracotta")
        # arches entre les pieds
        if ry < 16:
            ha = int(round(22 - ry * 0.36))
            for t in range(-ha + 4, ha - 3):
                ya = 15 - int(round(15 * (t / (ha - 3)) ** 2)) if ha > 3 else 0
                if ry == ya:
                    for x, z in ((cx + t, cz - ha), (cx + t, cz + ha), (cx - ha, cz + t), (cx + ha, cz + t)):
                        P(M, x, y, z, "brown_terracotta")
    for ry, half, mat in ((16, 17, "spruce_planks"), (40, 8, "spruce_planks")):
        y = SOL + ry
        for x in range(cx - half, cx + half + 1):
            for z in range(cz - half, cz + half + 1):
                inner = max(abs(x - cx), abs(z - cz)) < half - 3
                if not inner:
                    P(M, x, y, z, "brown_terracotta" if max(abs(x - cx), abs(z - cz)) == half else mat)
                    if max(abs(x - cx), abs(z - cz)) == half:
                        P(M, x, y + 1, z, "ochre_froglight" if (x + z) % 3 == 0 else "spruce_fence")
    for y in range(SOL + H, min(SOL + H + 10, MAXY)):
        P(M, cx, y, cz, "brown_terracotta" if y < SOL + H + 8 else "end_rod[facing=up]")
    P(M, cx, SOL + H - 1, cz, "sea_lantern")
    # Arc de triomphe
    az = 52
    for y in range(SOL + 1, SOL + 30):
        for x in range(cx - 12, cx + 13):
            for z in range(az, az + 7):
                ry = y - SOL
                vide = (abs(x - cx) <= 4 and ry < 17 - max(0, abs(x - cx) - 1) ** 2 * 0.3) or (cx - 12 < x < cx + 12 and 1 < z - az < 5 and ry < 11 and abs(x - cx) > 6)
                if vide:
                    continue
                if not (x in (cx - 12, cx + 12) or z in (az, az + 6) or ry in (1, 29) or ry >= 24):
                    continue
                b = "smooth_sandstone"
                if ry in (20, 24):
                    b = "chiseled_sandstone"
                if ry in (21, 22) and (x + z) % 3 == 0:
                    b = "ochre_froglight"
                P(M, x, y, z, b)
    BX(M, cx - 12, SOL + 30, az, cx + 12, SOL + 30, az + 6, "smooth_sandstone_slab[type=bottom]")
    # hôtels parisiens (toits mansardés)
    for x0 in (-62, 28):
        tour(M, x0, 66, 34, 30, 44, "calcaire", lobby=7, couronne=2, rng=rng, corniches=0, motif="damier")
        for k in range(6):
            yy = SOL + 45 + k
            for x in range(x0 + k, x0 + 34 - k):
                for z in (66 + k, 66 + 29 - k):
                    P(M, x, yy, z, "deepslate_tiles" if (x % 5 or k > 3) else "ochre_froglight")
            for z in range(66 + k, 66 + 30 - k):
                for x in (x0 + k, x0 + 33 - k):
                    P(M, x, yy, z, "deepslate_tiles" if (z % 5 or k > 3) else "ochre_froglight")
        BX(M, x0 + 6, SOL + 51, 72, x0 + 27, SOL + 51, 89, "deepslate_tiles")
        for x in range(x0 + 4, x0 + 30, 6):
            BX(M, x, SOL + 52, 76, x, SOL + 55, 76, "bricks")
    neon(M, cx + 0.5, SOL + 33, az - 0.6, comp("PARIS", "light_blue"), yaw=0, echelle=5.0)
    neon(M, cx + 0.5, SOL + 22, cz - 18.0, comp("Tour Eiffel", "gold", ital=True), yaw=0, echelle=3.0)
    for k in range(5):
        pnj(M, cx - 8 + k * 4, az + 10, 0, "touriste", ["Amélie", "Jean", "Margaux", "Pierre", "Inès"][k])


def tours_de_verre(M, rng):
    # tour courbe A
    w, d = 34, 50
    cxa, cza, R1, R2 = -10, d / 2, 34, 42

    def forme_a(ry):
        RX, RZ = np.meshgrid(np.arange(w), np.arange(d), indexing="ij")
        dist = np.hypot(RX - cxa, RZ - cza)
        r2 = R2 - (3 if ry > 90 else 0)
        return (dist >= R1) & (dist <= r2) & (np.abs(RZ - cza) <= 22 - (4 if ry > 110 else 0))
    tour(M, 112, 52, w, d, 130, "verre_bleu", forme=forme_a, lobby=8, couronne=5, rng=rng, corniches=0, motif="hasard", auvent_sud=False)
    # tour elliptique B à gradins
    w2, d2 = 30, 22

    def forme_b(ry):
        rr = 1.0 if ry < 60 else 0.85 if ry < 90 else 0.7
        return masque_cercle(w2, d2, (w2 - 1) / 2 * rr, (d2 - 1) / 2 * rr)
    tour(M, 104, 118, w2, d2, 104, "vert", forme=forme_b, lobby=7, couronne=4, flèche=14, rng=rng, corniches=20, auvent_sud=False, auvent_nord=True)
    # podium commun
    tour(M, 84, 44, 26, 24, 14, "verre_bleu", lobby=6, couronne=3, rng=rng, corniches=0, auvent_sud=False, auvent_nord=True)
    neon(M, 97.5, SOL + 16, 43.4, comp("ARIA", "aqua"), yaw=180, echelle=5.0)
    pnj(M, 96, 42, 180, "voiturier", "Hugo")


# ============================================================================ horizon de bordure
def horizon(M, rng, occupes):
    def libre(x1, z1, x2, z2):
        for (a1, b1, a2, b2) in occupes:
            if not (x2 < a1 - 1 or x1 > a2 + 1 or z2 < b1 - 1 or z1 > b2 + 1):
                return False
        return not (x2 >= CAS[0] and x1 <= CAS[1] and z2 >= CAS[2] and z1 <= CAS[3])
    styles = list(STYLES)
    k = 0
    slots = []
    for x in range(X0 + 1, X1 - 12, 15):
        slots.append((x, Z0 + 1, 13, 8)); slots.append((x, Z1 - 10, 13, 10))
    for z in range(Z0 + 13, Z1 - 24, 15):
        slots.append((X0 + 1, z, 10, 13)); slots.append((X1 - 10, z, 10, 13))
    for (x, z, w, d) in slots:
        if 2 <= z <= 44 or 2 <= z + d <= 44:
            continue       # le Strip reste ouvert
        if not libre(x, z, x + w, z + d):
            continue
        h = rng.randint(36, 110)
        st = styles[k % len(styles)]
        k += 1
        forme = gradins(w, d, [(int(h * 0.7), 1)], coins=rng.choice([0, 0, 2]))
        tour(M, x, z, w, d, h, st, forme=forme, lobby=6, couronne=rng.choice([3, 4, 5]), flèche=rng.choice([0, 0, 6, 10]),
             rng=rng, corniches=rng.choice([0, 16, 20]), auvent_sud=False)
    # tours moyennes de remplissage
    remplis = [(-150, 50, 20, 18), (60, 132, 22, 20), (-60, 128, 18, 18), (40, 130, 16, 16), (-150, -150, 0, 0)]
    for (x, z, w, d) in remplis:
        if w and libre(x, z, x + w, z + d):
            h = rng.randint(50, 100)
            tour(M, x, z, w, d, h, rng.choice(styles), forme=gradins(w, d, [(int(h * 0.6), 2)]), lobby=6, couronne=4,
                 flèche=rng.choice([0, 8]), rng=rng, corniches=20, auvent_sud=False, auvent_nord=True)
            occupes.append((x, z, x + w, z + d))
    # barrière invisible en bordure
    for y in range(SOL + 1, SOL + 60):
        BX(M, X0, y, Z0, X1, y, Z0, "barrier"); BX(M, X0, y, Z1, X1, y, Z1, "barrier")
        BX(M, X0, y, Z0, X0, y, Z1, "barrier"); BX(M, X1, y, Z0, X1, y, Z1, "barrier")


def casino_facade(M, x0, z0, w, d, nom, col, style, face, rng, haut=20, tour_h=0):
    """Casino de façade du Strip : bâtiment bas, marquise lumineuse, enseigne géante, tour d'hôtel derrière."""
    sud = face == "sud"
    tour(M, x0, z0, w, d, haut, style, lobby=8, couronne=3, rng=rng, corniches=0, motif="colonnes",
         auvent_sud=sud, auvent_nord=not sud)
    zf = z0 + d if sud else z0 - 1
    # marquise clignotante (ampoules) le long de la façade
    for x in range(x0, x0 + w):
        P(M, x, SOL + 9, zf, "ochre_froglight" if x % 2 else "gold_block")
        P(M, x, SOL + haut + 1, zf - (1 if sud else -1), "pearlescent_froglight" if x % 3 == 0 else "gold_block")
    # cadre d'enseigne sur le toit
    cx = x0 + w // 2
    lg = min(w // 2 - 1, len(nom) * 2 + 3)
    zc = z0 + d - 2 if sud else z0 + 1
    for x in range(cx - lg, cx + lg + 1):
        for y in (SOL + haut + 2, SOL + haut + 10):
            P(M, x, y, zc, "pearlescent_froglight" if (x + y) % 2 else "gold_block")
    for y in range(SOL + haut + 1, SOL + haut + 11):
        P(M, cx - lg, y, zc, "gold_block"); P(M, cx + lg, y, zc, "gold_block")
    yaw = 0 if sud else 180
    zt = zc + (0.6 if sud else -0.6)
    neon(M, cx + 0.5, SOL + haut + 4.2, zt, comp(nom, col), yaw=yaw, echelle=min(7.0, 2.2 * (2 * lg) / max(len(nom), 1) / 2.2))
    neon(M, cx + 0.5, SOL + 10.4, zf + (0.6 if sud else -0.6), comp(f"CASINO · HÔTEL · SPECTACLES", "white"), yaw=yaw, echelle=1.4)
    pnj(M, cx, zf + (2 if sud else -2), 0 if sud else 180, "voiturier", rng.choice(["Dédé", "Lulu", "Fanfan", "Riton", "Mimi"]))


VUES = [(-24, 41, 24, 135),      # axe de Paris : Arc, tour Eiffel
        (-124, 41, -92, 66),     # entrée de la pyramide
        (-116, -32, -84, 4),     # parvis du château
        (-130, -100, -94, -82),  # pied de la Stratosphère
        (100, -84, 132, -74),    # parvis du Doré
        (96, 118, 140, 144)]     # tour elliptique


def remplissage(M, rng):
    """Remplit les dalles libres de tours de tailles variées (et de jardins), pour une vraie ville dense."""
    styles = list(STYLES)
    pav = {M.idx.get("minecraft:polished_andesite"), M.idx.get("minecraft:smooth_stone")}
    pav.discard(None)
    n = 0
    for essai in range(2500):
            w, d = rng.randint(11, 22), rng.randint(11, 22)
            x0, z0 = rng.randint(X0 + 11, X1 - 11 - w), rng.randint(Z0 + 11, Z1 - 11 - d)
            if -70 <= x0 + w and x0 <= 70 and -62 <= z0 + d and z0 <= 8:
                continue
            if z0 <= 46 and z0 + d >= 0:
                continue
            if dans_casino(x0, z0) or dans_casino(x0 + w, z0 + d) or dans_casino(x0, z0 + d) or dans_casino(x0 + w, z0):
                continue
            if any(not (x0 + w < a1 or x0 > a2 or z0 + d < b1 or z0 > b2) for (a1, b1, a2, b2) in VUES):
                continue
            a = M.g[x0 - 2 - X0:x0 + w + 2 - X0, SOL - Y0, z0 - 2 - Z0:z0 + d + 2 - Z0]
            b = M.g[x0 - 2 - X0:x0 + w + 2 - X0, SOL + 1 - Y0:SOL + 40 - Y0, z0 - 2 - Z0:z0 + d + 2 - Z0]
            if b.any() or not np.isin(a, list(pav)).all():
                continue
            if rng.random() < (0.45 if w * d < 220 else 0.15):
                jardiniere(M, x0, z0, x0 + w - 1, z0 + d - 1, rng)
                fontaine_ronde(M, x0 + w // 2, z0 + d // 2, 3, rng)
                for k in range(4):
                    palmier(M, x0 + 2 + (k % 2) * (w - 5), z0 + 2 + (k // 2) * (d - 5), rng, socle=False)
                continue
            h = rng.choice([30, 40, 55, 70, 85, 100, 115])
            forme = gradins(w, d, [(int(h * 0.55), 1), (int(h * 0.8), 3)], coins=rng.choice([0, 0, 3]))
            if rng.random() < 0.25:
                forme = (lambda ww, dd: (lambda ry: masque_cercle(ww, dd)))(w, d)
            tour(M, x0, z0, w, d, h, rng.choice(styles), forme=forme, lobby=6, couronne=rng.choice([3, 4, 5]),
                 flèche=rng.choice([0, 0, 0, 6, 12]), rng=rng, corniches=rng.choice([0, 12, 20]),
                 auvent_sud=rng.random() < 0.5, auvent_nord=rng.random() < 0.3)
            n += 1
    return n


# ============================================================================ PNJ d'ambiance
def pnj_ambiance(M, rng):
    noms = ["Kevin", "Jessica", "Brandon", "Tiffany", "Dylan", "Brenda", "Steve", "Linda", "Chuck", "Wanda", "Gérard", "Josiane",
            "Momo", "Nadine", "Rico", "Sandy"]
    for k, (x, z, yaw) in enumerate(((-12, -6, 180), (-9, 2, 160), (14, 2, 200), (24, -6, 180), (-26, -5, 180), (6, -8, 0),
                                     (-3, -30, 90), (2, -22, -90), (-2, -40, 180), (40, -49, 180), (-40, -49, 180), (20, -50, 0))):
        pnj(M, x, z, yaw, "touriste", noms[k % len(noms)])
    for k, x in enumerate(range(-140, 150, 36)):
        if -16 <= x <= 16:
            continue
        pnj(M, x, 7 if k % 2 else 39, 0 if k % 2 else 180, "touriste", noms[(k + 5) % len(noms)])
    pnj(M, 6, -2, 0, "vigile", "Mamadou")
    pnj(M, 13, -3, 90, "vigile", "Tony")
    pnj(M, 4, -47, 0, "voiturier", "Jean-Mi")
    pnj(M, -5, -47, 0, "voiturier", "Kader")


# ============================================================================ assemblage
def construire(M):
    rng = random.Random(1966)
    sol_de_base(M, rng)
    le_strip(M, rng)
    avenues(M, rng)
    panneau_welcome(M, -128, rng)
    lac(M, rng)
    promenade_esplanade(M, rng)
    occupes = []
    # nord-ouest
    stratosphere(M, -112, -118, rng); occupes.append((-129, -135, -95, -101))
    excalibur(M, -142, -80, rng); occupes.append((-142, -80, -78, -30))
    # nord-est
    venitien(M, 80, -146, rng); occupes.append((76, -146, 146, -82))
    tour_doree(M, 86, -74, rng); occupes.append((86, -74, 146, -20))
    # sud
    luxor(M, -108, 94, rng); occupes.append((-138, 41, -78, 124))
    paris(M, rng); occupes.append((-62, 44, 62, 132))
    tours_de_verre(M, rng); occupes.append((84, 44, 146, 140))
    # casinos de façade le long du Strip
    for (x0, z0, w, d, nom, col, st, face) in ((-146, -26, 34, 24, "FLAMINGO", "light_purple", "rose", "sud"),
                                               (-106, -24, 26, 22, "MIRAGE", "aqua", "blanc", "sud"),
                                               (80, -16, 32, 18, "TROPICANA", "green", "vert", "sud"),
                                               (118, -16, 28, 18, "SAHARA", "gold", "sable", "sud"),
                                               (-66, 44, 32, 18, "GOLDEN NUGGET", "gold", "or", "nord"),
                                               (32, 44, 30, 18, "CIRCUS CIRCUS", "red", "violet", "nord"),
                                               (114, 44, 30, 6, "", "white", "verre_bleu", "nord")):
        if not nom:
            continue
        casino_facade(M, x0, z0, w, d, nom, col, st, face, rng)
        occupes.append((x0, z0, x0 + w, z0 + d))
    horizon(M, rng, occupes)
    remplissage(M, rng)
    pnj_ambiance(M, rng)
    # palmiers isolés dans les espaces libres (sur dalles)
    for k in range(140):
        x, z = rng.randint(X0 + 14, X1 - 14), rng.randint(Z0 + 14, Z1 - 14)
        if dans_casino(x, z) or -60 <= x <= 60 and -56 <= z <= 6 or 4 <= z <= 42:
            continue
        if all(M.get(x + a, y, z + b) is None for a in (-3, 0, 3) for b in (-3, 0, 3) for y in (SOL + 1, SOL + 6, SOL + 12)) \
                and M.get(x, SOL, z) in ("minecraft:polished_andesite", "minecraft:smooth_stone"):
            palmier(M, x, z, rng)
            if rng.random() < 0.4:
                lampadaire(M, x + 3, z, 5)
    # la zone du casino reste vide quoi qu'il arrive
    from monde import X0 as _X0, Y0 as _Y0, Z0 as _Z0
    M.g[CAS[0] - _X0:CAS[1] - _X0 + 1, :, CAS[2] - _Z0:CAS[3] - _Z0 + 1] = 0
    M.DEC[:] = [e for e in M.DEC if not dans_casino(e[0], e[1])]
    M.PNJ[:] = [p for p in M.PNJ if not dans_casino(int(math.floor(p[0])), int(math.floor(p[2])))]


# ============================================================================ aperçus (python ville.py)
COUL = [("water", (40, 90, 200)), ("lava", (230, 90, 20)), ("froglight", (250, 225, 150)), ("sea_lantern", (215, 240, 235)),
        ("shroomlight", (245, 150, 60)), ("glowstone", (250, 220, 120)), ("end_rod", (255, 255, 240)), ("lantern", (255, 210, 100)),
        ("gold", (245, 195, 30)), ("redstone_block", (200, 20, 20)), ("beacon", (120, 240, 240)),
        ("black_stained", (25, 25, 30)), ("light_blue_stained", (110, 170, 230)), ("cyan_stained", (60, 150, 170)),
        ("yellow_stained", (230, 210, 70)), ("orange_stained", (220, 130, 50)), ("magenta_stained", (190, 70, 180)),
        ("purple_stained", (120, 50, 160)), ("green_stained", (70, 140, 60)), ("light_gray_stained", (170, 170, 170)),
        ("glass", (200, 220, 230)), ("black", (25, 25, 28)), ("polished_blackstone", (45, 40, 45)), ("blackstone", (45, 40, 45)),
        ("white", (230, 230, 230)), ("quartz", (235, 230, 225)), ("calcite", (225, 225, 220)), ("diorite", (200, 200, 200)),
        ("light_gray", (160, 160, 155)), ("gray", (90, 90, 95)), ("andesite", (135, 135, 135)), ("smooth_stone", (165, 165, 165)),
        ("stone", (120, 120, 120)), ("sandstone", (220, 205, 150)), ("brick", (150, 75, 60)), ("pink", (215, 140, 160)),
        ("magenta", (190, 70, 180)), ("purple", (110, 40, 150)), ("red", (170, 40, 35)), ("blue", (45, 70, 170)),
        ("yellow", (240, 200, 40)), ("lime", (110, 190, 40)), ("green", (80, 110, 40)), ("orange", (230, 120, 30)),
        ("brown", (110, 70, 45)), ("copper", (190, 110, 80)), ("oxidized", (80, 160, 130)), ("prismarine", (80, 150, 140)),
        ("deepslate", (70, 70, 75)), ("jungle_leaves", (60, 140, 40)), ("leaves", (60, 130, 40)), ("jungle_log", (110, 85, 50)),
        ("grass", (90, 150, 60)), ("moss", (90, 120, 50)), ("spruce", (110, 80, 50)), ("dark_oak", (65, 45, 25)),
        ("iron", (220, 220, 220)), ("terracotta", (160, 100, 75)), ("concrete", (128, 128, 128))]


def couleur(nom):
    if nom is None:
        return (0, 0, 0)
    n = nom.split("[")[0].replace("minecraft:", "")
    for k, c in COUL:
        if k in n:
            return c
    return (150, 150, 150)


def rendu(M, x1, x2, z1, z2, fichier, s=2, y1=SOL - 2):
    from PIL import Image
    sub = M.g[x1 - X0:x2 - X0 + 1, y1 - Y0:, z1 - Z0:z2 - Z0 + 1]
    pal = np.array([couleur(b) for b in M.pal], dtype=np.float32)
    nb = sub != 0
    if "minecraft:barrier" in M.idx:
        nb &= sub != M.idx["minecraft:barrier"]
    vis = np.zeros_like(nb)
    vis[:-1] |= nb[:-1] & ~nb[1:]; vis[-1] |= nb[-1]
    vis[:, :-1] |= nb[:, :-1] & ~nb[:, 1:]; vis[:, -1] |= nb[:, -1]
    vis[:, :, :-1] |= nb[:, :, :-1] & ~nb[:, :, 1:]; vis[:, :, -1] |= nb[:, :, -1]
    xi, yi, zi = np.nonzero(vis)
    ids = sub[xi, yi, zi]
    u = (xi - zi) * s
    v = ((xi + zi) * s) // 2 - yi * s
    u -= u.min(); v -= v.min()
    W, H = int(u.max()) + 2 * s + 1, int(v.max()) + 2 * s + 1
    img = np.zeros((H, W, 3), np.float32) + np.array([12, 10, 22], np.float32)
    ordre = np.argsort(xi + zi + yi, kind="stable")
    u, v, ids = u[ordre], v[ordre], ids[ordre]
    col = pal[ids]
    lum = np.isin(ids, [M.idx[b] for b in M.pal[1:] if b and any(k in b for k in ("froglight", "lantern", "glowstone", "shroomlight", "end_rod", "gold"))])
    for dy in range(2 * s):
        for dx in range(2 * s):
            f = 1.08 if dy < s else (0.86 if dx < s else 0.68)
            c = col * f
            c[lum] = col[lum] * 1.1
            img[v + dy, u + dx] = c
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(fichier)


def plan(M, fichier):
    from PIL import Image
    pal = np.array([couleur(b) for b in M.pal], dtype=np.uint8)
    g = M.g
    occ = g != 0
    if "minecraft:barrier" in M.idx:
        occ &= g != M.idx["minecraft:barrier"]
    H = g.shape[1]
    top = H - 1 - np.argmax(occ[:, ::-1, :], axis=1)
    ids = np.take_along_axis(g, top[:, None, :], axis=1)[:, 0, :]
    img = pal[ids]
    hmap = (top - (SOL - Y0)).clip(0, 160)
    img = (img.astype(np.float32) * (0.6 + 0.4 * hmap[..., None] / 160)).clip(0, 255).astype(np.uint8)
    Image.fromarray(img.transpose(1, 0, 2)).resize((g.shape[0] * 3, g.shape[2] * 3), Image.NEAREST).save(fichier)


if __name__ == "__main__":
    import os, time
    t = time.time()
    M = Monde()
    construire(M)
    n = int((M.g != 0).sum())
    print(f"construit en {time.time() - t:.1f} s, {n} blocs, {len(M.pal)} types, {len(M.DEC)} entités, {len(M.ANIM)} anim, {len(M.PNJ)} PNJ")
    D = "/tmp/claude-0/s/809261697914/scratchpad/ville/"
    os.makedirs(D, exist_ok=True)
    plan(M, D + "plan.png")
    rendu(M, X0, X1, Z0, Z1, D + "ville_entiere.png", s=1)
    rendu(M, -70, 70, -60, 45, D + "lac_esplanade_strip.png", s=3)
    rendu(M, -160, -60, -160, 0, D + "nord_ouest.png", s=2)
    rendu(M, 60, 159, -160, 0, D + "nord_est.png", s=2)
    rendu(M, -160, -40, 40, 159, D + "sud_ouest.png", s=2)
    rendu(M, -70, 159, 40, 159, D + "sud_est.png", s=2)
    print(f"aperçus en {time.time() - t:.1f} s")
