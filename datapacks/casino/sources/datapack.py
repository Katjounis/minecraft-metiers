# -*- coding: utf-8 -*-
"""Génère le pack Casino : build/casino_datapack/ et casino.zip (convention de l'usine).

Une dimension à part (casino:casino) : une ville façon Las Vegas (ville.py), un casino géant (casino_bati.py), des PNJ
(pnj.py), assemblés dans une grille (monde.py) puis posés par structures .nbt tuile par tuile (moteur.py). Sept façons de perdre ses Écus
(Commerce) : machines à sous avec jackpot progressif, roulette, blackjack, pile ou face (avec quitte ou double sur
tout le solde), dés du Sept, tickets à gratter. Entrée : Commerce > Plus > Casino, ou /trigger casino.
Dépend de Commerce (scores c.ecus, c.hudv, registre commerce:j) et de Métiers (m.id).
"""
import json, os, shutil, sys, zipfile

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from monde import Monde
import moteur

NS = "casino"
ROOT = os.path.join(ICI, "..", "build", "casino_datapack")
F = f"data/{NS}/function/"
DATA_VERSION = 4903    # 26.2 (release). 26.3 = 5023 ; une valeur plus ancienne est mise à jour par le jeu, une plus récente serait refusée
DIM = "casino:casino"
if os.path.exists(ROOT):
    shutil.rmtree(ROOT)


def w(path, txt):
    if isinstance(txt, (list, tuple)):
        txt = "\n".join(txt)
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    lignes = [l.strip() for l in txt.strip().splitlines()]
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(l for l in lignes if l and not l.startswith("#")) + "\n")


def fn(nom, txt):
    w(F + nom + ".mcfunction", txt)


def wj(path, obj):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


ECU = "\ue010"
ECU_C = f'{{text:"{ECU}",font:"commerce:recette",color:"white",bold:false}}'


def T(text, col="white", bold=False):
    return f'{{text:"{text}",color:"{col}",bold:{"true" if bold else "false"},italic:false}}'


def L(*parts):
    return "[" + ",".join(['{text:""}'] + list(parts)) + "]"


def btn(label, val, width=150, tip=None):
    s = f"{{label:{label},width:{width}"
    if tip:
        s += f',tooltip:{{text:"{tip}"}}'
    return s + f',action:{{type:"run_command",command:"trigger casino set {val}"}}}}'


def msg(contents, width=310):
    return f'{{type:"minecraft:plain_message",width:{width},contents:{contents}}}'


def dlg(titre, body, actions, cols=2):
    return (f'dialog show @s {{type:"minecraft:multi_action",title:{titre},can_close_with_escape:true,pause:false,'
            f'body:[{",".join(body)}],actions:[{",".join(actions)}],columns:{cols}}}')


PREF = '{text:"[Casino] ",color:"light_purple",bold:true,italic:false}'


def dire(txt, col="gray", qui="@s"):
    return f"tellraw {qui} {L(PREF, T(txt, col))}"


S = "scoreboard players"

# ============================================================================ pack, dimension
wj("pack.mcmeta", {"pack": {"description": "Casino : machines à sous, roulette, blackjack, dés, grattage (Écus du Commerce)",
                            "min_format": 84, "max_format": 200}})
wj("data/minecraft/tags/function/load.json", {"values": [f"{NS}:load"]})
wj("data/minecraft/tags/function/tick.json", {"values": [f"{NS}:tick"]})
LIT = {"can_set_spawn": "never", "can_sleep": "never", "error_message": {"text": "On ne dort pas au casino."}}
# 12/12/2026 : type de dimension vanilla overworld (ciel normal, étoiles la nuit) ; l'ancien type sans ciel donnait un ciel violet avec les shaders
wj(f"data/{NS}/worldgen/biome/salle.json", {
    "attributes": {
        "minecraft:gameplay/natural_mob_spawns": {"argument": {"spawn_costs": {}, "spawns_by_category": {
            k: [] for k in ("ambient", "axolotls", "creature", "misc", "monster", "underground_water_creature", "water_ambient", "water_creature")}},
            "modifier": "overlay"},
        "minecraft:visual/fog_color": "#C0D8FF", "minecraft:visual/sky_color": "#78A7FF",
        "minecraft:visual/fog_start_distance": 120.0, "minecraft:visual/fog_end_distance": 320.0,
        "minecraft:audio/background_music": {"default": {"max_delay": 6000, "min_delay": 1200, "sound": "minecraft:music_disc.pigstep"}}},
    "carvers": [], "downfall": 0.0, "effects": {"water_color": "#3f2a4a"}, "features": [], "has_precipitation": False, "temperature": 0.5})
wj(f"data/{NS}/dimension/casino.json", {"type": "minecraft:overworld", "generator": {"type": "minecraft:flat", "settings": {
    "biome": f"{NS}:salle", "features": False, "lakes": False, "layers": [], "structure_overrides": []}}})

# ============================================================================ la ville : grille, modules, structures
RP = os.path.join(ICI, "..", "build", "casino_rp")
RP_ASSETS = os.path.join(RP, "assets")
if os.path.exists(RP):
    shutil.rmtree(RP)
os.makedirs(RP_ASSETS, exist_ok=True)


def ville_test(M):
    """Ville de secours (aucun module de ville) : un sol de 64 x 64, quelques jeux, la sortie."""
    M.BX(-32, 58, -32, 31, 63, 31, "stone"); M.BX(-32, 64, -32, 31, 64, 31, "polished_andesite")
    for x in range(-24, 25, 8):
        for z in range(-24, 25, 8):
            M.P(x, 65, z, "sea_lantern")
    for k, x in enumerate((-12, -8, -4)):
        M.BX(x, 65, -12, x, 67, -12, "gold_block")
        M.DEC.append((x, -12, f'summon minecraft:interaction {x + 0.5} 65 {-11.5} {{Tags:["casino.e","casino.i","casino.g1"],width:1.4f,height:3f,response:1b}}'))
    for k, (x, g) in enumerate(((4, 2), (8, 3), (12, 4), (16, 5), (20, 6))):
        M.BX(x, 65, -12, x + 1, 65, -11, "green_wool")
        M.DEC.append((x, -12, f'summon minecraft:interaction {x + 1} 65 {-11} {{Tags:["casino.e","casino.i","casino.g{g}"],width:2.4f,height:2f,response:1b}}'))
    M.DEC.append((0, 2, 'summon minecraft:interaction 0.5 65 2.5 {Tags:["casino.e","casino.i","casino.g9"],width:1.4f,height:2.5f,response:1b}'))
    M.DEC.append((0, 2, 'summon minecraft:text_display 0.5 67.6 2.5 {Tags:["casino.e"],billboard:"vertical",text:{text:"SORTIE",color:"white",bold:true}}'))
    M.DEC.append((0, -16, 'summon minecraft:text_display 0.5 69 -16 {Tags:["casino.e","casino.jack"],billboard:"vertical",text:{text:"JACKPOT"}}'))
    M.DEC.append((0, -16, 'summon minecraft:text_display 4.5 69 -16 {Tags:["casino.e","casino.rec"],billboard:"vertical",text:{text:"Record"}}'))


M = Monde()
MODS = {}
for _nom in ("ville", "casino_bati"):
    try:
        __import__(_nom).construire(M)
        MODS[_nom] = True
    except ModuleNotFoundError as e:
        if e.name != _nom:
            raise
        MODS[_nom] = False
if not any(MODS.values()):
    ville_test(M)
PNJ_FN, PNJ_DEC = {}, []
try:
    import pnj
    PNJ_FN, PNJ_DEC = pnj.generer(M, RP_ASSETS)
    MODS["pnj"] = True
except ModuleNotFoundError as e:
    if e.name != "pnj":
        raise
    MODS["pnj"] = False
M.DEC += list(PNJ_DEC)
for _nom, _l in PNJ_FN.items():
    _nom = _nom[4:] if _nom.startswith("pnj/") else _nom
    fn(f"pnj/{_nom}", _l)
if not any(k in PNJ_FN for k in ("seconde", "pnj/seconde")):
    fn("pnj/seconde", ["return 0"])
