# -*- coding: utf-8 -*-
"""Le Grand Couillon : casino géant de la dimension casino:casino (zone x -64..63, z -150..-52, y <= 200).

construire(M) remplit la grille partagée (monde.Monde), les accroches de jeu (M.DEC) et les PNJ (M.PNJ).

Socle (salle de jeu) : murs x = -62 et 61, z = -53 (façade sud) et z = -122, sol de la salle en y = 65 (on marche en
y = 66), plafond à caissons en y = 86, toit-terrasse en y = 87 (piscine, transats, palmiers). Mezzanine en y = 75
(on marche en y = 76) le long des murs ouest, est et nord, avec un salon VIP au nord-ouest.
Entrée : porche en retrait x -10..9, z -60..-53 (marquise lumineuse, colonnes, tapis rouge, marches), portes x -6..5.
Tour d'hôtel en Y : noyau centré en (0, -135), trois ailes (nord, sud-ouest, sud-est), sommet du noyau en y = 196,
couronne dorée et flèche jusqu'en y = 200, le nom en lettres géantes (text_display) face au sud et au nord.

Salle (de l'ouest à l'est) :
  - caisse et salon sous la mezzanine ouest, deux bancs de 40 machines à sous (80 en tout), dos à dos ;
  - roulettes et blackjacks à l'ouest du centre et à l'est (6 roulettes, 8 blackjacks dont 1 au salon VIP) ;
  - rotonde centrale : fontaine dorée sous l'immense affichage du jackpot ;
  - deux comptoirs de jeux près de l'entrée (pile ou face, dés du Sept, tickets à gratter : 2 de chaque) ;
  - bar sous la mezzanine est, ascenseur vitré, scène de spectacle au nord avec le mur des records.
"""
import math

XMIN, XMAX, ZMIN, ZMAX, YMAX = -64, 63, -150, -52, 200
F = 65          # sol de la salle (on marche en F + 1)
MZ = 75         # plancher de la mezzanine
PL = 86         # plafond
TOIT = 87       # toit-terrasse

M_ = None
FENCES = []     # positions à connecter (clôtures, vitres)


def P(x, y, z, b):
    if b is None:
        return
    if XMIN <= x <= XMAX and ZMIN <= z <= ZMAX and y <= YMAX:
        M_.P(x, y, z, b)
        n = b.split("[")[0]
        if n.endswith("_fence") or n.endswith("glass_pane") or n == "iron_bars":
            FENCES.append((x, y, z))


def BX(x1, y1, z1, x2, y2, z2, b):
    xa, xb = sorted((x1, x2)); ya, yb = sorted((y1, y2)); za, zb = sorted((z1, z2))
    xa, xb, za, zb, yb = max(xa, XMIN), min(xb, XMAX), max(za, ZMIN), min(zb, ZMAX), min(yb, YMAX)
    if xa > xb or za > zb or ya > yb:
        return
    M_.BX(xa, ya, za, xb, yb, zb, b)
    n = b.split("[")[0]
    if n.endswith("_fence") or n.endswith("glass_pane") or n == "iron_bars":
        for x in range(xa, xb + 1):
            for y in range(ya, yb + 1):
                for z in range(za, zb + 1):
                    FENCES.append((x, y, z))


def G(x, y, z):
    return M_.get(x, y, z)


def h(x, z, s=0):
    return ((x * 73856093) ^ (z * 19349663) ^ (s * 83492791) ^ 0x2545F491) % 100


# ------------------------------------------------------------------ accroches (entités)
def dec(x, z, cmd):
    M_.DEC.append((int(math.floor(x)), int(math.floor(z)), cmd))


def td(x, y, z, texte, tags=(), scale=1.0, bb="vertical", yaw=None, fond=True, lum=True):
    t = ",".join(['"casino.e"'] + [f'"{g}"' for g in tags])
    rot = f",Rotation:[{yaw}f,0f]" if yaw is not None else ""
    bg = "background:1342177280," if fond else "background:0,"
    br = "brightness:{sky:15,block:15}," if lum else ""
    dec(x, z, f"summon minecraft:text_display {x} {y} {z} {{Tags:[{t}],billboard:\"{bb}\"{rot},{bg}{br}shadow:1b,"
              f"transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[{scale}f,{scale}f,{scale}f]}},"
              f"text:{texte}}}")


def inter(x, y, z, l, ht, jeu, tags=()):
    t = "".join(f',"{g}"' for g in tags)
    dec(x, z, f'summon minecraft:interaction {x} {y} {z} {{Tags:["casino.e","casino.i","casino.g{jeu}"{t}],width:{l}f,height:{ht}f,response:1b}}')


def roue(x, y, z):
    dec(x, z, f'summon minecraft:item_display {x} {y} {z} {{Tags:["casino.e","casino.roue"],item:{{id:"minecraft:red_glazed_terracotta",count:1}},'
              'item_display:"none",brightness:{sky:15,block:15},transformation:{left_rotation:{angle:0f,axis:[0f,1f,0f]},right_rotation:[0f,0f,0f,1f],'
              'translation:[0f,0f,0f],scale:[1.7f,0.12f,1.7f]}}')
    dec(x, z, f'summon minecraft:item_display {x} {y + 0.08} {z} {{Tags:["casino.e"],item:{{id:"minecraft:gold_block",count:1}},item_display:"none",'
              'brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.28f,0.28f,0.28f]}}')


def pnj(x, y, z, yaw, role, nom):
    M_.PNJ.append((x, y, z, yaw, role, nom))


CPT = {"slots": 0, "roulette": 0, "blackjack": 0, "pile": 0, "sept": 0, "gratt": 0, "vpoker": 0, "poker": 0, "roue": 0}
PRENOMS = ["Lucien", "Margaux", "Ginette", "Raymond", "Solange", "Firmin", "Odette", "Gaston", "Huguette", "Marcel",
           "Simone", "Jacky", "Josiane", "Bernard", "Paulette", "Roger"]


def prenom(k):
    return PRENOMS[k % len(PRENOMS)]


# ------------------------------------------------------------------ mobilier de jeu
LUM_MACHINE = ["shroomlight", "ochre_froglight", "verdant_froglight", "pearlescent_froglight"]


SYMB = ["sweet_berries", "bell", "diamond", "apple", "melon_slice", "emerald", "gold_ingot"]
YAW = {"w": 90, "e": -90, "n": 180, "s": 0}


