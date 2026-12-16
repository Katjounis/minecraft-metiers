# -*- coding: utf-8 -*-
# Nouveaux jeux du casino (12/12/2026) : poker Texas Hold'em à plusieurs (g10), vidéo poker Jacks or Better (g7),
# Roue de la fortune (g8). Exécuté par datapack.py (partage fn, S, NS, T, L, btn, msg, dlg, page, L_SOLDE, L_RES,
# RANG_MISE, B_CASINO, ECU_C, PREF, NTP, MISES...). L'évaluation des mains est dans poker_eval.py (testée à part).
import poker_eval

for _n, _l in poker_eval.fonctions(NS).items():
    fn(_n, _l)

O = "ca.t"
RANGS_P = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "V", "D", "R", "A"]
COUL_P = ["♠", "♥", "♦", "♣"]
NOMS = poker_eval.NOMS_MAINS

# ---------------------------------------------------------------------------- cartes : libellé, tirage sans remise
# pk/carte : #x (0..51, -1 = cachée) -> storage casino:d <clé casino:t ck> = composant {text:"A♥",color:...}
fn("pk/carte", [
    'data modify storage casino:t cr set value "?"', 'data modify storage casino:t cs set value ""', 'data modify storage casino:t cc set value "gray"',
    f"execute if score #x {O} matches 0..51 run function {NS}:pk/carte_r",
    f"function {NS}:pk/carte_m with storage {NS}:t"])
fn("pk/carte_r", [f"{S} operation #xr {O} = #x {O}", f"{S} set #13 {O} 13", f"{S} operation #xr {O} %= #13 {O}",
                  f"{S} operation #xu {O} = #x {O}", f"{S} operation #xu {O} /= #13 {O}",
                  'data modify storage casino:t cc set value "white"'] +
   [f'execute if score #xr {O} matches {r} run data modify storage casino:t cr set value "{v}"' for r, v in enumerate(RANGS_P)] +
   [f'execute if score #xu {O} matches {u} run data modify storage casino:t cs set value "{c}"' for u, c in enumerate(COUL_P)] +
   [f'execute if score #xu {O} matches 1..2 run data modify storage casino:t cc set value "red"'])
fn("pk/carte_m", ['$data modify storage casino:d $(ck) set value {text:"$(cr)$(cs)",color:"$(cc)",bold:true}'])
# tirage : paquet = storage casino:p <casino:t k>.u (cartes déjà sorties) -> #card
fn("pk/tirer", [f"function {NS}:pk/tirer_m with storage {NS}:t"])
fn("pk/tirer_m", ['$data modify storage casino:t k set value "$(k)"',
                  "execute store result storage casino:t tc int 1 run random value 0..51",
                  f"function {NS}:pk/tirer_v with storage {NS}:t"])
fn("pk/tirer_v", [f'$execute if data storage casino:p $(k).u[{{c:$(tc)}}] run return run function {NS}:pk/tirer_m with storage {NS}:t',
                  '$data modify storage casino:p $(k).u append value {c:$(tc)}',
                  f"$scoreboard players set #card {O} $(tc)"])
fn("pk/vider", [f"function {NS}:pk/vider_m with storage {NS}:t"])
fn("pk/vider_m", ['$data modify storage casino:p $(k).u set value []'])

# ============================================================================ VIDÉO POKER (g7) : Jacks or Better 9/6
VP = "vpoker"
GAINS_VP = [("Quinte flush royale !", 800), ("Quinte flush !", 50), ("Carré !", 25), ("Full !", 9), ("Couleur !", 6),
            ("Quinte !", 4), ("Brelan !", 3), ("Deux paires !", 2), ("Paire de valets ou mieux !", 1)]
fn(f"{VP}/cle", [f"execute store result storage {NS}:t id int 1 run {S} get @s m.id", f"function {NS}:{VP}/cle_m with storage {NS}:t"])
fn(f"{VP}/cle_m", ['$data modify storage casino:t k set value "v$(id)"'])
VPP = [f"execute unless score @s ca.vpe matches 0.. run {S} set @s ca.vpe 0"]
for i in range(1, 6):
    VPP += [f"execute unless score @s ca.v{i} matches -1.. run {S} set @s ca.v{i} -1",
            f"execute unless score @s ca.h{i} matches 0.. run {S} set @s ca.h{i} 0",
            f"{S} operation #x {O} = @s ca.v{i}", f'data modify storage {NS}:t ck set value "vq{i}"', f"function {NS}:pk/carte",
            f'data modify storage {NS}:d vh{i} set value "·"', f'data modify storage {NS}:d vk{i} set value "gray"',
            f'execute if score @s ca.h{i} matches 1 run data modify storage {NS}:d vh{i} set value "✔"',
            f'execute if score @s ca.h{i} matches 1 run data modify storage {NS}:d vk{i} set value "green"']
fn(f"{VP}/page", [f"function {NS}:prep"] + VPP + [
    f"execute if score @s ca.vpe matches 1 run return run function {NS}:{VP}/page_m1 with storage {NS}:d",
    f"function {NS}:{VP}/page_m0 with storage {NS}:d"])
VP_CARTES = msg('[{text:""},$(vq1),{text:"   "},$(vq2),{text:"   "},$(vq3),{text:"   "},$(vq4),{text:"   "},$(vq5)]')
VP_REG = msg(L(T("Jacks or Better 9/6 : ", "aqua", True),
               T("Quinte flush royale x800, Quinte flush x50, Carré x25, Full x9, Couleur x6, Quinte x4, Brelan x3, Deux paires x2, "
                 "Paire de valets ou mieux x1. Mise maximale : 1 M.", "gray")))
fn(f"{VP}/page_m0", ["$" + dlg(L(T("Vidéo poker", "aqua", True)), [L_SOLDE, VP_CARTES, VP_REG, L_RES],
                               RANG_MISE + [btn(T("DISTRIBUER", "gold", True), 701, 200), B_CASINO], 6)])
fn(f"{VP}/page_m1", ["$" + dlg(L(T("Vidéo poker", "aqua", True)),
                               [L_SOLDE, VP_CARTES, msg(L(T("Clique sur les cartes à garder, puis TIRER.", "yellow"))), L_RES],
                               [btn(f'[{{text:""}},$(vq{i}),{{text:" $(vh{i})",color:"$(vk{i})",bold:true}}]', 710 + i, 58) for i in range(1, 6)] +
                               [btn(T("TIRER", "gold", True), 702, 150), B_CASINO], 5)])
fn(f"{VP}/action", [
    f"execute if score #v {O} matches 700 run return run function {NS}:{VP}/page",
    f"execute if score #v {O} matches 701 run return run function {NS}:{VP}/donner",
    f"execute if score #v {O} matches 702 run return run function {NS}:{VP}/tirer"] +
   [f"execute if score #v {O} matches {710 + i} if score @s ca.vpe matches 1 run function {NS}:{VP}/garder_{i}" for i in range(1, 6)] +
   [f"function {NS}:{VP}/page"])
for i in range(1, 6):
    fn(f"{VP}/garder_{i}", [f"{S} add @s ca.h{i} 1", f"execute if score @s ca.h{i} matches 2.. run {S} set @s ca.h{i} 0",
                            "playsound minecraft:item.book.page_turn master @s ~ ~ ~ 0.6 1.6", 'data modify storage casino:d rt set value ""'])
fn(f"{VP}/donner", [
    f"execute if score @s ca.vpe matches 1 run return run function {NS}:{VP}/page",
    f"function {NS}:mise",
    f'execute if score @s ca.mise matches 6 run data modify storage {NS}:d rt set value "Le vidéo poker accepte au plus 1 M par main."',
    f'execute if score @s ca.mise matches 6 run data modify storage {NS}:d rc set value "red"',
    f"execute if score @s ca.mise matches 6 run return run function {NS}:{VP}/page",
    f"function {NS}:miser", f"execute if score #ok {O} matches 0 run return run function {NS}:{VP}/page",
    f"function {NS}:{VP}/cle", f"function {NS}:pk/vider"] +
   sum([[f"function {NS}:pk/tirer", f"{S} operation @s ca.v{i} = #card {O}", f"{S} set @s ca.h{i} 0"] for i in range(1, 6)], []) + [
    f"{S} set @s ca.vpe 1",
    'data modify storage casino:d rt set value "Choisis les cartes à garder."', 'data modify storage casino:d rc set value "yellow"',
    "playsound minecraft:item.book.page_turn master @s ~ ~ ~ 1 1.2", f"function {NS}:{VP}/page"])
