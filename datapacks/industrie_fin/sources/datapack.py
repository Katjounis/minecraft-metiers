# -*- coding: utf-8 -*-
# Générateur du datapack « Fin d'Industrie » (06/12/2026) : rembourse aux joueurs tout ce qu'ils ont payé dans
# Industrie, qui est retiré du serveur. Écrit le pack dans ../build/industrie_fin_datapack et le zip dans
# ../industrie_fin.zip. Dépend de Commerce (c.ecus, registre des noms, spawner/donner) et de Métiers (m.id, m.ecl).
#
# Deux temps (voir README.md) :
#   1. Industrie encore installé : /function industrie_fin:releve parcourt toutes les îles de l'Archipel et note chaque
#      machine (propriétaire, type, niveau, spawner de l'usine) dans le stockage industrie_fin:r. Ce relevé survit au
#      retrait d'Industrie.
#   2. Industrie retiré : /function industrie_fin:ouvrir. Chaque joueur est remboursé à sa prochaine connexion,
#      même s'il était hors ligne pendant l'opération.
#
# Ce qui est rendu : machines au prix payé (achat + améliorations, sans la décote de revente), parcelles, Banque,
# Halle, brevets du Laboratoire (recherche en cours comprise), rangs, Grands Œuvres, changements de tubes, parts d'île
# achetées à d'autres joueurs (prix + taxe), éclats de boss dépensés, spawners pris par les usines. Le stock du Nexus
# est repris au prix du Commerce d'avant (moitié du prix d'Industrie). Le prêt encore dû est retenu.
import os, sys, json, shutil, zipfile
from itertools import combinations_with_replacement

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from tables_industrie import (PROD, PL, MACH, ML, MI, LV_PROD, LV_KW, LV_COUT, LV_ECL, MOBS, MOB_NOM, ANNEAUX, RANGS,
                              HALLE, TUBES, BANQUE_PRIX, BRANCHES, OEUVRES)

ROOT = os.path.join(ICI, "..", "build", "industrie_fin_datapack")
ZIP = os.path.join(ICI, "..", "industrie_fin.zip")
NS = "industrie_fin"
F = f"data/{NS}/function/"
VERSION = 3
DIM = "industrie:archipel"
S = "scoreboard players"
T_ = "if.t"
if os.path.exists(ROOT):
    shutil.rmtree(ROOT)


def w(path, txt):
    if isinstance(txt, list):
        txt = "\n".join(txt)
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")


def fn(name, lines):
    w(F + name + ".mcfunction", lines)


def wj(path, obj):
    w(path, json.dumps(obj, ensure_ascii=False, indent=1))


PREFIX = '{text:"[Industrie] ",color:"#F7C843"}'


def say(txt, col="gray", who="@s"):
    return f'tellraw {who} [{PREFIX},{{text:"{txt}",color:"{col}"}}]'


def sc(nom, obj=T_, col="gold"):
    return f'{{score:{{name:"{nom}",objective:"{obj}"}},color:"{col}"}}'


ADMINS = "@a[tag=if.admin]"

# ---------------------------------------------------------------- coûts d'une machine
def ecl_niv(m, l):
    """Éclats payés pour passer du niveau l au niveau l + 1 (même formule qu'Industrie)."""
    return max(MACH[m]["ecl"] * LV_ECL[l], [0, 0, 0, 3, 6][l]) if l >= 3 else 0


def cout(m, l):
    """(Écus, éclats) payés pour une machine de niveau l : achat puis chaque amélioration."""
    e = sum(MACH[m]["prix"] * LV_COUT[i] for i in range(l))
    c = MACH[m]["ecl"] + sum(ecl_niv(m, i) for i in range(1, l))
    return e, c


# ---------------------------------------------------------------- chargement
OBJ = [T_, "if.fait", "if.e", "if.c", "if.vu"]
# objectifs d'Industrie lus ici : recréés vides s'ils manquent, pour que chaque lecture marche
I_OBJ = ["i.ile", "i.rang", "i.halle", "i.tube", "i.bq", "i.rb", "i.go", "i.dette", "i.own", "i.mt", "i.ml", "i.mob",
         "i.spv", "i.spq", "c.a_ind", "m.ecl", "m.id"]