def machine(x0, z0, face, k, lev=1, y0=F, marquee=None, jeu=1):
    """Bandit manchot de 2 blocs de large et 3 de haut (caisson), qui regarde vers face.

    w / e : occupe (x0, z0) et (x0, z0 + 1) ; n / s : occupe (x0, z0) et (x0 + 1, z0).
    Socle, caisson doré, écran noir vitré avec 3 rouleaux (item_display) devant, fronton lumineux à 2 étages,
    levier sur le côté (lev = +1 : côté z0 + 2 ou x0 + 2 ; -1 : côté z0 - 1 ou x0 - 1), tabouret devant.
    """
    y = y0 + 1
    if face in ("w", "e"):
        cells = [(x0, z0), (x0, z0 + 1)]
        ax, az = 0, 1
    else:
        cells = [(x0, z0), (x0 + 1, z0)]
        ax, az = 1, 0
    dx, dz = {"w": (-1, 0), "e": (1, 0), "n": (0, -1), "s": (0, 1)}[face]
    lum = marquee or LUM_MACHINE[k % 4]
    for (x, z) in cells:
        P(x, y, z, "polished_blackstone_bricks")
        P(x, y + 1, z, "gold_block")
        P(x, y + 2, z, "black_stained_glass")
        P(x, y + 3, z, "gold_block")
        P(x, y + 4, z, lum)
        P(x, y + 5, z, "end_rod[facing=up]")
    # levier sur le côté, à hauteur de main
    if lev > 0:
        lx, lz = cells[1][0] + ax, cells[1][1] + az
        lf = "south" if az else "east"
    else:
        lx, lz = cells[0][0] - ax, cells[0][1] - az
        lf = "north" if az else "west"
    P(lx, y + 1, lz, f"lever[face=wall,facing={lf}]")
    P(lx, y, lz, "red_nether_bricks")
    # tabouret devant le milieu de la machine
    P(x0 + dx, y, z0 + dz, "dark_oak_fence"); P(x0 + dx, y + 1, z0 + dz, "red_carpet")
    # écran : 3 rouleaux devant la vitre
    cx = x0 + 0.5 + (0.5 if ax else 0) + dx * 0.53
    cz = z0 + 0.5 + (0.5 if az else 0) + dz * 0.53
    for i, off in enumerate((-0.62, 0.0, 0.62)):
        sx, sz = cx + ax * off, cz + az * off
        it = SYMB[(k * 3 + i * 2) % len(SYMB)] if jeu == 1 else ["paper", "paper", "paper"][i]
        dec(sx, sz, f'summon minecraft:item_display {round(sx, 3)} {y + 2.5} {round(sz, 3)} {{Tags:["casino.e","casino.rouleau"],'
                    f'item:{{id:"minecraft:{it}",count:1}},item_display:"fixed",Rotation:[{YAW[face]}f,0f],brightness:{{sky:15,block:15}},'
                    'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.55f,0.55f,0.55f]}}')
    # fronton : « 777 » lumineux devant le haut
    fronton = '{text:"7 7 7",color:"red",bold:true}' if jeu == 1 else '{text:"♠ POKER ♥",color:"aqua",bold:true}'
    td(cx + dx * 0.05, y + 4.25, cz + dz * 0.05, fronton, scale=0.9 if jeu == 1 else 0.7, bb="fixed", yaw=YAW[face], fond=False)
    # interaction qui couvre toute la machine
    inter(x0 + 0.5 + (0.5 if ax else 0), y0 + 0.9, z0 + 0.5 + (0.5 if az else 0), 1.95, 5.4, jeu)
    CPT["slots" if jeu == 1 else "vpoker"] += 1


def banc_machines(xc, z1, z2, k0):
    """Banc dos à dos : colonnes xc (machines face ouest) et xc+1 (face est), machines de 2 de large tous les 3 blocs."""
    k = k0
    z = z1
    while z + 1 <= z2:
        machine(xc, z, "w", k); machine(xc + 1, z, "e", k + 1); k += 2
        z += 3
    # extrémités du banc : totems lumineux
    for zz in (z1 - 1, z2 + 1):
        for x in (xc, xc + 1):
            BX(x, F + 1, zz, x, F + 6, zz, "quartz_pillar[axis=y]"); P(x, F + 7, zz, "gold_block"); P(x, F + 8, zz, "end_rod[facing=up]")
    td(xc + 1.0, F + 10.5, (z1 + z2) / 2 + 0.5, '{text:"MACHINES À SOUS",color:"red",bold:true}', scale=2.0)
    td(xc + 1.0, F + 9.2, (z1 + z2) / 2 + 0.5, '{text:"JACKPOT"}', ("casino.jack2",), scale=1.2)


def carrousel(cx, cz, k, jeu=1):
    """Îlot de 4 bandits manchots autour d'un fût doré 2 x 2 (leviers dans les coins, chacun le sien)."""
    BX(cx, F + 1, cz, cx + 1, F + 7, cz + 1, "gold_block"); BX(cx, F + 8, cz, cx + 1, F + 8, cz + 1, "sea_lantern")
    P(cx, F + 9, cz, "end_rod[facing=up]"); P(cx + 1, F + 9, cz + 1, "end_rod[facing=up]")
    lum = "sea_lantern" if jeu == 7 else None
    machine(cx, cz - 1, "n", k, lev=1, marquee=lum, jeu=jeu)
    machine(cx + 2, cz, "e", k + 1, lev=1, marquee=lum, jeu=jeu)
    machine(cx, cz + 2, "s", k + 2, lev=-1, marquee=lum, jeu=jeu)
    machine(cx - 1, cz, "w", k + 3, lev=-1, marquee=lum, jeu=jeu)
    if jeu == 1:
        td(cx + 1.0, F + 10.6, cz + 1.0, '{text:"JACKPOT"}', ("casino.jack2",), scale=1.0)
    else:
        td(cx + 1.0, F + 10.6, cz + 1.0, '{text:"VIDÉO POKER",color:"aqua",bold:true}', scale=1.3)


