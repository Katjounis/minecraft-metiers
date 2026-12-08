"""Boss sauvages (07/12/2026) : 8 boss qui apparaissent dans le monde, comme un creeper ou une araignée.

Pas d'arène ni d'inscription : toutes les 5 min, un joueur en survie tiré au hasard a une chance qu'un boss apparaisse
à ~26 blocs de lui, si l'endroit et l'heure correspondent (neige la nuit, désert la nuit, jungle, Nether...).
Un seul boss sauvage vivant à la fois, 20 min de répit après chaque boss, jamais pendant un boss d'arène ou de Métiers.

Chaque boss : un mob invisible porte la vie et les coups (husk, ou phantom pour le dragon), son squelette animé le suit
(item_display, comme les boss de Métiers redessinés), un point faible qui ouvre une fenêtre de vulnérabilité, quatre
attaques annoncées (marques au sol, puis impact) et trois phases (100, 60, 30 %).
PV calés sur les joueurs à moins de 64 blocs et leur score de métiers moyen (m.total) ; les dégâts aussi (3 paliers).
Récompense à chaque victoire, pour tous ceux qui l'ont frappé : Écus, XP Chasseur, éclats de boss, points d'XP.

Préfixes : fonctions boss:sv/..., scores bs.w, tags bs.w (tout ce qui appartient aux boss sauvages).
"""
import random
from commun import NS, RP, fn, wj, js, dire, titre, DEGATS_X
from rig import Rig, snbt_matrice
import rigdp
import modele_forge, modele_glace, modele_kraken, modele_horloger, modele_jungle, modele_pharaon, modele_dragon, modele_arbre

VIDE = '{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"boss:vide"}}'
INVIS = ('active_effects:[{id:"minecraft:invisibility",duration:-1,amplifier:0b,show_particles:0b,show_icon:0b},'
         '{id:"minecraft:fire_resistance",duration:-1,amplifier:0b,show_particles:0b,show_icon:0b}]')
HB = "@e[tag=bs.w.hb,limit=1]"
VIS = "gamemode=!spectator,gamemode=!creative"


def J(r):
    return f"@a[distance=..{r},{VIS}]"


FORCE = 1.5       # 08/12/2026 : boss sauvages trop faciles, tous les coups scriptés x1,5
CRANS = (1.0, 1.25, 1.5, 1.8, 2.1)   # palier de difficulté (0 à 2) + phase (1 à 3) - 1


def coup(d):
    """Dégâts au joueur courant : cran = palier de difficulté (#tier) + phase - 1, de x1 à x2,1."""
    a = max(1, d * DEGATS_X * FORCE)
    return f"function {NS}:sv/coup {{" + ",".join(f"{'abcde'[i]}:{round(a * m)}" for i, m in enumerate(CRANS)) + "}"


def marques_joueurs(r):
    return f'execute as {J(r)} at @s run summon minecraft:marker ~ ~ ~ {{Tags:["bs.w","bs.w.mk"]}}'


def marques_ligne(r_cible, decal=0, long=20):
    """Marques en ligne depuis le boss vers le joueur le plus proche (dans le plan horizontal)."""
    return (f"execute facing entity @p[distance=..{r_cible},{VIS}] feet rotated ~{decal} 0 run function {NS}:sv/ligne{long}")


def touche(r, cmds, h=5):
    """Applique cmds (en tant que joueur) à ceux qui sont dans un carré de rayon r autour d'une marque (hauteur tolérante)."""
    return ([f"execute at @e[type=minecraft:marker,tag=bs.w.mk] positioned ~-{r} ~-2 ~-{r} as @a[dx={2 * r},dy={h},dz={2 * r},{VIS}] run tag @s add bs.wt"]
            + [f"execute as @a[tag=bs.wt] at @s run {c}" for c in cmds] + ["tag @a remove bs.wt"])


def montre(couleur, r=1.2, n=6):
    return f"execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:dust{{color:{couleur},scale:1.6}} ~ ~0.2 ~ {r} 0 {r} 0 {n} force"


FIN_MARQUES = "kill @e[type=minecraft:marker,tag=bs.w.mk]"


def sbire(mob, nom, couleur, pv, extra=""):
    return (f'summon minecraft:{mob} ~ ~ ~ {{Tags:["bs.w","bs.w.sb"],PersistenceRequired:1b,DeathLootTable:"minecraft:empty",'
            f'CustomName:{js({"text": nom, "color": couleur})},Health:{pv}f,attributes:[{{id:"minecraft:max_health",base:{pv}d}},'
            f'{{id:"minecraft:follow_range",base:40d}}]{extra}}}')


# =============================================================================================== les 8 boss
# n : numéro ; mob, echelle : hitbox ; base, par : PV de base et par joueur en plus ; vit : vitesse ; atk : dégâts de mêlée
# repos / marche : animations de déplacement ; fen : animation de la fenêtre de vulnérabilité (et sa durée en ticks)
SV = {
    "forge": dict(n=1, nom="La Forge Colossale", col="gold", bar="red", mob="husk", ech=4.5, base=450, par=169, vit=0.2, atk=9,
                  rig=modele_forge.forge, anims=modele_forge.FORGE_ANIM, repos="repos", marche="marche", fen=("refroidi", 120),
                  coul="[1.0,0.45,0.1]", lum=13,
                  sous="Vide des seaux d'eau près de lui !",
                  astuce="Son cœur brûle : vide des seaux d'eau à moins de 5 blocs de lui pour le mettre à genoux, puis frappe."),
    "glace": dict(n=2, nom="La Reine des Glaces", col="aqua", bar="blue", mob="husk", ech=3.5, base=330, par=143, vit=0.22, atk=6,
                  rig=modele_glace.glace, anims=modele_glace.GLACE_ANIM, repos="repos", marche="marche", fen=("figee", 140),
                  coul="[0.6,0.9,1.0]", lum=14,
                  sous="Brise ses 3 éclats à l'arc !",
                  astuce="Trois éclats tournent autour d'elle : casse-les à l'arc (une flèche chacun), elle se fige 12 s."),
    "kraken": dict(n=3, nom="Le Kraken des Abysses", col="light_purple", bar="purple", mob="husk", ech=3.0, base=375, par=143, vit=0.0, atk=0,
                   rig=modele_kraken.kraken, anims=modele_kraken.KRAKEN_ANIM, repos="repos", marche=None, fen=("sonne", 120),
                   coul="[0.85,0.35,0.65]", lum=12,
                   sous="Tranche 4 tentacules !",
                   astuce="Le manteau est hors d'atteinte : tranche ses 4 tentacules (bulles), il émerge sonné 10 s."),
    "horloger": dict(n=4, nom="L'Horloger fou", col="yellow", bar="yellow", mob="husk", ech=3.5, base=300, par=130, vit=0.25, atk=6,
                     rig=modele_horloger.horloger, anims=modele_horloger.HORLOGER_ANIM, repos="repos", marche="marche", fen=("arrete", 140),
                     coul="[0.9,0.75,0.35]", lum=13,
                     sous="Casse ses 3 pendules !",
                     astuce="Tant qu'une de ses 3 pendules balance, il se soigne. Casse-les toutes : il s'arrête 12 s."),
    "jungle": dict(n=5, nom="Le Golem de la Jungle", col="green", bar="green", mob="husk", ech=3.5, base=390, par=156, vit=0.24, atk=10,
                   rig=modele_jungle.golem, anims=modele_jungle.JUNGLE_ANIM, repos="repos", marche="marche", fen=("sonne", 100),
                   coul="[0.25,0.95,0.5]", lum=15,
                   sous="Fais-le foncer dans un mur !",
                   astuce="Sa pierre encaisse presque tout. Quand il charge, place-toi devant un tronc ou un mur : il reste sonné 8 s."),
    "pharaon": dict(n=6, nom="Le Pharaon maudit", col="gold", bar="yellow", mob="husk", ech=3.0, base=330, par=143, vit=0.21, atk=6,
                    rig=modele_pharaon.pharaon, anims=modele_pharaon.PHARAON_ANIM, repos="repos", marche="marche", fen=("brule", 100),
                    coul="[0.95,0.8,0.25]", lum=13,
                    sous="Mets-lui le feu !",
                    astuce="Ses bandelettes absorbent tout : enflamme-le (flèche enflammée, Aura de feu, feu, lave), il prend les coups tant qu'il brûle."),
    "dragon": dict(n=7, nom="Le Dragon de cuivre", col="dark_aqua", bar="green", mob="phantom", ech=5.0, base=360, par=143, vit=0.0, atk=7,
                   rig=modele_dragon.dragon, anims=modele_dragon.DRAGON_ANIM, repos="vol", marche=None, fen=("foudroye", 120),
                   coul="[0.5,0.95,1.0]", lum=15,
                   sous="Pose un paratonnerre quand il charge !",
                   astuce="Quand il lève la tête et charge la foudre, pose un paratonnerre près de lui : il s'écrase au sol 10 s."),
    "arbre": dict(n=8, nom="L'Arbre-Mère corrompu", col="dark_purple", bar="purple", mob="husk", ech=5.0, base=480, par=169, vit=0.17, atk=8,
                  rig=modele_arbre.arbre, anims=modele_arbre.ARBRE_ANIM, repos="repos", marche="marche", fen=("deracine", 140),
                  coul="[0.75,0.3,1.0]", lum=12,
                  sous="Arrache ses racines (hache) !",
                  astuce="Ses 3 racines-pompes (pustules violettes) le rendent intouchable : arrache-les, à la hache c'est plus rapide."),
}
ORDRE = list(SV)
IDS = {k: v["n"] for k, v in SV.items()}

# attaques : nom -> (animation, phase minimale, délai avant l'impact en ticks, durée de l'effet en ticks après l'impact)
ATTAQUES = {
    "forge": [("marteau", "marteau", 1, 28, 0), ("coulee", "coulee", 1, 30, 60), ("etincelles", "etincelles", 2, 30, 0), ("forger", "forger", 3, 26, 0)],
    "glace": [("lances", "lances", 1, 20, 0), ("prison", "prison", 1, 16, 60), ("blizzard", "blizzard", 2, 10, 60), ("sentinelles", "sentinelles", 3, 20, 0)],
    "kraken": [("etreinte", "etreinte", 1, 12, 0), ("fouet", "fouet", 1, 16, 0), ("encre", "encre", 2, 14, 0), ("tourbillon", "tourbillon", 3, 6, 60)],
    "horloger": [("ralenti", "ralenti", 1, 20, 0), ("balancier", "balancier", 1, 16, 0), ("coucou", "coucou", 2, 10, 0), ("retour", "retour", 3, 100, 0)],
    "jungle": [("charge", "charge", 1, 12, 26), ("poings", "poings", 1, 16, 0), ("epines", "epines", 2, 25, 0), ("rocher", "rocher", 3, 26, 60)],
    "pharaon": [("malediction", "malediction", 1, 18, 0), ("scarabees", "scarabees", 1, 16, 0), ("tempete", "tempete", 2, 10, 60), ("sables", "sables", 3, 20, 60)],
    "dragon": [("souffle", "souffle", 1, 25, 0), ("pique", "pique", 1, 8, 12), ("bourrasque", "bourrasque", 2, 12, 20), ("charge", "orage", 1, 0, 0)],
    "arbre": [("ronces", "ronces", 1, 25, 0), ("chute", "chute", 1, 30, 0), ("spores", "spores", 2, 24, 0), ("rejetons", "rejetons", 3, 20, 0)],
}
# temps entre deux attaques (ticks) par phase
CADENCE = {1: 70, 2: 55, 3: 40}   # 08/12/2026 : 110/90/70 avant

# récompense de chaque victoire (pour chaque joueur qui l'a frappé)
ECUS, XP_CH, ECLATS, XP = 10000, 400, 2, 400


# =============================================================================================== petits modèles
def pendule():
    R = Rig("pendule")
    o = R.art(None, (0, 0, 0), nom="corps")
    BOIS = ("bois_mort", {})
    LAITON = ("metal", {"pal": ["#b08a3a", "#c49c48", "#9a7630", "#d8b45c"], "rivet": "#f0d890", "liseré": "#6e5220"})
    R.boite(o, (0, 20, 0), (12, 40, 8), *BOIS)
    R.boite(o, (0, 2, 0), (14, 4, 10), *BOIS)
    R.boite(o, (0, 42, 0), (14, 6, 10), *LAITON)
    R.boite(o, (0, 33, 4.2), (9, 9, .4), "uni", {"c": "#efe4c6", "bruit": 8})
    R.boite(o, (0, 35, 4.6), (1, 4, .3), "uni", {"c": "#16120e", "bruit": 4})
    R.boite(o, (0, 14, 4.2), (7, 18, .4), "uni", {"c": "#1a120c", "bruit": 4})
    R.boite(o, (0, 10, 4.5), (5, 5, .4), "uni", {"c": "#ffd860", "lueur": True})
    return R