VT = [f"execute unless score @s ca.vpe matches 1 run return run function {NS}:{VP}/page", f"function {NS}:{VP}/cle"]
for i in range(1, 6):
    VT += [f"execute if score @s ca.h{i} matches 0 run function {NS}:pk/tirer",
           f"execute if score @s ca.h{i} matches 0 run {S} operation @s ca.v{i} = #card {O}"]
VT += [f"{S} operation #x{i} {O} = @s ca.v{i}" for i in range(1, 6)] + [f"{S} set #x6 {O} -1", f"{S} set #x7 {O} -1",
                                                                        f"function {NS}:pk/ev/main",
                                                                        f"{S} set #xm {O} 0", 'data modify storage casino:d lab set value "Rien."']
for (nom, mult), cond in zip(GAINS_VP, [f"if score #e_cat {O} matches 8 if score #e_k1 {O} matches 12", f"if score #e_cat {O} matches 8",
                                        f"if score #e_cat {O} matches 7", f"if score #e_cat {O} matches 6", f"if score #e_cat {O} matches 5",
                                        f"if score #e_cat {O} matches 4", f"if score #e_cat {O} matches 3", f"if score #e_cat {O} matches 2",
                                        f"if score #e_cat {O} matches 1 if score #e_k1 {O} matches 9.."]):
    VT += [f"execute if score #xm {O} matches 0 {cond} run data modify storage {NS}:d lab set value \"{nom}\"",
           f"execute if score #xm {O} matches 0 {cond} run {S} set #xm {O} {mult}"]
VT += [f"{S} operation #g {O} = @s ca.m", f"{S} operation #g {O} *= #xm {O}", f"{S} set @s ca.vpe 0",
       f"execute if score #g {O} matches 1.. run function {NS}:payer",
       f"execute if score #g {O} matches 1.. run function {NS}:res_gain with storage {NS}:d",
       f"execute if score #g {O} matches 0 run function {NS}:res_perdu with storage {NS}:d",
       "execute if score #g ca.t matches 1.. run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
       "execute if score #g ca.t matches 0 run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8",
       f"function {NS}:{VP}/page"]
fn(f"{VP}/tirer", VT)

# ============================================================================ ROUE DE LA FORTUNE (g8)
RO2 = "roue"
SEGS = [("x2", 2, 93, "white"), ("x4", 4, 46, "yellow"), ("x8", 8, 23, "aqua"), ("x16", 16, 12, "green"),
        ("x25", 25, 7, "light_purple"), ("x50", 50, 3, "gold"), ("PERDU", 0, 16, "red")]
assert sum(s[2] for s in SEGS) == 200
fn(f"{RO2}/seg", [f'execute if score #s {O} matches {k} run data modify storage {NS}:d sl set value "{s[0]}"' for k, s in enumerate(SEGS, 1)] +
   [f'execute if score #s {O} matches {k} run data modify storage {NS}:d sc set value "{s[3]}"' for k, s in enumerate(SEGS, 1)])
fn(f"{RO2}/page_p", [f'execute unless data storage {NS}:d sl run data modify storage {NS}:d sl set value "-"',
                     f'execute unless data storage {NS}:d sc run data modify storage {NS}:d sc set value "gray"'])
page(RO2, L(T("Roue de la fortune", "gold", True)),
     [T("Choisis une case : la roue paie x2, x4, x8, x16, x25 ou x50 ta mise si elle s’arrête dessus. ", "gray"),
      T("Gare aux cases PERDU.", "red")],
     [btn(T(s[0], s[3], True), 800 + k, 60) for k, s in enumerate(SEGS[:6], 1)], cols=6,
     extra_body=[msg(L(T("Dernier arrêt : ", "gray"), '{text:"$(sl)",color:"$(sc)",bold:true}'))])
fn(f"{RO2}/action", [f"execute if score #v {O} matches 800 run return run function {NS}:{RO2}/page",
                     f"execute if score #v {O} matches 801..806 run function {NS}:{RO2}/jouer"])
RJ = [f"{S} operation @s ca.rlt = #v {O}", f"function {NS}:mise", f"function {NS}:miser",
      f"execute if score #ok {O} matches 0 run return run function {NS}:{RO2}/page",
      f"execute store result score #r {O} run random value 1..200", f"{S} set @s ca.rln 7"]
acc = 0
for k, s in enumerate(SEGS, 1):
    RJ.append(f"execute if score #r {O} matches {acc + 1}..{acc + s[2]} run {S} set @s ca.rln {k}")
    acc += s[2]
RJ += [f"{S} set @s ca.anim 52", f"{S} set @s ca.ja 8", "dialog clear @s", "title @s times 0 12 4",
       "playsound minecraft:block.wooden_trapdoor.open master @s ~ ~ ~ 1 0.6"]
fn(f"{RO2}/jouer", RJ)
fn(f"{RO2}/anim", [
    f"{S} operation #pair {O} = @s ca.anim", f"{S} set #4 {O} 4", f"{S} operation #pair {O} %= #4 {O}",
    f"execute if score @s ca.anim matches ..30 unless score #pair {O} matches 0 run return 0",
    f"execute if score @s ca.anim matches 31.. if score #pair {O} matches 1 run return 0",
    f"execute if score @s ca.anim matches 31.. if score #pair {O} matches 3 run return 0",
    f"execute store result score #s {O} run random value 1..7",
    f"execute if score @s ca.anim matches ..6 run {S} operation #s {O} = @s ca.rln",
    f"function {NS}:{RO2}/seg", f"function {NS}:{RO2}/titre with storage {NS}:d",
    "execute if score @s ca.anim matches 7.. run playsound minecraft:block.note_block.hat master @s ~ ~ ~ 0.6 1.4",
    "execute if score @s ca.anim matches ..6 run playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1"])
fn(f"{RO2}/titre", ['$title @s title {text:"$(sl)",color:"$(sc)",bold:true}', 'title @s subtitle {text:"Roue de la fortune",color:"gold"}'])
RF2 = [f"{S} operation #s {O} = @s ca.rln", f"function {NS}:{RO2}/seg", f"function {NS}:{RO2}/lab with storage {NS}:d",
       f"{S} set #x {O} 0", f"{S} operation #w {O} = @s ca.rlt", f"{S} remove #w {O} 800"]
for k, s in enumerate(SEGS[:6], 1):
    RF2.append(f"execute if score #w {O} matches {k} if score @s ca.rln matches {k} run {S} set #x {O} {s[1]}")
RF2 += [f"{S} operation #g {O} = @s ca.m", f"{S} operation #g {O} *= #x {O}",
        f"execute if score #g {O} matches 1.. run function {NS}:payer",
        f"execute if score #g {O} matches 1.. run function {NS}:res_gain with storage {NS}:d",
        f"execute if score #g {O} matches 0 run function {NS}:res_perdu with storage {NS}:d",
        "execute if score #g ca.t matches 1.. run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
        "execute if score #g ca.t matches 0 run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.6 0.8",
        f"function {NS}:{RO2}/page"]
fn(f"{RO2}/fin", RF2)
fn(f"{RO2}/lab", ['$data modify storage casino:d lab set value "La roue s’arrête sur $(sl)."'])
# la grande roue tourne en continu, plus vite quand quelqu'un joue
fn(f"{RO2}/seconde", [
    f"{S} set #gstep {O} 60",
    f"execute if entity @a[scores={{ca.ja=8,ca.anim=1..}}] run {S} set #gstep {O} 300",
    f"{S} operation #gang {O} += #gstep {O}", f"execute if score #gang {O} matches 628.. run {S} remove #gang {O} 628",
    f"execute store result storage {NS}:t gang float 0.01 run {S} get #gang {O}",
    f"execute as @e[type=minecraft:item_display,tag=casino.groue] run function {NS}:{RO2}/tourner with storage {NS}:t"])