def table_roulette(cx, cz, k):
    """Table ovale 9 x 5 centrée en (cx, cz) ; croupier au nord, roue au centre, 8 tabourets (M.TABLES_ROULETTE)."""
    kt = len(M_.TABLES_ROULETTE) + 1
    cases = []
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 2, cz + 3):
            if abs(x - cx) == 4 and abs(z - cz) == 2:
                continue
            cases.append((x, z))
    for x, z in cases:
        bord = any((x + dx, z + dz) not in cases for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        P(x, F + 1, z, "dark_oak_planks" if bord else "green_wool")
        if bord:
            P(x, F + 2, z, "dark_oak_slab[type=bottom]")
    P(cx, F + 2, cz, "polished_blackstone_slab[type=bottom]")
    BX(cx - 2, F, cz - 4, cx + 2, F, cz - 4, "gold_block")
    roue(cx + 0.5, F + 2.55, cz + 0.5)
    for dx in (-2.2, 2.2):
        inter(cx + 0.5 + dx, F + 0.9, cz + 0.5, 4.4, 2.4, 2, (f"casino.rt{kt}",))
    # sièges : 4 au sud (face au nord), 2 à chaque bout (face à la table)
    sieges = [(cx + d, F + 1, cz + 3, 180) for d in (-3, -1, 1, 3)]
    sieges += [(cx - 5, F + 1, cz + d, -90) for d in (-1, 1)] + [(cx + 5, F + 1, cz + d, 90) for d in (-1, 1)]
    for (sx, sy, sz, _y) in sieges:
        P(sx, sy, sz, "dark_oak_slab[type=bottom]")
        P(sx, sy - 1, sz, "gold_block")
    M_.TABLES_ROULETTE.append((kt, cx + 0.5, F + 1, cz + 0.5, [(sx + 0.5, sy, sz + 0.5, yw) for (sx, sy, sz, yw) in sieges]))
    td(cx + 0.5, F + 5.4, cz - 3.5, '{text:"ROULETTE",color:"red",bold:true}', scale=1.4)
    for dx in (-3, 3):  # lanternes de table
        P(cx + dx, F + 2, cz - 2, "lantern")
    pnj(cx + 0.5, F + 1, cz - 3.5, 0, "croupiere" if k % 2 else "croupier", prenom(k))
    CPT["roulette"] += 1


def table_poker(cx, cz, k):
    """Table de poker ovale 9 x 5 (feutre vert sombre), croupier au bout ouest, 6 places (3 au nord, 3 au sud),
    cartes communes affichées au-dessus de la table (text_display casino.pcartes<kt>). Déclarée dans M.TABLES_POKER."""
    kt = len(M_.TABLES_POKER) + 1
    cases = []
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 2, cz + 3):
            if abs(x - cx) == 4 and abs(z - cz) == 2:
                continue
            cases.append((x, z))
    for x, z in cases:
        bord = any((x + dx, z + dz) not in cases for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        P(x, F + 1, z, "dark_oak_planks" if bord else "green_wool" if (x + z) % 5 else "lime_wool")
        if bord:
            P(x, F + 2, z, "dark_oak_slab[type=bottom]")
    BX(cx - 1, F + 2, cz, cx + 1, F + 2, cz, "green_carpet")
    sieges = [(cx + d, F + 1, cz + 3, 180) for d in (-2, 0, 2)] + [(cx + d, F + 1, cz - 3, 0) for d in (2, 0, -2)]
    for (sx, sy, sz, _y) in sieges:
        P(sx, sy, sz, "dark_oak_slab[type=bottom]")
        P(sx, sy - 1, sz, "gold_block")
    M_.TABLES_POKER.append((kt, cx + 0.5, F + 1, cz + 0.5, [(sx + 0.5, sy, sz + 0.5, yw) for (sx, sy, sz, yw) in sieges]))
    for dx in (-2.2, 2.2):
        inter(cx + 0.5 + dx, F + 0.9, cz + 0.5, 4.4, 2.4, 10, (f"casino.pt{kt}",))
    td(cx + 0.5, F + 3.7, cz + 0.5, '{text:"? ? ? ? ?",color:"gray",bold:true}', (f"casino.pcartes{kt}",), scale=1.3)
    td(cx + 0.5, F + 5.4, cz + 0.5, f'{{text:"POKER · TABLE {kt}",color:"aqua",bold:true}}', scale=1.4)
    P(cx - 6, F + 1, cz, "gold_block"); P(cx - 6, F + 2, cz, "lantern")
    pnj(cx - 4.5, F + 1, cz + 0.5, -90, "croupier" if k % 2 else "croupiere", prenom(k + 9))
    CPT["poker"] += 1


def roue_fortune(cx, cz):
    """Roue de la fortune géante (verticale, face au sud) : cadre doré, disque qui tourne (item_display casino.groue),
    pointeur et étiquettes des gains, comptoir de mise devant. Interaction casino.g8."""
    z = cz - 2                       # plan de la roue
    for x in range(cx - 4, cx + 5):  # socle et cadre
        P(x, F + 1, z, "polished_blackstone_bricks")
    for y in range(F + 1, F + 11):
        P(cx - 4, y, z, "gold_block"); P(cx + 4, y, z, "gold_block")
    BX(cx - 4, F + 11, z, cx + 4, F + 11, z, "gold_block")
    BX(cx - 3, F + 2, z - 1, cx + 3, F + 10, z - 1, "black_concrete")
    for x in range(cx - 3, cx + 4, 2):
        P(x, F + 12, z, "end_rod[facing=up]")
    dec(cx + 0.5, z, f'summon minecraft:item_display {cx + 0.5} {F + 6.5} {z + 0.5} {{Tags:["casino.e","casino.groue"],'
                     'item:{id:"minecraft:magenta_glazed_terracotta",count:1},item_display:"none",brightness:{sky:15,block:15},'
                     'transformation:{left_rotation:{angle:0f,axis:[0f,0f,1f]},right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[6.6f,6.6f,0.3f]}}')
    dec(cx + 0.5, z, f'summon minecraft:item_display {cx + 0.5} {F + 6.5} {z + 0.75} {{Tags:["casino.e"],'
                     'item:{id:"minecraft:gold_block",count:1},item_display:"none",brightness:{sky:15,block:15},'
                     'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1f,1f,0.3f]}}')
    td(cx + 0.5, F + 9.9, z + 0.9, '{text:"▼",color:"red",bold:true}', scale=2.2, bb="fixed", yaw=0, fond=False)
    for i, (lab, col) in enumerate((("x2", "white"), ("x4", "yellow"), ("x8", "aqua"), ("x16", "green"), ("x25", "light_purple"), ("x50", "gold"))):
        x = cx - 3 + i * 1.2
        td(x + 0.5, F + 1.9, z + 0.9, f'{{text:"{lab}",color:"{col}",bold:true}}', scale=0.8, bb="fixed", yaw=0, fond=False)
    td(cx + 0.5, F + 13.2, z + 0.5, '{text:"ROUE DE LA FORTUNE",color:"gold",bold:true}', scale=2.0)
    # comptoir de mise devant la roue
    for x in range(cx - 3, cx + 4):
        P(x, F + 1, cz + 1, "dark_oak_planks"); P(x, F + 2, cz + 1, "polished_blackstone_slab[type=bottom]")
    inter(cx + 0.5, F + 0.9, cz + 1.5, 7.5, 2.6, 8)
    pnj(cx - 5.5 + 0.5, F + 1, cz - 0.5, -90, "croupiere", "Josette")
    CPT["roue"] += 1


def table_blackjack(cx, cz, k, croupier_nord=True, y0=F):
    """Table en demi-lune 7 x 4 ; croupier du côté nord (ou sud), chaises en face."""
    s = 1 if croupier_nord else -1        # le joueur est du côté +s*z
    rang = [(-3, 3), (-3, 3), (-2, 2), (-1, 1)]   # largeur par rangée, du côté croupier vers les joueurs
    cases = []
    for i, (a, b) in enumerate(rang):
        for x in range(cx + a, cx + b + 1):
            cases.append((x, cz - s + s * i))
    for x, z in cases:
        bord = any((x + dx, z + dz) not in cases for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        P(x, y0 + 1, z, "dark_oak_planks" if bord else "green_wool")
        if bord:
            P(x, y0 + 2, z, "dark_oak_slab[type=bottom]")
    zc = cz - 2 * s                       # rangée du croupier
    for x in range(cx - 1, cx + 2):
        P(x, y0, zc, "gold_block")
    # chaises côté joueurs
    zj = cz - s + s * 4
    for dx in (-2, 0, 2):
        P(cx + dx, y0 + 1, zj, f"dark_oak_stairs[facing={'south' if s == 1 else 'north'}]")
    inter(cx - 1.3 + 0.5, y0 + 0.9, cz + 0.5, 3.6, 2.4, 3)
    inter(cx + 1.3 + 0.5, y0 + 0.9, cz + 0.5, 3.6, 2.4, 3)
    td(cx + 0.5, y0 + 5.0, zc + 0.5, '{text:"BLACKJACK",color:"green",bold:true}', scale=1.2)
    pnj(cx + 0.5, y0 + 1, zc + 0.5, 0 if s == 1 else 180, "croupiere" if k % 2 == 0 else "croupier", prenom(k + 5))
    CPT["blackjack"] += 1


def comptoir(x1, x2, z, stations, k0):
    """Comptoir le long de x (rangée z), clients au nord (z-1), croupiers au sud (z+2)."""
    for x in range(x1, x2 + 1):
        P(x, F + 1, z, "stripped_dark_oak_log[axis=y]" if (x - x1) % 5 == 0 else "dark_oak_planks")
        P(x, F + 2, z, "polished_blackstone_slab[type=bottom]")
        P(x, F + 1, z + 3, "barrel[facing=north]"); P(x, F + 2, z + 3, "dark_oak_slab[type=top]")
        P(x, F + 3, z + 3, ["potted_red_tulip", "brewing_stand", "potted_bamboo", "decorated_pot"][(x - x1) % 4])
    for x in (x1 - 1, x2 + 1):
        BX(x, F + 1, z, x, F + 2, z + 3, "dark_oak_planks")
    noms = {4: ("PILE OU FACE", "yellow", "pile"), 5: ("DÉS DU SEPT", "aqua", "sept"), 6: ("GRATTAGE", "green", "gratt")}
    for i, (xs, jeu) in enumerate(stations):
        nom, col, cle = noms[jeu]
        inter(xs + 0.5, F + 0.9, z - 0.3, 2.8, 2.4, jeu)
        td(xs + 0.5, F + 4.6, z + 0.5, f'{{text:"{nom}",color:"{col}",bold:true}}', scale=1.0)
        P(xs, F + 3, z, "lantern")
        pnj(xs + 0.5, F + 1, z + 1.5, 180, "croupiere" if (k0 + i) % 2 else "croupier", prenom(k0 + i + 9))
        CPT[cle] += 1


def colonne(x, z, y1, y2):
    """Colonne 2 x 2 en quartz, base et chapiteau dorés, lampes."""
    BX(x, y1, z, x + 1, y1, z + 1, "chiseled_quartz_block")
    BX(x, y1 + 1, z, x + 1, y2 - 2, z + 1, "quartz_pillar[axis=y]")
    BX(x, y2 - 1, z, x + 1, y2, z + 1, "gold_block")
    for dx, dz, f in ((-1, 0, "west"), (2, 0, "east"), (0, -1, "north"), (0, 2, "south")):
        for yy in (y1 + 4, y2 - 4):
            P(x + dx if dx in (-1, 2) else x, yy, z + dz if dz in (-1, 2) else z, "ochre_froglight")


def lustre(cx, cz, ybas, ytop, r=3):
    """Lustre géant : tige d'end_rod, couronnes dorées étagées, pampilles de verre, lanternes."""
    for y in range(ybas + 4, ytop):
        P(cx, y, cz, "end_rod[facing=down]")
    for i, rr in enumerate((r, r - 1, max(1, r - 2))):
        y = ybas + i * 2
        for a in range(0, 360, 12):
            x = cx + round(rr * math.cos(math.radians(a))); z = cz + round(rr * math.sin(math.radians(a)))
            P(x, y, z, "gold_block")
            P(x, y - 1, z, "lantern[hanging=true]" if a % 36 == 0 else "glass")
        P(cx, y, cz, "sea_lantern")
    P(cx, ybas - 1, cz, "end_rod[facing=down]")


def lampadaire(x, z, y0):
    P(x, y0, z, "polished_blackstone_wall"); BX(x, y0 + 1, z, x, y0 + 2, z, "dark_oak_fence"); P(x, y0 + 3, z, "gold_block")
    P(x, y0 + 4, z, "pearlescent_froglight")


# ------------------------------------------------------------------ construction
def construire(M):
    global M_
    M_ = M
    if not hasattr(M, "TABLES_ROULETTE"):
        M.TABLES_ROULETTE = []
    if not hasattr(M, "TABLES_POKER"):
        M.TABLES_POKER = []
    FENCES.clear()
    socle()
    salle()
    porche()
    mezzanine()
    scene_bar_ascenseur()
    tour()
    toit()
    eclairage()
    connexions()
    return CPT


def socle():
    # fondation et sol de la zone
    BX(XMIN, 58, ZMIN, XMAX, F - 1, ZMAX, "polished_blackstone")
    BX(XMIN, F - 1, ZMIN, XMAX, F - 1, ZMAX, "smooth_stone")
    # parvis extérieur dans la zone (bordure du socle), dalles en damier crème et or
    for x in range(XMIN, XMAX + 1):
        for z in range(ZMIN, ZMAX + 1):
            P(x, F - 1, z, "smooth_quartz" if (x + z) % 2 else "smooth_sandstone")
    # sol de la salle : moquette à losanges
    for x in range(-61, 61):
        for z in range(-121, -53):
            d1, d2 = (x + z) % 8 == 0, (x - z) % 8 == 0
            b = "gold_block" if d1 and d2 else "black_concrete" if d1 or d2 else "red_concrete"
            P(x, F, z, b)
    # murs du socle
    for y in range(F, PL + 1):
        for x in range(-62, 62):
            mur_ext(x, y, -53, "s", x)
            mur_ext(x, y, -122, "n", x)
        for z in range(-122, -52):
            mur_ext(-62, y, z, "w", z)
            mur_ext(61, y, z, "e", z)
    # tourelles d'angle à dôme doré
    for cx, cz in ((-62, -53), (61, -53), (-62, -122), (61, -122)):
        tourelle(cx, cz)


def mur_ext(x, y, z, face, t):
    """Mur du socle : soubassement, grandes baies cintrées vitrées, pilastres et corniche en saillie."""
    dx, dz = {"s": (0, 1), "n": (0, -1), "w": (-1, 0), "e": (1, 0)}[face]
    tt = t % 8
    pil = tt == 0
    if y <= F + 1:
        b = "polished_blackstone_bricks"
    elif y in (PL - 2, PL - 1):
        b = "gold_block"
    elif y >= PL:
        b = "smooth_quartz"
    elif pil:
        b = "quartz_pillar[axis=y]"
    elif 2 <= tt <= 6 and F + 3 <= y <= PL - 6:
        # baie cintrée : verre doré, arc en haut
        haut = PL - 6 - (1 if tt in (2, 6) else 0)
        b = "orange_stained_glass" if y <= haut else "smooth_quartz"
        if y == F + 10 and face == "s":
            b = "gold_block"            # imposte
    else:
        b = "smooth_quartz"
    P(x, y, z, b)
    # saillies : pilastres et corniche (hors du plan du mur)
    xo, zo = x + dx, z + dz
    if pil and F + 1 <= y <= PL - 3:
        P(xo, y, zo, "quartz_pillar[axis=y]" if y < PL - 3 else "gold_block")
        if y == F + 1:
            P(xo, y, zo, "chiseled_quartz_block")
        if y in (F + 8, F + 15):
            P(xo + dx, y, zo + dz, "ochre_froglight")
    if y == PL - 2:
        P(xo, y, zo, "gold_block")
    if y == PL - 1:
        f = {"s": "north", "n": "south", "w": "east", "e": "west"}[face]
        P(xo, y, zo, f"quartz_stairs[facing={f},half=top]")
    if y == F + 2 and not pil:
        P(xo, y, zo, "end_rod[facing=up]" if t % 4 == 2 else None)


def tourelle(cx, cz):
    BX(cx - 2, F, cz - 2, cx + 2, PL + 6, cz + 2, "smooth_quartz")
    for y in range(F + 2, PL + 6, 4):
        for x, z in ((cx - 2, cz), (cx + 2, cz), (cx, cz - 2), (cx, cz + 2)):
            P(x, y, z, "ochre_froglight")
    BX(cx - 2, PL + 6, cz - 2, cx + 2, PL + 6, cz + 2, "gold_block")
    BX(cx - 1, PL + 7, cz - 1, cx + 1, PL + 7, cz + 1, "gold_block")
    P(cx, PL + 8, cz, "gold_block"); P(cx, PL + 9, cz, "end_rod[facing=up]"); P(cx, PL + 10, cz, "end_rod[facing=up]")
    for x, z, f in ((cx - 2, cz - 2, "south"), (cx + 2, cz - 2, "south"), (cx - 2, cz + 2, "north"), (cx + 2, cz + 2, "north")):
        P(x, PL + 7, z, "lantern")


def porche():
    # retrait de l'entrée : x -10..9, z -60..-53
    BX(-10, F, -60, 9, PL - 9, -53, "air")
    BX(-10, F, -60, 9, F, -53, "polished_blackstone")
    # marches et tapis rouge
    BX(-10, F - 1, -52, 9, F - 1, -52, "smooth_quartz")
    BX(-10, F, -53, 9, F, -53, "quartz_slab[type=bottom]")
    BX(-2, F, -60, 1, F, -54, "red_wool")
    # murs latéraux du porche et mur des portes (z = -61)
    for z in range(-60, -52):
        for y in range(F + 1, PL - 9):
            P(-11, y, z, "smooth_quartz" if (z % 3) else "quartz_pillar[axis=y]")
            P(10, y, z, "smooth_quartz" if (z % 3) else "quartz_pillar[axis=y]")
    for x in range(-10, 10):
        for y in range(F + 1, PL - 9):
            P(x, y, -61, "smooth_quartz")
    BX(-6, F + 1, -61, 5, F + 7, -61, "air")              # portes ouvertes (passage)
    BX(-7, F + 1, -61, -7, F + 8, -61, "gold_block"); BX(6, F + 1, -61, 6, F + 8, -61, "gold_block")
    BX(-6, F + 8, -61, 5, F + 8, -61, "gold_block")
    BX(-5, F + 9, -61, 4, F + 12, -61, "orange_stained_glass")   # vitrail au-dessus des portes
    # marquise lumineuse
    y = PL - 9
    BX(-12, y, -62, 11, y, -52, "gold_block")
    BX(-11, y - 1, -61, 10, y - 1, -53, "smooth_quartz_slab[type=top]")
    for x in range(-11, 11, 2):
        for z in range(-60, -53, 2):
            P(x, y - 1, z, "pearlescent_froglight")
    for x in range(-12, 12):
        P(x, y + 1, -52, "end_rod[facing=up]" if x % 2 == 0 else "gold_block")
    for z in range(-62, -51):
        P(-12, y + 1, z, "gold_block"); P(11, y + 1, z, "gold_block")
    # colonnes du porche
    for cx in (-10, 8):
        colonne(cx, -55, F, y - 1)
    td(0.5, y + 3.0, -51.6, '{text:"LE GRAND COUILLON",color:"gold",bold:true}', scale=4.0, bb="fixed", yaw=0, fond=False)
    td(0.5, y + 1.7, -51.6, '{text:"CASINO · HÔTEL · SPECTACLES",color:"light_purple",bold:true}', scale=1.6, bb="fixed", yaw=0, fond=False)
    # pots, palmiers en pot
    for x in (-9, 8):
        P(x, F + 1, -53, "potted_flowering_azalea_bush")
    pnj(-8.5, F + 1, -53.5, 0, "voiturier", "Kevin")
    pnj(9.5, F + 1, -53.5, 0, "voiturier", "Jordan")
    pnj(-8.5, F + 1, -59.5, 0, "vigile", "Mohamed")
    pnj(9.5, F + 1, -59.5, 0, "vigile", "Patrick")


def salle():
    # vide intérieur
    BX(-61, F + 1, -121, 60, PL - 1, -54, "air")
    # parement intérieur : lambris et tenture rouge entre pilastres
    for y in range(F + 1, PL):
        for x in range(-61, 61):
            for z in (-54, -121):
                if z == -54 and -10 <= x <= 9:
                    continue
                interieur(x, y, z, x)
        for z in range(-121, -53):
            interieur(-61, y, z, z); interieur(60, y, z, z)
    # plafond à caissons
    for x in range(-61, 61):
        for z in range(-121, -53):
            if x % 6 == 3 and z % 6 == 3:
                b = "pearlescent_froglight"
            elif x % 6 == 0 or z % 6 == 0:
                b = "gold_block" if (x % 6 == 0 and z % 6 == 0) else "stripped_dark_oak_log[axis=x]" if z % 6 == 0 else "stripped_dark_oak_log[axis=z]"
            else:
                b = "dark_oak_planks"
            P(x, PL, z, b)
    # allée centrale : tapis rouge de l'entrée à la rotonde
    BX(-2, F, -121, 1, F, -54, "red_wool")
    BX(-3, F, -121, -3, F, -54, "gold_block"); BX(2, F, -121, 2, F, -54, "gold_block")
    # colonnes de la salle
    for cx in (-24, -10, 9, 23, 35):
        for cz in (-66, -90, -112):
            if cx in (-10, 9) and cz == -90:
                continue
            colonne(cx, cz, F + 1, PL - 1)
    # deux bancs de machines à sous (ouest)
    banc_machines(-44, -104, -66, 0)
    banc_machines(-30, -104, -66, 40)
    # roulettes (6) et blackjacks (7 au sol)
    k = 0
    for cx, cz in ((-17, -81), (-17, -97), (19, -81), (19, -97)):
        table_roulette(cx, cz, k); k += 1
    for cz in (-81, -97):
        table_poker(41, cz, k); k += 1
    roue_fortune(41, -71)
    for cx in (-17, 19):
        table_blackjack(cx, -71, k, croupier_nord=False); k += 1
    for cx in (19, 41):
        table_blackjack(cx, -108, k, croupier_nord=True); k += 1
    table_blackjack(-17, -108, k, croupier_nord=True); k += 1
    # rotonde : fontaine dorée et jackpot
    fontaine(0, -86)
    td(0.5, F + 15.5, -85.5, '{text:"JACKPOT"}', ("casino.jack",), scale=5.0)
    lustre(0, -86, F + 17, PL, 5)
    # comptoirs de jeux près de l'entrée : ouest et est
    comptoir(-40, -14, -58, [(-36, 4), (-27, 5), (-18, 6)], 0)
    comptoir(13, 39, -58, [(17, 4), (26, 5), (35, 6)], 3)
    # sortie (près des portes, côté ouest)
    inter(-8.0, F + 0.9, -63.5, 2.4, 3.0, 9)
    BX(-9, F + 1, -64, -8, F + 3, -64, "black_stained_glass")
    BX(-10, F + 1, -64, -10, F + 4, -64, "gold_block"); BX(-7, F + 1, -64, -7, F + 4, -64, "gold_block"); BX(-10, F + 4, -64, -7, F + 4, -64, "gold_block")
    td(-7.9, F + 5.6, -63.4, '{text:"SORTIE",color:"white",bold:true}', scale=1.3)
    td(-7.9, F + 4.9, -63.4, '{text:"retour chez toi",color:"gray"}', scale=0.7)
    # lustres de la salle
    for cx in (-37, 30):
        for cz in (-72, -98):
            lustre(cx, cz, F + 13, PL, 3)
    for cx, cz in ((-17, -89), (19, -89), (41, -89)):
        lustre(cx, cz, F + 13, PL, 2)
    # jackpot secondaires
    td(30.5, F + 9.0, -88.5, '{text:"JACKPOT"}', ("casino.jack2",), scale=1.8)
    # caisse et salon sous la mezzanine ouest
    for z in range(-100, -76):
        P(-55, F + 1, z, "dark_oak_planks" if z % 4 else "stripped_dark_oak_log[axis=y]")
        P(-55, F + 2, z, "iron_bars")
        P(-55, F + 3, z, "gold_block")
    td(-54.4, F + 5.2, -87.5, '{text:"CAISSE",color:"gold",bold:true}', scale=1.6, bb="fixed", yaw=-90)
    for z in (-96, -88, -80):
        pnj(-57.5, F + 1, z + 0.5, -90, "croupiere", prenom(z))
    for z in (-112, -70):
        for dz in (-1, 0, 1):
            P(-58, F + 1, z + dz, "red_wool"); P(-59, F + 1, z + dz, "red_wool"); P(-59, F + 2, z + dz, "red_wool")
        P(-56, F + 1, z, "dark_oak_fence"); P(-56, F + 2, z, "spruce_pressure_plate")
    # coin du magicien
    BX(-52, F + 1, -62, -48, F + 1, -58, "purple_carpet")
    P(-50, F + 1, -60, "enchanting_table")
    td(-49.5, F + 4.8, -59.5, '{text:"Le Grand Zarbi, magicien",color:"light_purple",italic:true}', scale=0.9)
    pnj(-49.5, F + 1, -61.0, 0, "magicien", "Zarbi")
    # serveuses dans les allées
    for i, (x, z) in enumerate(((-37, -60), (-23, -86), (5, -70), (30, -64), (30, -90), (50, -60))):
        pnj(x + 0.5, F + 1, z + 0.5, (i * 90) % 360 - 180, "serveuse", ["Cindy", "Lola", "Nadine", "Vanessa", "Mylène", "Sabrina"][i])
    # vigiles dans la salle
    pnj(-3.5, F + 1, -63.5, 180, "vigile", "Didier"); pnj(4.5, F + 1, -63.5, 180, "vigile", "Franck")
    # plantes et lampadaires
    for x, z in ((-12, -62), (11, -62), (-12, -118), (12, -118), (-48, -64), (47, -64)):
        P(x, F + 1, z, "potted_bamboo")
    for x, z in ((-36, -62), (-22, -62), (22, -62), (36, -62)):
        lampadaire(x, z, F + 1)
    for i, (x, z) in enumerate(((-9, -71), (8, -71), (-9, -102), (8, -102))):
        carrousel(x, z, 100 + 4 * i, jeu=1 if z == -71 else 7)
    jardin_hotel()


def jardin_hotel():
    """Abords nord de l'hôtel (au sol, autour de la tour) : allée, palmiers, bassin, lampadaires."""
    BX(-3, F - 1, -150, 2, F - 1, -144, "red_concrete")
    for z in (-148, -140, -132):
        for x in (-22, 21):
            palmier(x, F, z)
    for x in (-40, -30, 30, 40):
        palmier(x, F, -128)
    for cx in (-26, 25):
        BX(cx - 3, F, -146, cx + 3, F, -138, "smooth_quartz")
        BX(cx - 2, F, -145, cx + 2, F, -139, "water")
        BX(cx - 2, F - 1, -145, cx + 2, F - 1, -139, "prismarine_bricks")
        P(cx, F - 1, -142, "sea_lantern"); P(cx, F + 1, -142, "gold_block"); P(cx, F + 2, -142, "water")
    for x in range(-56, 57, 8):
        lampadaire(x, -124, F)


def interieur(x, y, z, t):
    if y <= F + 2:
        b = "dark_oak_planks"
    elif y == F + 3:
        b = "gold_block"
    elif t % 6 == 0:
        b = "stripped_dark_oak_log[axis=y]"
        if y in (F + 7, F + 14):
            b = "ochre_froglight"
    elif y >= PL - 2:
        b = "dark_oak_planks"
    else:
        b = "red_terracotta"
    P(x, y, z, b)


def fontaine(cx, cz):
    """Fontaine du jackpot (12/12/2026) : bassin rond à margelle de quartz et d'or, vasque intermédiaire en surplomb,
    colonne dorée et coupe sommitale qui déborde en cascade dans la vasque. L'eau est contenue à chaque étage
    (posée en dernier par le moteur, quand tout est en place)."""
    def d(x, z):
        return math.hypot(x - cx, z - cz)
    R = 5.5
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            r = d(x, z)
            if r > R:
                continue
            ang = math.degrees(math.atan2(z - cz, x - cx)) % 45
            if r > R - 1:                                   # margelle : quartz, pilastres d'or tous les 45°
                pil = ang < 8 or ang > 37
                P(x, F, z, "chiseled_quartz_block")
                P(x, F + 1, z, "gold_block" if pil else "quartz_bricks")
                P(x, F + 2, z, "smooth_quartz_slab[type=bottom]" if not pil else "gold_block")
                if pil:
                    P(x, F + 3, z, "end_rod[facing=up]")
            else:                                           # bassin : fond en prismarine, couronne de lanternes marines
                P(x, F, z, "sea_lantern" if abs(r - 3.6) < 0.5 else "dark_prismarine" if r > 3 else "prismarine_bricks")
                P(x, F + 1, z, "water")
                P(x, F + 2, z, "air")
    # colonne de la vasque (rayon 2) puis vasque en surplomb (rayon 3) à F+4
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 4):
            r = d(x, z)
            if r <= 2.0:
                for y in range(F + 1, F + 4):
                    P(x, y, z, "quartz_pillar[axis=y]" if r > 1.2 else "gold_block")
            if 2.0 < r <= 3.2:
                P(x, F + 3, z, "smooth_quartz_slab[type=top]")
                P(x, F + 4, z, "gold_block" if (x + z) % 2 == 0 else "smooth_quartz")
                P(x, F + 5, z, "smooth_quartz_slab[type=bottom]")
            elif r <= 2.0:
                P(x, F + 4, z, "water")
    # colonne centrale dorée et coupe sommitale qui déborde
    BX(cx, F + 4, cz, cx, F + 7, cz, "gold_block")
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            P(x, F + 8, z, "gold_block" if (x, z) != (cx, cz) else "sea_lantern")
    P(cx, F + 9, cz, "water")
    for dx, dz in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        P(cx + dx, F + 7, cz + dz, "end_rod[facing=down]")
    # jets en particules (spectacle léger chaque seconde)
    M_.ANIM += [
        f"particle minecraft:splash {cx + 0.5} {F + 10.2} {cz + 0.5} 0.4 0.6 0.4 0.3 30 force",
        f"particle minecraft:falling_water {cx + 0.5} {F + 6} {cz + 0.5} 2.6 0.2 2.6 0 40 force",
        f"particle minecraft:bubble_pop {cx + 0.5} {F + 2.1} {cz + 0.5} 3.5 0.1 3.5 0 30 force",
        f"particle minecraft:end_rod {cx + 0.5} {F + 3.5} {cz + 0.5} 5 0.5 5 0 6 force"]


def mezzanine():
    y = MZ
    zones = [(-61, -121, -52, -54), (51, -121, 60, -54), (-61, -121, 60, -111)]
    for x1, z1, x2, z2 in zones:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if -14 <= x <= 13 and z >= -121 and x1 == -61 and x2 == 60:
                    continue               # trou au-dessus de la scène
                P(x, y, z, "dark_oak_planks")
                P(x, y + 1, z, "purple_carpet" if (x < -14 and z <= -111) or (x <= -52) else "red_carpet")
    # garde-corps (clôtures + lisse dorée sous) sur le bord intérieur
    for z in range(-110, -54):
        P(-52, y - 1, z, "gold_block"); P(51, y - 1, z, "gold_block")
        if not -110 <= z <= -105:
            P(-52, y + 1, z, "dark_oak_fence"); P(51, y + 1, z, "dark_oak_fence")
    for x in range(-51, 51):
        if -15 < x < 14:
            continue
        P(x, y - 1, -111, "gold_block")
        if not (-51 <= x <= -49 or 48 <= x <= 50):
            P(x, y + 1, -111, "dark_oak_fence")
    for z in range(-121, -110):
        P(-15, y + 1, z, "dark_oak_fence"); P(14, y + 1, z, "dark_oak_fence")
    # escaliers monumentaux (ouest et est) vers la mezzanine
    for xs, sens in ((-51, -1), (48, 1)):
        for k in range(1, 10):
            z = -95 - k
            for x in range(xs, xs + 3):
                P(x, F + k, z, "dark_oak_stairs[facing=north]")
                BX(x, F + 1, z, x, F + k - 1, z, "dark_oak_planks")
        for x in range(xs, xs + 3):
            BX(x, F + 1, -105, x, MZ - 1, -110, "dark_oak_planks")
            for z in range(-110, -104):
                P(x, MZ, z, "dark_oak_planks"); P(x, MZ + 1, z, "red_carpet")
        for k in range(1, 10):
            for x in (xs - 1, xs + 3):
                P(x, F + k + 1, -95 - k, "dark_oak_fence")
                P(x, F + k, -95 - k, "gold_block")
    # salon VIP (mezzanine nord-ouest) : canapés, table de blackjack privée, machines dorées
    td(-37.5, MZ + 6.5, -110.5, '{text:"SALON VIP",color:"light_purple",bold:true}', scale=1.8)
    table_blackjack(-37, -116, 20, croupier_nord=True, y0=MZ)
    for x0 in (-28, -22):
        for x in range(x0, x0 + 4):
            P(x, MZ + 1, -120, "dark_oak_stairs[facing=north]")
        P(x0 + 1, MZ + 1, -118, "dark_oak_fence"); P(x0 + 1, MZ + 2, -118, "potted_flowering_azalea_bush")
    for x in (-51, -48, -45):
        machine_vip(x, -120)
    pnj(-30.5, MZ + 1, -114.5, 180, "showgirl", "Rosalie")
    pnj(-44.5, MZ + 1, -113.5, 90, "vigile", "Bruno")
    # balcon est : lounge
    for z in (-100, -90, -80, -70):
        P(57, MZ + 1, z, "dark_oak_fence"); P(57, MZ + 2, z, "spruce_pressure_plate")
        P(58, MZ + 1, z, "red_wool"); P(56, MZ + 1, z, "red_wool")


def machine_vip(x, z):
    machine(x, z, "s", 7, lev=1, y0=MZ, marquee="amethyst_block")


def scene_bar_ascenseur():
    # scène (nord, x -12..11, z -121..-113), estrade en y = F + 1
    BX(-12, F + 1, -121, 11, F + 1, -113, "dark_oak_planks")
    BX(-12, F + 1, -112, 11, F + 1, -112, "dark_oak_stairs[facing=south]")
    BX(-13, F + 2, -121, -13, MZ + 6, -113, "red_wool"); BX(12, F + 2, -121, 12, MZ + 6, -113, "red_wool")
    BX(-12, F + 2, -121, 11, MZ + 6, -121, "black_wool")
    BX(-13, MZ + 7, -121, 12, MZ + 7, -112, "gold_block")
    for x in range(-12, 12, 3):
        P(x, MZ + 6, -113, "pearlescent_froglight")
        P(x, F + 2, -113, "end_rod[facing=up]")
    for x in range(-11, 11, 2):
        P(x, F + 2, -120, "sea_lantern")
    td(0.5, MZ + 9.5, -111.5, '{text:"★ LE SHOW ★",color:"gold",bold:true}', scale=2.0)
    pnj(0.5, F + 2, -117.5, 0, "chanteur", "Johnny")
    pnj(-6.5, F + 2, -116.5, 0, "showgirl", "Loulou"); pnj(7.5, F + 2, -116.5, 0, "showgirl", "Fifi")
    # mur des records au-dessus de la scène
    td(0.5, PL - 4.5, -120.4, '{text:"Plus gros gain"}', ("casino.rec",), scale=2.4, bb="fixed", yaw=0)
    # bar sous la mezzanine est (comptoir en x = 54)
    for z in range(-102, -70):
        P(54, F + 1, z, "stripped_dark_oak_log[axis=y]" if z % 5 == 0 else "dark_oak_planks")
        P(54, F + 2, z, "polished_blackstone_slab[type=bottom]")
        P(52, F + 1, z, "dark_oak_fence") if z % 2 == 0 else None
        P(52, F + 2, z, "red_carpet") if z % 2 == 0 else None
        P(59, F + 1, z, "barrel[facing=west]"); P(59, F + 2, z, "dark_oak_slab[type=top]")
        P(59, F + 3, z, ["brewing_stand", "potted_red_tulip", "decorated_pot", "glass"][z % 4])
        P(59, F + 5, z, "ochre_froglight" if z % 4 == 0 else "dark_oak_planks")
    td(53.5, F + 6.0, -86.5, '{text:"BAR",color:"aqua",bold:true}', scale=2.0)
    for z in (-96, -86, -76):
        pnj(56.5, F + 1, z + 0.5, 90, "barman", prenom(z))
    # ascenseur vitré (x 54..56, z -66..-64) jusqu'au plafond
    for y in range(F + 1, PL):
        for x in range(54, 57):
            for z in range(-66, -63):
                if x in (54, 56) or z in (-66, -64):
                    P(x, y, z, "gold_block" if (x in (54, 56) and z in (-66, -64)) else "glass")
                else:
                    P(x, y, z, "air")
    BX(55, MZ, -65, 55, MZ, -65, "air")
    BX(54, F + 7, -66, 56, F + 9, -64, "gold_block"); BX(55, F + 8, -65, 55, F + 8, -65, "sea_lantern")
    td(53.4, F + 3.5, -64.5, '{text:"ASCENSEUR",color:"gold",bold:true}', scale=0.8)


def tour():
    """Tour en Y : noyau rond + trois ailes, gradins aux extrémités, façade or et verre à fenêtres allumées."""
    cx, cz = 0, -135
    BASE = TOIT
    HMAX = 196
    ailes = [(0, -1), (-math.sin(math.radians(60)), math.cos(math.radians(60))), (math.sin(math.radians(60)), math.cos(math.radians(60)))]
    LONG = [14, 34, 34]
    haut = {}
    for x in range(XMIN, XMAX + 1):
        for z in range(ZMIN, ZMAX + 1):
            d = math.hypot(x - cx, z - cz)
            hh = 0
            if d <= 8.5:
                hh = HMAX
            for (ux, uz), L in zip(ailes, LONG):
                t = (x - cx) * ux + (z - cz) * uz
                perp = abs(-(x - cx) * uz + (z - cz) * ux)
                if 0 <= t <= L and perp <= 5.5:
                    f = t / L
                    hw = HMAX - 6 if f < 0.55 else HMAX - 22 if f < 0.8 else HMAX - 40
                    hh = max(hh, hw)
            if hh:
                haut[(x, z)] = hh
    for (x, z), hh in haut.items():
        y0 = BASE if -122 <= z <= -53 else F
        for y in range(y0, hh + 1):
            expo = y == hh
            if not expo:
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if haut.get((x + dx, z + dz), 0) < y:
                        expo = True
                        break
            if not expo:
                continue
            if y == hh:
                b = "smooth_quartz"
                bord = any(haut.get((x + dx, z + dz), 0) < hh for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if bord:
                    b = "gold_block"
            elif y <= y0 + 2:
                b = "polished_blackstone_bricks" if y0 == F else "gold_block"
            elif (y - y0) % 4 == 0:
                b = "gold_block"
            else:
                r = h(x * 7 + y, z, 3)
                b = "yellow_stained_glass"
                if r < 26:
                    b = "ochre_froglight"
                elif r < 32:
                    b = "shroomlight"
                elif r < 36:
                    b = "pearlescent_froglight"
            P(x, y, z, b)
    # ailerons dorés verticaux aux extrémités des ailes
    for (ux, uz), L in zip(ailes, LONG):
        x = round(cx + ux * (L + 1)); z = round(cz + uz * (L + 1))
        top = HMAX - 40
        for y in range(BASE if -122 <= z <= -53 else F, top + 6):
            P(x, y, z, "gold_block" if y % 6 else "ochre_froglight")
    # hall de l'hôtel au pied de la tour (aile nord, au sol) : entrée vitrée
    for x in range(-4, 5):
        for y in range(F + 1, F + 5):
            P(x, y, -150, "glass")
    BX(-5, F + 5, -150, 5, F + 5, -150, "gold_block")
    td(0.5, F + 7.0, -149.4, '{text:"HÔTEL",color:"gold",bold:true}', scale=2.0, bb="fixed", yaw=180, fond=False)
    # couronne et flèche
    for y in range(HMAX + 1, HMAX + 4):
        for a in range(0, 360, 10):
            r = 8 - (y - HMAX - 1) * 2
            P(cx + round(r * math.cos(math.radians(a))), y, cz + round(r * math.sin(math.radians(a))), "gold_block" if y % 2 else "sea_lantern")
    for y in range(HMAX + 1, YMAX + 1):
        P(cx, y, cz, "gold_block" if y < YMAX - 1 else "end_rod[facing=up]")
    for a in range(0, 360, 30):
        x = cx + round(8 * math.cos(math.radians(a))); z = cz + round(8 * math.sin(math.radians(a)))
        P(x, HMAX + 1, z, "end_rod[facing=up]")
    # le nom en lettres géantes
    # face sud : dans le creux du Y, entre les deux ailes (assez étroit pour ne pas les traverser)
    td(0.5, 152, -121.4, '{text:"LE GRAND COUILLON",color:"gold",bold:true}', scale=6.0, bb="fixed", yaw=0, fond=False)
    td(0.5, 144, -121.4, '{text:"CASINO",color:"light_purple",bold:true}', scale=5.0, bb="fixed", yaw=0, fond=False)
    td(0.5, HMAX - 14, -149.4, '{text:"LE GRAND COUILLON",color:"gold",bold:true}', scale=9.0, bb="fixed", yaw=180, fond=False)


def toit():
    """Toit-terrasse du socle : piscine, transats, parasols, palmiers, parapet à urnes lumineuses."""
    y = TOIT
    for x in range(-62, 62):
        for z in range(-122, -52):
            if G(x, y, z) is None:
                P(x, y, z, "smooth_sandstone" if (x + z) % 2 else "smooth_quartz")
    # parapet
    for x in range(-62, 62):
        for z in (-122, -53):
            P(x, y + 1, z, "smooth_quartz_slab[type=bottom]" if x % 4 else "gold_block")
            if x % 8 == 0:
                P(x, y + 2, z, "lantern")
    for z in range(-122, -52):
        for x in (-62, 61):
            P(x, y + 1, z, "smooth_quartz_slab[type=bottom]" if z % 4 else "gold_block")
            if z % 8 == 0:
                P(x, y + 2, z, "lantern")
    # piscines (ouest et est de la tour)
    for x0 in (-56, 30):
        x1 = x0 + 25
        BX(x0 - 1, y, -78, x1 + 1, y, -60, "smooth_quartz")
        BX(x0, y, -77, x1, y, -61, "water")
        BX(x0, y - 1, -77, x1, y - 1, -61, "prismarine_bricks")
        for x in range(x0, x1 + 1, 4):
            P(x, y - 1, -69, "sea_lantern")
        for x in range(x0, x1 + 1, 4):        # transats
            P(x, y + 1, -58, "white_wool"); P(x, y + 1, -57, "quartz_stairs[facing=south]")
        for x in (x0 + 2, x0 + 12, x0 + 22):  # parasols
            BX(x, y + 1, -82, x, y + 3, -82, "birch_fence")
            BX(x - 1, y + 4, -83, x + 1, y + 4, -81, "white_wool")
        for x in (x0 - 3, x1 + 3):            # palmiers
            palmier(x, y + 1, -64)
            palmier(x, y + 1, -76)
    for x in range(-60, 60, 6):               # projecteurs vers le ciel
        P(x, y + 1, -54, "end_rod[facing=up]")


def palmier(x, y, z):
    for k in range(7):
        P(x + (1 if k >= 5 else 0), y + k, z, "stripped_jungle_log[axis=y]")
    xt, yt = x + 1, y + 7
    P(xt, yt, z, "jungle_leaves[persistent=true]")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in (1, 2, 3):
            P(xt + dx * k, yt - (1 if k == 3 else 0), z + dz * k, "jungle_leaves[persistent=true]")


def eclairage():
    """Lumières invisibles (bloc light) partout où c'est vide dans la salle et sur la mezzanine : aucun coin sombre."""
    for y in (F + 3, F + 8, MZ + 3):
        for x in range(-60, 60, 5):
            for z in range(-120, -54, 5):
                if G(x, y, z) is None:
                    P(x, y, z, "light[level=15]")
    for x in range(-60, 61, 6):
        for z in range(-121, -53, 6):
            if G(x, TOIT + 2, z) is None:
                P(x, TOIT + 2, z, "light[level=15]")


def connexions():
    SOUPLE = ("stairs", "slab", "fence", "pane", "_wall", "door", "trapdoor", "lantern", "carpet", "sign", "candle",
              "pressure_plate", "ladder", "potted", "end_rod", "water", "light", "barrel", "brewing", "decorated_pot", "bars")

    def plein(b):
        return b is not None and b != "minecraft:air" and not any(k in b.split("[")[0] for k in SOUPLE)

    for (x, y, z) in set(FENCES):
        b = G(x, y, z)
        if b is None:
            continue
        n = b.split("[")[0]
        vois = {"north": G(x, y, z - 1), "south": G(x, y, z + 1), "west": G(x - 1, y, z), "east": G(x + 1, y, z)}
        if n.endswith("_fence"):
            s = ",".join(f"{d}={'true' if (v and v.split('[')[0].endswith('_fence')) or plein(v) else 'false'}" for d, v in vois.items())
        else:
            s = ",".join(f"{d}={'true' if (v and ('pane' in v or 'bars' in v)) or plein(v) else 'false'}" for d, v in vois.items())
        M_.P(x, y, z, f"{n}[{s}]")