def pompe():
    R = Rig("pompe")
    o = R.art(None, (0, 0, 0), nom="corps")
    for k, (x, z, rz) in enumerate(((-6, 0, 30), (6, 2, -30), (0, -6, 0), (2, 6, 0))):
        R.boite(o, (x, 3, z), (4, 10, 4), "bois_mort", {}, r=(0 if k < 2 else (30 if z < 0 else -30), 0, rz))
    R.boite(o, (0, 10, 0), (12, 12, 12), "uni", {"c": "#c04aff", "bruit": 30, "lueur": True})
    R.boite(o, (4, 17, 2), (6, 6, 6), "uni", {"c": "#d070ff", "bruit": 30, "lueur": True})
    return R


# =============================================================================================== génération
def generer(ecrire_rp=None):
    rigs = {}
    for k, b in SV.items():
        R = b["rig"]()
        R.construire(RP, NS)
        rigs[k] = R
    PEND, POMPE = pendule(), pompe()
    PEND.construire(RP, NS)
    POMPE.construire(RP, NS)

    # ------------------------------------------------------------------ prédicats et tags
    P = f"data/{NS}/predicate/sv_"
    nuit = {"type": "minecraft:time_check", "clock": "minecraft:overworld", "value": {"min": 13000, "max": 23000}, "period": 24000}
    wj(P + "nuit.json", nuit)
    wj(P + "orage.json", {"type": "minecraft:weather_check", "thundering": True})
    wj(P + "village.json", {"type": "minecraft:location_check", "predicate": {"structures": "#minecraft:village"}})
    wj(f"data/{NS}/tags/worldgen/biome/sv_neige.json", {"values": [
        "minecraft:snowy_plains", "minecraft:ice_spikes", "minecraft:snowy_taiga", "minecraft:snowy_slopes", "minecraft:frozen_peaks",
        "minecraft:jagged_peaks", "minecraft:grove", "minecraft:frozen_river", "minecraft:snowy_beach", "minecraft:frozen_ocean"]})
    wj(f"data/{NS}/tags/worldgen/biome/sv_kraken_terre.json", {"values": [
        "#minecraft:is_beach", "#minecraft:is_river", "minecraft:swamp", "minecraft:mangrove_swamp", "minecraft:stony_shore"]})
    wj(f"data/{NS}/tags/worldgen/biome/sv_montagne.json", {"values": [
        "#minecraft:is_mountain", "minecraft:windswept_hills", "minecraft:windswept_gravelly_hills", "minecraft:windswept_forest"]})
    wj(f"data/{NS}/tags/block/traverse.json", {"values": [
        "#boss:passable", "#minecraft:replaceable", "#minecraft:leaves", "#minecraft:flowers", "#minecraft:saplings",
        "minecraft:water", "minecraft:lava", "minecraft:snow", "minecraft:vine", "minecraft:cave_air", "minecraft:void_air",
        "minecraft:torch", "minecraft:wall_torch", "minecraft:lantern", "minecraft:sugar_cane", "minecraft:bamboo", "minecraft:cocoa",
        "minecraft:sweet_berry_bush", "#minecraft:crops"]})
    wj(f"data/{NS}/tags/block/sv_herbe.json", {"values": ["minecraft:grass_block", "minecraft:moss_block", "minecraft:podzol",
                                                       "minecraft:mud", "minecraft:rooted_dirt"]})

    # conditions d'apparition (exécutées en tant que joueur, à sa position)
    COND = {
        "forge": ["execute if dimension minecraft:the_nether run return 1", "return 0"],
        "glace": ["execute unless dimension minecraft:overworld run return 0", f"execute unless predicate {NS}:sv_nuit run return 0",
                  f"execute if biome ~ ~ ~ #{NS}:sv_neige run return 1", "return 0"],
        "kraken": ["execute unless dimension minecraft:overworld run return 0",
                   "execute if entity @s[y=55,dy=15] if biome ~ ~ ~ #minecraft:is_deep_ocean run return 1",
                   f"execute if predicate {NS}:sv_nuit if biome ~ ~ ~ #{NS}:sv_kraken_terre run return 1", "return 0"],
        "horloger": ["execute unless dimension minecraft:overworld run return 0", f"execute unless predicate {NS}:sv_nuit run return 0",
                     f"execute if predicate {NS}:sv_village run return 1", "return 0"],
        "jungle": ["execute unless dimension minecraft:overworld run return 0", "execute if biome ~ ~ ~ #minecraft:is_jungle run return 1", "return 0"],
        "pharaon": ["execute unless dimension minecraft:overworld run return 0", f"execute unless predicate {NS}:sv_nuit run return 0",
                    "execute if biome ~ ~ ~ minecraft:desert run return 1", "return 0"],
        "dragon": ["execute unless dimension minecraft:overworld run return 0", "execute unless entity @s[y=90,dy=300] run return 0",
                   f"execute if biome ~ ~ ~ #{NS}:sv_montagne run return 1", "return 0"],
        "arbre": ["execute unless dimension minecraft:overworld run return 0", f"execute unless predicate {NS}:sv_nuit run return 0",
                  "execute if biome ~ ~ ~ #minecraft:is_forest run return 1", "return 0"],
    }
    for k, c in COND.items():
        fn(f"sv/cond/{k}", c)

    # ------------------------------------------------------------------ chargement, minuteurs
    fn("sv/load", [
        "scoreboard objectives add bs.w dummy", "scoreboard objectives add bs.wid dummy",
        "scoreboard objectives add bs.wx dummy", "scoreboard objectives add bs.wy dummy", "scoreboard objectives add bs.wz dummy",
        "scoreboard objectives add bs.seau minecraft.used:minecraft.water_bucket",
        "scoreboard objectives add bs.para minecraft.used:minecraft.lightning_rod",
        "scoreboard players set #100 bs.w 100", "scoreboard players set #10 bs.w 10", "scoreboard players set #3 bs.w 3", "scoreboard players set #2 bs.w 2",
        "execute unless score #on bs.w matches 0..1 run scoreboard players set #on bs.w 1",
        "execute unless score #chance bs.w matches 0..100 run scoreboard players set #chance bs.w 35",
        "execute unless score #cd bs.w matches -1000000.. run scoreboard players set #cd bs.w 300",
        "execute unless score #chk bs.w matches 0.. run scoreboard players set #chk bs.w 300",
        "execute unless score #inst bs.w matches 0.. run scoreboard players set #inst bs.w 0",
        'bossbar add boss:sauvage ""', "bossbar set boss:sauvage style notched_10", "bossbar set boss:sauvage visible false",
        # un rechargement avec un boss sauvage en vie : il disparaît proprement (ses morceaux encore chargés aussi)
        "scoreboard players set #id bs.w 0", "kill @e[tag=bs.w]"])
    fn("sv/seconde", [
        "scoreboard players remove #cd bs.w 1",
        f"execute if score #id bs.w matches 0 run kill @e[tag=bs.w]",
        f"execute if score #id bs.w matches 1.. run function {NS}:sv/actif_s",
        f"execute if score #id bs.w matches 0 run function {NS}:sv/attente"])
    fn("sv/attente", [
        "scoreboard players remove #chk bs.w 1",
        "execute if score #chk bs.w matches 1.. run return 0",
        "scoreboard players set #chk bs.w 300",
        "execute unless score #on bs.w matches 1 run return 0",
        "execute if score #cd bs.w matches 1.. run return 0",
        "execute unless score #etat bs.ev matches 0 run return 0",
        "execute if score #actif m.boss matches 1 run return 0",
        "execute if score #compte m.boss matches 1.. run return 0",
        "execute if entity @e[tag=hr.c.croque] run return 0",
        "execute store result score #r bs.w run random value 1..100",
        "execute if score #r bs.w > #chance bs.w run return 0",
        f"execute as @r[gamemode=survival] at @s run function {NS}:sv/essai"])
    # on essaie les boss dans un ordre tiré au hasard : le premier dont les conditions collent apparaît
    fn("sv/essai", ["execute store result score #r bs.w run random value 0..7"] +
       [f"execute if score #r bs.w matches {s} run return run function {NS}:sv/essai_{s}" for s in range(8)])
    for s in range(8):
        lignes = []
        for i in range(8):
            k = ORDRE[(s + i) % 8]
            lignes.append(f"execute if function {NS}:sv/cond/{k} if function {NS}:sv/placer/{k} run return 1")
        fn(f"sv/essai_{s}", lignes + ["return 0"])

    # ------------------------------------------------------------------ placement près du joueur
    fn("sv/angle", ["execute store result storage boss:w a int 1 run random value 0..359",
                    "execute store result storage boss:w y int 1 run data get entity @s Pos[1]",
                    "execute store result score #y bs.w run data get entity @s Pos[1]",
                    "scoreboard players add #y bs.w 6",
                    "execute store result storage boss:w h int 1 run scoreboard players get #y bs.w"])
    fn("sv/pos_sol", '$execute rotated $(a) 0 positioned ^ ^ ^26 run summon minecraft:marker ~ ~ ~ {Tags:["bs.w","bs.w.pos"]}')
    # 08/12/2026 : sol trouvé avec la carte des hauteurs (sans les feuilles) au lieu de spreadplayers, qui posait le
    # point sur la cime des arbres (refusé) ; les refus tuent le point sans « return » (avant, « return run kill »
    # renvoyait 1 et faisait croire à une réussite : rien n'apparaissait, sans message). Jusqu'à 8 essais d'angle.
    MK = "@e[type=minecraft:marker,tag=bs.w.pos,limit=1]"
    fn("sv/pos_sol_ok", [
        f"execute as {MK} at @s positioned over motion_blocking_no_leaves run tp @s ~ ~ ~",
        f"execute as {MK} at @s unless block ~ ~ ~ #{NS}:traverse run kill @s",
        f"execute as {MK} at @s if block ~ ~ ~ minecraft:water run kill @s",
        f"execute as {MK} at @s if block ~ ~-1 ~ #{NS}:traverse run kill @s",
        f"execute as {MK} at @s unless block ~ ~2 ~ #{NS}:traverse run kill @s",
        "execute if entity @e[type=minecraft:marker,tag=bs.w.pos] run return 1", "return 0"])
    fn("sv/pos_nether", '$execute rotated $(a) 0 positioned ^ ^ ^22 run summon minecraft:marker ~ ~ ~ {Tags:["bs.w","bs.w.pos"]}')
    fn("sv/pos_nether_m", ["$execute as @e[type=minecraft:marker,tag=bs.w.pos,limit=1] at @s run spreadplayers ~ ~ 0 3 under $(h) false @s"])
    fn("sv/pos_nether_ok", [
        f"execute as {MK} at @s unless block ~ ~ ~ #{NS}:traverse run kill @s",
        f"execute as {MK} at @s if block ~ ~-1 ~ #{NS}:traverse run kill @s",
        f"execute as {MK} at @s unless block ~ ~4 ~ #{NS}:traverse run kill @s",
        "execute if entity @e[type=minecraft:marker,tag=bs.w.pos] run return 1", "return 0"])
    fn("sv/pos_mer", '$execute positioned ~ 62 ~ rotated $(a) 0 positioned ^ ^ ^16 if block ~ ~ ~ minecraft:water if block ~ ~-6 ~ minecraft:water '
                     'if block ~ ~1 ~ #minecraft:air run summon minecraft:marker ~ 63 ~ {Tags:["bs.w","bs.w.pos"]}')
    for k in ORDRE:
        if k == "forge":
            pos = [f"function {NS}:sv/angle", f"function {NS}:sv/pos_nether with storage boss:w",
                   f"function {NS}:sv/pos_nether_m with storage boss:w", f"execute unless function {NS}:sv/pos_nether_ok run return run function {NS}:sv/placer/{k}_essai"]
        elif k == "kraken":
            # en mer si possible (surface d'un océan profond), sinon sur la terre ferme
            pos = [f"function {NS}:sv/angle", f"function {NS}:sv/pos_mer with storage boss:w",
                   f"execute unless entity @e[type=minecraft:marker,tag=bs.w.pos] run function {NS}:sv/pos_sol with storage boss:w",
                   f"execute unless entity @e[type=minecraft:marker,tag=bs.w.pos,y=63,dy=0] unless function {NS}:sv/pos_sol_ok run return run function {NS}:sv/placer/{k}_essai"]
        else:
            pos = [f"function {NS}:sv/angle", f"function {NS}:sv/pos_sol with storage boss:w",
                   f"execute unless function {NS}:sv/pos_sol_ok run return run function {NS}:sv/placer/{k}_essai"]
        if k == "dragon":
            pos.append(f"execute as {MK} at @s run tp @s ~ ~12 ~")
        fn(f"sv/placer/{k}", ["kill @e[type=minecraft:marker,tag=bs.w.pos]", "scoreboard players set #essai bs.w 0", f"return run function {NS}:sv/placer/{k}_boucle"])
        fn(f"sv/placer/{k}_essai", ["kill @e[type=minecraft:marker,tag=bs.w.pos]", "scoreboard players add #essai bs.w 1",
                                    "execute if score #essai bs.w matches 8.. run return 0", f"return run function {NS}:sv/placer/{k}_boucle"])
        fn(f"sv/placer/{k}_boucle", pos + [f"execute at {MK} run function {NS}:sv/{k}/apparaitre",
                                           "kill @e[type=minecraft:marker,tag=bs.w.pos]", "return 1"])

    # ------------------------------------------------------------------ difficulté (à la position d'apparition, en tant que joueur)
    fn("sv/difficulte", [
        f"execute store result score #n bs.w if entity @a[distance=..64,{VIS}]",
        "execute if score #n bs.w matches ..0 run scoreboard players set #n bs.w 1",
        "scoreboard players set #tot bs.w 0",
        f"execute as @a[distance=..64,{VIS}] if score @s m.total matches 0.. run scoreboard players operation #tot bs.w += @s m.total",
        "scoreboard players operation #tot bs.w /= #n bs.w",
        "scoreboard players set #tier bs.w 0",
        "execute if score #tot bs.w matches 150.. run scoreboard players set #tier bs.w 1",
        "execute if score #tot bs.w matches 400.. run scoreboard players set #tier bs.w 2"])

    def pv(base, par):
        # PV = (base + par x (joueurs - 1)) x (1 ; 1,3 ; 1,6 selon le palier), plafonné à 1000 (au-delà : Résistance)
        return [f"scoreboard players set #c bs.w {par}",
                "scoreboard players operation #max bs.w = #n bs.w", "scoreboard players remove #max bs.w 1",
                "scoreboard players operation #max bs.w *= #c bs.w", f"scoreboard players add #max bs.w {base}",
                "scoreboard players set #c bs.w 10",
                "execute if score #tier bs.w matches 1 run scoreboard players set #c bs.w 13",
                "execute if score #tier bs.w matches 2 run scoreboard players set #c bs.w 16",
                "scoreboard players operation #max bs.w *= #c bs.w", "scoreboard players operation #max bs.w /= #10 bs.w",
                "scoreboard players set #res bs.w 0",
                "execute if score #max bs.w matches 1300.. run scoreboard players set #res bs.w 1",
                "execute if score #max bs.w matches 1001.. run scoreboard players set #max bs.w 1000",
                "execute store result storage boss:w hp int 1 run scoreboard players get #max bs.w"]

    # dégâts au joueur (palier de difficulté)
    fn("sv/coup", ["scoreboard players operation #cran bs.w = #tier bs.w", "scoreboard players operation #cran bs.w += #ph bs.w",
                   "scoreboard players remove #cran bs.w 1"] +
       [f"$execute if score #cran bs.w matches {i}{'..' if i == 4 else ''} run damage @s $({'abcde'[i]}) minecraft:mob_attack by @e[tag=bs.w.hb,limit=1]"
        for i in range(5)])
    fn("sv/aura", [f"execute as {J(5)} at @s run {coup(3)}",
                   f"execute as {J(5)} at @s facing entity {HB} feet run tp @s ^ ^0.3 ^-1.2",
                   f"execute if entity {J(5)} run particle minecraft:sweep_attack ~ ~1.5 ~ 2 0.5 2 0 6 force"])
    # soin du boss : + #gain PV (plafonné)
    fn("sv/soin", ["execute store result score #hp bs.w run data get entity @s Health",
                   "scoreboard players operation #hp bs.w += #gain bs.w",
                   "execute if score #hp bs.w > #max bs.w run scoreboard players operation #hp bs.w = #max bs.w",
                   "execute store result entity @s Health float 1 run scoreboard players get #hp bs.w"])
    # marques en ligne (20 ou 14 blocs), en partant à 2 blocs devant
    for long in (14, 20):
        fn(f"sv/ligne{long}", [f'summon minecraft:marker ^ ^0.2 ^{d} {{Tags:["bs.w","bs.w.mk"]}}' for d in range(2, long + 1, 2)])

    # ------------------------------------------------------------------ boucle
    fn("sv/tick", [f"execute if score #id bs.w matches 1.. run function {NS}:sv/actif"])
    fn("sv/actif", [
        f"execute unless entity {HB} run return run function {NS}:sv/perdu",
        *[f"execute if score #id bs.w matches {b['n']} run function {NS}:sv/{k}/tick" for k, b in SV.items()],
        "execute store result bossbar boss:sauvage value run data get entity @e[tag=bs.w.hb,limit=1] Health",
        f"execute as @e[tag=bs.w.sb] run function {NS}:sv/sbire"])
    fn("sv/sbire", ["scoreboard players add @s bs.w 1", "execute if score @s bs.w matches 1200.. run kill @s"])
    fn("sv/actif_s", [
        f"execute as {HB} at @s run bossbar set boss:sauvage players @a[distance=..80]",
        "scoreboard players add #duree bs.w 1",
        f"execute as {HB} at @s unless entity @a[distance=..64,{VIS}] run scoreboard players add #seul bs.w 1",
        f"execute as {HB} at @s if entity @a[distance=..64,{VIS}] run scoreboard players set #seul bs.w 0",
        f"execute if score #seul bs.w matches 45.. run return run function {NS}:sv/depart",
        f"execute if score #duree bs.w matches 1200.. run return run function {NS}:sv/depart",
        # phases
        f"execute as {HB} store result score #hp bs.w run data get entity @s Health",
        "scoreboard players operation #pct bs.w = #hp bs.w", "scoreboard players operation #pct bs.w *= #100 bs.w",
        "scoreboard players operation #pct bs.w /= #max bs.w",
        *[f"execute if score #id bs.w matches {b['n']} as {HB} at @s run function {NS}:sv/{k}/seconde" for k, b in SV.items()],
        "scoreboard players operation #t bs.w = #duree bs.w", "scoreboard players operation #t bs.w %= #2 bs.w",
        f"execute if score #t bs.w matches 0 unless score #st bs.w matches 1 as {HB} at @s run function {NS}:sv/aura",
        *[f"execute if score #id bs.w matches {b['n']} if score #ph bs.w matches 1 if score #pct bs.w matches ..60 as {HB} at @s run function {NS}:sv/{k}/phase2"
          for k, b in SV.items()],
        *[f"execute if score #id bs.w matches {b['n']} if score #ph bs.w matches 2 if score #pct bs.w matches ..30 as {HB} at @s run function {NS}:sv/{k}/phase3"
          for k, b in SV.items()]])
    fin_commune = ["scoreboard players set #id bs.w 0", "scoreboard players set #cd bs.w 1200", "scoreboard players set #chk bs.w 300",
                   "bossbar set boss:sauvage visible false", "bossbar set boss:sauvage players", "tag @a remove bs.wt"]
    fn("sv/perdu", fin_commune + ["kill @e[tag=bs.w]"])
    fn("sv/depart", [
        f"execute as {HB} at @s run particle minecraft:large_smoke ~ ~2 ~ 1.5 2 1.5 0.02 80 force",
        *[f"execute if score #id bs.w matches {b['n']} as {HB} at @s run {dire('@a[distance=..100]', {'text': b['nom'], 'color': b['col'], 'bold': True}, (' s’en retourne d’où il vient…', 'gray'))}"
          for k, b in SV.items()],
        *fin_commune, "kill @e[tag=bs.w]"])

    # ------------------------------------------------------------------ frappe et victoire (progrès)
    wj(f"data/{NS}/advancement/sv_frappe.json", {"criteria": {"f": {"trigger": "minecraft:player_hurt_entity", "conditions": {
        "entity": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"nbt": '{Tags:["bs.w"]}'}}}}},
        "rewards": {"function": f"{NS}:sv/frappe"}})
    fn("sv/frappe", [f"advancement revoke @s only {NS}:sv_frappe", "scoreboard players operation @s bs.wid = #inst bs.w"])
    wj(f"data/{NS}/advancement/sv_tue.json", {"criteria": {"f": {"trigger": "minecraft:player_killed_entity", "conditions": {
        "entity": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"nbt": '{Tags:["bs.w.hb"]}'}}}}},
        "rewards": {"function": f"{NS}:sv/victoire"}})
    wj(f"data/{NS}/advancement/sv_hache.json", {"criteria": {"f": {"trigger": "minecraft:player_hurt_entity", "conditions": {
        "player": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"equipment": {"mainhand": {"items": "#minecraft:axes"}}}},
        "entity": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"nbt": '{Tags:["bs.w.pompe"]}'}}}}},
        "rewards": {"function": f"{NS}:sv/hache"}})
    fn("sv/hache", [f"advancement revoke @s only {NS}:sv_hache",
                    "execute at @s as @e[tag=bs.w.pompe,distance=..7,sort=nearest,limit=1] at @s run function boss:sv/hache_coup"])
    fn("sv/hache_coup", ["damage @s 8 minecraft:generic", "particle minecraft:block{block_state:\"minecraft:dark_oak_log\"} ~ ~1 ~ 0.4 0.4 0.4 0 20"])
    fn("sv/victoire", [
        f"advancement revoke @s only {NS}:sv_tue",
        "execute unless score #id bs.w matches 1.. run return 0",
        "scoreboard players operation @s bs.wid = #inst bs.w",
        *[f"execute if score #id bs.w matches {b['n']} run {dire('@a', {'text': b['nom'], 'color': b['col'], 'bold': True}, (' est vaincu par ', 'gray'), {'selector': '@s', 'color': 'white'}, (' et ses alliés !', 'gray'))}"
          for k, b in SV.items()],
        *[f"execute if score #id bs.w matches {b['n']} run function {NS}:rig/{rigs[k].nom}/jouer/rugit" for k, b in SV.items()],
        f"execute as @a if score @s bs.wid = #inst bs.w at @s run function {NS}:sv/recompense",
        "execute at @s run particle minecraft:totem_of_undying ~ ~2 ~ 2 2 2 0.3 150 force",
        "kill @e[tag=bs.w,type=!minecraft:item_display]",
        "scoreboard players set #id bs.w 0", "scoreboard players set #cd bs.w 1200", "scoreboard players set #chk bs.w 300",
        "bossbar set boss:sauvage visible false", "bossbar set boss:sauvage players",
        # on laisse le rugissement se jouer, puis le squelette part en fumée
        f"schedule function {NS}:sv/fumee 40t replace"])
    fn("sv/fumee", ["execute at @e[type=minecraft:item_display,tag=bs.w] run particle minecraft:poof ~ ~1 ~ 0.6 0.6 0.6 0.05 2 force",
                    "execute unless score #id bs.w matches 1.. run kill @e[tag=bs.w]"])
    fn("sv/recompense", [
        f"execute if score @s c.ecus matches -2147483648.. run scoreboard players add @s c.ecus {ECUS}",
        f"execute unless score @s m.afk matches 240.. if score @s m.c_bal matches -2147483648.. run scoreboard players add @s m.c_bal {XP_CH}",
        f"execute if score @s m.ecl matches -2147483648.. run scoreboard players add @s m.ecl {ECLATS}",
        f"xp add @s {XP} points",
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.9",
        *titre("@s", "VICTOIRE !", "Boss sauvage vaincu", "gold", "yellow"),
        dire("@s", ("Récompense : ", "gold"), (f"{ECUS // 1000} 000 Écus, {XP_CH} XP Chasseur, {ECLATS} éclats de boss, {XP} points d'XP.", "yellow"))])

    # ------------------------------------------------------------------ chaque boss
    for k, b in SV.items():
        R = rigs[k]
        rn = R.nom
        anims = {a: dict(v) for a, v in b["anims"].items()}
        fen_anim, fen_t = b["fen"]
        if not anims[fen_anim]["boucle"]:
            anims[fen_anim]["fige"] = True
        ids = rigdp.generer(R, anims, f"{NS}:sv/{k}/defaut", luminosite=b["lum"], view=6.0, racine=(1.0, "bs.w"))
        long_anim = {a: sum(d for d, _ in v["cles"]) for a, v in anims.items()}
        fn(f"sv/{k}/defaut", [f"execute if score #st bs.w matches 1 run return run function {NS}:rig/{rn}/jouer/{fen_anim}",
                              f"function {NS}:rig/{rn}/jouer/{b['repos']}"])

        # hitbox
        tags = js(["bs.w", "bs.w.hb", f"bs.w.{k}"])
        nom = js({"text": b["nom"], "color": b["col"], "bold": True})
        attr = (f'{{id:"minecraft:max_health",base:$(hp)d}},{{id:"minecraft:scale",base:{b["ech"]}d}},{{id:"minecraft:armor",base:4d}},'
                f'{{id:"minecraft:knockback_resistance",base:1d}},{{id:"minecraft:follow_range",base:48d}}')
        if b["vit"]:
            attr += f',{{id:"minecraft:movement_speed",base:{b["vit"]}d}}'
        if b["atk"]:
            attr += f',{{id:"minecraft:attack_damage",base:{round(b["atk"] * DEGATS_X * FORCE)}d}}'
        extra = ""
        if k == "kraken":
            extra = "NoAI:1b,NoGravity:1b,Invulnerable:1b,"
        elif k in ("forge", "glace", "dragon", "arbre"):
            extra = "Invulnerable:1b,"
        fn(f"sv/{k}/invoquer", f"$summon minecraft:{b['mob']} ~ ~ ~ {{Tags:{tags},{extra}Silent:1b,PersistenceRequired:1b,CanPickUpLoot:0b,"
                               f"DeathLootTable:\"minecraft:empty\",Health:$(hp)f,CustomName:{nom},attributes:[{attr}],{INVIS},"
                               f"equipment:{{head:{VIDE}}},drop_chances:{{head:0f}}}}")
        apparaitre = [f"function {NS}:sv/difficulte", *pv(b["base"], b["par"]),
                      f"function {NS}:sv/{k}/invoquer with storage boss:w",
                      "scoreboard players add #inst bs.w 1",
                      f"scoreboard players set #id bs.w {b['n']}",
                      "scoreboard players set #st bs.w 0", "scoreboard players set #ph bs.w 1", "scoreboard players set #atk bs.w 100",
                      "scoreboard players set #fxt bs.w 0", "scoreboard players set #dur bs.w 0", "scoreboard players set #lock bs.w 0",
                      "scoreboard players set #seul bs.w 0", "scoreboard players set #duree bs.w 0", "scoreboard players set #m bs.w 0",
                      "execute if score #res bs.w matches 1 run effect give @e[tag=bs.w.hb,limit=1] minecraft:resistance infinite 0 true",
                      f"execute at {HB} run function {NS}:rig/{rn}/invoquer",
                      f"function {NS}:rig/{rn}/jouer/rugit",
                      f"bossbar set boss:sauvage name {nom}", f"bossbar set boss:sauvage color {b['bar']}",
                      "execute store result bossbar boss:sauvage max run scoreboard players get #max bs.w",
                      "execute store result bossbar boss:sauvage value run scoreboard players get #max bs.w",
                      "bossbar set boss:sauvage visible true",
                      dire("@a", {"text": b["nom"], "color": b["col"], "bold": True}, (" est apparu près de ", "gray"), {"selector": "@s", "color": "white"},
                           (" !", "gray")),
                      *titre(f"@a[distance=..64]", b["nom"], b["sous"], b["col"], "white"),
                      dire("@a[distance=..64]", (b["astuce"], "white")),
                      "playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 1 0.7",
                      f"execute as {HB} at @s run function {NS}:sv/{k}/init"]
        fn(f"sv/{k}/apparaitre", apparaitre)
        # forcer (admin) : à côté de soi, sans condition
        fn(f"sv/forcer/{k}", [f"execute if score #id bs.w matches 1.. run return run {dire('@s', ('Un boss sauvage est déjà en vie.', 'gray'))}",
                              f"execute unless function {NS}:sv/placer/{k} run return run {dire('@s', ('Pas de place autour de toi pour ce boss (8 essais) : essaie dans un endroit plus dégagé.', 'gray'))}",
                              "return 1"])

        # tick : squelette, suivi, mécanique, attaques
        decal = "~ ~-4.5 ~" if k == "dragon" else "~ ~ ~"
        marche = ""
        etat = [f"execute if score #st bs.w matches 1 run return 0", "execute if score #lock bs.w matches 1.. run return 0"]
        if b["marche"]:
            etat += [f"execute if predicate {NS}:bouge unless score #a{rn} bs.an matches {ids[b['marche']]} run function {NS}:rig/{rn}/jouer/{b['marche']}",
                     f"execute unless predicate {NS}:bouge unless score #a{rn} bs.an matches {ids[b['repos']]} run function {NS}:rig/{rn}/jouer/{b['repos']}"]
        else:
            etat += [f"execute if score #a{rn} bs.an matches 0 run function {NS}:rig/{rn}/jouer/{b['repos']}"]
        fn(f"sv/{k}/etat", etat)
        fn(f"sv/{k}/tick", [f"function {NS}:rig/{rn}/tick", f"execute as {HB} at @s run function {NS}:sv/{k}/ia"])
        at_lignes = []
        atq = ATTAQUES[k]
        for i, (an, anim, ph, delai, dur) in enumerate(atq, start=1):
            at_lignes.append((i, an, anim, ph, delai, dur))
        fn(f"sv/{k}/ia", [
            f"tp @e[type=minecraft:item_display,tag=bs.os.{rn}] {decal} ~ 0",
            f"function {NS}:sv/{k}/meca",
            "execute if score #lock bs.w matches 1.. run scoreboard players remove #lock bs.w 1",
            f"function {NS}:sv/{k}/etat",
            # fenêtre de vulnérabilité
            f"execute if score #st bs.w matches 1 run scoreboard players remove #vt bs.w 1",
            f"execute if score #st bs.w matches 1 if score #vt bs.w matches ..0 run function {NS}:sv/{k}/fen_fin",
            # attaque en attente (marques au sol), puis effet qui dure
            f"execute if score #fxt bs.w matches 1.. run function {NS}:sv/{k}/attente",
            f"execute if score #dur bs.w matches 1.. run function {NS}:sv/{k}/duree",
            # nouvelle attaque
            "execute unless score #st bs.w matches 0 run return 0",
            "execute if score #fxt bs.w matches 1.. run return 0", "execute if score #dur bs.w matches 1.. run return 0",
            "scoreboard players remove #atk bs.w 1",
            f"execute if score #atk bs.w matches ..0 if entity {J(28)} run function {NS}:sv/{k}/attaque"])
        nb_ph = {p: [x for x in at_lignes if x[3] <= p] for p in (1, 2, 3)}
        fn(f"sv/{k}/attaque", [
            *[f"execute if score #ph bs.w matches {p} run scoreboard players set #atk bs.w {CADENCE[p]}" for p in (1, 2, 3)],
            *[f"execute if score #ph bs.w matches {p} store result score #r bs.w run random value 1..{len(nb_ph[p])}" for p in (1, 2, 3)],
            *[f"execute if score #ph bs.w matches {p} if score #r bs.w matches {j} run return run function {NS}:sv/{k}/at/{x[1]}"
              for p in (1, 2, 3) for j, x in enumerate(nb_ph[p], start=1)]])
        # lancement générique de chaque attaque : animation, verrou, minuteurs ; le détail est dans DEBUT / IMPACT / PENDANT
        for i, an, anim, ph, delai, dur in at_lignes:
            fn(f"sv/{k}/at/{an}", [f"function {NS}:rig/{rn}/jouer/{anim}", f"scoreboard players set #lock bs.w {long_anim[anim]}",
                                   f"scoreboard players set #fx bs.w {i}", f"scoreboard players set #fxt bs.w {max(1, delai)}",
                                   f"scoreboard players set #durx bs.w {dur}",
                                   *DEBUT.get((k, an), [])])
        fn(f"sv/{k}/attente", [
            "scoreboard players remove #fxt bs.w 1",
            *[f"execute if score #fx bs.w matches {i} run function {NS}:sv/{k}/montre/{an}" for i, an, *_ in at_lignes if (k, an) in MONTRE],
            f"execute if score #fxt bs.w matches ..0 run function {NS}:sv/{k}/impact"])
        for i, an, *_ in at_lignes:
            if (k, an) in MONTRE:
                fn(f"sv/{k}/montre/{an}", MONTRE[(k, an)](b))
        fn(f"sv/{k}/impact", [
            "scoreboard players operation #dur bs.w = #durx bs.w",
            *[f"execute if score #fx bs.w matches {i} run function {NS}:sv/{k}/fx/{an}" for i, an, *_ in at_lignes],
            f"execute if score #durx bs.w matches ..0 run function {NS}:sv/{k}/fin_attaque"])
        for i, an, *_ in at_lignes:
            fn(f"sv/{k}/fx/{an}", IMPACT.get((k, an), ["return 0"]))
        fn(f"sv/{k}/duree", [
            "scoreboard players remove #dur bs.w 1",
            *[f"execute if score #fx bs.w matches {i} run function {NS}:sv/{k}/dur/{an}" for i, an, *_ in at_lignes if (k, an) in PENDANT],
            f"execute if score #dur bs.w matches ..0 run function {NS}:sv/{k}/fin_attaque"])
        for i, an, *_ in at_lignes:
            if (k, an) in PENDANT:
                fn(f"sv/{k}/dur/{an}", PENDANT[(k, an)])
        fn(f"sv/{k}/fin_attaque", [FIN_MARQUES, *[f"execute if score #fx bs.w matches {i} run function {NS}:sv/{k}/fin/{an}"
                                                  for i, an, *_ in at_lignes if (k, an) in FIN]])
        for i, an, *_ in at_lignes:
            if (k, an) in FIN:
                fn(f"sv/{k}/fin/{an}", FIN[(k, an)])

        # fenêtre de vulnérabilité (générique + propre au boss)
        fn(f"sv/{k}/fen_debut", [
            "scoreboard players set #st bs.w 1", f"scoreboard players set #vt bs.w {fen_t}",
            "scoreboard players set #fxt bs.w 0", "scoreboard players set #dur bs.w 0", "scoreboard players set #lock bs.w 0", FIN_MARQUES,
            *FIN_TOUT.get(k, []),
            f"function {NS}:rig/{rn}/jouer/{fen_anim}",
            *FEN_DEBUT[k],
            f"title @a[distance=..48] actionbar {js({'text': 'Il est vulnérable : frappe !', 'color': 'gold', 'bold': True})}",
            "playsound minecraft:block.anvil.land hostile @a[distance=..48] ~ ~ ~ 1 0.5",
            "playsound minecraft:entity.player.levelup hostile @a[distance=..48] ~ ~ ~ 0.6 1.6"])
        fn(f"sv/{k}/fen_fin", ["scoreboard players set #st bs.w 0", "scoreboard players set #atk bs.w 40", *FEN_FIN[k],
                               f"function {NS}:rig/{rn}/jouer/rugit", f"scoreboard players set #lock bs.w {long_anim['rugit']}"])
        fn(f"sv/{k}/init", INIT.get(k, ["return 0"]))
        fn(f"sv/{k}/meca", MECA.get(k, ["return 0"]))
        fn(f"sv/{k}/seconde", SECONDE.get(k, ["return 0"]))
        for p in (2, 3):
            fn(f"sv/{k}/phase{p}", [f"scoreboard players set #ph bs.w {p}",
                                    f"function {NS}:rig/{rn}/jouer/rugit", f"scoreboard players set #lock bs.w {long_anim['rugit']}",
                                    "playsound minecraft:entity.ravager.roar hostile @a[distance=..64] ~ ~ ~ 1.5 0.6",
                                    f"title @a[distance=..64] actionbar {js({'text': b['nom'] + ' enrage !', 'color': b['col'], 'bold': True})}",
                                    *PHASE.get((k, p), [])])

    # pièces des pendules et des pompes (modèle d'une pièce, sans animation)
    for R, nom in ((PEND, "pendule"), (POMPE, "pompe")):
        lignes = []
        for pid, nbt in rigdp.piece_simple(R, js(["bs.w", f"bs.w.{nom}d"]), luminosite=13, view=3.0):
            lignes.append("summon minecraft:item_display ~ ~ ~ {" + nbt[len('{id:"minecraft:item_display",'):])
        fn(f"sv/modele_{nom}", lignes)

    # administration
    fn("sauvage", [f"$execute if function {NS}:sv/forcer/$(id) run return 1"])
    fn("sauvage_retirer", [f"execute unless score #id bs.w matches 1.. run return run {dire('@s', ('Aucun boss sauvage en vie.', 'gray'))}",
                           f"function {NS}:sv/depart"])
    fn("sauvage_arret", ["scoreboard players set #on bs.w 0", dire("@s", ("Boss sauvages coupés.", "gray"))])
    fn("sauvage_marche", ["scoreboard players set #on bs.w 1", dire("@s", ("Boss sauvages relancés.", "gray"))])
    fn("sauvage_chance", ["$scoreboard players set #chance bs.w $(p)", dire("@s", ("Chance d'apparition enregistrée.", "gray"))])
    fn("sauvage_info", [dire("@s", ("Boss sauvage en vie : ", "gray"), {"score": {"name": "#id", "objective": "bs.w"}, "color": "yellow"},
                             (" ; répit : ", "gray"), {"score": {"name": "#cd", "objective": "bs.w"}, "color": "yellow"},
                             (" s ; prochain tirage : ", "gray"), {"score": {"name": "#chk", "objective": "bs.w"}, "color": "yellow"},
                             (" s ; chance : ", "gray"), {"score": {"name": "#chance", "objective": "bs.w"}, "color": "yellow"}, (" %.", "gray"))])
    return rigs