fn(f"{RO2}/tourner", ["$data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:$(gang),axis:[0f,0f,1f]},"
                      "right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[6.6f,6.6f,0.3f]}}"])

# ============================================================================ POKER TEXAS HOLD'EM À PLUSIEURS (g10)
# Marqueur de table (casino.ptab, casino.pm<k>) : ca.pt = numéro. État chargé dans #P_<champ> par pk/charger, rendu par
# pk/sauver. Sièges : joueurs (tag casino.pj, ca.pt = table, ca.ps = 1..6) et, s'il le faut, le croupier (marqueur
# casino.pj + casino.pbot). Main en cours : ca.pin = 1 et ca.pmn = numéro de la main de la table.
# Chaque joueur peut mettre au plus 100 grosses blindes par main (ca.cap) et doit les avoir pour s'asseoir :
# tout le monde peut suivre jusqu'au plafond, il n'y a donc jamais de pot secondaire.
PK = "pk"
CHAMPS = ["et", "cd", "ph", "pot", "cb", "mr", "tu", "bt", "bb", "cap", "mn", "k1", "k2", "k3", "k4", "k5"]
SEL = "@e[tag=casino.pj]"
TAB = f"if score @s ca.pt = #tk {O}"
MAIN = f"if score @s ca.pin matches 1 if score @s ca.pmn = #P_mn {O}"
CD_TOUR = 20
fn(f"{PK}/charger", [f"{S} operation #P_{c} {O} = @s ca.{c}" for c in CHAMPS])
fn(f"{PK}/sauver", [f"{S} operation @s ca.{c} = #P_{c} {O}" for c in CHAMPS])
CHARGER = f"execute as @e[type=minecraft:marker,tag=casino.ptab] {TAB} run function {NS}:{PK}/charger"
SAUVER = f"execute as @e[type=minecraft:marker,tag=casino.ptab] {TAB} run function {NS}:{PK}/sauver"
fn(f"{PK}/init", [f"execute if entity @s[tag=casino.pm{k}] run {S} set @s ca.pt {k}" for k in range(1, NTP + 1)] +
   [f"{S} set @s ca.{c} 0" for c in CHAMPS] + [f"{S} set @s ca.{c} -1" for c in ("k1", "k2", "k3", "k4", "k5")])
fn(f"{PK}/clic", [f"execute if entity @s[tag=casino.pt{k}] on target run {S} set @s ca.ptv {k}" for k in range(1, NTP + 1)] + ["return 0"])
fn(f"{PK}/cle", [f'execute if score #tk {O} matches {k} run data modify storage {NS}:t k set value "t{k}"' for k in range(1, NTP + 1)])
for i in range(1, 7):
    fn(f"{PK}/occupe_{i}", [f"execute as {SEL} {TAB} if score @s ca.ps matches {i} run return 1", "return 0"])


def suivant(var, extra):
    """pk/suivant_<var> : premier siège après #from (en tournant) qui remplit la condition -> #nx (0 : aucun)."""
    fn(f"{PK}/est_{var}", [f"execute as {SEL} {TAB} if score @s ca.ps = #c {O} {MAIN} {e}".rstrip() + " run return 1" for e in extra] + ["return 0"])
    L_ = [f"{S} set #nx {O} 0"]
    for d in range(1, 7):
        L_ += [f"{S} operation #c {O} = #from {O}", f"{S} add #c {O} {d}", f"execute if score #c {O} matches 7.. run {S} remove #c {O} 6",
               f"execute if score #nx {O} matches 0 if function {NS}:{PK}/est_{var} run {S} operation #nx {O} = #c {O}"]
    fn(f"{PK}/suivant_{var}", L_)


suivant("main", [""])
suivant("actif", [f"if score @s ca.pall matches 0"])
suivant("doit", [f"if score @s ca.pall matches 0 if score @s ca.pact matches 0", f"if score @s ca.pall matches 0 if score @s ca.pmi < #P_cb {O}"])
# compteurs de la table #tk : #nh (joueurs assis), #ns (sièges, croupier compris), #nin (dans la main), #nact (dans la main, pas à tapis)
fn(f"{PK}/compter", [f"{S} set #nh {O} 0", f"{S} set #ns {O} 0", f"{S} set #nin {O} 0", f"{S} set #nact {O} 0", f"{S} set #ndoit {O} 0",
                     f"execute as @a[tag=casino.pj] {TAB} run {S} add #nh {O} 1",
                     f"execute as {SEL} {TAB} run {S} add #ns {O} 1",
                     f"execute as {SEL} {TAB} {MAIN} run {S} add #nin {O} 1",
                     f"execute as {SEL} {TAB} {MAIN} if score @s ca.pall matches 0 run {S} add #nact {O} 1",
                     f"execute as {SEL} {TAB} {MAIN} if score @s ca.pall matches 0 if score @s ca.pact matches 0 run {S} add #ndoit {O} 1",
                     f"execute as {SEL} {TAB} {MAIN} if score @s ca.pall matches 0 if score @s ca.pact matches 1 if score @s ca.pmi < #P_cb {O} run {S} add #ndoit {O} 1"])
# nom d'un siège -> storage casino:t tn
fn(f"{PK}/nom", ['data modify storage casino:t tn set value "?"',
                 'execute if entity @s[type=minecraft:marker] run data modify storage casino:t tn set value "Le croupier"',
                 f"execute if entity @s[type=minecraft:player] run function {NS}:{PK}/nom_j"])
fn(f"{PK}/nom_j", [f"execute store result storage {NS}:t id int 1 run {S} get @s m.id", f"function {NS}:{PK}/nom_m with storage {NS}:t"])
fn(f"{PK}/nom_m", ['$data modify storage casino:t tn set from storage commerce:j l[{id:$(id)}].nom'])
# annonce à la table : storage casino:t am (texte), dite par le marqueur de la table à 16 blocs
fn(f"{PK}/dire", [f"execute as @e[type=minecraft:marker,tag=casino.ptab] {TAB} at @s run function {NS}:{PK}/dire_m with storage {NS}:t"])
fn(f"{PK}/dire_m", ['$tellraw @a[distance=..16] [{text:"[Poker] ",color:"aqua",bold:true},{text:"$(am)",color:"white",bold:false}]'])
fn(f"{PK}/dire_nom_m", ['$data modify storage casino:t am set value "$(tn) $(act)"'])


def annonce(act):
    """Annonce « <nom du siège courant (@s)> <act> » à la table."""
    return [f"function {NS}:{PK}/nom", f'data modify storage {NS}:t act set value "{act}"',
            f"function {NS}:{PK}/dire_nom_m with storage {NS}:t", f"function {NS}:{PK}/dire"]


# payer une somme #pm (siège @s, table chargée) : un joueur à court se couche (jamais de pot secondaire)
fn(f"{PK}/payer", [
    f"execute if entity @s[type=minecraft:player] if score @s c.ecus < #pm {O} run return run function {NS}:{PK}/a_sec",
    f"{S} operation #m {O} = #pm {O}",
    f"execute if entity @s[type=minecraft:player] if score #m {O} matches 1.. run function {NS}:miser",
    f"{S} operation @s ca.pmi += #pm {O}", f"{S} operation @s ca.ptot += #pm {O}", f"{S} operation #P_pot {O} += #pm {O}",
    f"execute if score @s ca.ptot >= #P_cap {O} run {S} set @s ca.pall 1"])
fn(f"{PK}/a_sec", [f"{S} set @s ca.pin 0"] + annonce("n’a plus assez d’Écus et se couche."))
# --- début d'une main
fn(f"{PK}/donner", [f"{S} set @s ca.pin 1", f"{S} operation @s ca.pmn = #P_mn {O}"] +
   [f"{S} set @s ca.{c} 0" for c in ("pmi", "ptot", "pact", "pall")] +
   [f"function {NS}:{PK}/tirer", f"{S} operation @s ca.c1 = #card {O}", f"function {NS}:{PK}/tirer", f"{S} operation @s ca.c2 = #card {O}"])
fn(f"{PK}/sans_fonds", [f"execute if score @s c.ecus < #P_cap {O} run function {NS}:{PK}/lever_force",
                        f"execute if score @s c.ecus < #P_cap {O} run " + dire("Il te faut au moins 100 grosses blindes pour rester à la table de poker.", "red")])