I_OBJ += [f"i.b{b}" for b in range(1, 5)] + [f"i.p{k}" for k in range(49)] + [f"i.s_{p}" for p in PL]
I_OBJ += [f"i.{x}_{m}" for m in ML for x in "nqk"] + [f"i.qs{k}" for k in range(len(MOBS))]
CONST = [-1, 2, 100, 2048, 16, 112]
LD = [f"scoreboard objectives add {o} dummy" for o in OBJ + I_OBJ] + [
    "scoreboard objectives add industrie trigger",
    f"{S} add #actif {T_} 0"] + [f"{S} set #{c} {T_} {c}" for c in CONST] + [
    f"data modify storage {NS}:noms l set value {json.dumps([n for n in MOB_NOM], ensure_ascii=False)}",
    f"data modify storage {NS}:noms l1 set value {json.dumps([''] + [n for n in MOB_NOM], ensure_ascii=False)}",
    f"execute unless data storage {NS}:r m run data modify storage {NS}:r m set value []",
    f"schedule function {NS}:seconde 1s replace"]
fn("load", LD)
wj(f"data/minecraft/tags/function/load.json", {"values": [f"{NS}:load"]})
fn("version", say(f"Fin d'Industrie, version {VERSION} : relevé des machines et remboursement des joueurs.", "gold"))

# ---------------------------------------------------------------- chaque seconde
fn("seconde", [
    f"schedule function {NS}:seconde 1s replace",
    "scoreboard players enable @a industrie",
    # la case Industrie du menu G (Commerce) et du livre (Métiers) lance encore « trigger industrie »
    f"execute as @a[scores={{industrie=1..}}] run function {NS}:info",
    f"execute if score #actif {T_} matches 1 as @a unless score @s if.fait matches 1.. run function {NS}:joueur"])
# 06/12/2026 : la case « Industrie » d'un vieux menu G (pack pas encore mis à jour) ouvre directement l'Atelier.
# Le remboursement n'est rappelé qu'une fois (if.vu), ensuite on va droit à l'Atelier.
fn("info", [
    f"{S} set @s industrie 0",
    f"execute unless score @s if.vu matches 1 if score @s if.fait matches 1 run tellraw @s [{PREFIX},{{text:\"Industrie a fermé. Tu as été remboursé de \",color:\"gray\"}},"
    f"{sc('@s', 'if.e')},{{text:\" Écus\",color:\"gold\"}},{{text:\" et de \",color:\"gray\"}},{sc('@s', 'if.c', 'light_purple')},"
    f"{{text:\" éclats de boss.\",color:\"light_purple\"}}]",
    f"execute unless score @s if.vu matches 1 unless score @s if.fait matches 1.. run " + say("Industrie ferme. Tout ce que tu y as payé te sera remboursé automatiquement.", "yellow"),
    f"execute if score @s if.fait matches 1.. run {S} set @s if.vu 1",
    # appel différé (macro) : si Commerce n'a pas encore l'Atelier, la fonction info se charge quand même
    'function industrie_fin:atelier {f:"commerce:atelier/page"}'])
fn("atelier", "$function $(f)")

# =====================================================================
# 1. RELEVÉ DES MACHINES (Industrie encore installé)
# =====================================================================
fn("releve", [
    "tag @s add if.admin",
    f"data modify storage {NS}:r m set value []",
    f"{S} set #ile {T_} 0", f"{S} set #nbm {T_} 0",
    f"{S} set #nb {T_} 0", f"execute store result score #nb {T_} run {S} get #next i.g",
    f"execute unless score #nb {T_} matches 1.. run return run " + say("Aucune île dans l'Archipel (ou Industrie déjà retiré) : rien à relever.", "red", ADMINS),
    f'tellraw {ADMINS} [{PREFIX},{{text:"Relevé des machines : ",color:"gray"}},{sc("#nb")},{{text:" îles, 4 secondes par île. Ne retire pas Industrie avant la fin.",color:"gray"}}]',
    f"function {NS}:releve/ile"])