# =============================================================================================== détail des mécaniques
# Toutes ces fonctions tournent en tant que hitbox du boss, à sa position (sauf mention).
def _tp_orbite(tag, rayon, dy, angles, phase_score=None):
    """Place des hitbox annexes autour du boss : angle MC = lacet du boss - angle du modèle (voir modele_glace)."""
    out = ["execute store result score #yaw bs.w run data get entity @s Rotation[0] 10"]
    if phase_score:
        out += [phase_score]
    out += ["execute store result entity @e[type=minecraft:marker,tag=bs.w.piv,limit=1] Rotation[0] float 0.1 run scoreboard players get #yaw bs.w",
            "tp @e[type=minecraft:marker,tag=bs.w.piv,limit=1] ~ ~ ~"]
    for i, a in enumerate(angles):
        out.append(f"execute at @e[type=minecraft:marker,tag=bs.w.piv,limit=1] rotated ~{-a} 0 positioned ^ ^{dy} ^{rayon} "
                   f"run tp @e[tag={tag}{i},limit=1] ~ ~ ~")
    return out


PIVOT = 'summon minecraft:marker ~ ~ ~ {Tags:["bs.w","bs.w.piv"]}'


def _annexe(tag, i, mob_scale, pv, nom, couleur, extra=""):
    return (f'summon minecraft:husk ~ ~ ~ {{Tags:["bs.w","{tag}","{tag}{i}"],NoAI:1b,NoGravity:1b,Silent:1b,PersistenceRequired:1b,'
            f'DeathLootTable:"minecraft:empty",Health:{pv}f,CustomName:{js({"text": nom, "color": couleur})},'
            f'attributes:[{{id:"minecraft:max_health",base:{pv}d}},{{id:"minecraft:scale",base:{mob_scale}d}},{{id:"minecraft:knockback_resistance",base:1d}}],'
            f'{INVIS},Glowing:1b,equipment:{{head:{VIDE}}},drop_chances:{{head:0f}}{extra}}}')