fn(f"{PK}/main", [
    f"function {NS}:{PK}/compter",
    f"execute if score #nh {O} matches 2.. as @e[tag=casino.pbot] {TAB} run kill @s",
    f"execute as @a[tag=casino.pj] {TAB} run function {NS}:{PK}/sans_fonds",
    f"function {NS}:{PK}/compter",
    f"execute if score #ns {O} matches ..1 run {S} set #P_et {O} 1",
    f"execute if score #ns {O} matches ..1 run return run {S} set #P_cd {O} 20",
    f"{S} add #P_mn {O} 1", f"{S} set #P_ph {O} 0", f"{S} set #P_pot {O} 0",
    f"function {NS}:{PK}/cle", f"function {NS}:{PK}/vider",
    f"execute as {SEL} {TAB} run function {NS}:{PK}/donner"] +
   sum([[f"function {NS}:{PK}/tirer", f"{S} operation #P_k{i} {O} = #card {O}"] for i in range(1, 6)], []) + [
    # bouton, blindes
    f"{S} operation #from {O} = #P_bt {O}", f"function {NS}:{PK}/suivant_main", f"{S} operation #P_bt {O} = #nx {O}",
    f"{S} operation #from {O} = #P_bt {O}", f"function {NS}:{PK}/suivant_main", f"{S} operation #sb {O} = #nx {O}",
    f"{S} operation #from {O} = #sb {O}", f"function {NS}:{PK}/suivant_main", f"{S} operation #bbs {O} = #nx {O}",
    f"{S} operation #pm {O} = #P_bb {O}", f"{S} operation #pm {O} /= #2 {O}",
    f"execute as {SEL} {TAB} if score @s ca.ps = #sb {O} run function {NS}:{PK}/payer",
    f"{S} operation #pm {O} = #P_bb {O}",
    f"execute as {SEL} {TAB} if score @s ca.ps = #bbs {O} run function {NS}:{PK}/payer",
    f"{S} operation #P_cb {O} = #P_bb {O}", f"{S} operation #P_mr {O} = #P_bb {O}",
    f"{S} set #P_et {O} 2", f"{S} set #P_cd {O} {CD_TOUR}",
    f"{S} operation #from {O} = #bbs {O}", f"function {NS}:{PK}/suivant_doit", f"{S} operation #P_tu {O} = #nx {O}",
    f"execute store result storage {NS}:t bbv int 1 run {S} get #P_bb {O}",
    f"function {NS}:{PK}/nouvelle_m with storage {NS}:t", f"function {NS}:{PK}/dire",
    f"execute as @e[type=minecraft:marker,tag=casino.ptab] {TAB} at @s run playsound minecraft:item.book.page_turn master @a[distance=..12] ~ ~ ~ 1 1",
    f"function {NS}:{PK}/afficher", f"{S} set #pref {O} 1"])
fn(f"{PK}/nouvelle_m", ['$data modify storage casino:t am set value "Nouvelle main ! Grosse blinde $(bbv) Écus. Cartes distribuées."'])
# --- actions : #act 1 coucher, 2 suivre/checker, 3 relancer, 4 tapis (siège @s, table chargée)
fn(f"{PK}/agir", [
    f"execute unless score @s ca.ps = #P_tu {O} run return 0",
    f"execute unless score @s ca.pin matches 1 run return 0",
    f"{S} operation #need {O} = #P_cb {O}", f"{S} operation #need {O} -= @s ca.pmi",
    f"{S} operation #room {O} = #P_cap {O}", f"{S} operation #room {O} -= @s ca.ptot",
    f"execute if score #act {O} matches 3 run function {NS}:{PK}/relance_ou_tapis",
    f"execute if score #act {O} matches 1 run function {NS}:{PK}/coucher",
    f"execute if score #act {O} matches 2 run function {NS}:{PK}/suivre",
    f"execute if score #act {O} matches 3 run function {NS}:{PK}/relancer",
    f"execute if score #act {O} matches 4 run function {NS}:{PK}/tapis",
    f"{S} set @s ca.pact 1",
    f"{S} set #pref {O} 1",
    f"function {NS}:{PK}/avancer"])
fn(f"{PK}/relance_ou_tapis", [f"{S} operation #rr {O} = #P_mr {O}", f"execute if score #rr {O} < #P_bb {O} run {S} operation #rr {O} = #P_bb {O}",
                              f"{S} operation #tg {O} = #P_cb {O}", f"{S} operation #tg {O} += #rr {O}",
                              f"{S} operation #pm {O} = #tg {O}", f"{S} operation #pm {O} -= @s ca.pmi",
                              f"execute if score #pm {O} >= #room {O} run {S} set #act {O} 4"])
fn(f"{PK}/coucher", [f"{S} set @s ca.pin 0"] + annonce("se couche."))
fn(f"{PK}/suivre", [f"execute if score #need {O} matches ..0 run return run function {NS}:{PK}/checker",
                    f"{S} operation #pm {O} = #need {O}", f"execute if score #pm {O} > #room {O} run {S} operation #pm {O} = #room {O}",
                    f"function {NS}:{PK}/payer"] + annonce("suit."))
fn(f"{PK}/checker", annonce("checke."))
fn(f"{PK}/relancer", [f"function {NS}:{PK}/payer", f"execute unless score @s ca.pin matches 1 run return 0",
                      f"{S} operation #P_cb {O} = #tg {O}", f"{S} operation #P_mr {O} = #rr {O}",
                      f"function {NS}:{PK}/relance_autres",
                      f"execute store result storage {NS}:t tgv int 1 run {S} get #P_cb {O}",
                      f"function {NS}:{PK}/nom", f"function {NS}:{PK}/relance_m with storage {NS}:t", f"function {NS}:{PK}/dire"])
fn(f"{PK}/relance_m", ['$data modify storage casino:t am set value "$(tn) relance à $(tgv) Écus !"'])
fn(f"{PK}/relance_autres", [f"{S} operation #moi {O} = @s ca.ps", f"execute as {SEL} {TAB} {MAIN} unless score @s ca.ps = #moi {O} run {S} set @s ca.pact 0"])
fn(f"{PK}/tapis", [f"execute if score #room {O} matches ..0 run return run function {NS}:{PK}/suivre",
                   f"{S} operation #pm {O} = #room {O}", f"function {NS}:{PK}/payer", f"execute unless score @s ca.pin matches 1 run return 0",
                   f"{S} set @s ca.pall 1",
                   f"execute if score @s ca.pmi > #P_cb {O} run function {NS}:{PK}/tapis_relance"] + annonce("fait TAPIS !") +
   [f"execute as @e[type=minecraft:marker,tag=casino.ptab] {TAB} at @s run playsound minecraft:entity.firework_rocket.blast master @a[distance=..14] ~ ~2 ~ 0.6 1"])
fn(f"{PK}/tapis_relance", [f"{S} operation #r2 {O} = @s ca.pmi", f"{S} operation #r2 {O} -= #P_cb {O}",
                           f"execute if score #r2 {O} >= #P_mr {O} run {S} operation #P_mr {O} = #r2 {O}",
                           f"{S} operation #P_cb {O} = @s ca.pmi", f"function {NS}:{PK}/relance_autres"])
# --- la suite après une action (table chargée)
fn(f"{PK}/avancer", [
    f"function {NS}:{PK}/compter",
    f"execute if score #nin {O} matches ..1 run return run function {NS}:{PK}/gagne_seul",
    f"execute if score #ndoit {O} matches 0 run return run function {NS}:{PK}/tour_suivant",
    f"{S} operation #from {O} = #P_tu {O}", f"function {NS}:{PK}/suivant_doit", f"{S} operation #P_tu {O} = #nx {O}",
    f"{S} set #P_cd {O} {CD_TOUR}", f"{S} set #pref {O} 1",
    f"execute as @a[tag=casino.pj] {TAB} if score @s ca.ps = #P_tu {O} at @s run playsound minecraft:block.note_block.pling master @s ~ ~ ~ 1 1.6"])