fn("releve/ile", [
    f"execute if score #ile {T_} >= #nb {T_} run return run function {NS}:releve/fin",
    # centre de l'île n : ((n % 16) x 2048, (n / 16) x 2048), grille de 7 x 7 parcelles de 32 blocs autour
    f"{S} operation #x {T_} = #ile {T_}", f"{S} operation #x {T_} %= #16 {T_}", f"{S} operation #x {T_} *= #2048 {T_}", f"{S} remove #x {T_} 112",
    f"{S} operation #z {T_} = #ile {T_}", f"{S} operation #z {T_} /= #16 {T_}", f"{S} operation #z {T_} *= #2048 {T_}", f"{S} remove #z {T_} 112",
    f"execute store result storage {NS}:t c.x1 int 1 run {S} get #x {T_}", f"execute store result storage {NS}:t c.z1 int 1 run {S} get #z {T_}",
    f"{S} add #x {T_} 223", f"{S} add #z {T_} 223",
    f"execute store result storage {NS}:t c.x2 int 1 run {S} get #x {T_}", f"execute store result storage {NS}:t c.z2 int 1 run {S} get #z {T_}",
    f"function {NS}:releve/charger with storage {NS}:t c",
    # les entités d'un bloc chargé de force arrivent quelques ticks après le terrain
    f"schedule function {NS}:releve/lire 80t replace"])
fn("releve/charger", f"$execute in {DIM} run forceload add $(x1) $(z1) $(x2) $(z2)")
fn("releve/lire", [f"function {NS}:releve/lire_m with storage {NS}:t c",
                   f"function {NS}:releve/liberer with storage {NS}:t c",
                   f"{S} add #ile {T_} 1", f"schedule function {NS}:releve/ile 1t replace"])
fn("releve/lire_m", f"$execute in {DIM} as @e[type=minecraft:item_display,tag=ind.m,x=$(x1),y=-64,z=$(z1),dx=224,dy=512,dz=224] run function {NS}:releve/un")
fn("releve/liberer", f"$execute in {DIM} run forceload remove $(x1) $(z1) $(x2) $(z2)")
fn("releve/un", [
    f"data modify storage {NS}:t e set value {{o:0,m:0,l:1,mob:0,v:0,q:0}}",
    f"execute store result storage {NS}:t e.o int 1 run {S} get @s i.own",
    f"execute store result storage {NS}:t e.m int 1 run {S} get @s i.mt",
    f"execute store result storage {NS}:t e.l int 1 run {S} get @s i.ml",
    f"execute store result storage {NS}:t e.mob int 1 run {S} get @s i.mob",
    f"execute store result storage {NS}:t e.v int 1 run {S} get @s i.spv",
    f"execute store result storage {NS}:t e.q int 1 run {S} get @s i.spq",
    f"data modify storage {NS}:r m append from storage {NS}:t e", f"{S} add #nbm {T_} 1"])
fn("releve/fin", [
    f"{S} set #releve {T_} 1",
    f'tellraw {ADMINS} [{PREFIX},{{text:"Relevé terminé : ",color:"green"}},{sc("#nbm")},{{text:" machines notées. Tu peux retirer industrie.zip, redémarrer, puis lancer /function {NS}:ouvrir.",color:"green"}}]'])

# =====================================================================
# 2. OUVERTURE DES REMBOURSEMENTS (Industrie retiré)
# =====================================================================
fn("ouvrir", [
    "tag @s add if.admin",
    f"execute unless score #releve {T_} matches 1 run " + say("Attention : aucun relevé des machines. Les niveaux seront déduits des scores (au plus favorable pour le joueur) et les spawners des usines seront à rendre à la main.", "red", ADMINS),
    f"{S} set #actif {T_} 1",
    say("Remboursements ouverts : chaque joueur est remboursé à sa connexion (tout de suite pour ceux en ligne).", "green", ADMINS),
    f"tellraw @a [{PREFIX},{{text:\"Industrie ferme. Tout ce que tu y as payé t'est remboursé (machines, parcelles, rangs, bâtiments, brevets, éclats, spawners).\",color:\"gold\"}}]"])
fn("fermer", [f"{S} set #actif {T_} 0", say("Remboursements suspendus.", "yellow", ADMINS)])