INIT, MECA, SECONDE, FEN_DEBUT, FEN_FIN, FIN_TOUT = {}, {}, {}, {}, {}, {}
DEBUT, MONTRE, IMPACT, PENDANT, FIN, PHASE = {}, {}, {}, {}, {}, {}


def _montre_std(r=1.2, n=6):
    return lambda b: [f"execute if score #fxt bs.w matches ..400 run {montre(b['coul'], r, n)}"]


# ------------------------------------------------------------------------------------------------ Forge Colossale
INIT["forge"] = ["scoreboard players set #need bs.w 2", "scoreboard players operation #need bs.w += #n bs.w",
                 "scoreboard players remove #need bs.w 1", "execute if score #need bs.w matches 5.. run scoreboard players set #need bs.w 4",
                 "scoreboard players reset @a bs.seau"]
MECA["forge"] = [
    "execute if score #st bs.w matches 0 as @a[distance=..6,scores={bs.seau=1..}] run function boss:sv/forge/seau",
    "scoreboard players reset @a[scores={bs.seau=1..}] bs.seau",
    "execute if score #st bs.w matches 0 if score #m bs.w >= #need bs.w run function boss:sv/forge/fen_debut",
    "execute if score #st bs.w matches 0 run particle minecraft:flame ~ ~3.5 ~0.9 0.3 0.3 0.3 0.02 1",
    "execute if score #st bs.w matches 1 run particle minecraft:cloud ~ ~3.5 ~0.9 0.4 0.4 0.4 0.02 1"]