fn("ville/anim", M.ANIM or ["return 0"])
# tables de roulette à plusieurs : un marqueur d'état au centre, des sièges (armor_stand invisibles) autour
TABLES = list(getattr(M, "TABLES_ROULETTE", []))
for _k, _cx, _y, _cz, _sieges in TABLES:
    # coordonnées données en centre de bloc ; le tabouret est une dalle basse posée en y (dessus à y + 0,5)
    M.DEC.append((int(_cx // 1), int(_cz // 1), f'summon minecraft:marker {_cx} {_y} {_cz} {{Tags:["casino.e","casino.rtab","casino.rm{_k}"]}}'))
    for _sx, _sy, _sz, _yaw in _sieges:
        M.DEC.append((int(_sx // 1), int(_sz // 1), f'summon minecraft:armor_stand {_sx} {_sy + 0.3} {_sz} {{Tags:["casino.e","casino.siege","casino.st{_k}"],'
                                          f'Invisible:1b,Marker:1b,NoGravity:1b,Invulnerable:1b,Small:1b,Silent:1b,Rotation:[{_yaw}f,0f]}}'))
NTAB = max([t[0] for t in TABLES] + [0])
# tables de poker : marqueur d'état casino.ptab / casino.pm<k>, sièges casino.pks<k>_<i> (i = 1..6)
TABLES_P = list(getattr(M, "TABLES_POKER", []))
for _k, _cx, _y, _cz, _sieges in TABLES_P:
    M.DEC.append((int(_cx // 1), int(_cz // 1), f'summon minecraft:marker {_cx} {_y} {_cz} {{Tags:["casino.e","casino.ptab","casino.pm{_k}"]}}'))
    for _i, (_sx, _sy, _sz, _yaw) in enumerate(_sieges, 1):
        M.DEC.append((int(_sx // 1), int(_sz // 1), f'summon minecraft:armor_stand {_sx} {_sy + 0.3} {_sz} {{Tags:["casino.e","casino.siege","casino.pks{_k}_{_i}"],'
                                          f'Invisible:1b,Marker:1b,NoGravity:1b,Invulnerable:1b,Small:1b,Silent:1b,Rotation:[{_yaw}f,0f]}}'))
NTP = max([t[0] for t in TABLES_P] + [0])
VERSION, NTUILES = moteur.ecrire(M, ROOT, NS, fn, DIM, DATA_VERSION)

# ============================================================================ mises
MISES = [100, 1000, 10000, 100000, 1000000, 10000000]
MLAB = ["100", "1 000", "10 000", "100 000", "1 M", "10 M"]
MAX_TAPIS = 500000000                     # quitte ou double sur tout le solde : plafonné (pas de débordement des scores)
JACK_MIN = 1000000                        # le jackpot repart de là après avoir été gagné
JACK_PART = [1, 3, 10, 30, 100]           # % du jackpot gagné sur 777 selon la mise (100 ... 1 M)

OBJ = ["ca.tab", "ca.et", "ca.cd", "ca.rr", "ca.rpr", "ca.t", "ca.mise", "ca.jeu", "ca.anim", "ca.ja", "ca.r1", "ca.r2", "ca.r3", "ca.rlt", "ca.rln", "ca.m",
       "ca.bjm", "ca.bjp", "ca.bja", "ca.bjn", "ca.bjc", "ca.bjca", "ca.bjf",
       "ca.px", "ca.py", "ca.pz", "ca.pd", "ca.mk", "ca.gk", "ca.ver", "ca.hud"]
fn("load", [f"scoreboard objectives add {o} dummy" for o in OBJ] + [
    "scoreboard objectives add casino trigger",
    f"function {NS}:jeux2/load",
    f"{S} set #2 ca.t 2", f"{S} set #3 ca.t 3", f"{S} set #5 ca.t 5", f"{S} set #10 ca.t 10", f"{S} set #20 ca.t 20", f"{S} set #100 ca.t 100",
    f"{S} set #1000 ca.t 1000",
    f"execute unless score #jack ca.t matches {JACK_MIN}.. run {S} set #jack ca.t {JACK_MIN}",
    f"execute unless score #rec ca.t matches 0.. run {S} set #rec ca.t 0",
    f'execute unless data storage {NS}:d recn run data modify storage {NS}:d recn set value "personne"',
    # ville à (re)construire si son contenu a changé (empreinte des structures)
    f"execute unless score #salle ca.ver matches {VERSION} run function {NS}:ville/preparer"])

# ============================================================================ tick et seconde
fn("tick", [
    "scoreboard players enable @a casino",
    f"execute as @a[scores={{casino=1..}}] at @s run function {NS}:trig",
    f"execute as @a[scores={{ca.anim=1..}}] at @s run function {NS}:anim",
    f"execute as @e[type=minecraft:interaction,tag=casino.i] if data entity @s interaction run function {NS}:clic",
    "execute as @e[type=minecraft:interaction,tag=casino.i] if data entity @s attack run data remove entity @s attack",
    f"function {NS}:ville/tick",
    f"{S} add #tk ca.t 1",
    f"execute if score #tk ca.t matches 20.. run function {NS}:seconde"])
fn("seconde", [
    f"{S} set #tk ca.t 0",
    # mode aventure dans le casino, survie en sortant
    f"execute as @a[gamemode=survival] at @s if dimension {DIM} run function {NS}:mode_in",
    f"execute as @a[tag=casino.mode] at @s unless dimension {DIM} run function {NS}:mode_out",
    f"execute as @a at @s if dimension {DIM} run effect give @s minecraft:saturation 2 0 true",
    f"execute as @a at @s if dimension {DIM} run effect give @s minecraft:resistance 2 4 true",
    f"execute as @a at @s if dimension {DIM} if entity @s[y=0,dy=60] run function {NS}:arrivee_tp",
    f"execute as @a[scores={{ca.hud=1..}}] run function {NS}:hud_retour",
    f"function {NS}:affichages",
    f"execute as @e[type=minecraft:marker,tag=casino.rtab] at @s run function {NS}:rtab/seconde",
    f"function {NS}:jeux2/seconde",
    f"execute as @e[type=minecraft:armor_stand,tag=casino.occ] unless function {NS}:rtab/a_passager run tag @s remove casino.occ",
    f"function {NS}:pnj/seconde",
    f"execute in {DIM} positioned 0 65 0 if entity @a[distance=0..] run function {NS}:ville/anim"])
fn("mode_in", ["tag @s add casino.mode", "gamemode adventure @s"])
fn("mode_out", ["tag @s remove casino.mode", "execute if entity @s[gamemode=adventure] run gamemode survival @s"])
fn("hud_retour", [f"{S} remove @s ca.hud 1", f"execute if score @s ca.hud matches 0 run {S} set @s c.hudv -1"])

# affichages (jackpot, record) et roue de la roulette
fn("affichages", [
    f"execute store result storage {NS}:d jk int 1 run {S} get #jack ca.t",
    f"execute store result storage {NS}:d rec int 1 run {S} get #rec ca.t",
    f"function {NS}:affichages_m with storage {NS}:d",
    f"{S} add #ang ca.t 250", f"execute if score #ang ca.t matches 628.. run {S} remove #ang ca.t 628",
    f"execute as @e[type=minecraft:item_display,tag=casino.roue] run function {NS}:roue"])
fn("affichages_m", [
    f'$data merge entity @e[type=minecraft:text_display,tag=casino.jack,limit=1] {{text:[{{text:"★ JACKPOT ★\\n",color:"gold",bold:true}},{{text:"$(jk) Écus",color:"yellow",bold:true}}]}}',
    f'$execute as @e[type=minecraft:text_display,tag=casino.jack2] run data merge entity @s {{text:[{{text:"JACKPOT  ",color:"gold",bold:true}},{{text:"$(jk) Écus",color:"yellow"}}]}}',
    f'$data merge entity @e[type=minecraft:text_display,tag=casino.rec,limit=1] {{text:[{{text:"Plus gros gain\\n",color:"light_purple",bold:true}},{{text:"$(recn)\\n",color:"white"}},{{text:"+$(rec) Écus",color:"gold"}}]}}'])
fn("roue", [f"execute store result storage {NS}:t ang float 0.01 run {S} get #ang ca.t", f"function {NS}:roue_m with storage {NS}:t"])
fn("roue_m", ["$data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:$(ang),axis:[0f,1f,0f]},"
              "right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.7f,0.12f,1.7f]}}"])



# ============================================================================ entrée et sortie
fn("arrivee_tp", ["tp @s 0.5 65 -3.5 180 0"])
fn("entrer", [
    f"execute if score #salle ca.ver matches {VERSION} unless dimension {DIM} run function {NS}:sauver",
    f"execute unless score #salle ca.ver matches {VERSION} run return run " + dire("La ville du casino se construit (barre violette en haut de l’écran), réessaie dans un moment.", "gray"),
    f"execute unless dimension {DIM} in {DIM} run tp @s 0.5 65 -3.5 180 0",
    "playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 0.8",
    "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.6",
    'title @s times 5 40 10', 'title @s subtitle {text:"Faites vos jeux",color:"gold",italic:true}',
    'title @s title {text:"CASINO",color:"light_purple",bold:true}',
    f"{S} set @s ca.hud 3",
    dire("Bienvenue à Las Vegas ! Le Grand Couillon est droit devant, de l’autre côté des fontaines. Clique sur une machine ou une table pour jouer.", "light_purple")])
fn("sauver", [
    f"execute store result score @s ca.px run data get entity @s Pos[0] 10", f"execute store result score @s ca.py run data get entity @s Pos[1] 10",
    f"execute store result score @s ca.pz run data get entity @s Pos[2] 10", f"{S} set @s ca.pd 0",
    f"execute if dimension minecraft:the_nether run {S} set @s ca.pd 1", f"execute if dimension minecraft:the_end run {S} set @s ca.pd 2",
    f"execute if dimension commerce:parcelles run {S} set @s ca.pd 3"])
fn("sortir", [
    f"execute unless dimension {DIM} run return 0",
    "dialog clear @s",
    "execute unless score @s ca.px = @s ca.px run return run execute in minecraft:overworld run tp @s 0 100 0",
    f"execute store result storage {NS}:t rx double 0.1 run {S} get @s ca.px",
    f"execute store result storage {NS}:t ry double 0.1 run {S} get @s ca.py",
    f"execute store result storage {NS}:t rz double 0.1 run {S} get @s ca.pz",
    f'data modify storage {NS}:t rd set value "minecraft:overworld"',
    f'execute if score @s ca.pd matches 1 run data modify storage {NS}:t rd set value "minecraft:the_nether"',
    f'execute if score @s ca.pd matches 2 run data modify storage {NS}:t rd set value "minecraft:the_end"',
    f'execute if score @s ca.pd matches 3 run data modify storage {NS}:t rd set value "commerce:parcelles"',
    f"function {NS}:sortir_m with storage {NS}:t",
    "playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 0.8 1"])
fn("sortir_m", ["$execute in $(rd) run tp @s $(rx) $(ry) $(rz)"])

# ============================================================================ trigger et clics
JEUX = {1: "slots", 2: "roulette", 3: "bj", 4: "pile", 5: "sept", 6: "gratt", 7: "vpoker", 8: "roue", 10: "poker"}
fn("clic", [f"execute if entity @s[tag=casino.g2] run function {NS}:rtab/clic", f"execute if entity @s[tag=casino.g10] run function {NS}:pk/clic"] + [f"execute if entity @s[tag=casino.g{g}] on target at @s run function {NS}:{n}/ouvrir" for g, n in JEUX.items()] + [
    f"execute if entity @s[tag=casino.g9] on target at @s run function {NS}:sortir",
    "data remove entity @s interaction", "data remove entity @s attack"])
for g, n in JEUX.items():
    fn(f"{n}/ouvrir", ["execute if score @s ca.anim matches 1.. run return 0",
                       'data modify storage casino:d rt set value ""', f"{S} set @s ca.jeu {g}",
                       "playsound minecraft:block.note_block.bell master @s ~ ~ ~ 0.5 1.6", f"function {NS}:{n}/page"])

TR = [f"{S} operation #v ca.t = @s casino", f"{S} set @s casino 0",
      f"execute if score #v ca.t matches 1 if dimension {DIM} run return run function {NS}:hub",
      f"execute if score #v ca.t matches 1 run return run function {NS}:entrer",
      f"execute if score #v ca.t matches 2 run return run function {NS}:sortir",
      f"execute unless dimension {DIM} run return run " + dire("Les jeux se jouent dans le casino : Commerce > Plus > Casino.", "gray"),
      "execute if score @s ca.anim matches 1.. run return 0",
      f"execute if score #v ca.t matches 3 run return run function {NS}:hub",
      # mise (11 à 16), puis on rouvre la page du jeu en cours
      f"execute if score #v ca.t matches 11..16 run {S} operation @s ca.mise = #v ca.t",
      f"execute if score #v ca.t matches 11..16 run {S} remove @s ca.mise 10",
      f"execute if score #v ca.t matches 11..16 run return run function {NS}:rouvrir"]
for g, n in JEUX.items():
    TR.append(f"execute if score #v ca.t matches {g * 100}..{g * 100 + 99} run {S} set @s ca.jeu {g}")
    TR.append(f"execute if score #v ca.t matches {g * 100}..{g * 100 + 99} run return run function {NS}:{n}/action")
fn("trig", TR)
fn("rouvrir", ['data modify storage casino:d rt set value ""'] + [f"execute if score @s ca.jeu matches {g} run return run function {NS}:{n}/page" for g, n in JEUX.items()] +
   [f"function {NS}:hub"])

# ============================================================================ mise, paiement, préparation des pages
fn("mise", ["execute unless score @s ca.mise matches 1..6 run scoreboard players set @s ca.mise 2"] +
   [f"execute if score @s ca.mise matches {k} run {S} set #m ca.t {m}" for k, m in enumerate(MISES, 1)])
# miser : #m (montant) -> retire, compte ; #ok = 1 si c'est passé
fn("miser", [
    f"{S} set #ok ca.t 0",
    "execute if score @s c.ecus < #m ca.t run return run function casino:pauvre",
    f"{S} operation @s c.ecus -= #m ca.t", f"{S} set #ok ca.t 1",
    f"{S} operation @s ca.m = #m ca.t",
    f"{S} operation #k ca.t = #m ca.t", f"{S} operation #k ca.t /= #1000 ca.t", f"{S} operation @s ca.mk += #k ca.t",
    f"{S} operation #k ca.t = #m ca.t", f"{S} operation #k ca.t /= #100 ca.t", f"{S} operation #jack ca.t += #k ca.t",
    "playsound minecraft:block.chain.place master @s ~ ~ ~ 0.6 1.4"])
fn("pauvre", ['data modify storage casino:d rt set value "Pas assez d’Écus pour cette mise."', 'data modify storage casino:d rc set value "red"',
              "playsound minecraft:entity.villager.no master @s ~ ~ ~ 0.7 1"])
# payer : #g (gain total rendu au joueur, mise comprise)
fn("payer", [
    f"{S} operation @s c.ecus += #g ca.t",
    f"{S} operation #k ca.t = #g ca.t", f"{S} operation #k ca.t /= #1000 ca.t", f"{S} operation @s ca.gk += #k ca.t",
    f"execute store result storage {NS}:d g int 1 run {S} get #g ca.t",
    f"execute if score #g ca.t > #rec ca.t run function {NS}:record",
    f"execute if score #g ca.t matches 1000000.. run function {NS}:annonce",
    f"execute if score #g ca.t matches 1.. run {S} set @s c.hudv -1"])
fn("record", [f"{S} operation #rec ca.t = #g ca.t", f"execute store result storage {NS}:t id int 1 run {S} get @s m.id",
              f"function {NS}:record_m with storage {NS}:t"])
fn("record_m", [f"$data modify storage {NS}:d recn set from storage commerce:j l[{{id:$(id)}}].nom"])
fn("annonce", [f'tellraw @a [{PREF[:-1]}}},{{selector:"@s",color:"gold"}},{{text:" vient de gagner ",color:"gray"}},'
               f'{{storage:"{NS}:d",nbt:"g",color:"gold",bold:true}},{{text:" Écus au casino !",color:"gray"}}]',
               "execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.5 1.4"] +
   ([f"execute at @s run function {NS}:pnj/gros_gain"] if any(k.endswith("gros_gain") for k in PNJ_FN) else []))
# texte du résultat : gagné -> "<lab> +<g> Écus"
fn("res_gain", ['$data modify storage casino:d rt set value "$(lab)  +$(g) Écus"', 'data modify storage casino:d rc set value "gold"'])
fn("res_perdu", ['$data modify storage casino:d rt set value "$(lab)  Perdu."', 'data modify storage casino:d rc set value "red"'])
# préparation commune des pages : solde, mise, couleurs des boutons de mise
PREP = [f"function {NS}:mise"] + [f"execute unless score @s {o} = @s {o} run {S} set @s {o} 0" for o in
        ("ca.mk", "ca.gk", "ca.bjm", "ca.bjp", "ca.bja", "ca.bjn", "ca.bjc", "ca.bjca", "ca.rlt")] + [
        f"execute store result storage {NS}:d se int 1 run {S} get @s c.ecus",
        f'execute unless data storage {NS}:d rt run data modify storage {NS}:d rt set value ""',
        f'execute unless data storage {NS}:d rc run data modify storage {NS}:d rc set value "white"']
for k, lab in enumerate(MLAB, 1):
    PREP += [f'data modify storage {NS}:d c{k} set value "gray"', f'execute if score @s ca.mise matches {k} run data modify storage {NS}:d c{k} set value "gold"',
             f'execute if score @s ca.mise matches {k} run data modify storage {NS}:d mt set value "{lab}"']
PREP += [f"execute store result storage {NS}:d jk int 1 run {S} get #jack ca.t"]
fn("prep", PREP)
L_SOLDE = msg(L(T("Solde : ", "gray"), T("$(se) ", "gold", True), ECU_C, T("     Mise : ", "gray"), T("$(mt) ", "yellow", True), ECU_C))
L_RES = msg(L(T("$(rt)", "$(rc)", True)))
RANG_MISE = [btn(T(lab, f"$(c{k})", True), 10 + k, 52) for k, lab in enumerate(MLAB, 1)]
B_CASINO = btn(T("Casino", "light_purple"), 3, 100, "Tous les jeux, ton bilan, la sortie.")


def page(n, titre, regles, actions, cols=2, mises=True, extra_body=()):
    body = [L_SOLDE] + list(extra_body) + [msg(L(*regles))] + [L_RES]
    acts = (list(RANG_MISE) if mises else []) + list(actions)
    fn(f"{n}/page", [f"function {NS}:prep", f"function {NS}:{n}/page_p", f"function {NS}:{n}/page_m with storage {NS}:d"])
    fn(f"{n}/page_m", ["$" + dlg(titre, body, acts + [B_CASINO], cols)])


# ============================================================================ hub
fn("hub", [f"{S} set @s ca.jeu 0", f"function {NS}:prep",
           f"execute store result storage {NS}:d mk int 1 run {S} get @s ca.mk",
           f"execute store result storage {NS}:d gk int 1 run {S} get @s ca.gk",
           f"function {NS}:hub_m with storage {NS}:d"])
fn("hub_m", ["$" + dlg(L(T("Casino des Couillons", "light_purple", True)),
                       [L_SOLDE,
                        msg(L(T("Jackpot des machines : ", "gray"), T("$(jk) ", "gold", True), ECU_C)),
                        msg(L(T("Ton bilan : ", "gray"), T("$(mk) k misés, $(gk) k gagnés", "white"))),
                        msg(L(T("Plus gros gain : $(recn), +$(rec) Écus", "light_purple")))],
                       [btn(T("Machines à sous", "red", True), 100, 150), btn(T("Roulette", "red", True), 200, 150),
                        btn(T("Blackjack", "dark_green", True), 300, 150), btn(T("Pile ou face", "yellow", True), 400, 150),
                        btn(T("Dés du Sept", "aqua", True), 500, 150), btn(T("Tickets à gratter", "green", True), 600, 150),
                        btn(T("Vidéo poker", "aqua", True), 700, 150), btn(T("Roue de la fortune", "gold", True), 800, 150),
                        btn(T("Poker Texas Hold’em", "aqua", True), 1000, 304, "Clique d’abord sur une table de poker pour la choisir."),
                        btn(T("Sortir du casino", "white"), 2, 304)], 2)])

# ============================================================================ 1. machines à sous
SYM = [("Baies", 30, '{object:"atlas",atlas:"minecraft:items",sprite:"minecraft:item/sweet_berries"}', 6, 2),
       ("Pommes", 24, '{object:"atlas",atlas:"minecraft:items",sprite:"minecraft:item/apple"}', 10, 1),
       ("Pastèques", 20, '{object:"atlas",atlas:"minecraft:items",sprite:"minecraft:item/melon_slice"}', 20, 1),
       ("Cloches", 13, '{object:"atlas",atlas:"minecraft:items",sprite:"minecraft:item/bell"}', 50, 2),
       ("Diamants", 8, '{object:"atlas",atlas:"minecraft:items",sprite:"minecraft:item/diamond"}', 150, 3),
       ("7", 5, '{text:"7",color:"red",bold:true}', 250, 5)]
SL = "slots"
# tirage pondéré d'un rouleau -> #s (1..6)
TIR = ["execute store result score #r ca.t run random value 1..100"]
acc = 0
for k, (_, p, *_r) in enumerate(SYM, 1):
    TIR.append(f"execute if score #r ca.t matches {acc + 1}..{acc + p} run {S} set #s ca.t {k}")
    acc += p
fn(f"{SL}/tirer", TIR)
for r in "abc":
    fn(f"{SL}/sym_{r}", [f"execute if score #s ca.t matches {k} run data modify storage {NS}:d {r} set value {s[2]}" for k, s in enumerate(SYM, 1)])
REG_SL = [T("Trois identiques : ", "gray")] + [T(f"{s[0]} x{s[3]}" + (", " if k < 5 else ""), "white") for k, s in enumerate(SYM)] + [
    T(". Les deux premiers identiques : ", "gray"), T("Baies ou Cloches x2, Diamants x3, 7 x5, sinon x1. ", "white"),
    T("777 rapporte aussi une part du jackpot (1 % à 100 % selon la mise). Mise maximale : 1 M.", "gold")]
fn(f"{SL}/page_p", [f'execute unless data storage {NS}:d a run data modify storage {NS}:d a set value {SYM[5][2]}',
                    f'execute unless data storage {NS}:d b run data modify storage {NS}:d b set value {SYM[5][2]}',
                    f'execute unless data storage {NS}:d c run data modify storage {NS}:d c set value {SYM[5][2]}'])
page(SL, L(T("Machine à sous", "red", True)), REG_SL,
     [btn(T("TIRER LE LEVIER", "gold", True), 101, 200)], cols=6,
     extra_body=[msg(L(T("Jackpot : ", "gray"), T("$(jk) ", "gold", True), ECU_C)),
                 msg("[{text:\"\"},$(a),{text:\"      \"},$(b),{text:\"      \"},$(c)]")])
fn(f"{SL}/action", [
    f"execute if score #v ca.t matches 100 run return run function {NS}:{SL}/page",
    f"execute if score #v ca.t matches 101 run function {NS}:{SL}/jouer"])
fn(f"{SL}/jouer", [
    f"function {NS}:mise",
    f"execute if score @s ca.mise matches 6 run data modify storage {NS}:d rt set value \"La machine à sous accepte au plus 1 M par tirage.\"",
    f"execute if score @s ca.mise matches 6 run data modify storage {NS}:d rc set value \"red\"",
    f"execute if score @s ca.mise matches 6 run return run function {NS}:{SL}/page",
    f"function {NS}:miser",
    f"execute if score #ok ca.t matches 0 run return run function {NS}:{SL}/page",
    f"function {NS}:{SL}/tirer", f"{S} operation @s ca.r1 = #s ca.t",
    f"function {NS}:{SL}/tirer", f"{S} operation @s ca.r2 = #s ca.t",
    f"function {NS}:{SL}/tirer", f"{S} operation @s ca.r3 = #s ca.t",
    f"{S} set @s ca.anim 34", f"{S} set @s ca.ja 1", "dialog clear @s", "title @s times 0 12 4",
    "playsound minecraft:block.lever.click master @s ~ ~ ~ 1 0.8"])
fn(f"{SL}/anim", [
    # rouleaux qui tournent : un nouveau symbole tous les 2 ticks, arrêt du 1er à 22, du 2e à 13, du 3e à 4
    "execute store result score #pair ca.t run scoreboard players get @s ca.anim", f"{S} operation #pair ca.t %= #2 ca.t",
    "execute if score #pair ca.t matches 1 run return 0",
    f"execute store result score #s ca.t run random value 1..6", f"function {NS}:{SL}/sym_a",
    f"execute store result score #s ca.t run random value 1..6", f"function {NS}:{SL}/sym_b",
    f"execute store result score #s ca.t run random value 1..6", f"function {NS}:{SL}/sym_c",
    f"execute if score @s ca.anim matches ..22 run {S} operation #s ca.t = @s ca.r1",
    f"execute if score @s ca.anim matches ..22 run function {NS}:{SL}/sym_a",
    f"execute if score @s ca.anim matches ..13 run {S} operation #s ca.t = @s ca.r2",
    f"execute if score @s ca.anim matches ..13 run function {NS}:{SL}/sym_b",
    f"execute if score @s ca.anim matches ..4 run {S} operation #s ca.t = @s ca.r3",
    f"execute if score @s ca.anim matches ..4 run function {NS}:{SL}/sym_c",
    f"function {NS}:{SL}/titre with storage {NS}:d",
    "execute if score @s ca.anim matches 23..24 run playsound minecraft:block.note_block.basedrum master @s ~ ~ ~ 1 1",
    "execute if score @s ca.anim matches 14..15 run playsound minecraft:block.note_block.basedrum master @s ~ ~ ~ 1 1",
    "execute if score @s ca.anim matches 5..6 run playsound minecraft:block.note_block.basedrum master @s ~ ~ ~ 1 1",
    "playsound minecraft:block.note_block.hat master @s ~ ~ ~ 0.4 1.6"])
fn(f"{SL}/titre", ['$title @s title [{text:""},$(a),{text:"   "},$(b),{text:"   "},$(c)]',
                   'title @s subtitle {text:"Machine à sous",color:"red",bold:true}'])
FIN = [f"{S} set #g ca.t 0", f"{S} set #x ca.t 0"]
for k, (nom, _p, _s, m3, m2) in enumerate(SYM, 1):
    FIN += [f"execute if score @s ca.r1 matches {k} if score @s ca.r2 matches {k} run {S} set #x ca.t {m2}",
            f"execute if score @s ca.r1 matches {k} if score @s ca.r2 matches {k} if score @s ca.r3 matches {k} run {S} set #x ca.t {m3}",
            f'execute if score @s ca.r1 matches {k} if score @s ca.r2 matches {k} run data modify storage {NS}:d lab set value "Deux {nom.lower() if nom != "7" else "7"} !"',
            f'execute if score @s ca.r1 matches {k} if score @s ca.r2 matches {k} if score @s ca.r3 matches {k} run data modify storage {NS}:d lab set value "Trois {nom.lower() if nom != "7" else "7"} !"']
FIN += [f'execute if score #x ca.t matches 0 run data modify storage {NS}:d lab set value "Rien."',
        f"{S} operation #g ca.t = @s ca.m", f"{S} operation #g ca.t *= #x ca.t",
        f"execute if score @s ca.r1 matches 6 if score @s ca.r2 matches 6 if score @s ca.r3 matches 6 run function {NS}:{SL}/jackpot",
        f"execute if score #g ca.t matches 1.. run function {NS}:payer",
        f"execute if score #g ca.t matches 1.. run function {NS}:res_gain with storage {NS}:d",
        f"execute if score #g ca.t matches 0 run function {NS}:res_perdu with storage {NS}:d",
        "execute if score #g ca.t matches 1.. run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
        "execute if score #g ca.t matches 0 run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8",
        f"function {NS}:{SL}/page"]
fn(f"{SL}/fin", FIN)
JP = [f"{S} set #pc ca.t 0"]
for k, pc in enumerate(JACK_PART, 1):
    JP.append(f"execute if score @s ca.mise matches {k} run {S} set #pc ca.t {pc}")
JP += [f"{S} operation #jg ca.t = #jack ca.t", f"{S} operation #jg ca.t /= #100 ca.t", f"{S} operation #jg ca.t *= #pc ca.t",
       f"{S} operation #jack ca.t -= #jg ca.t", f"execute if score #jack ca.t matches ..{JACK_MIN - 1} run {S} set #jack ca.t {JACK_MIN}",
       f"{S} operation #g ca.t += #jg ca.t",
       f"execute store result storage {NS}:d jg int 1 run {S} get #jg ca.t",
       f'tellraw @a [{PREF[:-1]}}},{{selector:"@s",color:"gold",bold:true}},{{text:" décroche le JACKPOT : ",color:"yellow"}},{{storage:"{NS}:d",nbt:"jg",color:"gold",bold:true}},{{text:" Écus !",color:"yellow"}}]',
       "execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1",
       "summon minecraft:firework_rocket ~ ~2 ~ {LifeTime:20,FireworksItem:{id:\"minecraft:firework_rocket\",count:1,components:{\"minecraft:fireworks\":{flight_duration:1,explosions:[{shape:\"large_ball\",colors:[I;16766720,16711680],has_twinkle:true}]}}}}"]
fn(f"{SL}/jackpot", JP)

# ============================================================================ animation commune
fn("anim", [f"{S} remove @s ca.anim 1"] + [
    f"execute if score @s ca.ja matches {g} if score @s ca.anim matches 1.. run function {NS}:{n}/anim" for g, n in JEUX.items() if n in ("slots", "roulette", "pile", "sept", "gratt", "roue")] + [
    f"execute if score @s ca.anim matches 0 run {S} set @s ca.hud 2"] + [
    f"execute if score @s ca.ja matches {g} if score @s ca.anim matches 0 run function {NS}:{n}/fin" for g, n in JEUX.items() if n in ("slots", "roulette", "pile", "sept", "gratt", "roue")])

# ============================================================================ 2. roulette
RO = "roulette"
ROUGES = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
PARIS = {201: ("Rouge", 2), 202: ("Noir", 2), 203: ("Pair", 2), 204: ("Impair", 2), 205: ("1 à 18", 2), 206: ("19 à 36", 2),
         207: ("1re douzaine", 3), 208: ("2e douzaine", 3), 209: ("3e douzaine", 3)}
fn(f"{RO}/couleur", [f'data modify storage {NS}:d ncol set value "white"', f'execute if score #n ca.t matches 0 run data modify storage {NS}:d ncol set value "green"'] +
   [f"execute if score #n ca.t matches 1..36 run data modify storage {NS}:d ncol set value \"dark_gray\""] +
   [f'execute if score #n ca.t matches {r} run data modify storage {NS}:d ncol set value "red"' for r in ROUGES] +
   [f"{S} set #rouge ca.t 0"] + [f"execute if score #n ca.t matches {r} run {S} set #rouge ca.t 1" for r in ROUGES])
fn(f"{RO}/page_p", [f"function {NS}:rtab/ligne", f'execute unless data storage {NS}:d n run data modify storage {NS}:d n set value "-"',
                    f'execute unless data storage {NS}:d ncol run data modify storage {NS}:d ncol set value "gray"'])
page(RO, L(T("Roulette", "red", True)),
     [T("Une seule case 0. Rouge, noir, pair, impair, 1 à 18, 19 à 36 : x2. Douzaine : x3. Numéro plein : x36.", "gray")],
     [btn(T(nom, "red" if v == 201 else "dark_gray" if v == 202 else "white", True), v, 100) for v, (nom, _m) in PARIS.items()] +
     [btn(T("Un numéro...", "gold", True), 250, 100), btn(T("PRÊT !", "green", True), 270, 100, "Quand tous les joueurs de la table sont prêts, la bille part 3 s plus tard.")], cols=3,
     extra_body=[msg(L(T("$(tlig)", "aqua", True))), msg(L(T("Dernier numéro : ", "gray"), '{text:"$(n)",color:"$(ncol)",bold:true}'))])
NUMS = [btn('{text:"0",color:"green",bold:true}', 210, 40)] + [
    btn(f'{{text:"{n}",color:"{"red" if n in ROUGES else "dark_gray"}",bold:true}}', 210 + n, 40) for n in range(1, 37)]
fn(f"{RO}/numeros", [f"function {NS}:prep", f"function {NS}:{RO}/numeros_m with storage {NS}:d"])
fn(f"{RO}/numeros_m", ["$" + dlg(L(T("Roulette : numéro plein (x36)", "red", True)), [L_SOLDE], NUMS + [btn(T("Retour", "white"), 200, 304)], 6)])
fn(f"{RO}/action", [
    f"execute if score #v ca.t matches 200 run return run function {NS}:{RO}/page",
    f"execute if score #v ca.t matches 250 run return run function {NS}:{RO}/numeros",
    f"execute if score #v ca.t matches 260 run {S} operation #v ca.t = @s ca.rlt",
    f"execute if score #v ca.t matches 270 run return run function {NS}:rtab/pret",
    f"execute if score #v ca.t matches 201..246 run function {NS}:{RO}/jouer"])
fn(f"{RO}/jouer", [
    f"execute if score @s ca.tab matches 1.. if entity @e[type=minecraft:marker,tag=casino.rtab,distance=..24] run return run function {NS}:rtab/miser",
    f"{S} operation @s ca.rlt = #v ca.t",
    f"function {NS}:mise", f"function {NS}:miser",
    f"execute if score #ok ca.t matches 0 run return run function {NS}:{RO}/page",
    f"execute store result score @s ca.rln run random value 0..36",
    f"{S} set @s ca.anim 44", f"{S} set @s ca.ja 2", "dialog clear @s", "title @s times 0 12 4",
    "playsound minecraft:entity.item.pickup master @s ~ ~ ~ 1 0.6"])
fn(f"{RO}/anim", [
    "execute store result score #pair ca.t run scoreboard players get @s ca.anim", f"{S} operation #pair ca.t %= #2 ca.t",
    "execute if score #pair ca.t matches 1 if score @s ca.anim matches ..30 run return 0",
    "execute store result score #n ca.t run random value 0..36",
    f"execute if score @s ca.anim matches ..6 run {S} operation #n ca.t = @s ca.rln",
    f"function {NS}:{RO}/couleur", f"execute store result storage {NS}:d n int 1 run {S} get #n ca.t",
    f"function {NS}:{RO}/titre with storage {NS}:d",
    "execute if score @s ca.anim matches 7.. run playsound minecraft:block.note_block.hat master @s ~ ~ ~ 0.5 1.9",
    "execute if score @s ca.anim matches 6 run playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1"])
fn(f"{RO}/titre", ['$title @s title {text:"$(n)",color:"$(ncol)",bold:true}', 'title @s subtitle {text:"Roulette",color:"red",bold:true}'])
RF = [f"{S} operation #n ca.t = @s ca.rln", f"function {NS}:{RO}/couleur", f"execute store result storage {NS}:d n int 1 run {S} get #n ca.t",
      f"{S} set #x ca.t 0", f"{S} operation #pa ca.t = #n ca.t", f"{S} operation #pa ca.t %= #2 ca.t",
      f"execute if score @s ca.rlt matches 201 if score #rouge ca.t matches 1 run {S} set #x ca.t 2",
      f"execute if score @s ca.rlt matches 202 if score #n ca.t matches 1.. if score #rouge ca.t matches 0 run {S} set #x ca.t 2",
      f"execute if score @s ca.rlt matches 203 if score #n ca.t matches 1.. if score #pa ca.t matches 0 run {S} set #x ca.t 2",
      f"execute if score @s ca.rlt matches 204 if score #pa ca.t matches 1 run {S} set #x ca.t 2",
      f"execute if score @s ca.rlt matches 205 if score #n ca.t matches 1..18 run {S} set #x ca.t 2",
      f"execute if score @s ca.rlt matches 206 if score #n ca.t matches 19..36 run {S} set #x ca.t 2",
      f"execute if score @s ca.rlt matches 207 if score #n ca.t matches 1..12 run {S} set #x ca.t 3",
      f"execute if score @s ca.rlt matches 208 if score #n ca.t matches 13..24 run {S} set #x ca.t 3",
      f"execute if score @s ca.rlt matches 209 if score #n ca.t matches 25..36 run {S} set #x ca.t 3",
      f"{S} operation #nn ca.t = #n ca.t", f"{S} add #nn ca.t 210",
      f"execute if score @s ca.rlt = #nn ca.t run {S} set #x ca.t 36",
      f"function {NS}:{RO}/lab with storage {NS}:d",
      f"{S} operation #g ca.t = @s ca.m", f"{S} operation #g ca.t *= #x ca.t",
      f"execute if score #g ca.t matches 1.. run function {NS}:payer",
      f"execute if score #g ca.t matches 1.. run function {NS}:res_gain with storage {NS}:d",
      f"execute if score #g ca.t matches 0 run function {NS}:res_perdu with storage {NS}:d",
      "execute if score #g ca.t matches 1.. run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
      "execute if score #g ca.t matches 0 run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8",
      f"function {NS}:{RO}/page_fin"]
fn(f"{RO}/fin", RF)
fn(f"{RO}/lab", ['$data modify storage casino:d lab set value "Le $(n) sort."'])
# page de résultat : avec « Rejouer le même pari »
fn(f"{RO}/page_fin", [f"function {NS}:prep", f"function {NS}:{RO}/page_fin_m with storage {NS}:d"])
fn(f"{RO}/page_fin_m", ["$" + dlg(L(T("Roulette", "red", True)),
                                  [L_SOLDE, msg(L(T("Numéro : ", "gray"), '{text:"$(n)",color:"$(ncol)",bold:true}')), L_RES],
                                  [btn(T("Rejouer le même pari", "gold", True), 260, 200), btn(T("Autre pari", "white"), 200, 100), B_CASINO], 3)])

# ---------------------------------------------------------------------------- roulette à plusieurs (tables)
# Marqueur de table : ca.tab = numéro, ca.et = 0 attente, 1 mises ouvertes (compte à rebours ca.cd en s), 2 la bille tourne ;
# ca.rr = numéro du tour en cours. Joueur : ca.tab = table choisie (clic), ca.rr = tour où il a misé, ca.rpr = tour où il est prêt.
CD = 20
fn("rtab/clic", [f"execute if entity @s[tag=casino.rt{k}] on target run {S} set @s ca.tab {k}" for k in range(1, NTAB + 1)] + ["return 0"])
fn("rtab/init", [f"execute if entity @s[tag=casino.rm{k}] run {S} set @s ca.tab {k}" for k in range(1, NTAB + 1)] +
   [f"{S} set @s ca.et 0", f"{S} set @s ca.cd 0", f"{S} set @s ca.rr 0"])
fn("rtab/a_passager", ["execute on passengers run return 1", "return 0"])
fn("rtab/assis", ["execute on vehicle run return 1", "return 0"])
# lire l'état de la table du joueur -> #et #cd #rr #nj (joueurs qui ont misé) #np (prêts)
fn("rtab/lire", [f"{S} set #et ca.t -1", f"{S} set #cd ca.t 0", f"{S} set #rr ca.t -1", f"{S} operation #tk ca.t = @s ca.tab",
                 f"execute as @e[type=minecraft:marker,tag=casino.rtab] if score @s ca.tab = #tk ca.t run function {NS}:rtab/lire_m"])
fn("rtab/lire_m", [f"{S} operation #et ca.t = @s ca.et", f"{S} operation #cd ca.t = @s ca.cd", f"{S} operation #rr ca.t = @s ca.rr"])
fn("rtab/ligne", [
    'data modify storage casino:d tlig set value ""',
    "execute unless score @s ca.tab matches 1.. run return 0",
    f"function {NS}:rtab/lire",
    f"execute store result storage {NS}:t tl.k int 1 run {S} get @s ca.tab",
    f"execute store result storage {NS}:t tl.cd int 1 run {S} get #cd ca.t",
    'data modify storage casino:t tl.m set value ""',
    f'execute if score #et ca.t matches 1 if score @s ca.rr = #rr ca.t run data modify storage casino:t tl.m set value " · ta mise est posée"',
    f"execute if score #et ca.t matches 0 run function {NS}:rtab/ligne0 with storage {NS}:t tl",
    f"execute if score #et ca.t matches 1 run function {NS}:rtab/ligne1 with storage {NS}:t tl",
    f"execute if score #et ca.t matches 2 run function {NS}:rtab/ligne2 with storage {NS}:t tl"])
fn("rtab/ligne0", ['$data modify storage casino:d tlig set value "Table n° $(k) · la première mise lance la partie ($(cd) s pour rejoindre)"'.replace("$(cd)", str(CD))])
fn("rtab/ligne1", ['$data modify storage casino:d tlig set value "Table n° $(k) · rien ne va plus dans $(cd) s$(m)"'])
fn("rtab/ligne2", ['$data modify storage casino:d tlig set value "Table n° $(k) · la bille tourne..."'])
# miser à une table
fn("rtab/miser", [
    f"function {NS}:rtab/lire",
    f"execute if score #et ca.t matches 2 run data modify storage {NS}:d rt set value \"La bille tourne : attends le tour suivant.\"",
    f"execute if score #et ca.t matches 2 run data modify storage {NS}:d rc set value \"red\"",
    f"execute if score #et ca.t matches 2 run return run function {NS}:{RO}/page",
    f"execute if score #et ca.t matches 1 if score @s ca.rr = #rr ca.t run data modify storage {NS}:d rt set value \"Ta mise est déjà posée pour ce tour.\"",
    f"execute if score #et ca.t matches 1 if score @s ca.rr = #rr ca.t run data modify storage {NS}:d rc set value \"yellow\"",
    f"execute if score #et ca.t matches 1 if score @s ca.rr = #rr ca.t run return run function {NS}:{RO}/page",
    f"function {NS}:mise", f"function {NS}:miser",
    f"execute if score #ok ca.t matches 0 run return run function {NS}:{RO}/page",
    f"{S} operation @s ca.rlt = #v ca.t",
    # première mise : la table ouvre un nouveau tour
    f"execute if score #et ca.t matches 0 as @e[type=minecraft:marker,tag=casino.rtab] if score @s ca.tab = #tk ca.t at @s run function {NS}:rtab/ouvrir",
    f"function {NS}:rtab/lire",
    f"{S} operation @s ca.rr = #rr ca.t",
    f"execute unless function {NS}:rtab/assis run function {NS}:rtab/asseoir",
    'data modify storage casino:d rt set value "Mise posée ! Clique sur PRÊT quand tu as fini."', 'data modify storage casino:d rc set value "green"',
    "playsound minecraft:block.chain.place master @a[distance=..10] ~ ~ ~ 0.6 1.4",
    f"function {NS}:{RO}/page"])
fn("rtab/asseoir", [f"execute if score @s ca.tab matches {k} run ride @s mount @e[type=minecraft:armor_stand,tag=casino.st{k},tag=!casino.occ,limit=1,sort=nearest]"
                    for k in range(1, NTAB + 1)] + ["execute on vehicle run tag @s add casino.occ"])
fn("rtab/ouvrir", [f"{S} add #rid ca.t 1", f"{S} operation @s ca.rr = #rid ca.t", f"{S} set @s ca.et 1", f"{S} set @s ca.cd {CD}",
                   f"execute store result storage {NS}:t tk int 1 run {S} get @s ca.tab",
                   f"function {NS}:rtab/annonce_m with storage {NS}:t",
                   "playsound minecraft:block.note_block.bell master @a[distance=..20] ~ ~ ~ 1 1.2"])
fn("rtab/annonce_m", ['$tellraw @a[distance=..20] [{text:"[Roulette] ",color:"red",bold:true},{text:"Une partie s’ouvre à la table n° $(tk) : ' + str(CD) + ' s pour miser. Asseyez-vous !",color:"gold"}]'])
fn("rtab/pret", [f"function {NS}:rtab/lire",
                 f"execute unless score #et ca.t matches 1 run return run function {NS}:{RO}/page",
                 f"execute unless score @s ca.rr = #rr ca.t run return run function {NS}:{RO}/page",
                 f"{S} operation @s ca.rpr = #rr ca.t",
                 'data modify storage casino:d rt set value "Tu es prêt. La bille part quand tout le monde l’est."', 'data modify storage casino:d rc set value "green"',
                 f"function {NS}:{RO}/page"])
# chaque seconde, pour chaque table
fn("rtab/seconde", [
    f"execute unless score @s ca.tab matches 1.. run function {NS}:rtab/init",
    f"{S} operation #rr ca.t = @s ca.rr", f"{S} operation #tk ca.t = @s ca.tab",
    f"execute if score @s ca.et matches 1 run function {NS}:rtab/compte",
    f"execute if score @s ca.et matches 2 run function {NS}:rtab/tourne"])
fn("rtab/compte", [
    f"{S} remove @s ca.cd 1",
    f"{S} set #nj ca.t 0", f"{S} set #np ca.t 0",
    f"execute as @a if score @s ca.tab = #tk ca.t if score @s ca.rr = #rr ca.t run {S} add #nj ca.t 1",
    f"execute as @a if score @s ca.tab = #tk ca.t if score @s ca.rr = #rr ca.t if score @s ca.rpr = #rr ca.t run {S} add #np ca.t 1",
    f"execute if score #nj ca.t matches 1.. if score #np ca.t = #nj ca.t if score @s ca.cd matches 4.. run {S} set @s ca.cd 3",
    f"execute store result storage {NS}:t rb.cd int 1 run {S} get @s ca.cd",
    f"execute store result storage {NS}:t rb.nj int 1 run {S} get #nj ca.t",
    f"execute store result storage {NS}:t rb.np int 1 run {S} get #np ca.t",
    f"function {NS}:rtab/barre with storage {NS}:t rb",
    "execute if score @s ca.cd matches 1..3 run playsound minecraft:block.note_block.hat master @a[distance=..14] ~ ~ ~ 1 1.5",
    f"execute if score @s ca.cd matches ..0 run function {NS}:rtab/lancer"])
fn("rtab/barre", ['$title @a[distance=..14] actionbar [{text:"Roulette · rien ne va plus dans ",color:"gold"},{text:"$(cd) s",color:"yellow",bold:true},{text:"   ($(np)/$(nj) prêts)",color:"gray"}]'])
fn("rtab/lancer", [
    f"{S} set @s ca.et 2", f"{S} set @s ca.cd 4",
    "execute store result score @s ca.rln run random value 0..36",
    f"{S} operation #res ca.t = @s ca.rln",
    'title @a[distance=..14] actionbar {text:"Rien ne va plus !",color:"red",bold:true}',
    "playsound minecraft:entity.item.pickup master @a[distance=..14] ~ ~ ~ 1 0.6",
    f"execute as @a if score @s ca.tab = #tk ca.t if score @s ca.rr = #rr ca.t run function {NS}:rtab/partir"])
fn("rtab/partir", [f"{S} operation @s ca.rln = #res ca.t", f"{S} set @s ca.anim 44", f"{S} set @s ca.ja 2", f"{S} set @s ca.rr -1",
                   "dialog clear @s", "title @s times 0 12 4"])
fn("rtab/tourne", [
    f"{S} remove @s ca.cd 1",
    f"execute if score @s ca.cd matches 1.. run return 0",
    f"{S} set @s ca.et 0",
    f"{S} operation #n ca.t = @s ca.rln", f"function {NS}:{RO}/couleur",
    f"execute store result storage {NS}:d n int 1 run {S} get #n ca.t",
    f"function {NS}:rtab/resultat_m with storage {NS}:d"])
fn("rtab/resultat_m", ['$tellraw @a[distance=..16] [{text:"[Roulette] ",color:"red",bold:true},{text:"Le ",color:"gray"},{text:"$(n)",color:"$(ncol)",bold:true},{text:" sort !",color:"gray"}]'])

# ============================================================================ 3. blackjack (sabot infini, le croupier reste à 17, blackjack payé 3 pour 2)
BJ = "bj"
RANGS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "V", "D", "R"]
COUL = ["♠", "♥", "♦", "♣"]
fn(f"{BJ}/carte", ["execute store result score #c ca.t run random value 1..13",
                   "execute store result score #u ca.t run random value 1..4"] +
   [f'execute if score #c ca.t matches {k} run data modify storage {NS}:t h.r set value "{r}"' for k, r in enumerate(RANGS, 1)] +
   [f'execute if score #u ca.t matches {k} run data modify storage {NS}:t h.s set value "{c}"' for k, c in enumerate(COUL, 1)] +
   [f"{S} operation #cv ca.t = #c ca.t", f"execute if score #cv ca.t matches 11.. run {S} set #cv ca.t 10"])
fn(f"{BJ}/au_joueur", [f"function {NS}:{BJ}/carte", f"{S} operation @s ca.bjp += #cv ca.t", f"execute if score #c ca.t matches 1 run {S} set @s ca.bja 1",
                       f"{S} add @s ca.bjn 1", f"function {NS}:{BJ}/aj_m with storage {NS}:t h"])
fn(f"{BJ}/aj_m", ['$data modify storage casino:t h.m set value "$(m) $(r)$(s)"'])
fn(f"{BJ}/au_croupier", [f"function {NS}:{BJ}/carte", f"{S} operation @s ca.bjc += #cv ca.t", f"execute if score #c ca.t matches 1 run {S} set @s ca.bjca 1",
                         f"function {NS}:{BJ}/ac_m with storage {NS}:t h"])
fn(f"{BJ}/ac_m", ['$data modify storage casino:t h.c set value "$(c) $(r)$(s)"'])
# totaux : #tj (joueur) et #tc (croupier), as compté 11 si ça ne dépasse pas
fn(f"{BJ}/totaux", [f"{S} operation #tj ca.t = @s ca.bjp", f"execute if score @s ca.bja matches 1 if score @s ca.bjp matches ..11 run {S} add #tj ca.t 10",
                    f"{S} operation #tc ca.t = @s ca.bjc", f"execute if score @s ca.bjca matches 1 if score @s ca.bjc matches ..11 run {S} add #tc ca.t 10",
                    f"execute store result storage {NS}:t h.tj int 1 run {S} get #tj ca.t",
                    f"execute store result storage {NS}:t h.tc int 1 run {S} get #tc ca.t"])
fn(f"{BJ}/charger", [f"execute store result storage {NS}:t id int 1 run {S} get @s m.id", f"function {NS}:{BJ}/charger_m with storage {NS}:t"])
fn(f"{BJ}/charger_m", ['data remove storage casino:t h', '$data modify storage casino:t h set from storage casino:bj p$(id)',
                       'execute unless data storage casino:t h.m run data modify storage casino:t h set value {m:"",c:"",c1:""}'])
fn(f"{BJ}/sauver", [f"execute store result storage {NS}:t id int 1 run {S} get @s m.id", f"function {NS}:{BJ}/sauver_m with storage {NS}:t"])
fn(f"{BJ}/sauver_m", ['$data modify storage casino:bj p$(id) set from storage casino:t h'])
fn(f"{BJ}/page", [f"function {NS}:prep", f"function {NS}:{BJ}/charger", f"function {NS}:{BJ}/totaux",
                  f"execute store result storage {NS}:d bjm int 1 run {S} get @s ca.bjm",
                  f"data modify storage {NS}:d hm set from storage {NS}:t h.m",
                  f'data modify storage {NS}:d cv set from storage {NS}:t h.c',
                  f'execute if score @s ca.bjm matches 1.. run data modify storage {NS}:d cv set from storage {NS}:t h.c1',
                  f"data modify storage {NS}:d tj set from storage {NS}:t h.tj", f"data modify storage {NS}:d tc set from storage {NS}:t h.tc",
                  f'execute if score @s ca.bjm matches 1.. run data modify storage {NS}:d tc set value "?"',
                  f'execute if score @s ca.bjm matches 0 if score @s ca.bjn matches 0 run data modify storage {NS}:d tc set value "-"',
                  f'execute if score @s ca.bjm matches 0 if score @s ca.bjn matches 0 run data modify storage {NS}:d tj set value "-"',
                  f"execute if score @s ca.bjm matches 1.. if score @s ca.bjn matches 2 run return run function {NS}:{BJ}/page_jeu2 with storage {NS}:d",
                  f"execute if score @s ca.bjm matches 1.. run return run function {NS}:{BJ}/page_jeu with storage {NS}:d",
                  f"function {NS}:{BJ}/page_m with storage {NS}:d"])
MAINS = [msg(L(T("Croupier : ", "gray"), T("$(cv)", "white", True), T("   ($(tc))", "gray"))),
         msg(L(T("Toi : ", "gray"), T("$(hm)", "white", True), T("   ($(tj))", "gold")))]
REG_BJ = msg(L(T("Le plus près de 21 sans dépasser. Le croupier tire jusqu’à 17. Blackjack (as + 10 d’entrée) payé 3 pour 2, victoire x2, égalité rendue.", "gray")))
fn(f"{BJ}/page_m", ["$" + dlg(L(T("Blackjack", "dark_green", True)), [L_SOLDE, REG_BJ] + MAINS + [L_RES],
                              RANG_MISE + [btn(T("DISTRIBUER", "gold", True), 301, 200), B_CASINO], 6)])
EN_JEU = msg(L(T("En jeu : ", "gray"), T("$(bjm) ", "yellow", True), ECU_C))
fn(f"{BJ}/page_jeu2", ["$" + dlg(L(T("Blackjack", "dark_green", True)), [L_SOLDE, EN_JEU] + MAINS + [L_RES],
                                 [btn(T("Tirer", "green", True), 302, 100), btn(T("Rester", "red", True), 303, 100),
                                  btn(T("Doubler", "gold", True), 304, 100, "Double la mise, une seule carte de plus, puis le croupier joue.")], 3)])
fn(f"{BJ}/page_jeu", ["$" + dlg(L(T("Blackjack", "dark_green", True)), [L_SOLDE, EN_JEU] + MAINS + [L_RES],
                                [btn(T("Tirer", "green", True), 302, 150), btn(T("Rester", "red", True), 303, 150)], 2)])
fn(f"{BJ}/action", [
    f"execute if score #v ca.t matches 300 run return run function {NS}:{BJ}/page",
    f"execute if score #v ca.t matches 301 if score @s ca.bjm matches 0 run return run function {NS}:{BJ}/distribuer",
    f"execute if score @s ca.bjm matches 0 run return run function {NS}:{BJ}/page",
    f"function {NS}:{BJ}/charger",
    f"execute if score #v ca.t matches 302 run function {NS}:{BJ}/tirer",
    f"execute if score #v ca.t matches 303 run function {NS}:{BJ}/rester",
    f"execute if score #v ca.t matches 304 if score @s ca.bjn matches 2 run function {NS}:{BJ}/doubler",
    f"function {NS}:{BJ}/sauver", f"function {NS}:{BJ}/page"])
fn(f"{BJ}/distribuer", [
    f"function {NS}:mise", f"function {NS}:miser",
    f"execute if score #ok ca.t matches 0 run return run function {NS}:{BJ}/page",
    f"{S} operation @s ca.bjm = #m ca.t",
    f"data modify storage {NS}:t h set value {{m:\"\",c:\"\",c1:\"\"}}",
    *[f"{S} set @s {o} 0" for o in ("ca.bjp", "ca.bja", "ca.bjn", "ca.bjc", "ca.bjca")],
    'data modify storage casino:d rt set value ""',
    f"function {NS}:{BJ}/au_joueur", f"function {NS}:{BJ}/au_croupier",
    f"data modify storage {NS}:t h.c1 set from storage {NS}:t h.c",
    f"function {NS}:{BJ}/au_joueur", f"function {NS}:{BJ}/au_croupier",
    "playsound minecraft:item.book.page_turn master @s ~ ~ ~ 1 1.2",
    f"function {NS}:{BJ}/totaux",
    # blackjacks d'entrée
    f"execute if score #tj ca.t matches 21 if score #tc ca.t matches 21 run function {NS}:{BJ}/egalite",
    f"execute if score #tj ca.t matches 21 unless score #tc ca.t matches 21 run function {NS}:{BJ}/blackjack",
    f"execute if score @s ca.bjm matches 1.. if score #tc ca.t matches 21 run function {NS}:{BJ}/perdu_bj",
    f"function {NS}:{BJ}/sauver", f"function {NS}:{BJ}/page"])
fn(f"{BJ}/tirer", [f"function {NS}:{BJ}/au_joueur", "playsound minecraft:item.book.page_turn master @s ~ ~ ~ 1 1.3", f"function {NS}:{BJ}/totaux",
                   f"execute if score #tj ca.t matches 22.. run return run function {NS}:{BJ}/perdu",
                   f"execute if score #tj ca.t matches 21 run function {NS}:{BJ}/rester"])
fn(f"{BJ}/doubler", [f"{S} operation #m ca.t = @s ca.bjm", f"function {NS}:miser",
                     f"execute if score #ok ca.t matches 0 run return 0",
                     f"{S} operation @s ca.bjm += #m ca.t", f"function {NS}:{BJ}/au_joueur", f"function {NS}:{BJ}/totaux",
                     f"execute if score #tj ca.t matches 22.. run return run function {NS}:{BJ}/perdu",
                     f"function {NS}:{BJ}/rester"])
fn(f"{BJ}/croupier", [f"function {NS}:{BJ}/totaux", f"execute if score #tc ca.t matches ..16 run function {NS}:{BJ}/au_croupier",
                      f"function {NS}:{BJ}/totaux", f"execute if score #tc ca.t matches ..16 run function {NS}:{BJ}/croupier"])
fn(f"{BJ}/rester", [f"function {NS}:{BJ}/croupier", f"function {NS}:{BJ}/totaux",
                    f"execute if score #tc ca.t matches 22.. run return run function {NS}:{BJ}/gagne",
                    f"execute if score #tj ca.t > #tc ca.t run return run function {NS}:{BJ}/gagne",
                    f"execute if score #tj ca.t = #tc ca.t run return run function {NS}:{BJ}/egalite",
                    f"function {NS}:{BJ}/perdu"])


def bj_fin(nom, mult_num, mult_den, lab, son):
    L_ = [f"{S} operation #g ca.t = @s ca.bjm", f"{S} set #k ca.t {mult_num}", f"{S} operation #g ca.t *= #k ca.t"]
    if mult_den > 1:
        L_ += [f"{S} set #k ca.t {mult_den}", f"{S} operation #g ca.t /= #k ca.t"]
    L_ += [f'data modify storage {NS}:d lab set value "{lab}"', f"{S} set @s ca.bjm 0",
           f"execute if score #g ca.t matches 1.. run function {NS}:payer",
           f"execute if score #g ca.t matches 1.. run function {NS}:res_gain with storage {NS}:d",
           f"execute if score #g ca.t matches 0 run function {NS}:res_perdu with storage {NS}:d", son]
    fn(f"{BJ}/{nom}", L_)


bj_fin("gagne", 2, 1, "Gagné !", "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2")
bj_fin("blackjack", 5, 2, "BLACKJACK !", "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.2")
bj_fin("egalite", 1, 1, "Égalité, mise rendue.", "playsound minecraft:block.note_block.chime master @s ~ ~ ~ 0.8 1")
bj_fin("perdu", 0, 1, "Perdu.", "playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8")
bj_fin("perdu_bj", 0, 1, "Blackjack du croupier.", "playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8")

# ============================================================================ 4. pile ou face (x1,95), quitte ou double sur tout le solde
PI = "pile"
fn(f"{PI}/page_p", [])
page(PI, L(T("Pile ou face", "yellow", True)),
     [T("Une chance sur deux, payé x1,95. ", "gray"), T("Tapis : tu mises tout ton solde d’un coup (500 M au plus).", "red")],
     [btn(T("PILE", "gold", True), 401, 90), btn(T("FACE", "gold", True), 402, 90),
      btn(T("TAPIS", "red", True), 405, 90, "Tout ton solde (500 M au plus) sur un seul lancer.")], cols=6)
fn(f"{PI}/tapis_m", ["$" + dlg(L(T("Tapis", "red", True)),
                               [L_SOLDE, msg(L(T("Tu vas miser ", "gray"), T("$(se) ", "gold", True), ECU_C, T(" (500 M au plus) sur un seul lancer. Sûr ?", "gray")))],
                               [btn(T("TAPIS sur PILE", "red", True), 407, 150), btn(T("TAPIS sur FACE", "red", True), 408, 150),
                                btn(T("Non, retour", "white"), 400, 304)], 2)])
fn(f"{PI}/action", [
    f"execute if score #v ca.t matches 400 run return run function {NS}:{PI}/page",
    f"execute if score #v ca.t matches 405 run function {NS}:prep",
    f"execute if score #v ca.t matches 405 run return run function {NS}:{PI}/tapis_m with storage {NS}:d",
    f"execute if score #v ca.t matches 401..402 run function {NS}:mise",
    f"execute if score #v ca.t matches 407..408 run {S} operation #m ca.t = @s c.ecus",
    f"execute if score #v ca.t matches 407..408 if score #m ca.t matches {MAX_TAPIS + 1}.. run {S} set #m ca.t {MAX_TAPIS}",
    f"execute if score #v ca.t matches 407..408 if score #m ca.t matches ..0 run return run function {NS}:{PI}/page",
    f"execute if score #v ca.t matches 407..408 run {S} remove #v ca.t 6",
    f"execute if score #v ca.t matches 401..402 run function {NS}:{PI}/jouer"])
fn(f"{PI}/jouer", [f"{S} operation @s ca.rlt = #v ca.t", f"function {NS}:miser",
                   f"execute if score #ok ca.t matches 0 run return run function {NS}:{PI}/page",
                   "execute store result score @s ca.rln run random value 1..2",
                   f"{S} set @s ca.anim 26", f"{S} set @s ca.ja 4", "dialog clear @s", "title @s times 0 10 4",
                   "playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 0.6"])
PIECE = '{object:"atlas",atlas:"minecraft:items",sprite:"minecraft:item/gold_nugget"}'
fn(f"{PI}/anim", ["execute store result score #pair ca.t run scoreboard players get @s ca.anim", f"{S} operation #pair ca.t %= #3 ca.t",
                  "execute unless score #pair ca.t matches 0 run return 0",
                  "execute store result score #n ca.t run random value 1..2",
                  f"execute if score @s ca.anim matches ..4 run {S} operation #n ca.t = @s ca.rln",
                  f'execute if score #n ca.t matches 1 run title @s title [{{text:""}},{PIECE},{{text:" PILE ",color:"gold",bold:true}},{PIECE}]',
                  f'execute if score #n ca.t matches 2 run title @s title [{{text:""}},{PIECE},{{text:" FACE ",color:"yellow",bold:true}},{PIECE}]',
                  'title @s subtitle {text:"Pile ou face",color:"yellow"}',
                  "playsound minecraft:block.chain.hit master @s ~ ~ ~ 0.5 1.8"])
fn(f"{PI}/fin", [f"{S} set #g ca.t 0",
                 f'execute if score @s ca.rln matches 1 run data modify storage {NS}:d lab set value "Pile !"',
                 f'execute if score @s ca.rln matches 2 run data modify storage {NS}:d lab set value "Face !"',
                 f"{S} operation #w ca.t = @s ca.rlt", f"{S} remove #w ca.t 400",
                 f"execute if score #w ca.t = @s ca.rln run {S} operation #g ca.t = @s ca.m",
                 f"execute if score #w ca.t = @s ca.rln run {S} operation #g ca.t *= #2 ca.t",
                 f"{S} operation #k ca.t = @s ca.m", f"{S} operation #k ca.t /= #20 ca.t",
                 f"execute if score #g ca.t matches 1.. run {S} operation #g ca.t -= #k ca.t",
                 f"execute if score #g ca.t matches 1.. run function {NS}:payer",
                 f"execute if score #g ca.t matches 1.. run function {NS}:res_gain with storage {NS}:d",
                 f"execute if score #g ca.t matches 0 run function {NS}:res_perdu with storage {NS}:d",
                 "execute if score #g ca.t matches 1.. run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
                 "execute if score #g ca.t matches 0 run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8",
                 f"function {NS}:{PI}/page"])

# ============================================================================ 5. dés du Sept (deux dés)
SE = "sept"
DES = ["⚀", "⚁", "⚂", "⚃", "⚄", "⚅"]
PS = {501: ("Moins de 7", "x2,2"), 502: ("Pile 7", "x5,5"), 503: ("Plus de 7", "x2,2"), 504: ("Un double", "x5,5")}
fn(f"{SE}/page_p", [])
page(SE, L(T("Dés du Sept", "aqua", True)),
     [T("Deux dés. Moins de 7 ou plus de 7 : x2,2. Pile 7 ou un double : x5,5.", "gray")],
     [btn(T(nom, "aqua", True), v, 90, f"Payé {m}") for v, (nom, m) in PS.items()], cols=6)
fn(f"{SE}/action", [f"execute if score #v ca.t matches 500 run return run function {NS}:{SE}/page",
                    f"execute if score #v ca.t matches 501..504 run function {NS}:{SE}/jouer"])
fn(f"{SE}/jouer", [f"{S} operation @s ca.rlt = #v ca.t", f"function {NS}:mise", f"function {NS}:miser",
                   f"execute if score #ok ca.t matches 0 run return run function {NS}:{SE}/page",
                   "execute store result score @s ca.r1 run random value 1..6", "execute store result score @s ca.r2 run random value 1..6",
                   f"{S} set @s ca.anim 28", f"{S} set @s ca.ja 5", "dialog clear @s", "title @s times 0 10 4",
                   "playsound minecraft:block.bamboo_wood.hit master @s ~ ~ ~ 1 0.8"])
fn(f"{SE}/face_a", [f'execute if score #s ca.t matches {k} run data modify storage {NS}:d da set value "{d}"' for k, d in enumerate(DES, 1)])
fn(f"{SE}/face_b", [f'execute if score #s ca.t matches {k} run data modify storage {NS}:d db set value "{d}"' for k, d in enumerate(DES, 1)])
fn(f"{SE}/anim", ["execute store result score #pair ca.t run scoreboard players get @s ca.anim", f"{S} operation #pair ca.t %= #2 ca.t",
                  "execute if score #pair ca.t matches 1 run return 0",
                  "execute store result score #s ca.t run random value 1..6", f"function {NS}:{SE}/face_a",
                  "execute store result score #s ca.t run random value 1..6", f"function {NS}:{SE}/face_b",
                  f"execute if score @s ca.anim matches ..10 run {S} operation #s ca.t = @s ca.r1", f"execute if score @s ca.anim matches ..10 run function {NS}:{SE}/face_a",
                  f"execute if score @s ca.anim matches ..4 run {S} operation #s ca.t = @s ca.r2", f"execute if score @s ca.anim matches ..4 run function {NS}:{SE}/face_b",
                  f"function {NS}:{SE}/titre with storage {NS}:d",
                  "playsound minecraft:block.bamboo_wood.step master @s ~ ~ ~ 0.8 1.4"])
fn(f"{SE}/titre", ['$title @s title [{text:"$(da) ",color:"white",bold:true},{text:"$(db)",color:"white",bold:true}]',
                   'title @s subtitle {text:"Dés du Sept",color:"aqua"}'])
fn(f"{SE}/fin", [f"{S} operation #t ca.t = @s ca.r1", f"{S} operation #t ca.t += @s ca.r2",
                 f"execute store result storage {NS}:d tot int 1 run {S} get #t ca.t",
                 f"function {NS}:{SE}/lab with storage {NS}:d",
                 f"{S} set #g ca.t 0", f"{S} operation #m ca.t = @s ca.m",
                 # x2,2 = 2 + 1/5 ; x5,5 = 5 + 1/2
                 f"{S} operation #a ca.t = #m ca.t", f"{S} operation #a ca.t *= #2 ca.t", f"{S} operation #k ca.t = #m ca.t", f"{S} operation #k ca.t /= #5 ca.t", f"{S} operation #a ca.t += #k ca.t",
                 f"{S} operation #b ca.t = #m ca.t", f"{S} operation #b ca.t *= #5 ca.t", f"{S} operation #k ca.t = #m ca.t", f"{S} operation #k ca.t /= #2 ca.t", f"{S} operation #b ca.t += #k ca.t",
                 f"execute if score @s ca.rlt matches 501 if score #t ca.t matches ..6 run {S} operation #g ca.t = #a ca.t",
                 f"execute if score @s ca.rlt matches 502 if score #t ca.t matches 7 run {S} operation #g ca.t = #b ca.t",
                 f"execute if score @s ca.rlt matches 503 if score #t ca.t matches 8.. run {S} operation #g ca.t = #a ca.t",
                 f"execute if score @s ca.rlt matches 504 if score @s ca.r1 = @s ca.r2 run {S} operation #g ca.t = #b ca.t",
                 f"execute if score #g ca.t matches 1.. run function {NS}:payer",
                 f"execute if score #g ca.t matches 1.. run function {NS}:res_gain with storage {NS}:d",
                 f"execute if score #g ca.t matches 0 run function {NS}:res_perdu with storage {NS}:d",
                 "execute if score #g ca.t matches 1.. run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
                 "execute if score #g ca.t matches 0 run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8",
                 f"function {NS}:{SE}/page"])
fn(f"{SE}/lab", ['$data modify storage casino:d lab set value "$(da) $(db) = $(tot)."'])

# ============================================================================ 6. tickets à gratter
GR = "gratt"
LOTS = [(1, 1800, "item/copper_ingot", "Cuivre"), (2, 900, "item/iron_ingot", "Fer"), (3, 500, "item/gold_ingot", "Or"),
        (5, 300, "item/emerald", "Émeraude"), (10, 120, "item/diamond", "Diamant"), (50, 15, "item/netherite_ingot", "Netherite"),
        (200, 3, "item/nether_star", "Étoile du Nether")]
GSYM = [f'{{object:"atlas",atlas:"minecraft:items",sprite:"minecraft:{s}"}}' for _m, _p, s, _n in LOTS]
fn(f"{GR}/page_p", [f'execute unless data storage {NS}:d ga run data modify storage {NS}:d ga set value {{text:"?",color:"gray",bold:true}}',
                    f'execute unless data storage {NS}:d gb run data modify storage {NS}:d gb set value {{text:"?",color:"gray",bold:true}}',
                    f'execute unless data storage {NS}:d gc run data modify storage {NS}:d gc set value {{text:"?",color:"gray",bold:true}}'])
page(GR, L(T("Tickets à gratter", "green", True)),
     [T("Un ticket coûte la mise. Trois symboles identiques : ", "gray")] +
     [T(f"{n} x{m}" + (", " if k < len(LOTS) - 1 else "."), "white") for k, (m, _p, _s, n) in enumerate(LOTS)],
     [btn(T("GRATTER UN TICKET", "green", True), 601, 200)], cols=6,
     extra_body=[msg("[{text:\"\"},$(ga),{text:\"      \"},$(gb),{text:\"      \"},$(gc)]")])
fn(f"{GR}/action", [f"execute if score #v ca.t matches 600 run return run function {NS}:{GR}/page",
                    f"execute if score #v ca.t matches 601 run function {NS}:{GR}/jouer"])
TG = ["execute store result score #r ca.t run random value 1..10000", f"{S} set @s ca.r1 0"]
acc = 0
for k, (_m, p, _s, _n) in enumerate(LOTS, 1):
    TG.append(f"execute if score #r ca.t matches {acc + 1}..{acc + p} run {S} set @s ca.r1 {k}")
    acc += p
fn(f"{GR}/jouer", [f"function {NS}:mise", f"function {NS}:miser", f"execute if score #ok ca.t matches 0 run return run function {NS}:{GR}/page"] + TG + [
    f"{S} set @s ca.anim 20", f"{S} set @s ca.ja 6", "dialog clear @s", "title @s times 0 10 4",
    "playsound minecraft:item.brush.brushing.generic master @s ~ ~ ~ 1 1.2"])
for r in ("ga", "gb", "gc"):
    fn(f"{GR}/sym_{r}", [f"execute if score #s ca.t matches {k} run data modify storage {NS}:d {r} set value {s}" for k, s in enumerate(GSYM, 1)])
fn(f"{GR}/anim", ["execute store result score #pair ca.t run scoreboard players get @s ca.anim", f"{S} operation #pair ca.t %= #2 ca.t",
                  "execute if score #pair ca.t matches 1 run return 0",
                  f'data modify storage {NS}:d ga set value {{text:"?",color:"gray",bold:true}}',
                  f'data modify storage {NS}:d gb set value {{text:"?",color:"gray",bold:true}}',
                  f'data modify storage {NS}:d gc set value {{text:"?",color:"gray",bold:true}}',
                  f"execute if score @s ca.anim matches ..2 run function {NS}:{GR}/devoiler",
                  f"function {NS}:{GR}/titre with storage {NS}:d",
                  "playsound minecraft:item.brush.brushing.sand master @s ~ ~ ~ 0.8 1.4"])
fn(f"{GR}/titre", ['$title @s title [{text:""},$(ga),{text:"   "},$(gb),{text:"   "},$(gc)]', 'title @s subtitle {text:"Ticket à gratter",color:"green"}'])
# symboles du ticket : 3 identiques si gagné, sinon 3 au hasard qui ne sont pas tous pareils
fn(f"{GR}/devoiler", [
    f"execute if score @s ca.r1 matches 1.. run {S} operation #s ca.t = @s ca.r1",
    f"execute if score @s ca.r1 matches 1.. run function {NS}:{GR}/sym_ga",
    f"execute if score @s ca.r1 matches 1.. run function {NS}:{GR}/sym_gb",
    f"execute if score @s ca.r1 matches 1.. run return run function {NS}:{GR}/sym_gc",
    "execute store result score #s ca.t run random value 1..7", f"{S} operation #s1 ca.t = #s ca.t", f"function {NS}:{GR}/sym_ga",
    "execute store result score #s ca.t run random value 1..7", f"{S} operation #s2 ca.t = #s ca.t", f"function {NS}:{GR}/sym_gb",
    "execute store result score #s ca.t run random value 1..7",
    f"execute if score #s1 ca.t = #s2 ca.t if score #s ca.t = #s1 ca.t run {S} add #s ca.t 1",
    f"execute if score #s ca.t matches 8 run {S} set #s ca.t 1",
    f"function {NS}:{GR}/sym_gc"])
GF = [f"function {NS}:{GR}/devoiler", f"{S} set #x ca.t 0"]
for k, (m, _p, _s, n) in enumerate(LOTS, 1):
    GF += [f"execute if score @s ca.r1 matches {k} run {S} set #x ca.t {m}",
           f'execute if score @s ca.r1 matches {k} run data modify storage {NS}:d lab set value "Trois {n.lower()} !"']
GF += [f'execute if score @s ca.r1 matches 0 run data modify storage {NS}:d lab set value "Pas de chance."',
       f"{S} operation #g ca.t = @s ca.m", f"{S} operation #g ca.t *= #x ca.t",
       f"execute if score #g ca.t matches 1.. run function {NS}:payer",
       f"execute if score #g ca.t matches 1.. run function {NS}:res_gain with storage {NS}:d",
       f"execute if score #g ca.t matches 0 run function {NS}:res_perdu with storage {NS}:d",
       "execute if score #g ca.t matches 1.. run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
       "execute if score #g ca.t matches 0 run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8",
       f"function {NS}:{GR}/page"]
fn(f"{GR}/fin", GF)

# nouveaux jeux (12/12/2026) : poker à plusieurs, vidéo poker, roue de la fortune
exec(open(os.path.join(ICI, "jeux2.py"), encoding="utf-8").read())
# journal des Écus de Commerce : chaque mise et chaque gain annoncés sur c.a_cas
exec(open(os.path.join(ICI, "..", "..", "metiers", "sources", "journal_ecus.py"), encoding="utf-8").read())
print("journal des Écus :", miroir_ecus(ROOT, "c.a_cas"), "lignes")
# ============================================================================ zip
nf = 0
ZIP = os.path.join(ICI, "..", "casino.zip")
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for dp, _d, fs in os.walk(ROOT):
        for f in sorted(fs):
            full = os.path.join(dp, f)
            zi = zipfile.ZipInfo(os.path.relpath(full, ROOT).replace(os.sep, "/"), date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, open(full, "rb").read())
            nf += 1
print(f"datapack casino : {nf} fichiers -> casino.zip ; {NTUILES} tuiles ; version {VERSION} ; modules {MODS}")