# ---------------------------------------------------------------- remboursement d'un joueur
J = [f"{S} operation #me {T_} = @s m.id", f"{S} set #E {T_} 0", f"{S} set #C {T_} 0", f"{S} set #nsp {T_} 0"]
J += [f"{S} set #e{k} {T_} 0" for k in range(len(ML))] + [f"{S} set #c{k} {T_} 0" for k in range(len(ML))] + [f"{S} set #n{k} {T_} 0" for k in range(len(ML))]
# parts d'île achetées à d'autres joueurs (stockage d'Industrie, toujours présent après son retrait)
J += [f"data modify storage {NS}:t W set value []", f"data modify storage {NS}:t W set from storage industrie:parts h",
      f"function {NS}:parts/boucle"]
# rien à rembourser : ni île, ni part
J += [f"execute unless score @s i.ile matches 0.. if score #E {T_} matches 0 run return run {S} set @s if.fait 2"]
# machines relevées
J += [f"data modify storage {NS}:t W set from storage {NS}:r m", f"function {NS}:mach/boucle"]
for k, m in enumerate(ML):
    J += [f"{S} add @s i.n_{m} 0", f"execute unless score #n{k} {T_} = @s i.n_{m} run function {NS}:repli/{k}",
          f"{S} operation #E {T_} += #e{k} {T_}", f"{S} operation #C {T_} += #c{k} {T_}"]
# la Carrière offerte à la création de l'île
J += [f"execute if score @s i.ile matches 0.. if score @s i.n_carriere matches 1.. run {S} remove #E {T_} {MACH['carriere']['prix']}"]
# parcelles (la centrale est offerte)
for idx in range(49):
    i, j = idx % 7, idx // 7
    ring = max(abs(i - 3), abs(j - 3))
    if ring == 0:
        continue
    J.append(f"execute if score @s i.p{idx} matches 1 run {S} add #E {T_} {ANNEAUX[ring][1]}")
    if ring == 3:
        J.append(f"execute if score @s i.p{idx} matches 1 run {S} add #C {T_} 5")
# Banque, Halle, rangs, Grands Œuvres
J.append(f"execute if score @s i.bq matches 1 run {S} add #E {T_} {BANQUE_PRIX}")
for h in range(1, len(HALLE)):
    J.append(f"execute if score @s i.halle matches {h}.. run {S} add #E {T_} {HALLE[h][2]}")
    if HALLE[h][3]:
        J.append(f"execute if score @s i.halle matches {h}.. run {S} add #C {T_} {HALLE[h][3]}")
for r in range(2, 6):
    J.append(f"execute if score @s i.rang matches {r}.. run {S} add #E {T_} {RANGS[r][3]}")
    if RANGS[r][4]:
        J.append(f"execute if score @s i.rang matches {r}.. run {S} add #C {T_} {RANGS[r][4]}")
for n in range(1, len(OEUVRES) + 1):
    J += [f"execute if score @s i.go matches {n}.. run {S} add #E {T_} {int(8_000_000 * 1.8 ** (n - 1))}",
          f"execute if score @s i.go matches {n}.. run {S} add #C {T_} {10 * n}"]
# brevets du Laboratoire, et la recherche payée mais pas finie (i.rb = branche en cours)
for b, (cle, nom, effet, base, res, qb) in enumerate(BRANCHES, 1):
    for n in range(1, 11):
        e = int(base * 2.2 ** (n - 1))
        J.append(f"execute if score @s i.b{b} matches {n}.. run {S} add #E {T_} {e}")
        J.append(f"execute if score @s i.rb matches {b} if score @s i.b{b} matches {n - 1} run {S} add #E {T_} {e}")
# tubes : le changement se payait par machine posée (compté sur les machines d'aujourd'hui)
J += [f"{S} set #nm {T_} 0"] + [f"{S} operation #nm {T_} += @s i.n_{m}" for m in ML]
for t in range(1, len(TUBES)):
    J += [f"execute if score @s i.tube matches {t}.. run {S} set #x {T_} {TUBES[t][3]}",
          f"execute if score @s i.tube matches {t}.. run {S} operation #x {T_} *= #nm {T_}",
          f"execute if score @s i.tube matches {t}.. run {S} operation #E {T_} += #x {T_}"]
    if TUBES[t][4]:
        J += [f"execute if score @s i.tube matches {t}.. run {S} set #x {T_} {TUBES[t][4]}",
              f"execute if score @s i.tube matches {t}.. run {S} operation #x {T_} *= #nm {T_}",
              f"execute if score @s i.tube matches {t}.. run {S} operation #C {T_} += #x {T_}"]