RUES = {1: "Le flop", 2: "Le turn", 3: "La river"}
fn(f"{PK}/tour_suivant", [
    f"{S} add #P_ph {O} 1",
    f"execute as {SEL} {TAB} run {S} set @s ca.pmi 0", f"execute as {SEL} {TAB} run {S} set @s ca.pact 0",
    f"{S} set #P_cb {O} 0", f"{S} operation #P_mr {O} = #P_bb {O}",
    f"execute if score #P_ph {O} matches 4.. run return run function {NS}:{PK}/abattage"] +
   [f'execute if score #P_ph {O} matches {p} run data modify storage {NS}:t am set value "{n} tombe."' for p, n in RUES.items()] + [
    f"function {NS}:{PK}/dire",
    f"execute as @e[type=minecraft:marker,tag=casino.ptab] {TAB} at @s run playsound minecraft:item.book.page_turn master @a[distance=..12] ~ ~ ~ 1 1.4",
    f"function {NS}:{PK}/afficher", f"{S} set #pref {O} 1",
    f"function {NS}:{PK}/compter",
    f"execute if score #nact {O} matches ..1 run return run function {NS}:{PK}/tour_suivant",
    f"{S} operation #from {O} = #P_bt {O}", f"function {NS}:{PK}/suivant_actif", f"{S} operation #P_tu {O} = #nx {O}",
    f"{S} set #P_cd {O} {CD_TOUR}"])
# --- fin de main
fn(f"{PK}/net", [f"{S} operation #rk {O} = #P_pot {O}", f"{S} operation #rk {O} /= #20 {O}",
                 f"{S} operation #net {O} = #P_pot {O}", f"{S} operation #net {O} -= #rk {O}"])
fn(f"{PK}/gagne_seul", [f"function {NS}:{PK}/net", f"{S} operation #g {O} = #net {O}",
                        f"execute as {SEL} {TAB} {MAIN} at @s run function {NS}:{PK}/encaisser",
                        f"function {NS}:{PK}/fin_main"])
fn(f"{PK}/encaisser", [f"execute if entity @s[type=minecraft:player] if score #g {O} matches 1.. run function {NS}:payer",
                       f"execute store result storage {NS}:t gv int 1 run {S} get #g {O}",
                       f"function {NS}:{PK}/nom", f"function {NS}:{PK}/encaisser_m with storage {NS}:t", f"function {NS}:{PK}/dire",
                       "execute if entity @s[type=minecraft:player] run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.2"])
fn(f"{PK}/encaisser_m", ['$data modify storage casino:t am set value "$(tn) remporte $(gv) Écus !"'])
fn(f"{PK}/fin_main", [f"{S} set #P_et {O} 1", f"{S} set #P_cd {O} 10", f"{S} set #pref {O} 1", f"function {NS}:{PK}/afficher"])
# abattage : chaque main est évaluée (7 cartes), le meilleur score gagne, égalité = partage
ABA = [f"{S} set #best {O} -1", f"execute as {SEL} {TAB} {MAIN} at @s run function {NS}:{PK}/evaluer",
       f"execute as {SEL} {TAB} {MAIN} if score @s ca.psc > #best {O} run {S} operation #best {O} = @s ca.psc",
       f"{S} set #nw {O} 0", f"execute as {SEL} {TAB} {MAIN} if score @s ca.psc = #best {O} run {S} add #nw {O} 1",
       f"function {NS}:{PK}/net", f"{S} operation #g {O} = #net {O}", f"execute if score #nw {O} matches 1.. run {S} operation #g {O} /= #nw {O}",
       f"{S} set #P_ph {O} 4",
       f"execute as {SEL} {TAB} {MAIN} if score @s ca.psc = #best {O} at @s run function {NS}:{PK}/encaisser",
       f"function {NS}:{PK}/fin_main"]
fn(f"{PK}/abattage", ABA)
EV = [f"{S} operation #x1 {O} = @s ca.c1", f"{S} operation #x2 {O} = @s ca.c2"] + [f"{S} operation #x{i + 2} {O} = #P_k{i} {O}" for i in range(1, 6)] + [
    f"function {NS}:{PK}/ev/main", f"{S} operation @s ca.psc = #e_sc {O}"] + \
    [f'execute if score #e_cat {O} matches {c} run data modify storage {NS}:t hn set value "{n}"' for c, n in enumerate(NOMS)] + [
    f"{S} operation #x {O} = @s ca.c1", f'data modify storage {NS}:t ck set value "s1"', f"function {NS}:{PK}/carte",
    f"{S} operation #x {O} = @s ca.c2", f'data modify storage {NS}:t ck set value "s2"', f"function {NS}:{PK}/carte",
    f"function {NS}:{PK}/nom", f"data modify storage {NS}:d tn set from storage {NS}:t tn", f"data modify storage {NS}:d hn set from storage {NS}:t hn",
    f"function {NS}:{PK}/montrer_m with storage {NS}:d"]
fn(f"{PK}/evaluer", EV)
fn(f"{PK}/montrer_m", ['$tellraw @a[distance=..16] [{text:"[Poker] ",color:"aqua",bold:true},{text:"$(tn) : ",color:"white",bold:false},$(s1),{text:" "},$(s2),{text:"  $(hn)",color:"gold",bold:false}]'])
# cartes communes au-dessus de la table (selon la rue) et dans les fenêtres : storage casino:d q1..q5
AFF = []
for i in range(1, 6):
    vis = {1: 1, 2: 1, 3: 1, 4: 2, 5: 3}[i]
    AFF += [f"{S} set #x {O} -1", f"execute if score #P_ph {O} matches {vis}.. run {S} operation #x {O} = #P_k{i} {O}",
            f"execute if score #P_et {O} matches 0 run {S} set #x {O} -1",
            f'data modify storage {NS}:t ck set value "q{i}"', f"function {NS}:{PK}/carte"]
fn(f"{PK}/communes", AFF)
fn(f"{PK}/afficher", [f"function {NS}:{PK}/communes", f"execute store result storage {NS}:d tk int 1 run {S} get #tk {O}",
                      f"function {NS}:{PK}/afficher_m with storage {NS}:d"])
fn(f"{PK}/afficher_m", ['$execute as @e[type=minecraft:text_display,tag=casino.pcartes$(tk)] run data merge entity @s '
                        '{text:[{text:""},$(q1),{text:"  "},$(q2),{text:"  "},$(q3),{text:"  "},$(q4),{text:"  "},$(q5)]}'])
# --- rafraîchir les fenêtres des joueurs assis à la table #tk (après sauvegarde)
fn(f"{PK}/rafraichir", [f"{S} operation #tkr {O} = #tk {O}",
                        f"execute as @a[tag=casino.pj] if score @s ca.pt = #tkr {O} at @s run function {NS}:poker/page",
                        f"{S} operation #tk {O} = #tkr {O}", f"{S} set #pref {O} 0"])
# --- croupier (IA simple)
BOT = [f"{S} operation #x1 {O} = @s ca.c1", f"{S} operation #x2 {O} = @s ca.c2"]
for i in range(1, 6):
    vis = {1: 1, 2: 1, 3: 1, 4: 2, 5: 3}[i]
    BOT += [f"{S} set #x{i + 2} {O} -1", f"execute if score #P_ph {O} matches {vis}.. run {S} operation #x{i + 2} {O} = #P_k{i} {O}"]
