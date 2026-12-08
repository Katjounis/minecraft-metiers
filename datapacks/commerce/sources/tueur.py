# -*- coding: utf-8 -*-
# Tueur de monstres (08/12/2026) : gadget 5 de l'Atelier (tailleur de pierre). Exécuté par atelier.py.
#
# Chaque seconde, il frappe les monstres autour de lui (tag atelier_monstres) et toutes les créatures de spawner
# (commerce.spm), sauf ce qui porte un nom (boss, créatures nommées). Cinq améliorations, gardées par le marqueur
# (c.tk1 à c.tk5) et recopiées dans l'objet quand on le casse :
#   Tranchant  : dégâts par seconde        4, 6, 9, 13, 18
#   Butin      : butin en plus à la mort   rien, 50 % d'un tirage, 1 tirage, 1 tirage + 50 %
#   Portée     : rayon                     3, 5, 7, 10 blocs
#   Aura de feu: les monstres brûlent, la viande tombe cuite
#   Expérience : la mort lâche de l'XP (les créatures tuées sans joueur n'en lâchent pas d'habitude)
# Le butin en plus passe par « loot spawn ... kill » : la table de butin de la créature, tirée une fois de plus.
# Réglages : regarder son tueur (6 blocs au plus), G, Atelier, « Améliorer mon Tueur » (8070) ; achats 8071 à 8075.
TU = F + "tueur/"
DEG = [4, 6, 9, 13, 18]
RAY = [3, 5, 7, 10]
#     n, nom, niveaux (texte), coûts en Écus pour atteindre chaque niveau, éclats
UPS = [(1, "Tranchant", [f"{d} dégâts par seconde" for d in DEG], [0, 20000, 45000, 90000, 160000], [0, 0, 0, 2, 5]),
       (2, "Butin", ["pas de butin en plus", "50 % de chance d'un butin en plus", "un butin en plus", "un butin en plus, 50 % d'en avoir deux"],
        [0, 40000, 90000, 180000], [0, 0, 2, 5]),
       (3, "Portée", [f"rayon de {r} blocs" for r in RAY], [0, 15000, 35000, 70000], [0, 0, 0, 0]),
       (4, "Aura de feu", ["éteinte", "les monstres brûlent, la viande tombe cuite"], [0, 30000], [0, 0]),
       (5, "Expérience", ["pas d'XP", "chaque monstre tué lâche de l'XP"], [0, 50000], [0, 0])]
TUOBJ = [f"c.tk{n}" for n, *_ in UPS]
TUC = "minecraft:stonecutter[minecraft:custom_data~{atelier:5}]"
fmt_e = lambda n: f"{n:,}".replace(",", " ")

w(TU + "load.mcfunction", [f"scoreboard objectives add {o} dummy" for o in TUOBJ])

# ---------------------------------------------------------------- l'objet tenu : on retient ses niveaux (pour la pose)
for sl, path, slot in (("main", "SelectedItem", "weapon.mainhand"), ("off", "equipment.offhand", "weapon.offhand")):
    w(TU + f"memo_{sl}.mcfunction", [
        f'execute store result score @s c.tk{n} run data get entity @s {path}.components."minecraft:custom_data".tk.n{n}' for n, *_ in UPS])
w(TU + "memo.mcfunction", [f"execute if items entity @s weapon.mainhand {TUC} run return run function {NS}:tueur/memo_main",
                           f"function {NS}:tueur/memo_off"])
# installer : exécuté par le marqueur, le poseur est @p (le plus proche, celui qui vient de poser)
w(TU + "installer.mcfunction", [f"scoreboard players operation @s c.tk{n} = @p c.tk{n}" for n, *_ in UPS] +
  [f"execute unless score @s c.tk{n} matches 0.. run scoreboard players set @s c.tk{n} 0" for n, *_ in UPS])
# cassé : l'objet rendu (summon de casse_5, juste avant) garde les niveaux
w(TU + "casse.mcfunction", [
    'data modify entity @e[type=minecraft:item,distance=..1,limit=1,sort=nearest] Item.components."minecraft:custom_data".tk set value {}'] + [
    f'execute store result entity @e[type=minecraft:item,distance=..1,limit=1,sort=nearest] Item.components."minecraft:custom_data".tk.n{n} int 1 run scoreboard players get @s c.tk{n}'
    for n, *_ in UPS])