# stock du Nexus, repris au prix du Commerce d'avant (moitié du prix de base d'Industrie, qui est en centièmes)
for p in PL:
    p0 = PROD[p][2]
    J += [f"{S} operation #x {T_} = @s i.s_{p}"]
    if p0 >= 200:
        J += [f"{S} set #y {T_} {p0 // 200}", f"{S} operation #x {T_} *= #y {T_}"]
    else:
        J += [f"{S} set #y {T_} {p0}", f"{S} operation #x {T_} *= #y {T_}", f"{S} set #y {T_} 200", f"{S} operation #x {T_} /= #y {T_}"]
    J += [f"execute if score #x {T_} matches 1.. run {S} operation #E {T_} += #x {T_}"]
# prêt encore dû
J += [f"execute if score @s i.dette matches 1.. run {S} operation #E {T_} -= @s i.dette",
      f"execute if score #E {T_} matches ..-1 run {S} set #E {T_} 0"]
# paiement (doublé sur c.a_ind : la banque du Commerce l'inscrit au nom d'Industrie)
J += [f"{S} operation @s c.ecus += #E {T_}", f"{S} operation @s c.a_ind += #E {T_}",
      f"{S} operation @s m.ecl += #C {T_}",
      f"{S} operation @s if.e = #E {T_}", f"{S} operation @s if.c = #C {T_}", f"{S} set @s if.fait 1",
      f"tellraw @s [{PREFIX},{{text:\"Industrie a fermé. Remboursement : \",color:\"gold\"}},{sc('#E', T_, 'yellow')},{{text:\" Écus\",color:\"gold\"}},"
      f"{{text:\" et \",color:\"gold\"}},{sc('#C', T_, 'light_purple')},{{text:\" éclats de boss.\",color:\"light_purple\"}}]",
      f"execute if score #nsp {T_} matches 1.. run tellraw @s [{PREFIX},{sc('#nsp', T_, 'light_purple')},{{text:\" spawner(s) de tes usines te sont rendus, avec leurs améliorations.\",color:\"light_purple\"}}]",
      f"execute if score @s i.dette matches 1.. run " + say("Ton prêt d'Industrie encore dû a été retenu sur ce remboursement.", "gray"),
      f'tellraw {ADMINS} [{PREFIX},{{selector:"@s",color:"white"}},{{text:" remboursé : ",color:"gray"}},{sc("#E")},{{text:" Écus, ",color:"gray"}},{sc("#C", T_, "light_purple")},{{text:" éclats.",color:"gray"}}]',
      "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1"]
fn("joueur", J)

# ---------------------------------------------------------------- parts : prix payé + 5 % de taxe
fn("parts/boucle", [f"execute unless data storage {NS}:t W[0] run return 0",
                    f"function {NS}:parts/une with storage {NS}:t W[0]", f"data remove storage {NS}:t W[0]", f"function {NS}:parts/boucle"])
fn("parts/une", ["$execute unless score #me if.t matches $(hid) run return 0",
                 f"$scoreboard players set #x {T_} $(p)", f"{S} operation #y {T_} = #x {T_}", f"{S} set #z {T_} 20",
                 f"{S} operation #y {T_} /= #z {T_}", f"{S} operation #E {T_} += #x {T_}", f"{S} operation #E {T_} += #y {T_}"])

# ---------------------------------------------------------------- machines relevées
fn("mach/boucle", [f"execute unless data storage {NS}:t W[0] run return 0",
                   f"function {NS}:mach/une with storage {NS}:t W[0]", f"data remove storage {NS}:t W[0]", f"function {NS}:mach/boucle"])