fn_extra = []
SECONDE["forge"] = [f"title @a[distance=..24] actionbar [{{\"text\":\"Cœur de la Forge : \",\"color\":\"gold\"}},"
                    "{\"score\":{\"name\":\"#m\",\"objective\":\"bs.w\"},\"color\":\"aqua\"},{\"text\":\" / \",\"color\":\"gray\"},"
                    "{\"score\":{\"name\":\"#need\",\"objective\":\"bs.w\"},\"color\":\"aqua\"},{\"text\":\" seaux d'eau\",\"color\":\"gold\"}]"]
FEN_DEBUT["forge"] = ["scoreboard players set #m bs.w 0", "data merge entity @s {Invulnerable:0b,NoAI:1b}",
                      "particle minecraft:cloud ~ ~4 ~ 2 2 2 0.05 120 force", "playsound minecraft:block.fire.extinguish hostile @a[distance=..48] ~ ~ ~ 2 0.6"]
FEN_FIN["forge"] = ["data merge entity @s {Invulnerable:1b,NoAI:0b}", "particle minecraft:lava ~ ~4 ~ 1.5 1.5 1.5 0 30 force"]
IMPACT[("forge", "marteau")] = [
    "particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force", "particle minecraft:flame ~ ~0.3 ~ 4 0.1 4 0.12 250 force",
    "playsound minecraft:block.anvil.land hostile @a[distance=..48] ~ ~ ~ 2 0.5", "playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1.5 0.7",
    f"execute as {J(9)} at @s if predicate boss:au_sol run {coup(10)}",
    f"execute as {J(9)} at @s if predicate boss:au_sol run effect give @s minecraft:levitation 1 3 true"]
DEBUT[("forge", "coulee")] = [marques_ligne(28), "execute if score #ph bs.w matches 2.. run " + marques_ligne(28, 28),
                              "execute if score #ph bs.w matches 2.. run " + marques_ligne(28, -28)]
MONTRE[("forge", "coulee")] = lambda b: [montre("[1.0,0.55,0.1]", 0.5, 2)]
IMPACT[("forge", "coulee")] = ["playsound minecraft:block.lava.pop hostile @a[distance=..48] ~ ~ ~ 2 0.6"]
PENDANT[("forge", "coulee")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:lava ~ ~0.2 ~ 0.6 0 0.6 0 1",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:flame ~ ~0.2 ~ 0.7 0.1 0.7 0.01 3",
    "scoreboard players operation #t bs.w = #dur bs.w", "scoreboard players operation #t bs.w %= #10 bs.w",
    *[f"execute if score #t bs.w matches 0 run {c}" for c in touche(1.4, [coup(4)])]]
DEBUT[("forge", "etincelles")] = [marques_joueurs(26)]
MONTRE[("forge", "etincelles")] = _montre_std(1.6, 8)
IMPACT[("forge", "etincelles")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:lava ~ ~0.5 ~ 1.2 0.3 1.2 0 20 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:explosion ~ ~0.5 ~ 0.5 0.2 0.5 0 2 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run playsound minecraft:entity.generic.explode hostile @a[distance=..16] ~ ~ ~ 1 1.2",
    *touche(2.5, [coup(9)]), FIN_MARQUES]
IMPACT[("forge", "forger")] = [
    "playsound minecraft:block.anvil.use hostile @a[distance=..48] ~ ~ ~ 2 0.6",
    *[f"execute positioned ^{x} ^ ^3 run " + sbire("husk", "Forgeron de fer", "gray", 24,
      ',Fire:2000s,active_effects:[{id:"minecraft:fire_resistance",duration:-1,amplifier:0b,show_particles:0b}],'
      'equipment:{head:{id:"minecraft:iron_helmet",count:1},chest:{id:"minecraft:iron_chestplate",count:1},mainhand:{id:"minecraft:iron_axe",count:1}},'
      'drop_chances:{head:0f,chest:0f,mainhand:0f}') for x in (-3, 3)]]

PHASE[("forge", 2)] = ["scoreboard players add #need bs.w 1"]

# ------------------------------------------------------------------------------------------------ Reine des Glaces
ANG3 = (0, 120, 240)
INIT["glace"] = [PIVOT, *[_annexe("bs.w.e", i, 0.6, 1, "Éclat de glace", "aqua") for i in range(3)]]
# lacet des éclats = lacet du boss - (angle propre + 3 degrés par tick de l'animation d'orbite, qui boucle en 41 ticks)
_GA = list(modele_glace.GLACE_ANIM)
MECA["glace"] = [
    "execute store result score #yaw bs.w run data get entity @s Rotation[0] 10",
    "scoreboard players set #o bs.w 0",
    f"execute if score #aglace bs.an matches {_GA.index('repos') + 1} run scoreboard players operation #o bs.w = #fglace bs.an",
    f"execute if score #aglace bs.an matches {_GA.index('marche') + 1} run scoreboard players operation #o bs.w = #fglace bs.an",
    "scoreboard players set #c bs.w 30", "scoreboard players operation #o bs.w *= #c bs.w",
    "scoreboard players operation #yaw bs.w -= #o bs.w",
    "execute store result entity @e[type=minecraft:marker,tag=bs.w.piv,limit=1] Rotation[0] float 0.1 run scoreboard players get #yaw bs.w",
    "tp @e[type=minecraft:marker,tag=bs.w.piv,limit=1] ~ ~ ~",
    *[f"execute at @e[type=minecraft:marker,tag=bs.w.piv,limit=1] rotated ~{-a} 0 positioned ^ ^5.75 ^2.75 run tp @e[tag=bs.w.e{i},limit=1] ~ ~ ~"
      for i, a in enumerate(ANG3)],
    "execute at @e[tag=bs.w.e] run particle minecraft:end_rod ~ ~0.3 ~ 0.1 0.1 0.1 0 1",
    "execute if score #st bs.w matches 0 unless entity @e[tag=bs.w.e] run function boss:sv/glace/fen_debut"]
FEN_DEBUT["glace"] = ["data merge entity @s {Invulnerable:0b,NoAI:1b}", "particle minecraft:item_snowball ~ ~5 ~ 2 1 2 0.2 80 force",
                      "playsound minecraft:block.glass.break hostile @a[distance=..48] ~ ~ ~ 2 0.6"]
FEN_FIN["glace"] = ["data merge entity @s {Invulnerable:1b,NoAI:0b}",
                    *[f"execute positioned ~ ~5.75 ~ run {_annexe('bs.w.e', i, 0.6, 1, 'Éclat de glace', 'aqua')}" for i in range(3)]]