# ---------------------------------------------------------------- chaque seconde
w(TU + "seconde.mcfunction", [f"execute as @e[{ATL},tag=commerce.atl5] at @s run function {NS}:tueur/frapper"])
FR = ["scoreboard players set #deg c.t 0"]
FR += [f"execute if score @s c.tk1 matches {L_} run scoreboard players set #deg c.t {d}" for L_, d in enumerate(DEG)]
FR += ["scoreboard players operation #but c.t = @s c.tk2", "scoreboard players operation #feu c.t = @s c.tk4",
       "scoreboard players operation #txp c.t = @s c.tk5", "scoreboard players set #tn c.t 0",
       f"execute store result storage {NS}:t tk.d int 1 run scoreboard players get #deg c.t"]
CIBLE = "unless data entity @s CustomName unless entity @s[type=minecraft:player]"
for L_, r in enumerate(RAY):
    FR.append(f"execute if score @s c.tk3 matches {L_} as @e[type=#{NS}:atelier_monstres,distance=..{r}] {CIBLE} at @s run function {NS}:tueur/coup")
    FR.append(f"execute if score @s c.tk3 matches {L_} as @e[tag=commerce.spm,type=!#{NS}:atelier_monstres,distance=..{r}] {CIBLE} at @s run function {NS}:tueur/coup")
FR += ["execute if score #tn c.t matches 1.. run particle minecraft:crit ~ ~0.8 ~ 0.3 0.2 0.3 0.1 6",
       "execute if score #tn c.t matches 1.. run playsound minecraft:ui.stonecutter.take_result block @a[distance=..16] ~ ~ ~ 0.5 0.7"]
w(TU + "frapper.mcfunction", FR)
w(TU + "coup.mcfunction", [
    "scoreboard players add #tn c.t 1",
    "execute if score #feu c.t matches 1 run data merge entity @s {Fire:60s}",
    "execute store result score #hp c.t run data get entity @s Health",
    f"execute if score #hp c.t <= #deg c.t run function {NS}:tueur/mort",
    f"function {NS}:tueur/degats with storage {NS}:t tk",
    "particle minecraft:sweep_attack ~ ~0.8 ~ 0 0 0 0 1"])
w(TU + "degats.mcfunction", "$damage @s $(d) minecraft:generic")
w(TU + "mort.mcfunction", [
    f"execute if score #but c.t matches 1 if predicate {NS}:tueur_moitie run loot spawn ~ ~0.4 ~ kill @s",
    "execute if score #but c.t matches 2.. run loot spawn ~ ~0.4 ~ kill @s",
    f"execute if score #but c.t matches 3 if predicate {NS}:tueur_moitie run loot spawn ~ ~0.4 ~ kill @s",
    "execute if score #txp c.t matches 1 run summon minecraft:experience_orb ~ ~0.4 ~ {Value:5s}"])
wj(f"data/{NS}/predicate/tueur_moitie.json", {"type": "minecraft:random_chance", "chance": 0.5})

# ---------------------------------------------------------------- réglages (8070 viser, 8071 à 8075 améliorer)
w(TU + "viser.mcfunction", [
    "tag @s add commerce.atvis", f"{S} set @s c.atsel 0", f"{S} operation #o c.t = @s m.id", f"{S} set #ray c.t 0",
    f"execute anchored eyes positioned ^ ^ ^ run function {NS}:tueur/rayon", "tag @s remove commerce.atvis",
    f"execute if score @s c.atsel matches 1.. run return run function {NS}:tueur/page",
    say("Regarde ton Tueur de monstres (à 6 blocs au plus), puis rouvre ce bouton.", "red")])
w(TU + "rayon.mcfunction", [
    f"execute align xyz positioned ~0.5 ~0.5 ~0.5 as @e[{ATL},tag=commerce.atl5,distance=..0.3] if score @s c.own = #o c.t run function {NS}:atelier/f_trouve",
    "execute if score @s c.atsel matches 1.. run return 0",
    f"{S} add #ray c.t 1", f"execute if score #ray c.t matches ..60 positioned ^ ^ ^0.1 run function {NS}:tueur/rayon"])
# lit les niveaux du tueur choisi (c.atsel) dans #l1..#l5 ; #ok = 1 s'il existe
w(TU + "lire.mcfunction", [f"{S} set #ok c.t 0", f"{S} operation #sel c.t = @s c.atsel",
                           f"tag @e[{ATL},tag=commerce.tsel] remove commerce.tsel",
                           f"execute as @e[{ATL},tag=commerce.atl5] if score @s c.atid = #sel c.t run function {NS}:tueur/lire_m"])