fn("mach/une", ["$execute unless score #me if.t matches $(o) run return 0",
                "$function industrie_fin:mach/m$(m)_$(l)",
                f"$execute if score #k {T_} matches {MI['spawner']} run function {NS}:mach/spawner {{mob:$(mob),v:$(v),q:$(q)}}"])
for k, m in enumerate(ML):
    for l in range(1, 6):
        e, c = cout(m, l)
        fn(f"mach/m{k}_{l}", [f"{S} set #k {T_} {k}", f"{S} add #e{k} {T_} {e}", f"{S} add #n{k} {T_} 1"] +
           ([f"{S} add #c{k} {T_} {c}"] if c else []))
fn("mach/spawner", [f"data modify storage {NS}:t sp set value {{p:0,c:0}}",
                    f"$data modify storage {NS}:t sp.nom set from storage {NS}:noms l[$(mob)]",
                    f"$scoreboard players set #x {T_} $(mob)", f"{S} add #x {T_} 1",
                    f"execute store result storage {NS}:t sp.m int 1 run {S} get #x {T_}",
                    f"$data modify storage {NS}:t sp.v set value $(v)", f"$data modify storage {NS}:t sp.q set value $(q)",
                    f"function commerce:spawner/donner with storage {NS}:t sp", f"{S} add #nsp {T_} 1"])

# ---------------------------------------------------------------- repli sans relevé : niveaux déduits des scores
# i.q_<m> = somme des niveaux en % (LV_PROD), i.k_<m> = somme des consommations (LV_KW). Le couple (q, k) donne la
# répartition des niveaux, sauf à partir de 4 machines du même type où plusieurs répartitions sont possibles : on
# prend alors la plus chère (au plus favorable pour le joueur). Résultat codé U x 10000 + n4 x 100 + n5
# (U = coût en multiples du prix d'achat, n4 et n5 = machines de niveau 4 ou plus et de niveau 5).
CU = [sum(LV_COUT[:l]) for l in range(1, 6)]
DEC = {}
for n in range(1, 10):
    for comb in combinations_with_replacement(range(5), n):
        key = (n, sum(LV_PROD[i] for i in comb), sum(LV_KW[i] for i in comb))
        code = sum(CU[i] for i in comb) * 10000 + sum(1 for i in comb if i >= 3) * 100 + sum(1 for i in comb if i == 4)
        if key not in DEC or code // 10000 > DEC[key] // 10000:
            DEC[key] = code
fn("repli/decode", [f"execute if score #dn {T_} matches {n} if score #dq {T_} matches {q} if score #dk {T_} matches {k} run return {c}"
                    for (n, q, k), c in sorted(DEC.items())] + ["return -1"])
fn("repli/defaut", [f"{S} operation #code {T_} = #dn {T_}", f"{S} set #y {T_} 10000", f"{S} operation #code {T_} *= #y {T_}"])
for k, m in enumerate(ML):
    d = MACH[m]
    e4, e5 = ecl_niv(m, 3), ecl_niv(m, 4)
    R = [f"{S} operation #dn {T_} = @s i.n_{m}", f"{S} operation #dq {T_} = @s i.q_{m}", f"{S} operation #dk {T_} = @s i.k_{m}",
         f"{S} set #e{k} {T_} 0", f"{S} set #c{k} {T_} 0",
         f"execute unless score #dn {T_} matches 1.. run return 0",
         f"execute store result score #code {T_} run function {NS}:repli/decode",
         # scores incohérents (aucune répartition possible) : toutes comptées au niveau 1
         f"execute if score #code {T_} matches ..-1 run function {NS}:repli/defaut",
         f"{S} operation #u {T_} = #code {T_}", f"{S} set #y {T_} 10000", f"{S} operation #u {T_} /= #y {T_}",
         f"{S} operation #n4 {T_} = #code {T_}", f"{S} operation #n4 {T_} %= #y {T_}", f"{S} operation #n4 {T_} /= #100 {T_}",
         f"{S} operation #n5 {T_} = #code {T_}", f"{S} operation #n5 {T_} %= #100 {T_}",
         f"{S} set #y {T_} {d['prix']}", f"{S} operation #e{k} {T_} = #u {T_}", f"{S} operation #e{k} {T_} *= #y {T_}"]
    if d["ecl"]:
        R += [f"{S} set #y {T_} {d['ecl']}", f"{S} operation #c{k} {T_} = #dn {T_}", f"{S} operation #c{k} {T_} *= #y {T_}"]
    if e4:
        R += [f"{S} set #y {T_} {e4}", f"{S} operation #n4 {T_} *= #y {T_}", f"{S} operation #c{k} {T_} += #n4 {T_}"]
    if e5:
        R += [f"{S} set #y {T_} {e5}", f"{S} operation #n5 {T_} *= #y {T_}", f"{S} operation #c{k} {T_} += #n5 {T_}"]
    if m == "spawner":
        R += [f'tellraw {ADMINS} [{PREFIX},{{selector:"@s",color:"white"}},{{text:" : usine(s) à spawner absente(s) du relevé, spawner(s) à rendre à la main (voir README). Créatures :",color:"red"}}]']
        R += [f'execute if score @s i.qs{mk} matches 1.. run tellraw {ADMINS} [{{text:"  - {MOB_NOM[mk].replace(chr(39), chr(8217))} (n° {mk + 1})",color:"gray"}}]'
              for mk in range(len(MOBS))]
    fn(f"repli/{k}", R)