BOT += [f"function {NS}:{PK}/ev/main",
        f"{S} operation #r1 {O} = @s ca.c1", f"{S} operation #r1 {O} %= #13 {O}", f"{S} operation #r2 {O} = @s ca.c2", f"{S} operation #r2 {O} %= #13 {O}",
        f"{S} set #force {O} 0",
        f"execute if score #e_cat {O} matches 2.. run {S} set #force {O} 2",
        f"execute if score #P_ph {O} matches 0 if score #e_cat {O} matches 1 if score #r1 {O} matches 8.. run {S} set #force {O} 2",
        f"execute if score #force {O} matches 0 if score #e_cat {O} matches 1 run {S} set #force {O} 1",
        f"execute if score #force {O} matches 0 if score #P_ph {O} matches 0 if score #r1 {O} matches 8.. if score #r2 {O} matches 8.. run {S} set #force {O} 1",
        f"execute if score #force {O} matches 0 if score #P_ph {O} matches 0 if score #r1 {O} matches 12 run {S} set #force {O} 1",
        f"execute if score #force {O} matches 0 if score #P_ph {O} matches 0 if score #r2 {O} matches 12 run {S} set #force {O} 1",
        f"{S} operation #need {O} = #P_cb {O}", f"{S} operation #need {O} -= @s ca.pmi",
        f"{S} operation #lim {O} = #P_bb {O}", f"{S} set #6 {O} 6", f"{S} operation #lim {O} *= #6 {O}",
        f"{S} operation #cap4 {O} = #P_cap {O}", f"{S} operation #cap4 {O} /= #4 {O}",
        "execute store result score #r ca.t run random value 1..100",
        f"{S} set #act {O} 1",
        f"execute if score #need {O} matches ..0 run {S} set #act {O} 2",
        f"execute if score #force {O} matches 0 if score #need {O} matches 1.. if score #need {O} <= #P_bb {O} if score #r {O} matches ..40 run {S} set #act {O} 2",
        f"execute if score #force {O} matches 1 if score #need {O} <= #lim {O} run {S} set #act {O} 2",
        f"execute if score #force {O} matches 1 if score #r {O} matches ..25 run {S} set #act {O} 2",
        f"execute if score #force {O} matches 2 run {S} set #act {O} 2",
        f"execute if score #force {O} matches 2 if score #r {O} matches ..55 if score #P_cb {O} < #cap4 {O} run {S} set #act {O} 3",
        f"function {NS}:{PK}/agir"]
fn(f"{PK}/bot_jouer", BOT)
# --- chaque seconde, pour chaque table (en tant que marqueur)
fn(f"{PK}/seconde", [
    f"execute unless score @s ca.pt matches 1.. run function {NS}:{PK}/init",
    f"{S} operation #tk {O} = @s ca.pt", f"function {NS}:{PK}/charger", f"{S} set #pref {O} 0",
    f"function {NS}:{PK}/compter",
    f"execute if score #nh {O} matches 0 run function {NS}:{PK}/vide",
    f"execute if score #nh {O} matches 1.. if score #P_et {O} matches 1 run function {NS}:{PK}/attente",
    f"execute if score #nh {O} matches 1.. if score #P_et {O} matches 2 run function {NS}:{PK}/en_jeu",
    f"function {NS}:{PK}/sauver",
    f"execute if score #pref {O} matches 1 run function {NS}:{PK}/rafraichir"])
fn(f"{PK}/vide", [f"execute as @e[tag=casino.pbot] {TAB} run kill @s",
                  f"execute unless score #P_et {O} matches 0 run {S} set #pref {O} 1",
                  f"{S} set #P_et {O} 0", f"{S} set #P_ph {O} 0", f"{S} set #P_pot {O} 0"])
fn(f"{PK}/attente", [
    f"{S} remove #P_cd {O} 1",
    f"{S} operation #mn1 {O} = #P_mn {O}", f"{S} add #mn1 {O} 1",
    f"{S} set #nr {O} 0", f"execute as @a[tag=casino.pj] {TAB} if score @s ca.prd = #mn1 {O} run {S} add #nr {O} 1",
    f"execute if score #ns {O} matches 2.. if score #nr {O} = #nh {O} if score #P_cd {O} matches 4.. run {S} set #P_cd {O} 3",
    f"execute store result storage {NS}:t pb.cd int 1 run {S} get #P_cd {O}",
    f"execute store result storage {NS}:t pb.ns int 1 run {S} get #ns {O}",
    f"execute if score #ns {O} matches 2.. run function {NS}:{PK}/barre_att with storage {NS}:t pb",
    f"execute if score #ns {O} matches ..1 as @a[tag=casino.pj] {TAB} run title @s actionbar {{text:\"Poker : en attente d’un 2e joueur, ou joue contre le croupier.\",color:\"aqua\"}}",
    f"execute if score #P_cd {O} matches 1..3 as @e[type=minecraft:marker,tag=casino.ptab] {TAB} at @s run playsound minecraft:block.note_block.hat master @a[distance=..12] ~ ~ ~ 1 1.5",
    f"execute if score #P_cd {O} matches ..0 if score #ns {O} matches 2.. run return run function {NS}:{PK}/main",
    f"execute if score #P_cd {O} matches ..0 run {S} set #P_cd {O} 20"])
fn(f"{PK}/barre_att", ['$execute as @a[tag=casino.pj] if score @s ca.pt = #tk ca.t run title @s actionbar [{text:"Poker · main suivante dans ",color:"aqua"},'
                       '{text:"$(cd) s",color:"yellow",bold:true},{text:"   ($(ns) joueurs, PRÊT pour accélérer)",color:"gray"}]'])
fn(f"{PK}/en_jeu", [
    f"{S} remove #P_cd {O} 1",
    # le joueur dont c'est le tour est parti : on passe
    f"execute unless function {NS}:{PK}/tour_la run return run function {NS}:{PK}/avancer",
    f"execute if score #P_cd {O} matches ..17 as @e[tag=casino.pbot] {TAB} if score @s ca.ps = #P_tu {O} run return run function {NS}:{PK}/bot_jouer",
    f"execute if score #P_cd {O} matches ..0 as {SEL} {TAB} if score @s ca.ps = #P_tu {O} run return run function {NS}:{PK}/delai",
    f"execute store result storage {NS}:t pb.cd int 1 run {S} get #P_cd {O}",
    f"execute store result storage {NS}:t pb.pot int 1 run {S} get #P_pot {O}",
    f"execute as {SEL} {TAB} if score @s ca.ps = #P_tu {O} run function {NS}:{PK}/nom",
    f"data modify storage {NS}:t pb.tn set from storage {NS}:t tn",
    f"execute as @a[tag=casino.pj] {TAB} unless score @s ca.ps = #P_tu {O} run function {NS}:{PK}/barre_jeu with storage {NS}:t pb",
    f"execute as @a[tag=casino.pj] {TAB} if score @s ca.ps = #P_tu {O} run function {NS}:{PK}/barre_toi with storage {NS}:t pb",
    f"execute if score #P_cd {O} matches 1..5 as @a[tag=casino.pj] {TAB} if score @s ca.ps = #P_tu {O} at @s run playsound minecraft:block.note_block.hat master @s ~ ~ ~ 1 1.8"])
fn(f"{PK}/tour_la", [f"execute as {SEL} {TAB} if score @s ca.ps = #P_tu {O} {MAIN} if score @s ca.pall matches 0 run return 1", "return 0"])
fn(f"{PK}/barre_jeu", ['$title @s actionbar [{text:"Poker · pot $(pot) Écus · ",color:"aqua"},{text:"$(tn)",color:"white"},{text:" réfléchit ($(cd) s)",color:"gray"}]'])
fn(f"{PK}/barre_toi", ['$title @s actionbar [{text:"À TOI DE JOUER ! ",color:"gold",bold:true},{text:"$(cd) s · pot $(pot) Écus",color:"yellow"}]'])
fn(f"{PK}/delai", [f"{S} set #act {O} 1", f"execute if score @s ca.pmi >= #P_cb {O} run {S} set #act {O} 2", f"function {NS}:{PK}/agir"])

# --- joueurs : s'asseoir, se lever, prêt, contre le croupier, actions
fn(f"{PK}/table_joueur", [f"{S} set #tk {O} 0",
                          f"execute if entity @s[tag=casino.pj] run {S} operation #tk {O} = @s ca.pt",
                          f"execute unless entity @s[tag=casino.pj] if score @s ca.ptv matches 1.. run {S} operation #tk {O} = @s ca.ptv"])