w(TU + "lire_m.mcfunction", [f"{S} set #ok c.t 1", "tag @s add commerce.tsel"] + [f"scoreboard players operation #l{n} c.t = @s c.tk{n}" for n, *_ in UPS])
PG_ = [f"function {NS}:tueur/lire", "execute if score #ok c.t matches 0 run return run " + say("Ce tueur n’existe plus.", "red"),
       f"data modify storage {NS}:t tp set value {{A:[]}}"]
BARRE = lambda L_, mx: "■" * L_ + "□" * (mx - L_)
for n, nom, niv, couts, ecl in UPS:
    mx = len(niv) - 1
    for L_ in range(len(niv)):
        if L_ == mx:
            lab = L(T(f"{nom}  ", "gray", True), T(BARRE(L_, mx), "green"), T("  max", "dark_gray"))
            tip, act = f"Niveau maximum : {niv[L_]}.", "trigger commerce set 8070"
        else:
            prix = fmt_e(couts[L_ + 1]) + " Écus" + (f" + {ecl[L_ + 1]} éclats" if ecl[L_ + 1] else "")
            lab = L(T(f"{nom}  ", "white", True), T(BARRE(L_, mx), "yellow"), T(f"  {fmt_e(couts[L_ + 1])}", "gold"))
            tip, act = f"Maintenant : {niv[L_]}.\\nNiveau {L_ + 1} : {niv[L_ + 1]}.\\nPrix : {prix}", f"trigger commerce set {8070 + n}"
        PG_.append(f'execute if score #l{n} c.t matches {L_} run data modify storage {NS}:t tp.A append value '
                   f'{{label:{lab},width:150,tooltip:{{text:"{tip}"}},action:{{type:"run_command",command:"{act}"}}}}')
PG_ += [f'data modify storage {NS}:t tp.A append value {{label:{T("Atelier", "white")},width:150,action:{{type:"run_command",command:"trigger commerce set 8000"}}}}',
        f"function {NS}:tueur/page_d with storage {NS}:t tp"]
w(TU + "page.mcfunction", PG_)
w(TU + "page_d.mcfunction",
  '$dialog show @s {type:"minecraft:multi_action",title:' + T("Tueur de monstres", "red", True) + ',can_close_with_escape:true,pause:false,'
  'body:[{type:"minecraft:plain_message",width:310,contents:' + L(
      T("Améliorations de ce tueur, gardées si tu le casses et le reposes. ", "gray"), T("Prix au survol.", "dark_gray")) + '}],'
  'actions:$(A),columns:2}')
for n, nom, niv, couts, ecl in UPS:
    mx = len(niv) - 1
    AM = [f"function {NS}:tueur/lire", "execute if score #ok c.t matches 0 run return run " + say("Ce tueur n’existe plus.", "red"),
          f"execute if score #l{n} c.t matches {mx}.. run return run function {NS}:tueur/page"]
    for L_ in range(mx):
        c, e = couts[L_ + 1], ecl[L_ + 1]
        cond = f"execute if score #l{n} c.t matches {L_}"
        AM.append(f"{cond} unless score @s c.ecus matches {c}.. run return run " + say(f"Il te faut {fmt_e(c)} Écus pour {nom} niveau {L_ + 1}.", "red"))
        if e:
            AM.append(f"{cond} unless score @s m.ecl matches {e}.. run return run " + say(f"Il te faut aussi {e} éclats de boss.", "red"))
            AM.append(f"{cond} run {S} remove @s m.ecl {e}")
        AM += [f"{cond} run {S} add @s c.ta {c}", f"{cond} run {S} remove @s c.ecus {c}"]
    AM += [f"{S} add @e[{ATL},tag=commerce.tsel,limit=1] c.tk{n} 1",
           f"execute at @e[{ATL},tag=commerce.tsel,limit=1] run particle minecraft:enchant ~ ~0.5 ~ 0.4 0.4 0.4 0.5 30",
           "playsound minecraft:block.anvil.use master @s ~ ~ ~ 0.7 1.4", say(f"{nom} amélioré.", "green"), f"function {NS}:tueur/page"]
    w(TU + f"ameliorer_{n}.mcfunction", AM)
w(TU + "entree.mcfunction", [f"execute if score #v c.t matches 8070 run return run function {NS}:tueur/viser"] +
  [f"execute if score #v c.t matches {8070 + n} run return run function {NS}:tueur/ameliorer_{n}" for n, *_ in UPS])