# rendre un spawner à la main : /execute as <joueur> run function industrie_fin:admin_spawner {n:<n° de la créature>,v:0,q:0}
fn("admin_spawner", [f"data modify storage {NS}:t sp set value {{p:0,c:0}}", "$data modify storage industrie_fin:t sp.m set value $(n)",
                     "$data modify storage industrie_fin:t sp.v set value $(v)", "$data modify storage industrie_fin:t sp.q set value $(q)",
                     "$data modify storage industrie_fin:t sp.nom set from storage industrie_fin:noms l1[$(n)]",
                     f"function commerce:spawner/donner with storage {NS}:t sp", say("Un spawner de ton usine d'Industrie t'est rendu.", "light_purple")])

# ---------------------------------------------------------------- suivi pour les admins
fn("attente", [
    "tag @s add if.admin",
    say("Joueurs qui ont une île et ne sont pas encore remboursés (ils le seront à leur prochaine connexion) :", "yellow", ADMINS),
    f"data modify storage {NS}:t W set from storage commerce:j l", f"function {NS}:attente/boucle"])
fn("attente/boucle", [f"execute unless data storage {NS}:t W[0] run return 0",
                      f"function {NS}:attente/un with storage {NS}:t W[0]", f"data remove storage {NS}:t W[0]", f"function {NS}:attente/boucle"])
fn("attente/un", ["$execute unless score $(nom) i.ile matches 0.. run return 0",
                  "$execute if score $(nom) if.fait matches 1.. run return 0",
                  f'$tellraw {ADMINS} [{{text:"  - $(nom)",color:"white"}}]'])
fn("desinstaller", [
    say("Scores de la Fin d'Industrie retirés. Les scores i.* d'Industrie restent : /function industrie_fin:nettoyer quand tout le monde est remboursé.", "yellow"),
    f"schedule clear {NS}:seconde"] + [f"scoreboard objectives remove {o}" for o in OBJ])
fn("nettoyer", [say("Scores et stockage d'Industrie supprimés.", "yellow"), "data remove storage industrie:parts h",
                "data remove storage industrie:parts offres", f"data remove storage {NS}:r m"] +
   [f"scoreboard objectives remove {o}" for o in I_OBJ if o.startswith("i.")])

# ---------------------------------------------------------------- pack.mcmeta et zip
wj("pack.mcmeta", {"pack": {"description": "Fin d'Industrie : relevé des machines et remboursement des joueurs", "min_format": 84, "max_format": 200}})
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for dp, _, fs in os.walk(ROOT):
        for f_ in sorted(fs):
            p = os.path.join(dp, f_)
            z.write(p, os.path.relpath(p, ROOT).replace(os.sep, "/"))
print("Fin d'Industrie :", sum(len(fs) for _, _, fs in os.walk(ROOT)), "fichiers ;", len(DEC), "répartitions de niveaux ;",
      "machine la plus chère au niveau 5 :", max(cout(m, 5)[0] for m in ML), "Écus")