DEBUT[("glace", "lances")] = [marques_ligne(28)]
MONTRE[("glace", "lances")] = lambda b: [montre("[0.7,0.95,1.0]", 0.5, 2)]
IMPACT[("glace", "lances")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:block{block_state:\"minecraft:packed_ice\"} ~ ~0.6 ~ 0.4 0.8 0.4 0 12 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:end_rod ~ ~1 ~ 0.2 1 0.2 0.05 3",
    "playsound minecraft:block.glass.break hostile @a[distance=..48] ~ ~ ~ 2 0.5",
    *touche(1.5, [coup(9), "effect give @s minecraft:levitation 1 4 true"]), FIN_MARQUES]
DEBUT[("glace", "prison")] = [f"tag @r[distance=..22,{VIS}] add bs.wpr"]
MONTRE[("glace", "prison")] = lambda b: ["execute at @a[tag=bs.wpr] run particle minecraft:snowflake ~ ~1 ~ 0.6 1 0.6 0 6"]
IMPACT[("glace", "prison")] = [
    'execute at @a[tag=bs.wpr] run summon minecraft:block_display ~-0.6 ~ ~-0.6 {Tags:["bs.w","bs.w.glacon"],block_state:{Name:"minecraft:ice"},'
    'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.2f,2.2f,1.2f]}}',
    "execute as @a[tag=bs.wpr] run effect give @s minecraft:slowness 3 9 true",
    "execute as @a[tag=bs.wpr] run effect give @s minecraft:jump_boost 3 200 true",
    "execute as @a[tag=bs.wpr] run effect give @s minecraft:mining_fatigue 3 2 true",
    f"execute as @a[tag=bs.wpr] at @s run {coup(4)}",
    "execute at @a[tag=bs.wpr] run playsound minecraft:block.glass.place hostile @a[distance=..16] ~ ~ ~ 1.5 0.6",
    "tag @a remove bs.wpr"]
FIN[("glace", "prison")] = ["execute at @e[tag=bs.w.glacon] run particle minecraft:block{block_state:\"minecraft:ice\"} ~0.6 ~1 ~0.6 0.5 1 0.5 0 30",
                            "kill @e[tag=bs.w.glacon]"]
FIN_TOUT["glace"] = ["kill @e[tag=bs.w.glacon]", "tag @a remove bs.wpr"]
PENDANT[("glace", "blizzard")] = [
    "particle minecraft:snowflake ~ ~3 ~ 6 2 6 0.05 30", "particle minecraft:white_ash ~ ~3 ~ 8 2 8 0 20",
    "scoreboard players operation #t bs.w = #dur bs.w", "scoreboard players operation #t bs.w %= #10 bs.w",
    f"execute if score #t bs.w matches 0 as {J(10)} run effect give @s minecraft:slowness 2 2 true",
    f"execute if score #t bs.w matches 0 as {J(10)} run effect give @s minecraft:mining_fatigue 2 1 true",
    f"execute if score #t bs.w matches 0 if score #dur bs.w matches 20 as {J(10)} at @s run {coup(3)}",
    f"execute if score #t bs.w matches 0 if score #dur bs.w matches 40 as {J(10)} at @s run {coup(3)}",
    "execute if score #t bs.w matches 0 run playsound minecraft:item.elytra.flying hostile @a[distance=..24] ~ ~ ~ 0.5 1.5"]
IMPACT[("glace", "sentinelles")] = [
    "playsound minecraft:entity.stray.ambient hostile @a[distance=..48] ~ ~ ~ 2 0.6",
    *[f"execute positioned ^{x} ^ ^{z} run " + sbire("stray", "Sentinelle de givre", "aqua", 24,
      ',equipment:{head:{id:"minecraft:chainmail_helmet",count:1},chest:{id:"minecraft:chainmail_chestplate",count:1},mainhand:{id:"minecraft:bow",count:1}},'
      'drop_chances:{head:0f,chest:0f,mainhand:0f}') for x, z in ((-3, 2), (3, 2), (0, -3))]]

# ------------------------------------------------------------------------------------------------ Kraken des Abysses
ANG_T = (22.5, 112.5, 202.5, 292.5)


def _tentacules():
    return [f"execute positioned ~ ~ ~ run {_annexe('bs.w.t', i, 1.6, '$(tp)', 'Tentacule', 'light_purple')}" for i in range(4)]


INIT["kraken"] = [PIVOT, "execute store result entity @s Rotation[0] float 1 run random value 0..359", "scoreboard players set #c bs.w 12", "scoreboard players operation #tpv bs.w = #max bs.w",
                  "scoreboard players operation #tpv bs.w /= #c bs.w", "execute if score #tpv bs.w matches ..19 run scoreboard players set #tpv bs.w 20",
                  "execute store result storage boss:w tp int 1 run scoreboard players get #tpv bs.w",
                  "function boss:sv/kraken/tentacules with storage boss:w"]
MECA["kraken"] = [
    # 08/12/2026 : il ne pivote plus vers les joueurs (ses tentacules tournaient avec lui, impossibles à viser)
    *_tp_orbite("bs.w.t", 5, 0.2, ANG_T),
    "execute at @e[tag=bs.w.t] run particle minecraft:bubble_pop ~ ~0.6 ~ 0.4 0.3 0.4 0 2",
    "execute at @e[tag=bs.w.t] run particle minecraft:dust{color:[0.85,0.35,0.65],scale:1.2} ~ ~1.2 ~ 0.3 0.4 0.3 0 1",
    "execute if score #st bs.w matches 0 unless entity @e[tag=bs.w.t] run function boss:sv/kraken/fen_debut"]
FEN_DEBUT["kraken"] = ["data merge entity @s {Invulnerable:0b}", "particle minecraft:splash ~ ~1 ~ 3 1 3 0.3 200 force",
                       "playsound minecraft:entity.elder_guardian.hurt hostile @a[distance=..48] ~ ~ ~ 2 0.6"]
FEN_FIN["kraken"] = ["data merge entity @s {Invulnerable:1b}", "function boss:sv/kraken/tentacules with storage boss:w",
                     "particle minecraft:bubble_column_up ~ ~ ~ 4 0.5 4 0.2 100 force"]
DEBUT[("kraken", "etreinte")] = [f"tag @r[distance=..18,{VIS}] add bs.wpr"]
MONTRE[("kraken", "etreinte")] = lambda b: ["execute at @a[tag=bs.wpr] run particle minecraft:squid_ink ~ ~0.5 ~ 0.6 0.3 0.6 0 4"]
IMPACT[("kraken", "etreinte")] = [
    "execute as @a[tag=bs.wpr] run ride @s dismount",
    f"execute as @a[tag=bs.wpr] at @s facing entity {HB} feet run tp @s ^ ^-1 ^3",
    f"execute as @a[tag=bs.wpr] at @s run {coup(6)}",
    "execute as @a[tag=bs.wpr] run effect give @s minecraft:slowness 3 2 true",
    "execute at @a[tag=bs.wpr] run playsound minecraft:entity.squid.squirt hostile @a[distance=..16] ~ ~ ~ 2 0.5",
    "tag @a remove bs.wpr"]
IMPACT[("kraken", "fouet")] = [
    "particle minecraft:splash ~ ~1 ~ 8 0.5 8 0.5 400 force", "playsound minecraft:entity.generic.splash hostile @a[distance=..48] ~ ~ ~ 2 0.5",
    f"execute as {J(11)} run ride @s dismount", f"execute as {J(11)} at @s run {coup(8)}",
    f"execute as {J(11)} run effect give @s minecraft:levitation 1 2 true"]
IMPACT[("kraken", "encre")] = [
    "particle minecraft:squid_ink ~ ~1 ~ 8 2 8 0.05 400 force", "playsound minecraft:entity.glow_squid.squirt hostile @a[distance=..48] ~ ~ ~ 2 0.5",
    f"execute as {J(16)} run effect give @s minecraft:blindness 6 0 true", f"execute as {J(16)} run effect give @s minecraft:slowness 6 1 true",
    *[f"execute positioned ^{x} ^ ^4 run " + sbire("drowned", "Noyé des abysses", "dark_aqua", 20,
      ',equipment:{mainhand:{id:"minecraft:trident",count:1}},drop_chances:{mainhand:0f}') for x in (-3, 3)]]
PENDANT[("kraken", "tourbillon")] = [
    "particle minecraft:bubble_column_up ~ ~0.3 ~ 6 0.2 6 0.1 30", "particle minecraft:splash ~ ~0.6 ~ 6 0.2 6 0.2 20",
    f"execute as {J(14)} at @s facing entity {HB} feet run tp @s ^ ^ ^0.22",
    "scoreboard players operation #t bs.w = #dur bs.w", "scoreboard players operation #t bs.w %= #10 bs.w",
    f"execute if score #t bs.w matches 0 as {J(14)} run ride @s dismount",
    f"execute if score #t bs.w matches 0 as {J(3.5)} at @s run {coup(5)}"]
PHASE[("kraken", 2)] = []
SECONDE["kraken"] = [
    "execute store result score #nt bs.w if entity @e[tag=bs.w.t]",
    "execute if score #st bs.w matches 0 run title @a[distance=..40] actionbar [" + js({"text": "Le manteau est intouchable : tranche les tentacules en surbrillance (", "color": "light_purple"})
    + ',{"score":{"name":"#nt","objective":"bs.w"},"color":"white","bold":true},' + js({"text": " restants)", "color": "light_purple"}) + "]"]

# ------------------------------------------------------------------------------------------------ Horloger fou
INIT["horloger"] = ["function boss:sv/horloger/pendules"]
MECA["horloger"] = ["execute at @e[tag=bs.w.pend] run particle minecraft:dust{color:[1.0,0.85,0.4],scale:1} ~ ~2.6 ~ 0.2 0.2 0.2 0 1",
                    "execute if score #st bs.w matches 0 unless entity @e[tag=bs.w.pend] run function boss:sv/horloger/fen_debut"]
SECONDE["horloger"] = [
    # il se soigne de 1,5 % de sa vie par pendule qui balance
    "execute store result score #np bs.w if entity @e[tag=bs.w.pend]",
    "scoreboard players operation #gain bs.w = #max bs.w", "scoreboard players operation #gain bs.w *= #np bs.w",
    "scoreboard players set #c bs.w 66", "scoreboard players operation #gain bs.w /= #c bs.w",
    "execute if score #st bs.w matches 0 if score #np bs.w matches 1.. as @e[tag=bs.w.hb,limit=1] at @s run function boss:sv/soin",
    "execute if score #st bs.w matches 0 if score #np bs.w matches 1.. at @e[tag=bs.w.pend] run playsound minecraft:block.note_block.hat hostile @a[distance=..20] ~ ~ ~ 1 0.6",
    # un morceau de pendule sans sa hitbox (cassée) disparaît
    "execute as @e[type=minecraft:item_display,tag=bs.w.penduled] at @s unless entity @e[tag=bs.w.pend,distance=..1] run function boss:sv/horloger/debris"]
FEN_DEBUT["horloger"] = ["data merge entity @s {NoAI:1b}", "particle minecraft:electric_spark ~ ~5 ~ 1 1 1 0.2 60 force",
                         "playsound minecraft:block.chain.break hostile @a[distance=..48] ~ ~ ~ 2 0.5"]
FEN_FIN["horloger"] = ["data merge entity @s {NoAI:0b}", "function boss:sv/horloger/pendules"]
DEBUT[("horloger", "ralenti")] = ["particle minecraft:enchant ~ ~4 ~ 3 2 3 1 120"]
IMPACT[("horloger", "ralenti")] = ["playsound minecraft:block.bell.resonate hostile @a[distance=..48] ~ ~ ~ 2 0.5",
                                   "particle minecraft:dust{color:[0.9,0.75,0.35],scale:2} ~ ~1 ~ 8 1 8 0 200 force",
                                   f"execute as {J(12)} run effect give @s minecraft:slowness 6 2 true",
                                   f"execute as {J(12)} run effect give @s minecraft:mining_fatigue 6 2 true"]
IMPACT[("horloger", "balancier")] = ["particle minecraft:sweep_attack ~ ~2 ~ 3 0.5 3 0 12 force",
                                     "playsound minecraft:entity.player.attack.sweep hostile @a[distance=..32] ~ ~ ~ 2 0.5",
                                     f"execute as {J(7)} at @s run {coup(9)}"]
IMPACT[("horloger", "coucou")] = [
    "playsound minecraft:entity.parrot.imitate.vex hostile @a[distance=..48] ~ ~ ~ 2 1.4",
    *[f"execute positioned ~ ~4 ~ run " + sbire("vex", "Coucou mécanique", "yellow", 6, ",LifeTicks:400")
      for _ in range(3)]]
DEBUT[("horloger", "retour")] = [f"execute as {J(24)} at @s run function boss:sv/horloger/marquer"]
MONTRE[("horloger", "retour")] = lambda b: ["execute as @a[tag=bs.wrt] run function boss:sv/horloger/montre_m"]
IMPACT[("horloger", "retour")] = ["execute as @a[tag=bs.wrt] run function boss:sv/horloger/ramener",
                                  "playsound minecraft:block.portal.travel hostile @a[distance=..48] ~ ~ ~ 0.4 2"]
FIN_TOUT["horloger"] = ["tag @a remove bs.wrt"]

# ------------------------------------------------------------------------------------------------ Golem de la Jungle
INIT["jungle"] = ["effect give @s minecraft:resistance infinite 3 true"]
FEN_DEBUT["jungle"] = ["effect clear @s minecraft:resistance", "data merge entity @s {NoAI:1b}",
                       "particle minecraft:block{block_state:\"minecraft:mossy_stone_bricks\"} ~ ~3 ~ 1.5 1.5 1.5 0 80 force",
                       "playsound minecraft:entity.iron_golem.damage hostile @a[distance=..48] ~ ~ ~ 2 0.5"]
FEN_FIN["jungle"] = ["effect give @s minecraft:resistance infinite 3 true", "data merge entity @s {NoAI:0b}",
                     "execute if score #res bs.w matches 1 run effect give @s minecraft:resistance infinite 3 true"]
SECONDE["jungle"] = [
    # phase 3 : il se régénère sur l'herbe et la mousse (0,5 % par seconde)
    "execute unless score #ph bs.w matches 3 run return 0",
    "scoreboard players operation #gain bs.w = #max bs.w", "scoreboard players set #c bs.w 200", "scoreboard players operation #gain bs.w /= #c bs.w",
    "execute as @e[tag=bs.w.hb,limit=1] at @s if block ~ ~-1 ~ #boss:sv_herbe run function boss:sv/soin"]
DEBUT[("jungle", "charge")] = [f"rotate @s facing entity @p[distance=..28,{VIS}] feet", "data merge entity @s {NoAI:1b}",
                               "tag @a remove bs.wch", "execute rotated as @s rotated ~ 0 run function boss:sv/ligne20"]
MONTRE[("jungle", "charge")] = lambda b: [montre("[0.25,0.95,0.5]", 0.6, 2)]
IMPACT[("jungle", "charge")] = [FIN_MARQUES, "playsound minecraft:entity.ravager.roar hostile @a[distance=..48] ~ ~ ~ 2 0.8"]
PENDANT[("jungle", "charge")] = ["execute rotated as @s rotated ~ 0 run function boss:sv/jungle/pas"]
FIN[("jungle", "charge")] = ["execute unless score #st bs.w matches 1 as @e[tag=bs.w.hb,limit=1] run data merge entity @s {NoAI:0b}",
                             "tag @a remove bs.wch"]
FIN_TOUT["jungle"] = ["tag @a remove bs.wch"]
IMPACT[("jungle", "poings")] = ["particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force",
                                "particle minecraft:block{block_state:\"minecraft:mossy_cobblestone\"} ~ ~0.3 ~ 4 0.2 4 0 120 force",
                                "playsound minecraft:entity.iron_golem.attack hostile @a[distance=..48] ~ ~ ~ 2 0.5",
                                f"execute as {J(8)} at @s if predicate boss:au_sol run {coup(9)}",
                                f"execute as {J(8)} at @s if predicate boss:au_sol run effect give @s minecraft:levitation 1 3 true"]
DEBUT[("jungle", "epines")] = [marques_joueurs(20)]
MONTRE[("jungle", "epines")] = _montre_std(1.4, 6)
IMPACT[("jungle", "epines")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:block{block_state:\"minecraft:vine\"} ~ ~1 ~ 0.6 1 0.6 0 30 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run playsound minecraft:block.sweet_berry_bush.break hostile @a[distance=..16] ~ ~ ~ 2 0.6",
    *touche(1.8, [coup(6), "effect give @s minecraft:poison 4 1 true", "effect give @s minecraft:slowness 2 6 true"]), FIN_MARQUES]
DEBUT[("jungle", "rocher")] = [f"execute at @r[distance=..26,{VIS}] run summon minecraft:marker ~ ~ ~ {{Tags:[\"bs.w\",\"bs.w.mk\",\"bs.w.cible\"]}}"]
MONTRE[("jungle", "rocher")] = _montre_std(2.5, 10)
IMPACT[("jungle", "rocher")] = [
    'summon minecraft:block_display ~ ~7 ~ {Tags:["bs.w","bs.w.roc"],teleport_duration:1,block_state:{Name:"minecraft:mossy_cobblestone"},'
    'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-1.25f,-1.25f,-1.25f],scale:[2.5f,2.5f,2.5f]}}',
    "playsound minecraft:entity.iron_golem.attack hostile @a[distance=..48] ~ ~ ~ 2 0.4"]
PENDANT[("jungle", "rocher")] = ["execute as @e[tag=bs.w.roc,limit=1] at @s facing entity @e[tag=bs.w.cible,limit=1] feet run tp @s ^ ^ ^1.2",
                                 "execute at @e[tag=bs.w.roc,limit=1] if entity @e[tag=bs.w.cible,distance=..1.6] run function boss:sv/jungle/impact_roc"]
FIN[("jungle", "rocher")] = ["kill @e[tag=bs.w.roc]", "kill @e[tag=bs.w.cible]"]
FIN_TOUT["jungle"] += ["kill @e[tag=bs.w.roc]", "kill @e[tag=bs.w.cible]"]

# ------------------------------------------------------------------------------------------------ Pharaon maudit
INIT["pharaon"] = ["effect give @s minecraft:resistance infinite 4 true"]
MECA["pharaon"] = [
    "execute store result score #feu bs.w run data get entity @s Fire",
    "execute if score #st bs.w matches 0 if score #feu bs.w matches 1.. run function boss:sv/pharaon/fen_debut",
    "execute if score #st bs.w matches 1 run particle minecraft:flame ~ ~3 ~ 0.8 1.5 0.8 0.03 4"]
FEN_DEBUT["pharaon"] = ["effect clear @s minecraft:resistance", "data merge entity @s {Fire:200s}",
                        "execute if score #ph bs.w matches 3 run scoreboard players set #vt bs.w 100",
                        "playsound minecraft:entity.blaze.shoot hostile @a[distance=..48] ~ ~ ~ 2 0.5"]
FEN_FIN["pharaon"] = ["effect give @s minecraft:resistance infinite 4 true", "data merge entity @s {Fire:0s}",
                      "particle minecraft:block{block_state:\"minecraft:sand\"} ~ ~1 ~ 1.5 1 1.5 0 100 force",
                      "playsound minecraft:block.sand.break hostile @a[distance=..48] ~ ~ ~ 2 0.5"]
DEBUT[("pharaon", "malediction")] = [f"tag @r[distance=..22,{VIS}] add bs.wpr"]
MONTRE[("pharaon", "malediction")] = lambda b: ["execute at @a[tag=bs.wpr] run particle minecraft:witch ~ ~1 ~ 0.5 1 0.5 0 3"]
IMPACT[("pharaon", "malediction")] = ["execute as @a[tag=bs.wpr] run effect give @s minecraft:hunger 15 2 true",
                                      "execute as @a[tag=bs.wpr] run effect give @s minecraft:weakness 15 1 true",
                                      "execute at @a[tag=bs.wpr] run playsound minecraft:entity.evoker.prepare_wololo hostile @a[distance=..16] ~ ~ ~ 2 0.6",
                                      "tag @a remove bs.wpr"]
FIN_TOUT["pharaon"] = ["tag @a remove bs.wpr"]
IMPACT[("pharaon", "scarabees")] = [
    "playsound minecraft:entity.silverfish.ambient hostile @a[distance=..48] ~ ~ ~ 2 0.5",
    *[f"execute at @r[distance=..18,{VIS}] positioned ~{x} ~ ~{z} run " + sbire("silverfish", "Scarabée", "gold", 8) for x, z in ((2, 0), (-2, 0), (0, 2), (0, -2))]]
PENDANT[("pharaon", "tempete")] = [
    "particle minecraft:falling_dust{block_state:\"minecraft:sand\"} ~ ~3 ~ 8 3 8 0 40",
    "particle minecraft:block{block_state:\"minecraft:sand\"} ~ ~1 ~ 6 1 6 0 20",
    f"execute as {J(14)} at @s facing entity {HB} feet run tp @s ^ ^ ^-0.18",
    "scoreboard players operation #t bs.w = #dur bs.w", "scoreboard players operation #t bs.w %= #10 bs.w",
    f"execute if score #t bs.w matches 0 as {J(14)} run effect give @s minecraft:blindness 2 0 true"]
DEBUT[("pharaon", "sables")] = [marques_joueurs(20)]
MONTRE[("pharaon", "sables")] = _montre_std(2, 8)
PENDANT[("pharaon", "sables")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:block{block_state:\"minecraft:sand\"} ~ ~0.2 ~ 1.5 0.1 1.5 0 6",
    *touche(2.5, ["effect give @s minecraft:slowness 1 4 true"]),
    "scoreboard players operation #t bs.w = #dur bs.w", "scoreboard players set #c bs.w 20", "scoreboard players operation #t bs.w %= #c bs.w",
    *[f"execute if score #t bs.w matches 0 run {c}" for c in touche(2.5, [coup(3)])]]
PHASE[("pharaon", 2)] = [f"execute positioned ^{x} ^ ^3 run " + sbire("husk", "Momie", "gold", 26) for x in (-3, 0, 3)]

# ------------------------------------------------------------------------------------------------ Dragon de cuivre
INIT["dragon"] = ["weather thunder 6000", "scoreboard players reset @a bs.para", "scoreboard players set #orage bs.w 300"]
MECA["dragon"] = [
    "data merge entity @s {Fire:0s}",
    # charge de foudre (attaque « charge ») : un paratonnerre posé près de lui la détourne
    "execute if score #st bs.w matches 2 run particle minecraft:electric_spark ~ ~1 ~ 1.5 1 1.5 0.3 8 force",
    "execute if score #st bs.w matches 2 as @a[distance=..20,scores={bs.para=1..}] run scoreboard players add #m bs.w 1",
    "scoreboard players reset @a[scores={bs.para=1..}] bs.para",
    "execute if score #st bs.w matches 2 if score #m bs.w >= #need bs.w run function boss:sv/dragon/fen_debut",
    "execute if score #st bs.w matches 2 run scoreboard players remove #ct bs.w 1",
    "execute if score #st bs.w matches 2 if score #ct bs.w matches ..0 run function boss:sv/dragon/orage_rate"]
SECONDE["dragon"] = ["execute if score #st bs.w matches 2 run title @a[distance=..40] actionbar "
                     + js({"text": "Il charge la foudre : pose un paratonnerre près de lui !", "color": "aqua", "bold": True})]
FEN_DEBUT["dragon"] = ["summon minecraft:lightning_bolt ~ ~ ~", "data merge entity @s {Invulnerable:0b,NoAI:1b}",
                       "execute positioned over motion_blocking_no_leaves run tp @s ~ ~ ~", "scoreboard players set #m bs.w 0"]
FEN_FIN["dragon"] = ["data merge entity @s {Invulnerable:1b,NoAI:0b}", "tp @s ~ ~8 ~"]
DEBUT[("dragon", "charge")] = ["scoreboard players set #st bs.w 2", "scoreboard players set #m bs.w 0", "scoreboard players reset @a bs.para",
                               "scoreboard players set #ct bs.w 60", "execute if score #ph bs.w matches 2.. run scoreboard players set #ct bs.w 40",
                               "scoreboard players set #need bs.w 1", "execute if score #ph bs.w matches 3 run scoreboard players set #need bs.w 2",
                               "data merge entity @s {NoAI:1b}", "playsound minecraft:entity.lightning_bolt.thunder hostile @a[distance=..64] ~ ~ ~ 1 1.6",
                               "scoreboard players set #fxt bs.w 0", "scoreboard players set #lock bs.w 60"]
DEBUT[("dragon", "souffle")] = [f"execute at @p[distance=..36,{VIS}] facing entity @s feet rotated ~90 0 positioned ^ ^ ^-10 run function boss:sv/ligne20"]
MONTRE[("dragon", "souffle")] = lambda b: [montre("[0.5,0.95,1.0]", 0.5, 2)]
IMPACT[("dragon", "souffle")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:electric_spark ~ ~0.5 ~ 0.5 0.5 0.5 0.3 10 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:end_rod ~ ~0.5 ~ 0.3 0.3 0.3 0.05 6 force",
    "playsound minecraft:entity.lightning_bolt.impact hostile @a[distance=..64] ~ ~ ~ 2 1.2",
    *touche(1.5, [coup(8)]), FIN_MARQUES]
DEBUT[("dragon", "pique")] = [f"tag @r[distance=..36,{VIS}] add bs.wpr", "data merge entity @s {NoAI:1b}"]
PENDANT[("dragon", "pique")] = [f"execute facing entity @a[tag=bs.wpr,limit=1] eyes run tp @s ^ ^ ^1.4",
                                f"execute as {J(3)} unless entity @s[tag=bs.wch] at @s run {coup(8)}",
                                f"tag {J(3)} add bs.wch"]
FIN[("dragon", "pique")] = ["execute unless score #st bs.w matches 1 as @e[tag=bs.w.hb,limit=1] at @s run data merge entity @s {NoAI:0b}",
                            "execute as @e[tag=bs.w.hb,limit=1] at @s run tp @s ~ ~6 ~", "tag @a remove bs.wpr", "tag @a remove bs.wch"]
IMPACT[("dragon", "bourrasque")] = ["playsound minecraft:entity.ender_dragon.flap hostile @a[distance=..64] ~ ~ ~ 3 0.6",
                                    f"execute as {J(14)} run effect give @s minecraft:levitation 1 1 true"]
PENDANT[("dragon", "bourrasque")] = ["particle minecraft:cloud ~ ~-2 ~ 5 1 5 0.2 20",
                                     f"execute as {J(14)} at @s facing entity {HB} feet run tp @s ^ ^0.05 ^-0.45"]
MONTRE[("dragon", "charge")] = _montre_std(2, 8)
IMPACT[("dragon", "charge")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:electric_spark ~ ~1 ~ 0.6 2 0.6 0.4 40 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:end_rod ~ ~1 ~ 0.3 1 0.3 0.05 10 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run playsound minecraft:entity.lightning_bolt.impact hostile @a[distance=..24] ~ ~ ~ 2 1",
    *touche(2.5, [coup(9)]), FIN_MARQUES]
FIN_TOUT["dragon"] = ["tag @a remove bs.wpr", "tag @a remove bs.wch"]

# ------------------------------------------------------------------------------------------------ Arbre-Mère corrompu
INIT["arbre"] = ["function boss:sv/arbre/pompes"]
MECA["arbre"] = ["execute at @e[tag=bs.w.pompe] run particle minecraft:dust{color:[0.75,0.3,1.0],scale:1.4} ~ ~1.2 ~ 0.4 0.4 0.4 0 1",
                 "execute if score #st bs.w matches 0 unless entity @e[tag=bs.w.pompe] run function boss:sv/arbre/fen_debut"]
SECONDE["arbre"] = [
    "execute as @e[type=minecraft:item_display,tag=bs.w.pomped] at @s unless entity @e[tag=bs.w.pompe,distance=..1] run function boss:sv/arbre/debris",
    # la sève remonte : un trait de particules de chaque pompe vers le tronc
    "execute as @e[tag=bs.w.pompe] at @s facing entity @e[tag=bs.w.hb,limit=1] feet run particle minecraft:dust{color:[0.75,0.3,1.0],scale:1} ^ ^1 ^1.5 0.2 0.2 0.2 0 3"]
FEN_DEBUT["arbre"] = ["data merge entity @s {Invulnerable:0b,NoAI:1b}",
                      "particle minecraft:block{block_state:\"minecraft:dark_oak_log\"} ~ ~2 ~ 2 1 2 0 120 force",
                      "playsound minecraft:entity.zoglin.angry hostile @a[distance=..48] ~ ~ ~ 2 0.5"]
FEN_FIN["arbre"] = ["data merge entity @s {Invulnerable:1b,NoAI:0b}", "function boss:sv/arbre/pompes"]
DEBUT[("arbre", "ronces")] = [marques_joueurs(18)]
MONTRE[("arbre", "ronces")] = _montre_std(1.4, 6)
IMPACT[("arbre", "ronces")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:block{block_state:\"minecraft:dark_oak_log\"} ~ ~1 ~ 0.6 1 0.6 0 30 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run playsound minecraft:block.wood.break hostile @a[distance=..16] ~ ~ ~ 2 0.5",
    *touche(1.8, [coup(6), "effect give @s minecraft:slowness 3 6 true", "effect give @s minecraft:jump_boost 3 200 true"]), FIN_MARQUES]
DEBUT[("arbre", "chute")] = [marques_joueurs(20), 'execute positioned ~3 ~ ~4 run summon minecraft:marker ~ ~ ~ {Tags:["bs.w","bs.w.mk"]}',
                             'execute positioned ~-4 ~ ~-2 run summon minecraft:marker ~ ~ ~ {Tags:["bs.w","bs.w.mk"]}']
MONTRE[("arbre", "chute")] = _montre_std(2, 8)
IMPACT[("arbre", "chute")] = [
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:block{block_state:\"minecraft:oak_log\"} ~ ~2 ~ 0.8 2 0.8 0 40 force",
    "execute at @e[type=minecraft:marker,tag=bs.w.mk] run playsound minecraft:block.wood.fall hostile @a[distance=..16] ~ ~ ~ 2 0.5",
    *touche(2.2, [coup(8)]), FIN_MARQUES]
IMPACT[("arbre", "spores")] = ["particle minecraft:dust{color:[0.75,0.3,1.0],scale:2} ~ ~4 ~ 6 3 6 0 200 force",
                               "particle minecraft:spore_blossom_air ~ ~4 ~ 6 3 6 0 80 force",
                               "playsound minecraft:block.slime_block.break hostile @a[distance=..48] ~ ~ ~ 2 0.5",
                               f"execute as {J(10)} run effect give @s minecraft:poison 5 1 true",
                               f"execute as {J(10)} run effect give @s minecraft:nausea 8 0 true"]
IMPACT[("arbre", "rejetons")] = [
    "playsound minecraft:entity.zombie.ambient hostile @a[distance=..48] ~ ~ ~ 2 0.5",
    *[f"execute positioned ^{x} ^ ^3 run " + sbire("zombie", "Rejeton d'écorce", "dark_purple", 16,
      ',IsBaby:1b,equipment:{head:{id:"minecraft:dark_oak_log",count:1}},drop_chances:{head:0f}') for x in (-3, 0, 3)]]


def generer_details():
    """Fonctions annexes appelées par les mécaniques ci-dessus."""
    fn("sv/forge/seau", ["scoreboard players add #m bs.w 1",
                         "execute at @e[tag=bs.w.hb,limit=1] run particle minecraft:cloud ~ ~3 ~ 1 1 1 0.05 40 force",
                         "execute at @e[tag=bs.w.hb,limit=1] run playsound minecraft:block.fire.extinguish hostile @a[distance=..32] ~ ~ ~ 1.5 0.8"])
    fn("sv/kraken/tentacules", [f"$execute positioned ~ ~ ~ run {_annexe('bs.w.t', i, 1.6, '$(tp)', 'Tentacule', 'light_purple')}" for i in range(4)])
    # pendules : 3 autour du boss, entre 8 et 15 blocs, posées au sol
    fn("sv/horloger/pendules", ["kill @e[tag=bs.w.pend]", "kill @e[tag=bs.w.penduled]",
                                *["function boss:sv/horloger/pendule_une" for _ in range(3)]])
    fn("sv/horloger/pendule_une", ["execute store result storage boss:w a int 1 run random value 0..359",
                                   "execute store result storage boss:w r int 1 run random value 8..15",
                                   "function boss:sv/horloger/pendule_m with storage boss:w"])
    fn("sv/horloger/pendule_m", ["$execute rotated $(a) 0 positioned ^ ^ ^$(r) positioned over motion_blocking_no_leaves run function boss:sv/horloger/pendule_poser"])
    pv_p = "Health:50f,attributes:[{id:\"minecraft:max_health\",base:50d},{id:\"minecraft:scale\",base:1.6d},{id:\"minecraft:knockback_resistance\",base:1d}]"
    fn("sv/horloger/pendule_poser", [
        'summon minecraft:husk ~ ~ ~ {Tags:["bs.w","bs.w.pend"],NoAI:1b,Silent:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",'
        + pv_p + ',CustomName:{"text":"Pendule","color":"yellow"},' + INVIS + ",equipment:{head:" + VIDE + "},drop_chances:{head:0f}}",
        "function boss:sv/modele_pendule",
        "particle minecraft:electric_spark ~ ~1 ~ 0.4 1 0.4 0.1 20"])
    fn("sv/horloger/debris", ["particle minecraft:block{block_state:\"minecraft:dark_oak_planks\"} ~ ~1.5 ~ 0.4 1 0.4 0 40 force",
                              "playsound minecraft:block.chain.break hostile @a[distance=..24] ~ ~ ~ 1.5 0.8", "kill @s"])
    fn("sv/horloger/marquer", ["tag @s add bs.wrt",
                               "execute store result score @s bs.wx run data get entity @s Pos[0] 10",
                               "execute store result score @s bs.wy run data get entity @s Pos[1] 10",
                               "execute store result score @s bs.wz run data get entity @s Pos[2] 10",
                               'summon minecraft:marker ~ ~ ~ {Tags:["bs.w","bs.w.mk"]}'])
    fn("sv/horloger/montre_m", ["execute at @e[type=minecraft:marker,tag=bs.w.mk] run particle minecraft:reverse_portal ~ ~1 ~ 0.3 0.8 0.3 0 3"])
    fn("sv/horloger/ramener", ["execute store result storage boss:w x double 0.1 run scoreboard players get @s bs.wx",
                               "execute store result storage boss:w y double 0.1 run scoreboard players get @s bs.wy",
                               "execute store result storage boss:w z double 0.1 run scoreboard players get @s bs.wz",
                               "function boss:sv/horloger/ramener_m with storage boss:w", "tag @s remove bs.wrt",
                               "execute at @s run particle minecraft:reverse_portal ~ ~1 ~ 0.4 1 0.4 0.2 60"])
    fn("sv/horloger/ramener_m", ["$tp @s $(x) $(y) $(z)"])
    # golem : un pas de charge (0,9 bloc), choc contre un mur = sonné
    fn("sv/jungle/pas", [
        f"execute positioned ^ ^1 ^2.2 unless block ~ ~ ~ #boss:traverse run return run function boss:sv/jungle/choc",
        f"execute positioned ^ ^3 ^2.2 unless block ~ ~ ~ #boss:traverse run return run function boss:sv/jungle/choc",
        "tp @s ^ ^ ^0.9",
        "execute at @s unless block ~ ~ ~ #boss:traverse run tp @s ~ ~1 ~",
        "execute at @s if block ~ ~-1 ~ #boss:traverse run tp @s ~ ~-1 ~",
        "execute at @s run particle minecraft:block{block_state:\"minecraft:mossy_cobblestone\"} ~ ~0.2 ~ 1 0.1 1 0 6",
        f"execute at @s as @a[distance=..2.8,{VIS},tag=!bs.wch] at @s run {coup(10)}",
        f"execute at @s as @a[distance=..2.8,{VIS},tag=!bs.wch] run effect give @s minecraft:levitation 1 2 true",
        f"execute at @s run tag @a[distance=..2.8,{VIS}] add bs.wch"])
    fn("sv/jungle/choc", ["particle minecraft:explosion_emitter ^ ^2 ^2 0 0 0 0 1 force",
                          "playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 2 0.6",
                          "function boss:sv/jungle/fen_debut"])
    fn("sv/jungle/impact_roc", [
        "execute at @e[tag=bs.w.cible,limit=1] run particle minecraft:block{block_state:\"minecraft:mossy_cobblestone\"} ~ ~1 ~ 1.5 1 1.5 0 120 force",
        "execute at @e[tag=bs.w.cible,limit=1] run particle minecraft:explosion ~ ~1 ~ 1 0.5 1 0 4 force",
        "execute at @e[tag=bs.w.cible,limit=1] run playsound minecraft:entity.generic.explode hostile @a[distance=..24] ~ ~ ~ 1.5 0.8",
        f"execute at @e[tag=bs.w.cible,limit=1] as {J(3)} at @s run {coup(10)}",
        "kill @e[tag=bs.w.roc]", "kill @e[tag=bs.w.cible]", "scoreboard players set #dur bs.w 1"])
    # dragon : charge ratée (personne n'a posé de paratonnerre) : la foudre tombe autour des joueurs
    fn("sv/dragon/orage_rate", [
        "scoreboard players set #st bs.w 0", "data merge entity @s {NoAI:0b}",
        marques_joueurs(40), "scoreboard players set #fx bs.w 4", "scoreboard players set #fxt bs.w 20", "scoreboard players set #durx bs.w 0",
        "playsound minecraft:entity.lightning_bolt.thunder hostile @a[distance=..64] ~ ~ ~ 2 0.8"])
    # arbre : pompes (3, ou 4 en phase 2+) entre 6 et 12 blocs
    fn("sv/arbre/pompes", ["kill @e[tag=bs.w.pompe]", "kill @e[tag=bs.w.pomped]",
                           *["function boss:sv/arbre/pompe_une" for _ in range(3)],
                           "execute if score #ph bs.w matches 2.. run function boss:sv/arbre/pompe_une"])
    fn("sv/arbre/pompe_une", ["execute store result storage boss:w a int 1 run random value 0..359",
                              "execute store result storage boss:w r int 1 run random value 6..12",
                              "function boss:sv/arbre/pompe_m with storage boss:w"])
    fn("sv/arbre/pompe_m", ["$execute rotated $(a) 0 positioned ^ ^ ^$(r) positioned over motion_blocking_no_leaves run function boss:sv/arbre/pompe_poser"])
    fn("sv/arbre/pompe_poser", [
        "execute store result storage boss:w pp int 1 run scoreboard players get #n bs.w",
        'summon minecraft:husk ~ ~ ~ {Tags:["bs.w","bs.w.pompe"],NoAI:1b,Silent:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",'
        'Health:60f,attributes:[{id:"minecraft:max_health",base:60d},{id:"minecraft:scale",base:0.9d},{id:"minecraft:knockback_resistance",base:1d}],'
        'CustomName:{"text":"Racine-pompe","color":"dark_purple"},' + INVIS + ",equipment:{head:" + VIDE + "},drop_chances:{head:0f}}",
        "function boss:sv/modele_pompe",
        "particle minecraft:block{block_state:\"minecraft:rooted_dirt\"} ~ ~0.5 ~ 0.6 0.3 0.6 0 30"])
    fn("sv/arbre/debris", ["particle minecraft:dust{color:[0.75,0.3,1.0],scale:2} ~ ~1 ~ 0.5 0.5 0.5 0 40 force",
                           "playsound minecraft:block.roots.break hostile @a[distance=..24] ~ ~ ~ 1.5 0.6", "kill @s"])