AS = [f"function {NS}:{PK}/table_joueur",
      f'execute if entity @s[tag=casino.pj] run data modify storage {NS}:d rt set value "Tu es déjà assis."',
      f"execute if entity @s[tag=casino.pj] run return run function {NS}:poker/page",
      f"execute unless score #tk {O} matches 1.. run return run function {NS}:poker/page",
      CHARGER, f"function {NS}:mise",
      f'execute if score #P_et {O} matches 0 if score @s ca.mise matches 6 run data modify storage {NS}:d rt set value "Grosse blinde de 1 M au plus."',
      f"execute if score #P_et {O} matches 0 if score @s ca.mise matches 6 run return run function {NS}:poker/page",
      f"execute if score #P_et {O} matches 0 run {S} operation #P_bb {O} = #m {O}",
      f"execute if score #P_et {O} matches 0 run {S} operation #P_cap {O} = #m {O}",
      f"execute if score #P_et {O} matches 0 run {S} operation #P_cap {O} *= #100 {O}",
      f"execute store result storage {NS}:t capv int 1 run {S} get #P_cap {O}",
      f"execute if score @s c.ecus < #P_cap {O} run return run function {NS}:{PK}/trop_pauvre with storage {NS}:t",
      f"{S} set #ps {O} 0"] + \
     [f"execute if score #ps {O} matches 0 unless function {NS}:{PK}/occupe_{i} run {S} set #ps {O} {i}" for i in range(1, 7)] + [
      f'execute if score #ps {O} matches 0 run data modify storage {NS}:d rt set value "La table est complète."',
      f"execute if score #ps {O} matches 0 run return run function {NS}:poker/page",
      f"{S} operation @s ca.pt = #tk {O}", f"{S} operation @s ca.ps = #ps {O}", "tag @s add casino.pj",
      f"{S} set @s ca.pin 0", f"{S} set @s ca.pmn -1", f"{S} set @s ca.prd -1"] + \
     [f"execute if score #tk {O} matches {k} if score #ps {O} matches {i} run ride @s mount @e[type=minecraft:armor_stand,tag=casino.pks{k}_{i},limit=1]"
      for k in range(1, NTP + 1) for i in range(1, 7)] + [
      f"execute if score #P_et {O} matches 0 run {S} set #P_cd {O} 30",
      f"execute if score #P_et {O} matches 0 run {S} set #P_et {O} 1"] + annonce("s’assoit à la table.") + [
      'data modify storage casino:d rt set value "Bienvenue à la table ! La main commence quand le compte à rebours arrive à zéro."',
      'data modify storage casino:d rc set value "green"',
      SAUVER, f"function {NS}:{PK}/rafraichir"]
fn(f"{PK}/asseoir", AS)
fn(f"{PK}/trop_pauvre", ['$data modify storage casino:d rt set value "Il faut au moins $(capv) Écus (100 grosses blindes) pour s’asseoir."',
                         'data modify storage casino:d rc set value "red"', f"function {NS}:poker/page"])
fn(f"{PK}/lever_force", ["tag @s remove casino.pj", f"{S} set @s ca.ps 0", f"{S} set @s ca.pin 0", "ride @s dismount"])
fn(f"{PK}/lever", [
    f"execute unless entity @s[tag=casino.pj] run return run function {NS}:poker/page",
    f"function {NS}:{PK}/table_joueur", CHARGER,
    f"execute if score #P_et {O} matches 2 if score @s ca.ps = #P_tu {O} if score @s ca.pin matches 1 run {S} set #act {O} 1",
    f"execute if score #P_et {O} matches 2 if score @s ca.ps = #P_tu {O} if score @s ca.pin matches 1 run function {NS}:{PK}/agir",
    f"{S} set @s ca.pin 0"] + annonce("quitte la table.") + [
    f"function {NS}:{PK}/lever_force",
    f"execute if score #P_et {O} matches 2 run function {NS}:{PK}/compter",
    f"execute if score #P_et {O} matches 2 if score #nin {O} matches ..1 run function {NS}:{PK}/gagne_seul",
    SAUVER, f"function {NS}:{PK}/rafraichir",
    'data modify storage casino:d rt set value "Tu as quitté la table."', f"function {NS}:poker/page"])
fn(f"{PK}/partir", [
    f"function {NS}:{PK}/table_joueur", CHARGER,
    f"execute if score #P_et {O} matches 2 if score @s ca.ps = #P_tu {O} if score @s ca.pin matches 1 run {S} set #act {O} 1",
    f"execute if score #P_et {O} matches 2 if score @s ca.ps = #P_tu {O} if score @s ca.pin matches 1 run function {NS}:{PK}/agir",
    f"{S} set @s ca.pin 0"] + annonce("quitte la table.") + [
    f"function {NS}:{PK}/lever_force",
    f"execute if score #P_et {O} matches 2 run function {NS}:{PK}/compter",
    f"execute if score #P_et {O} matches 2 if score #nin {O} matches ..1 run function {NS}:{PK}/gagne_seul",
    SAUVER, f"function {NS}:{PK}/rafraichir"])
fn(f"{PK}/pret", [f"execute unless entity @s[tag=casino.pj] run return run function {NS}:poker/page",
                  f"function {NS}:{PK}/table_joueur", CHARGER,
                  f"{S} operation @s ca.prd = #P_mn {O}", f"{S} add @s ca.prd 1",
                  'data modify storage casino:d rt set value "Prêt ! La main part quand tout le monde l’est."', 'data modify storage casino:d rc set value "green"',
                  f"function {NS}:poker/page"])
fn(f"{PK}/contre_croupier", [
    f"execute unless entity @s[tag=casino.pj] run return run function {NS}:poker/page",
    f"function {NS}:{PK}/table_joueur", CHARGER, f"function {NS}:{PK}/compter",
    f'execute unless score #nh {O} matches 1 run data modify storage {NS}:d rt set value "Le croupier ne joue que si tu es seul à la table."',
    f"execute unless score #nh {O} matches 1 run return run function {NS}:poker/page",
    f"execute if entity @e[tag=casino.pbot] if function {NS}:{PK}/bot_la run return run function {NS}:poker/page",
    f"{S} set #ps {O} 0"] +
    [f"execute if score #ps {O} matches 0 unless function {NS}:{PK}/occupe_{i} run {S} set #ps {O} {i}" for i in range(1, 7)] + [
    f"execute as @e[type=minecraft:marker,tag=casino.ptab] {TAB} at @s run summon minecraft:marker ~ ~ ~ {{Tags:[\"casino.e\",\"casino.pj\",\"casino.pbot\",\"casino.pnew\"]}}",
    f"execute as @e[tag=casino.pnew] run function {NS}:{PK}/bot_init",
    f"execute if score #P_cd {O} matches 4.. run {S} set #P_cd {O} 3",
    'data modify storage casino:d am set value ""', 'data modify storage casino:t am set value "Le croupier prend place : heads-up !"',
    f"function {NS}:{PK}/dire", SAUVER, f"function {NS}:{PK}/rafraichir"])
fn(f"{PK}/bot_la", [f"execute as @e[tag=casino.pbot] {TAB} run return 1", "return 0"])
fn(f"{PK}/bot_init", ["tag @s remove casino.pnew", f"{S} operation @s ca.pt = #tk {O}", f"{S} operation @s ca.ps = #ps {O}",
                      f"{S} set @s c.ecus 2000000000", f"{S} set @s ca.pin 0", f"{S} set @s ca.pmn -1"])
JOUER = [f"execute unless entity @s[tag=casino.pj] run return run function {NS}:poker/page",
         f"function {NS}:{PK}/table_joueur", CHARGER,
         f"execute unless score #P_et {O} matches 2 run return run function {NS}:poker/page",
         f"execute unless score @s ca.ps = #P_tu {O} run data modify storage {NS}:d rt set value \"Ce n’est pas ton tour.\"",
         f"execute unless score @s ca.ps = #P_tu {O} run return run function {NS}:poker/page",
         f"{S} operation #act {O} = #v {O}", f"{S} remove #act {O} 1009",
         'data modify storage casino:d rt set value ""',
         f"function {NS}:{PK}/agir", SAUVER, f"function {NS}:{PK}/rafraichir"]
fn(f"{PK}/jouer", JOUER)
fn("poker/action", [
    f"execute if score #v {O} matches 1000 run return run function {NS}:poker/page",
    f"execute if score #v {O} matches 1001 run return run function {NS}:{PK}/asseoir",
    f"execute if score #v {O} matches 1002 run return run function {NS}:{PK}/lever",
    f"execute if score #v {O} matches 1003 run return run function {NS}:{PK}/pret",
    f"execute if score #v {O} matches 1004 run return run function {NS}:{PK}/contre_croupier",
    f"execute if score #v {O} matches 1010..1013 run return run function {NS}:{PK}/jouer"])
# --- fenêtre du joueur
PG = [f"function {NS}:prep", f"function {NS}:{PK}/table_joueur",
      'data modify storage casino:d tl set value "Clique sur une table de poker pour y jouer."',
      f"execute store result storage {NS}:d tk int 1 run {S} get #tk {O}"] + \
     [f'data modify storage {NS}:d {k} set value {{text:"?",color:"gray"}}' for k in ("q1", "q2", "q3", "q4", "q5", "m1", "m2")] + \
     [f'data modify storage {NS}:d {k} set value 0' for k in ("pot", "bb", "cap", "need", "rr")] + \
     [f"execute if score #tk {O} matches 1.. run function {NS}:{PK}/page_t",
      f"execute if entity @s[tag=casino.pj] if score #P_et {O} matches 2 if score @s ca.ps = #P_tu {O} if score @s ca.pin matches 1 if score @s ca.pmn = #P_mn {O} "
      f"run return run function {NS}:{PK}/page_tour with storage {NS}:d",
      f"execute if entity @s[tag=casino.pj] run return run function {NS}:{PK}/page_att with storage {NS}:d",
      f"function {NS}:{PK}/page_libre with storage {NS}:d"]
fn("poker/page", PG)
PT = [CHARGER, f"function {NS}:{PK}/compter", f"function {NS}:{PK}/communes"] + \
     [f"execute store result storage {NS}:d {k} int 1 run {S} get #P_{c} {O}" for k, c in (("pot", "pot"), ("bb", "bb"), ("cap", "cap"))] + [
    f"execute store result storage {NS}:d cdv int 1 run {S} get #P_cd {O}",
    f"execute store result storage {NS}:d nsv int 1 run {S} get #ns {O}",
    f"execute if entity @s[tag=casino.pj] if score @s ca.pmn = #P_mn {O} run function {NS}:{PK}/mes_cartes",
    f"{S} operation #need {O} = #P_cb {O}", f"{S} operation #need {O} -= @s ca.pmi",
    f"execute unless score @s ca.pmn = #P_mn {O} run {S} operation #need {O} = #P_cb {O}",
    f"execute if score #need {O} matches ..-1 run {S} set #need {O} 0",
    f"execute store result storage {NS}:d need int 1 run {S} get #need {O}",
    f"{S} operation #rr {O} = #P_mr {O}", f"execute if score #rr {O} < #P_bb {O} run {S} operation #rr {O} = #P_bb {O}",
    f"{S} operation #rr {O} += #P_cb {O}", f"execute store result storage {NS}:d rr int 1 run {S} get #rr {O}",
    f'data modify storage {NS}:d lc set value "Checker"',
    f"execute if score #need {O} matches 1.. run function {NS}:{PK}/lc_m with storage {NS}:d",
    f"execute if score #P_et {O} matches 0 run function {NS}:{PK}/tl0 with storage {NS}:d",
    f"execute if score #P_et {O} matches 1 run function {NS}:{PK}/tl1 with storage {NS}:d",
    f"execute if score #P_et {O} matches 2 as {SEL} {TAB} if score @s ca.ps = #P_tu {O} run function {NS}:{PK}/nom",
    f"execute if score #P_et {O} matches 2 run data modify storage {NS}:d tn set from storage {NS}:t tn",
    f"execute if score #P_et {O} matches 2 run function {NS}:{PK}/tl2 with storage {NS}:d"]
fn(f"{PK}/page_t", PT)
fn(f"{PK}/lc_m", ['$data modify storage casino:d lc set value "Suivre ($(need))"'])
fn(f"{PK}/tl0", ['$data modify storage casino:d tl set value "Table n° $(tk) libre : choisis la grosse blinde (ta mise) puis assieds-toi."'])
fn(f"{PK}/tl1", ['$data modify storage casino:d tl set value "Table n° $(tk) · main suivante dans $(cdv) s · $(nsv) joueur(s)"'])
fn(f"{PK}/tl2", ['$data modify storage casino:d tl set value "Table n° $(tk) · tour de $(tn) ($(cdv) s)"'])
fn(f"{PK}/mes_cartes", [f"{S} operation #x {O} = @s ca.c1", f'data modify storage {NS}:t ck set value "m1"', f"function {NS}:{PK}/carte",
                        f"{S} operation #x {O} = @s ca.c2", f'data modify storage {NS}:t ck set value "m2"', f"function {NS}:{PK}/carte"])
PK_CORPS = [L_SOLDE, msg(L(T("$(tl)", "aqua", True))),
            msg(L(T("Pot : ", "gray"), T("$(pot) ", "gold", True), ECU_C, T("    Grosse blinde : $(bb)    Plafond par main : $(cap)", "gray"))),
            msg('[{text:"Table :  ",color:"gray"},$(q1),{text:"  "},$(q2),{text:"  "},$(q3),{text:"  "},$(q4),{text:"  "},$(q5)]'),
            msg('[{text:"Tes cartes :  ",color:"gray"},$(m1),{text:"  "},$(m2)]'), L_RES]
TITRE_PK = L(T("Poker Texas Hold’em", "aqua", True))
fn(f"{PK}/page_libre", ["$" + dlg(TITRE_PK, PK_CORPS + [msg(L(T("Choisis la grosse blinde avec la mise (le plafond par main vaut 100 grosses blindes, il faut les avoir), puis assieds-toi. Maison : 5 % du pot.", "gray")))],
                                  RANG_MISE[:5] + [btn(T("S’ASSEOIR", "gold", True), 1001, 150), B_CASINO], 5)])
fn(f"{PK}/page_att", ["$" + dlg(TITRE_PK, PK_CORPS,
                                [btn(T("PRÊT", "green", True), 1003, 100, "La main part 3 s après que tous les joueurs assis sont prêts."),
                                 btn(T("Contre le croupier", "gold"), 1004, 150, "Seul à la table ? Le croupier joue contre toi (heads-up)."),
                                 btn(T("Se lever", "red"), 1002, 100), B_CASINO], 2)])
fn(f"{PK}/page_tour", ["$" + dlg(TITRE_PK, PK_CORPS + [msg(L(T("À toi de jouer !", "gold", True)))],
                                 [btn(T("Se coucher", "red", True), 1010, 100), btn(T("$(lc)", "green", True), 1011, 130),
                                  btn(T("Relancer à $(rr)", "yellow", True), 1012, 150), btn(T("TAPIS", "dark_red", True), 1013, 100)], 2)])
# déconnexion ou éloignement : le joueur quitte sa table
fn(f"{PK}/seconde_tout", [
    f"execute as @a[tag=casino.pj,scores={{ca.quit=1..}}] run function {NS}:{PK}/lever_force",
    f"{S} set @a[scores={{ca.quit=1..}}] ca.quit 0",
    f"execute as @a[tag=casino.pj] at @s unless entity @e[type=minecraft:marker,tag=casino.ptab,distance=..12] run function {NS}:{PK}/partir",
    f"execute as @e[type=minecraft:marker,tag=casino.ptab] at @s run function {NS}:{PK}/seconde"])

OBJ2 = ["ca.ptv", "ca.pt", "ca.ps", "ca.pin", "ca.pmi", "ca.ptot", "ca.pact", "ca.pall", "ca.pmn", "ca.prd", "ca.c1", "ca.c2", "ca.psc",
        "ca.ph", "ca.pot", "ca.cb", "ca.mr", "ca.tu", "ca.bt", "ca.bb", "ca.cap", "ca.mn", "ca.k1", "ca.k2", "ca.k3", "ca.k4", "ca.k5",
        "ca.vpe"] + [f"ca.v{i}" for i in range(1, 6)] + [f"ca.h{i}" for i in range(1, 6)]
fn("jeux2/load", [f"scoreboard objectives add {o} dummy" for o in OBJ2] + [
    "scoreboard objectives add ca.quit minecraft.custom:minecraft.leave_game",
    f"{S} set #4 {O} 4", f"{S} set #6 {O} 6", f"{S} set #13 {O} 13"])
fn("jeux2/seconde", [f"function {NS}:{PK}/seconde_tout", f"function {NS}:{RO2}/seconde"])
