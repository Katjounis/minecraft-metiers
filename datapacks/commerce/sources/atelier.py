# -*- coding: utf-8 -*-
# Atelier (06/12/2026) : objets utiles achetés en Écus, 7e case du menu G (à la place d'Industrie).
# Exécuté par datapack.py (partage w, F, NS, S, T, L, say, btn, dlg, SOLDE, SOLDE_TXT, spr, VIDE).
#
#   Entonnoir aspirateur : un entonnoir qui attire à lui tous les objets au sol de son chunk (toutes les 10 ticks).
#     08/12/2026 : débit achetable x2, x4, x8 (bouton dans son Filtre) ; plusieurs entonnoirs d'un chunk se partagent les objets.
#   Lanterne anti-monstres : aucun monstre ne reste dans un rayon de 64 blocs (24 avant le 11/12/2026) (il disparaît sans butin), sauf les
#                            boss, créatures nommées ou de spawner (tout ce qui a PersistenceRequired).
#   Chargeur de chunk : garde son chunk chargé même sans joueur (fours, entonnoirs, redstone). 2 par joueur au plus.
#
# Pose : même méthode que les spawners. Chaque tick on retient quel objet de l'Atelier le joueur tient ; quand la
# statistique « used » du bloc augmente, on suit son regard jusqu'au bloc posé et on y met un marqueur. Si le bloc
# disparaît (cassé, explosion), le bloc ordinaire lâché est retiré et l'objet de l'Atelier revient à sa place :
# impossible de le perdre, ou de le casser pour récupérer une magnétite ou un entonnoir normal.
import textwrap as _tw
import re
A = F + "atelier/"
ATL = "type=minecraft:marker,tag=commerce.atl"
MAX_CHARGEURS = 2
MAX_TUEURS = 2
#        k, bloc, nom, couleur, prix en Écus, éclats, description
GADGETS = [(1, "hopper", "Entonnoir aspirateur", "gold", 20000, 0,
            "Attire tous les objets au sol de son chunk et les avale. Pratique sous une ferme ou une zone de minage."),
           (2, "lodestone", "Chargeur de chunk", "aqua", 80000, 5,
            f"Garde son chunk et les 8 autour chargés même quand personne n'est là : spawners, fours, entonnoirs et redstone continuent. {MAX_CHARGEURS} par joueur."),
           (3, "lantern", "Lanterne anti-monstres", "yellow", 15000, 0,
            "Aucun monstre ne reste à moins de 64 blocs : il disparaît sans butin. Les boss et les monstres de spawner ne sont pas touchés."),
           # 07/12/2026 : Carrière (carriere.py)
           (4, "observer", "Carrière", "light_purple", 150000, 10,
            "Creuse tout son chunk sous elle, couche par couche, et range le butin dans le coffre posé sur elle. 4 blocs par seconde, améliorable. 4 par joueur."),
           # 08/12/2026 : Tueur de monstres (tueur.py)
           (5, "stonecutter", "Tueur de monstres", "red", 60000, 3,
            "Frappe chaque seconde les monstres autour de lui (et les créatures de spawner). Tranchant, Butin, Portée, Aura de feu et Expérience améliorables. 2 par joueur.")]
CAP_PRIX = 30000
CAP_PRIX_TXT = "30 000 Écus"
CAP_DESC = "Clic droit sur un animal ou un villageois : il entre dedans. Clic droit sur un bloc : il ressort, tel quel (nom, métier, échanges). Réutilisable."
COMPO = {}
for k, bloc, nom, col, prix, ecl, desc in GADGETS:
    lore = [f'{{text:"{ligne}",color:"gray",italic:false}}' for ligne in _tw.wrap(desc, 42)]
    COMPO[k] = (f'"minecraft:custom_name":{{text:"{nom}",color:"{col}",italic:false}},"minecraft:lore":[{",".join(lore)}],'
                f'"minecraft:custom_data":{{atelier:{k}}},"minecraft:enchantment_glint_override":true')
# 08/12/2026 : on ne remplace que les clés de composants (avant : tout « ": », y compris dans une ligne de lore qui
# commençait par « : », ce qui cassait la commande give de la Lanterne)
_cles = lambda c: re.sub(r'"(minecraft:[a-z_]+)":', r"\1=", c)
GIVE = {k: "give @s minecraft:{b}[{c}]".format(b=b, c=_cles(COMPO[k])) for k, b, *_ in GADGETS}
ITEM = {k: f'{{id:"minecraft:{b}",count:1,components:{{{COMPO[k]}}}}}' for k, b, *_ in GADGETS}
TENU = {k: f"minecraft:{b}[minecraft:custom_data~{{atelier:{k}}}]" for k, b, *_ in GADGETS}
TENU_TUEUR = TENU[5]

# entités chassées par la lanterne
MONSTRES = ["zombie", "husk", "drowned", "zombie_villager", "skeleton", "stray", "bogged", "spider", "cave_spider", "creeper", "witch",
            "enderman", "slime", "phantom", "silverfish", "pillager", "vindicator", "magma_cube", "zombified_piglin", "piglin_brute",
            "hoglin", "blaze", "ghast", "wither_skeleton", "parched"]
wj(f"data/{NS}/tags/entity_type/atelier_monstres.json", {"values": [{"id": f"minecraft:{m}", "required": False} for m in MONSTRES]})

w(A + "load.mcfunction", [f"function {NS}:carriere/load", f"function {NS}:tueur/load", f"function {NS}:capture/load", f"function {NS}:seau/load", f"function {NS}:parcelle/load", "scoreboard objectives add c.atid dummy", "scoreboard objectives add c.atsel dummy", f"{S} add #atn c.g 0",
                          f"scoreboard objectives add c.atl dummy", "scoreboard objectives add c.atx dummy", "scoreboard objectives add c.atz dummy", "scoreboard objectives add c.atd dummy", "scoreboard objectives add c.atdh dummy"] +
  [f"scoreboard objectives add c.au{k} minecraft.used:minecraft.{b}" for k, b, *_ in GADGETS])

# ---------------------------------------------------------------- chaque tick : pose, puis objet tenu
TK = [f"execute as @a[scores={{c.au{k}=1..}}] at @s run function {NS}:atelier/pose_{k}" for k, *_ in GADGETS]
TK += [f"execute as @a run function {NS}:atelier/memo", f"function {NS}:capture/tick", f"function {NS}:seau/tick", f"function {NS}:parcelle/tick",
       f"{S} add #at10 c.g 1", f"execute if score #at10 c.g matches 10.. run function {NS}:atelier/dix",
       # 08/12/2026 : débit de l'entonnoir (x2, x4, x8) : on remet son délai de transfert à 0
       f"{S} add #at4 c.g 1", f"execute if score #at4 c.g matches 4.. run {S} set #at4 c.g 0",
       f"execute as @e[{ATL},tag=commerce.atl1,scores={{c.atd=1..}}] at @s run function {NS}:atelier/debit_tick"]
w(A + "tick.mcfunction", TK)
MEMO = [f"{S} set @s c.atl 0"]
for k, b, *_ in GADGETS:
    MEMO.append(f"execute if items entity @s weapon.mainhand {TENU[k]} run return run {S} set @s c.atl {k}" if k != 1 else
                f"execute if items entity @s weapon.mainhand {TENU[k]} run return run function {NS}:atelier/memo1")
for k, b, *_ in GADGETS:
    # main gauche : seulement si la main droite ne tient pas un bloc du même type (sinon c'est lui qui est posé)
    MEMO.append(f"execute if items entity @s weapon.offhand {TENU[k]} unless items entity @s weapon.mainhand minecraft:{b} run return run {S} set @s c.atl {k}")
MEMO.insert(0, f"execute if items entity @s weapon.* {TENU_TUEUR} run function {NS}:tueur/memo")
w(A + "memo.mcfunction", MEMO)
w(A + "memo1.mcfunction", [f"{S} set @s c.atl 1",
                           'execute store result score @s c.atdh run data get entity @s SelectedItem.components."minecraft:custom_data".debit'])

for k, b, nom, col, prix, ecl, desc in GADGETS:
    w(A + f"pose_{k}.mcfunction", [f"{S} set @s c.au{k} 0", f"execute unless score @s c.atl matches {k} run return 0",
                                   f"{S} set #ray c.t 0", f"execute anchored eyes positioned ^ ^ ^ run function {NS}:atelier/rayon_{k}"])
    w(A + f"rayon_{k}.mcfunction", [
        f"execute if block ~ ~ ~ minecraft:{b} align xyz positioned ~0.5 ~0.5 ~0.5 unless entity @e[{ATL},distance=..0.3] run return run function {NS}:atelier/installer_{k}",
        f"{S} add #ray c.t 1",
        f"execute if score #ray c.t matches ..70 positioned ^ ^ ^0.1 run function {NS}:atelier/rayon_{k}"])
    INST = []
    if k == 2:
        INST += [f"{S} set #n c.t 0", f"{S} operation #o c.t = @s m.id",
                 f"execute as @e[{ATL},tag=commerce.atl2] if score @s c.own = #o c.t run {S} add #n c.t 1",
                 f"execute if score #n c.t matches {MAX_CHARGEURS}.. run return run function {NS}:atelier/trop_chargeurs"]
    INST += [f'summon minecraft:marker ~ ~ ~ {{Tags:["commerce.atl","commerce.atl{k}","commerce.atn"]}}',
             f"{S} operation @e[{ATL},tag=commerce.atn,distance=..0.3] c.own = @s m.id",
             f"execute as @e[{ATL},tag=commerce.atn,distance=..0.3] run function {NS}:atelier/chunk",
             f"tag @e[{ATL},tag=commerce.atn,distance=..0.3] remove commerce.atn"]
    if k == 1:
        INST.insert(-1, f"execute if score @s c.atl matches 1 run {S} operation @e[{ATL},tag=commerce.atn,distance=..0.3] c.atdh = @s c.atdh")
        INST.insert(-1, f"execute as @e[{ATL},tag=commerce.atn,distance=..0.3] run {S} operation @s c.atd = @s c.atdh")
    if k == 2:
        # 08/12/2026 : 3 x 3 chunks (le sien et ses 8 voisins) : les créatures d'un spawner qui débordent sur le chunk
        # d'à côté, ou un entonnoir / coffre [SELL] juste de l'autre côté de la limite, continuent de tourner.
        INST += ["forceload add ~-16 ~-16 ~16 ~16"]
    if k == 5:
        INST = [f"{S} set #n c.t 0", f"{S} operation #o c.t = @s m.id",
                f"execute as @e[{ATL},tag=commerce.atl5] if score @s c.own = #o c.t run {S} add #n c.t 1",
                f"execute if score #n c.t matches {MAX_TUEURS}.. run return run function {NS}:atelier/trop_tueurs"] + INST + [
                f"execute as @e[{ATL},tag=commerce.atl5,distance=..0.3] run function {NS}:tueur/installer"]
    if k == 4:
        INST = [f"{S} set #n c.t 0", f"{S} operation #o c.t = @s m.id",
                f"execute as @e[{ATL},tag=commerce.atl4] if score @s c.own = #o c.t run {S} add #n c.t 1",
                f"execute if score #n c.t matches 4.. run return run function {NS}:atelier/trop_carrieres"] + INST + [
                f"execute as @e[{ATL},tag=commerce.atl4,distance=..0.3] run function {NS}:carriere/installer"]
    INST += ["particle minecraft:enchant ~ ~0.5 ~ 0.4 0.4 0.4 0.5 30", "playsound minecraft:block.enchantment_table.use master @s ~ ~ ~ 0.8 1.4",
             say(f"{nom} : en place. Si le bloc est cassé, il te revient tel quel.", "green")]
    w(A + f"installer_{k}.mcfunction", INST)
w(A + "trop_chargeurs.mcfunction", [
    "setblock ~ ~ ~ minecraft:air", GIVE[2],
    say(f"Tu as déjà {MAX_CHARGEURS} chargeurs de chunk posés. Casse-en un pour poser celui-ci.", "red")])
# coin nord-ouest du chunk (la division du tableau de scores arrondit vers le bas, même en négatif)
w(A + "chunk.mcfunction", [
    "execute store result score @s c.atx run data get entity @s Pos[0]", "execute store result score @s c.atz run data get entity @s Pos[2]",
    f"{S} set #16 c.t 16", "scoreboard players operation @s c.atx /= #16 c.t", "scoreboard players operation @s c.atx *= #16 c.t",
    "scoreboard players operation @s c.atz /= #16 c.t", "scoreboard players operation @s c.atz *= #16 c.t",
    "execute store result entity @s data.x int 1 run scoreboard players get @s c.atx",
    "execute store result entity @s data.z int 1 run scoreboard players get @s c.atz"])

# ---------------------------------------------------------------- toutes les 10 ticks : aspirer, chasser
w(A + "dix.mcfunction", [
    f"{S} set #at10 c.g 0",
    # un tas marqué qui n'est plus sur un entonnoir (poussé, entonnoir cassé) redevient libre
    f"execute as @e[type=minecraft:item,tag=commerce.aspi] at @s unless entity @e[{ATL},tag=commerce.atl1,distance=..1.6] run tag @s remove commerce.aspi",
    f"execute as @e[{ATL},tag=commerce.atl1] at @s run function {NS}:atelier/aspirer_debut",
    f"execute as @e[{ATL},tag=commerce.atl3] at @s as @e[type=#{NS}:atelier_monstres,distance=..64,tag=!commerce.spm] unless data entity @s {{PersistenceRequired:1b}} run function {NS}:atelier/chasser"])
# les objets du chunk viennent se poser sur l'entonnoir (au-dessus, là où il aspire)
# 08/12/2026 : 12 tas au plus par entonnoir et par passage, pris au hasard et marqués : plusieurs entonnoirs du même chunk
# se partagent le butin au lieu que le dernier prenne tout.
w(A + "aspirer.mcfunction", f"$execute as @e[type=minecraft:item,x=$(x),y=-64,z=$(z),dx=15,dy=448,dz=15,distance=1..,tag=!commerce.aspi,limit=12,sort=random] run function {NS}:atelier/aspirer_un")
w(A + "aspirer_un.mcfunction", ["tp @s ~ ~0.7 ~", "tag @s add commerce.aspi"])
# 06/12/2026 : filtre de l'entonnoir (data.m : 0 tout, 1 seulement la liste, 2 tout sauf la liste ; data.f : [{i:"stone"}])
w(A + "aspirer_debut.mcfunction", [
    f"execute unless score @s c.atid matches 1.. run function {NS}:atelier/donner_id",
    f"{S} set #am c.t 0", f"{S} set #pris c.t 0", "execute store result score #am c.t run data get entity @s data.m",
    f"data modify storage {NS}:t AF set value []", f"data modify storage {NS}:t AF set from entity @s data.f",
    f"execute unless data storage {NS}:t AF[0] if score #am c.t matches 1 run return 0",
    f"execute unless data storage {NS}:t AF[0] run return run function {NS}:atelier/aspirer with entity @s data",
    f"execute if score #am c.t matches 0 run return run function {NS}:atelier/aspirer with entity @s data",
    f"function {NS}:atelier/aspirer_filtre with entity @s data"])
w(A + "donner_id.mcfunction", [f"{S} add #atn c.g 1", f"{S} operation @s c.atid = #atn c.g"])
w(A + "aspirer_filtre.mcfunction", f"$execute as @e[type=minecraft:item,x=$(x),y=-64,z=$(z),dx=15,dy=448,dz=15,distance=1..,tag=!commerce.aspi,sort=random] run function {NS}:atelier/aspirer_tri")
w(A + "aspirer_tri.mcfunction", [
    "execute if score #pris c.t matches 12.. run return 0",
    f"data modify storage {NS}:t ai set value {{}}", f"data modify storage {NS}:t ai.i set string entity @s Item.id 10",
    f"{S} set #in c.t 0", f"function {NS}:atelier/aspirer_tri_m with storage {NS}:t ai",
    f"execute if score #am c.t matches 1 if score #in c.t matches 1 run {S} add #pris c.t 1",
    f"execute if score #am c.t matches 2 if score #in c.t matches 0 run {S} add #pris c.t 1",
    f"execute if score #am c.t matches 1 if score #in c.t matches 1 run function {NS}:atelier/aspirer_un",
    f"execute if score #am c.t matches 2 if score #in c.t matches 0 run function {NS}:atelier/aspirer_un"])
w(A + "aspirer_tri_m.mcfunction", f'$execute if data storage {NS}:t AF[{{i:"$(i)"}}] run scoreboard players set #in c.t 1')

# ---------------------------------------------------------------- réglage du filtre (8020 à 8079)
# Le joueur regarde son entonnoir (6 blocs au plus) et ouvre G, Atelier, « Filtre de l'entonnoir regardé ».
MAXA = 36
w(A + "f_viser.mcfunction", [
    f"{S} set @s c.atsel 0", f"{S} operation #o c.t = @s m.id", f"{S} set #ray c.t 0",
    f"execute anchored eyes positioned ^ ^ ^ run function {NS}:atelier/f_rayon",
    "execute if score @s c.atsel matches 1.. run return run function " + f"{NS}:atelier/f_page",
    say("Regarde ton Entonnoir aspirateur ou ta Carrière (à 6 blocs au plus), puis rouvre ce bouton.", "red")])
w(A + "f_rayon.mcfunction", [
    f"execute align xyz positioned ~0.5 ~0.5 ~0.5 as @e[{ATL},tag=!commerce.atl2,tag=!commerce.atl3,distance=..0.3] if score @s c.own = #o c.t run function {NS}:atelier/f_trouve",
    "execute if score @s c.atsel matches 1.. run return 0",
    f"{S} add #ray c.t 1", f"execute if score #ray c.t matches ..60 positioned ^ ^ ^0.1 run function {NS}:atelier/f_rayon"])
w(A + "f_trouve.mcfunction", [f"execute unless score @s c.atid matches 1.. run function {NS}:atelier/donner_id",
                              f"{S} operation @p[tag=commerce.atvis] c.atsel = @s c.atid"])
# charge / sauve le filtre de l'entonnoir choisi (c.atsel du joueur) dans commerce:t AF et #am
w(A + "f_charger.mcfunction", [
    f"data modify storage {NS}:t AF set value []", f"{S} set #am c.t 0", f"{S} operation #sel c.t = @s c.atsel",
    f"execute as @e[{ATL}] if score @s c.atid = #sel c.t run function {NS}:atelier/f_charger_m"])
w(A + "f_charger_m.mcfunction", [f"execute store success score #e1 c.t if entity @s[tag=commerce.atl1]",
                                  f"{S} set #deb c.t 0", f"{S} operation #deb c.t = @s c.atd",
                                  f"data modify storage {NS}:t AF set from entity @s data.f",
                                  "execute store result score #am c.t run data get entity @s data.m", f"{S} set #ok c.t 1"])
w(A + "f_sauver.mcfunction", [
    f"{S} operation #sel c.t = @s c.atsel",
    f"execute as @e[{ATL}] if score @s c.atid = #sel c.t run function {NS}:atelier/f_sauver_m"])
w(A + "f_sauver_m.mcfunction", [f"data modify entity @s data.f set from storage {NS}:t AF",
                                 "execute store result entity @s data.m int 1 run scoreboard players get #am c.t"])
MODES = [("Tout garder", "gray", "La liste est ignorée : il garde tout."), ("Seulement ces objets", "green", "Il ne garde que les objets de la liste."),
         ("Tout sauf ces objets", "red", "Il garde tout, sauf les objets de la liste (la carrière détruit le reste).")]
DEBIT_PRIX = [25000, 60000, 120000]      # 08/12/2026 : débit x2, x4, x8
FP = [f"{S} set #ok c.t 0", f"{S} set #e1 c.t 0", f"function {NS}:atelier/f_charger",
      "execute if score #ok c.t matches 0 run return run " + say("Cet entonnoir n’existe plus.", "red"),
      f"function {NS}:filtre/noms",
      f"data modify storage {NS}:t pf set value {{A:[]}}"]
for m, (nm, col, tip) in enumerate(MODES):
    FP.append(f'execute if score #am c.t matches {m} run data modify storage {NS}:t pf.A append value {{label:{T(nm, col, True)},width:150,tooltip:{{text:"Mode du filtre. {tip} Clique pour changer."}},action:{{type:"run_command",command:"trigger commerce set 8023"}}}}')
FP += [
              f'execute if score #e1 c.t matches 1 if score #deb c.t matches {n} run data modify storage {NS}:t pf.A append value {{label:{L(T("Débit → x" + str(2 ** (n + 1)), "gold", True), T(" " + f"{DEBIT_PRIX[n] // 1000} k", "white"))},width:150,tooltip:{{text:"L’entonnoir fait passer les objets plus vite (de base : 2,5 objets par seconde). Le débit reste dans l’entonnoir si tu le casses."}},action:{{type:"run_command",command:"trigger commerce set 8087"}}}}'
       for n in range(3)] + [
       f'execute if score #e1 c.t matches 1 if score #deb c.t matches 3.. run data modify storage {NS}:t pf.A append value {{label:{T("Débit x8 (max)", "gold", True)},width:150,action:{{type:"run_command",command:"trigger commerce set 8020"}}}}']
# sans débit (Carrière) : une case vide pour garder Mode seul sur sa ligne
FP += [f'execute if score #e1 c.t matches 0 run data modify storage {NS}:t pf.A append value {{label:{{text:"",color:"dark_gray"}},width:150}}']
FP += [f"data modify storage {NS}:t W set from storage {NS}:t AF", f"{S} set #fk c.t 8030", f"function {NS}:atelier/f_boucle",
       f"execute store result storage {NS}:t pf.n int 1 if data storage {NS}:t AF[]",
       # nombre d'objets impair : une case vide, pour que Ajouter / Vider restent sur la même ligne
       f"execute store result score #fn c.t if data storage {NS}:t AF[]", f"{S} set #deux c.t 2", "scoreboard players operation #fn c.t %= #deux c.t",
       f'execute if score #fn c.t matches 1 run data modify storage {NS}:t pf.A append value {{label:{{text:"",color:"dark_gray"}},width:150}}',
       f'data modify storage {NS}:t pf.A append value {{label:{T("+ Ajouter l’objet en main", "green", True)},width:150,tooltip:{{text:"Prends l’objet en main, puis clique ici."}},action:{{type:"run_command",command:"trigger commerce set 8022"}}}}',
       f'data modify storage {NS}:t pf.A append value {{label:{T("Vider la liste", "red")},width:150,action:{{type:"run_command",command:"trigger commerce set 8024"}}}}',
       f'data modify storage {NS}:t pf.A append value {{label:{T("Atelier", "white")},width:150,action:{{type:"run_command",command:"trigger commerce set 8000"}}}}',
       f"function {NS}:atelier/f_page_d with storage {NS}:t pf"]
w(A + "f_page.mcfunction", FP)
w(A + "debit.mcfunction", [
    f"{S} set #ok c.t 0", f"{S} set #e1 c.t 0", f"function {NS}:atelier/f_charger",
    "execute if score #ok c.t matches 0 run return run " + say("Cet entonnoir n’existe plus.", "red"),
    "execute if score #e1 c.t matches 0 run return run " + say("Le débit ne s’achète que pour un Entonnoir aspirateur.", "red"),
    "execute if score #deb c.t matches 3.. run return run " + say("Débit déjà au maximum (x8).", "gray")] + [
    f"execute if score #deb c.t matches {n} unless score @s c.ecus matches {DEBIT_PRIX[n]}.. run return run " + say(f"Il te faut {DEBIT_PRIX[n]:,} Écus.".replace(",", " "), "red")
    for n in range(3)] + [
    f"execute if score #deb c.t matches {n} run {S} remove @s c.ecus {DEBIT_PRIX[n]}" for n in range(3)] + [
    f"execute if score #deb c.t matches {n} run {S} add @s c.ta {DEBIT_PRIX[n]}" for n in range(3)] + [
    f"{S} operation #sel c.t = @s c.atsel",
    f"execute as @e[{ATL},tag=commerce.atl1] if score @s c.atid = #sel c.t run {S} add @s c.atd 1",
    "playsound minecraft:block.anvil.use master @s ~ ~ ~ 0.6 1.4",
    say("Débit de l’entonnoir amélioré.", "green"),
    f"function {NS}:atelier/f_page"])
w(A + "debit_tick.mcfunction", [
    "execute if score @s c.atd matches 3.. run return run data modify block ~ ~ ~ TransferCooldown set value 0",
    "execute if score @s c.atd matches 2 if score #at4 c.g matches 0 run return run data modify block ~ ~ ~ TransferCooldown set value 0",
    "execute if score @s c.atd matches 2 if score #at4 c.g matches 2 run return run data modify block ~ ~ ~ TransferCooldown set value 0",
    "execute if score @s c.atd matches 1 if score #at4 c.g matches 0 run data modify block ~ ~ ~ TransferCooldown set value 0"])
w(A + "debit_objet.mcfunction",
  'execute store result entity @e[type=minecraft:item,distance=..1,limit=1,sort=nearest] Item.components."minecraft:custom_data".debit int 1 run scoreboard players get @s c.atd')
w(A + "f_boucle.mcfunction", [
    f"execute unless data storage {NS}:t W[0] run return 0",
    f"data modify storage {NS}:t fe set value {{}}", f"data modify storage {NS}:t fe.i set from storage {NS}:t W[0].i",
    f"data modify storage {NS}:t fe.n set from storage {NS}:t W[0].i",
    f"execute store result storage {NS}:t fe.c int 1 run {S} get #fk c.t",
    f"function {NS}:filtre/bouton_nom with storage {NS}:t fe", f"function {NS}:filtre/bouton with storage {NS}:t fe",
    f"{S} add #fk c.t 1", f"data remove storage {NS}:t W[0]", f"function {NS}:atelier/f_boucle"])
w(A + "f_page_d.mcfunction",
  '$dialog show @s {type:"minecraft:multi_action",title:' + T("Filtre", "gold", True) + ',can_close_with_escape:true,pause:false,'
  'body:[{type:"minecraft:plain_message",width:310,contents:' + L(
      T("Liste : $(n)/" + str(MAXA) + " objets. ", "white"),
      T("Prends un objet en main et clique sur Ajouter ; clique sur un objet de la liste pour le retirer.", "gray")) + '}],'
  'actions:$(A),columns:2}')
w(A + "f_ajouter.mcfunction", [
    "execute unless data entity @s SelectedItem run return run " + say("Prends en main l’objet à ajouter.", "red"),
    f"{S} set #ok c.t 0", f"function {NS}:atelier/f_charger",
    "execute if score #ok c.t matches 0 run return run " + say("Cet entonnoir n’existe plus.", "red"),
    f"execute store result score #fn c.t if data storage {NS}:t AF[]",
    f"execute if score #fn c.t matches {MAXA}.. run return run " + say(f"La liste est pleine ({MAXA} objets).", "red"),
    f"data modify storage {NS}:t fa set value {{}}", f"data modify storage {NS}:t fa.i set string entity @s SelectedItem.id 10",
    f"function {NS}:atelier/f_ajouter_m with storage {NS}:t fa",
    # première liste : on passe tout seul en « Seulement ces objets »
    f"execute if score #am c.t matches 0 run {S} set #am c.t 1",
    f"function {NS}:atelier/f_sauver", f"function {NS}:atelier/f_page"])
w(A + "f_ajouter_m.mcfunction", [f'$execute if data storage {NS}:t AF[{{i:"$(i)"}}] run return 0',
                                 f'$data modify storage {NS}:t AF append value {{i:"$(i)"}}'])
w(A + "f_mode.mcfunction", [f"{S} set #ok c.t 0", f"function {NS}:atelier/f_charger", "execute if score #ok c.t matches 0 run return 0",
                            f"{S} add #am c.t 1", f"execute if score #am c.t matches 3.. run {S} set #am c.t 0",
                            f"function {NS}:atelier/f_sauver", f"function {NS}:atelier/f_page"])
w(A + "f_vider.mcfunction", [f"{S} set #ok c.t 0", f"function {NS}:atelier/f_charger", "execute if score #ok c.t matches 0 run return 0",
                             f"data modify storage {NS}:t AF set value []", f"{S} set #am c.t 0",
                             f"function {NS}:atelier/f_sauver", f"function {NS}:atelier/f_page"])
w(A + "f_retirer.mcfunction", [f"{S} set #ok c.t 0", f"function {NS}:atelier/f_charger", "execute if score #ok c.t matches 0 run return 0",
                               "scoreboard players operation #k c.t = #v c.t", "scoreboard players remove #k c.t 8030",
                               f"execute store result storage {NS}:t fr.k int 1 run {S} get #k c.t",
                               f"function {NS}:atelier/f_retirer_m with storage {NS}:t fr",
                               f"function {NS}:atelier/f_sauver", f"function {NS}:atelier/f_page"])
w(A + "f_retirer_m.mcfunction", f"$data remove storage {NS}:t AF[$(k)]")
w(A + "chasser.mcfunction", ["particle minecraft:poof ~ ~1 ~ 0.3 0.5 0.3 0.02 8", "tp @s ~ -400 ~", "kill @s"])

# ---------------------------------------------------------------- chaque seconde : le bloc est-il toujours là ?
w(A + "seconde.mcfunction", [f"execute as @e[{ATL},tag=commerce.atl{k}] at @s unless block ~ ~ ~ minecraft:{b} run function {NS}:atelier/casse_{k}"
                             for k, b, *_ in GADGETS] + [f"function {NS}:carriere/seconde", f"function {NS}:tueur/seconde",
   # chargeurs déjà posés (avant le 08/12/2026, un seul chunk) : on les passe en 3 x 3, et on le garde si un admin a vidé les forceload
   f"execute as @e[{ATL},tag=commerce.atl2] at @s run forceload add ~-16 ~-16 ~16 ~16"])
for k, b, nom, *_ in GADGETS:
    w(A + f"casse_{k}.mcfunction", [
        f'kill @e[type=minecraft:item,distance=..2,nbt={{Item:{{id:"minecraft:{b}"}}}},nbt=!{{Item:{{components:{{"minecraft:custom_data":{{}}}}}}}},limit=1,sort=nearest]',
        f"summon minecraft:item ~ ~ ~ {{Item:{ITEM[k]},PickupDelay:10s}}"] + (["forceload remove ~-16 ~-16 ~16 ~16", f"execute as @e[{ATL},tag=commerce.atl2] at @s run forceload add ~-16 ~-16 ~16 ~16"] if k == 2 else []) +
        ([f"execute if score @s c.atd matches 1.. run function {NS}:atelier/debit_objet"] if k == 1 else []) +
        ([f"function {NS}:carriere/sauver"] if k == 4 else []) + ([f"function {NS}:tueur/casse"] if k == 5 else []) + [
        "particle minecraft:smoke ~ ~0.5 ~ 0.3 0.3 0.3 0.02 10", "kill @s"])

# ---------------------------------------------------------------- page et achats (8000 à 8099)
# 09/12/2026 : page refaite, une ligne par objet (3 colonnes) : [nom · prix → acheter] [réglage] [amélioration].
# Les cases sans action restent vides pour que tout reste aligné.
COURT = {1: "Entonnoir aspirateur", 2: "Chargeur de chunk", 3: "Lanterne anti-monstres", 4: "Carrière", 5: "Tueur de monstres"}
def _k(n):
    return (f"{n // 1000} k" if n % 1000 == 0 else f"{n:,}".replace(",", " "))
VIDE = '{label:{text:"·",color:"dark_gray"},width:100}'
def _b(label, col, cmd, tip):
    return f'{{label:{T(label, col)},width:100,tooltip:{{text:"{tip}"}},action:{{type:"run_command",command:"trigger commerce set {cmd}"}}}}'
REGL = {1: (_b("Filtre", "white", 8020, "Regarde ton Entonnoir aspirateur (6 blocs au plus), puis clique : ce qu’il garde ou non."),
            _b("Débit", "gold", 8020, "Regarde ton Entonnoir aspirateur, puis clique : le débit x2, x4, x8 s’achète en bas de sa page.")),
        4: (_b("Filtre", "white", 8020, "Regarde ta Carrière (6 blocs au plus), puis clique : ce qu’elle garde ou détruit."),
            _b("Améliorer", "light_purple", 8085, "Niveau 2 : 8 blocs/s (60 000 Écus). Niveau 3 : 16 blocs/s (180 000 Écus + 10 éclats).")),
        5: (VIDE, _b("Améliorer", "red", 8070, "Regarde ton Tueur (6 blocs au plus), puis clique : Tranchant, Butin, Portée, Aura de feu, Expérience."))}
ACTS = []
for k, b, nom, col, prix, ecl, desc in GADGETS:
    cout = f"{prix:,}".replace(",", " ") + " Écus" + (f" + {ecl} éclats de boss" if ecl else "")
    court = _k(prix) + (f" + {ecl} ✦" if ecl else "")
    ACTS.append(f'{{label:{L(spr(b), T(" " + COURT[k], col, True), T("  " + court, "gray"))},width:220,tooltip:{{text:"{desc}\\nPrix : {cout}\\nClique pour l’acheter."}},'
                f'action:{{type:"run_command",command:"trigger commerce set {8000 + k}"}}}}')
    ACTS += list(REGL.get(k, (VIDE, VIDE)))
ACTS += [f'{{label:{L(spr("lead"), T(" Capsule de capture", "green", True), T("  " + _k(CAP_PRIX), "gray"))},width:220,tooltip:{{text:"{CAP_DESC}\\nPrix : {CAP_PRIX_TXT}\\nClique pour l’acheter."}},action:{{type:"run_command",command:"trigger commerce set 8090"}}}}',
         VIDE, VIDE,
         # 11/12/2026 : seaux infinis (seau.py), prix repris là-bas
         f'{{label:{L(spr("water_bucket"), T(" Seau d’eau infini", "aqua", True), T("  25 k", "gray"))},width:220,tooltip:{{text:"Pose de l’eau autant que tu veux : il ne se vide jamais.\\nPrix : 25 000 Écus\\nClique pour l’acheter."}},action:{{type:"run_command",command:"trigger commerce set 8093"}}}}',
         VIDE, VIDE,
         f'{{label:{L(spr("lava_bucket"), T(" Seau de lave infini", "gold", True), T("  60 k", "gray"))},width:220,tooltip:{{text:"Pose de la lave autant que tu veux : il ne se vide jamais.\\nPrix : 60 000 Écus\\nClique pour l’acheter."}},action:{{type:"run_command",command:"trigger commerce set 8094"}}}}',
         VIDE, VIDE,
         f'{{label:{L(spr("emerald"), T(" Revendre l’objet en main", "green"))},width:220,tooltip:{{text:"Prends en main un objet de l’Atelier (pas posé, ou cassé pour le récupérer), puis clique : prix rendu en entier, éclats, débit et améliorations du Tueur compris."}},action:{{type:"run_command",command:"trigger commerce set 8086"}}}}',
         f'{{label:{T("Panneaux", "white")},width:100,tooltip:{{text:"[Privé], [Guilde], [Vente], [SELL] : coffres privés, de guilde, magasins et coffres de vente."}},action:{{type:"run_command",command:"trigger commerce set 8010"}}}}',
         btn(T("Commerce", "white"), 1, 100),
         f'{{label:{L(spr("enchanted_book"), T(" Forge d’enchantements", "light_purple", True))},width:220,tooltip:{{text:"Monte tes enchantements au-delà du maximum du jeu (Tranchant X, Fortune VI...)."}},action:{{type:"run_command",command:"trigger commerce set 8200"}}}}',
         f'{{label:{T("Invocations", "red", True)},width:100,tooltip:{{text:"Réveille un boss quand tu veux."}},action:{{type:"run_command",command:"trigger commerce set 8250"}}}}',
         f'{{label:{T("Parcelles", "dark_green", True)},width:100,tooltip:{{text:"Ta parcelle géante dans une dimension vide, chunk par chunk."}},action:{{type:"run_command",command:"trigger commerce set 8300"}}}}']
w(A + "page.mcfunction", SOLDE(f"{NS}:at") + ["playsound minecraft:item.book.page_turn player @s ~ ~ ~ 0.7 1", f"function {NS}:atelier/page_d with storage {NS}:at"])
w(A + "page_d.mcfunction", "$" + dlg(T("Atelier", "gold", True),
    [f'{{type:"minecraft:plain_message",width:440,contents:{L(SOLDE_TXT, T("\\nClique sur un objet pour l’acheter (prix et détails au survol). Pour Filtre, Débit et Améliorer, regarde d’abord ton objet posé, à 6 blocs au plus. Cassé, un objet te revient avec ses réglages.", "gray"))}}}'],
    ACTS, cols=3))
ENT = [f"execute if score #v c.t matches 8000 run return run function {NS}:atelier/page"]
for k, b, nom, col, prix, ecl, desc in GADGETS:
    ENT.append(f"execute if score #v c.t matches {8000 + k} run return run function {NS}:atelier/acheter_{k}")
    AC = [f"execute unless score @s c.ecus matches {prix}.. run return run " + say(f"Il te faut {prix} Écus pour l'objet {nom}.", "red")]
    if ecl:
        AC.append(f"execute unless score @s m.ecl matches {ecl}.. run return run " + say(f"Il te faut aussi {ecl} éclats de boss.", "red"))
        AC.append(f"{S} remove @s m.ecl {ecl}")
    AC += [f"{S} remove @s c.ecus {prix}", f"{S} add @s c.ta {prix}", GIVE[k],
           "playsound minecraft:entity.villager.yes master @s ~ ~ ~ 0.8 1.2", say(f"Acheté : {nom}. Pose-le où tu veux.", "green"),
           f"function {NS}:atelier/page"]
    w(A + f"acheter_{k}.mcfunction", AC)
ENT += [f"execute if score #v c.t matches 8070..8079 run return run function {NS}:tueur/entree",
        f"execute if score #v c.t matches 8090..8091 run return run function {NS}:capture/entree",
        f"execute if score #v c.t matches 8093..8094 run return run function {NS}:seau/entree",
        # 08/12/2026 : était 8005, déjà pris par l'achat du gadget 5 (Tueur) : on achetait un tueur au lieu d'améliorer
        f"execute if score #v c.t matches 8085 run return run function {NS}:carriere/ameliorer",
        f"execute if score #v c.t matches 8086 run return run function {NS}:atelier/revendre",
        f"execute if score #v c.t matches 8087 run return run function {NS}:atelier/debit",
        f"execute if score #v c.t matches 8010 run return run function {NS}:atelier/panneaux",
        f"execute if score #v c.t matches 8020 run return run function {NS}:atelier/f_viser_tag",
        f"execute if score #v c.t matches 8022 run return run function {NS}:atelier/f_ajouter",
        f"execute if score #v c.t matches 8023 run return run function {NS}:atelier/f_mode",
        f"execute if score #v c.t matches 8024 run return run function {NS}:atelier/f_vider",
        f"execute if score #v c.t matches 8030..{8030 + MAXA - 1} run return run function {NS}:atelier/f_retirer"]
w(A + "f_viser_tag.mcfunction", ["tag @s add commerce.atvis", f"function {NS}:atelier/f_viser", "tag @s remove commerce.atvis"])
w(A + "entree.mcfunction", ENT)
w(A + "trop_carrieres.mcfunction", ["setblock ~ ~ ~ minecraft:air", GIVE[4], say("Tu as déjà 4 Carrières posées. Casse-en une pour poser celle-ci.", "red")])
exec(open(os.path.join(HERE, "carriere.py"), encoding="utf-8").read())
w(A + "trop_tueurs.mcfunction", ["setblock ~ ~ ~ minecraft:air", GIVE[5], say(f"Tu as déjà {MAX_TUEURS} tueurs de monstres posés. Casse-en un pour poser celui-ci.", "red")])
exec(open(os.path.join(HERE, "tueur.py"), encoding="utf-8").read())
exec(open(os.path.join(HERE, "capture.py"), encoding="utf-8").read())
exec(open(os.path.join(HERE, "seau.py"), encoding="utf-8").read())
exec(open(os.path.join(HERE, "luxe.py"), encoding="utf-8").read())
exec(open(os.path.join(HERE, "parcelles.py"), encoding="utf-8").read())
# 08/12/2026 : revente d'un objet de l'Atelier tenu en main, remboursé en entier (le Tueur avec ses améliorations)
RVA = [f"execute if items entity @s weapon.mainhand {TENU[k]} run return run function {NS}:atelier/revendre_{k}" for k, *_ in GADGETS]
RVA += [f'execute if items entity @s weapon.mainhand minecraft:carrot_on_a_stick[minecraft:custom_data~{{commerce_cap:{{plein:1b}}}}] run return run ' + say("Relâche d’abord la créature qui est dans la capsule.", "red"),
        f'execute if items entity @s weapon.mainhand minecraft:carrot_on_a_stick[minecraft:custom_data~{{commerce_cap:{{}}}}] run return run function {NS}:atelier/revendre_cap',
        f'execute if items entity @s weapon.mainhand {SEAU_SEL[1]} run return run function {NS}:atelier/revendre_seau1',
        f'execute if items entity @s weapon.mainhand {SEAU_SEL[2]} run return run function {NS}:atelier/revendre_seau2',
        say("Prends en main un objet de l’Atelier (pas posé), puis clique sur Revendre.", "red"),
        "playsound minecraft:entity.villager.no master @s ~ ~ ~ 0.8 1"]
w(A + "revendre.mcfunction", RVA)
FIN_RV = ["item modify entity @s weapon.mainhand {function:\"minecraft:set_count\",type:\"minecraft:set_count\",count:-1,add:true}",
          "scoreboard players operation @s c.ecus += #rb c.t", "scoreboard players operation @s c.ta -= #rb c.t",
          "execute if score @s c.ta matches ..-1 run scoreboard players set @s c.ta 0",
          "scoreboard players operation @s m.ecl += #re c.t",
          "playsound minecraft:entity.villager.trade master @s ~ ~ ~ 0.8 1",
          f"execute store result storage {NS}:t rv.n int 1 run scoreboard players get #rb c.t",
          f"execute store result storage {NS}:t rv.e int 1 run scoreboard players get #re c.t",
          f"function {NS}:atelier/revendu with storage {NS}:t rv", f"function {NS}:atelier/page"]
w(A + "revendu.mcfunction", "$" + say("Revendu : $(n) Écus et $(e) éclats rendus.", "green"))
for k, b, nom, col, prix, ecl, desc in GADGETS:
    R = [f"{S} set #rb c.t {prix}", f"{S} set #re c.t {ecl}"]
    if k == 1:      # 08/12/2026 : débit de l'entonnoir remboursé
        R += ['execute store result score #d c.t run data get entity @s SelectedItem.components."minecraft:custom_data".debit'] + [
              f"execute if score #d c.t matches {n}.. run {S} add #rb c.t {DEBIT_PRIX[n - 1]}" for n in (1, 2, 3)]
    if k == 5:      # Tueur : niveaux lus dans l'objet tenu, coûts cumulés rendus
        R += [f"function {NS}:tueur/memo_main"]
        for n, unom, niv, couts, ecls in UPS:
            for L_ in range(1, len(couts)):
                R += [f"execute if score @s c.tk{n} matches {L_} run {S} add #rb c.t {sum(couts[1:L_ + 1])}",
                      f"execute if score @s c.tk{n} matches {L_} run {S} add #re c.t {sum(ecls[1:L_ + 1])}"]
    w(A + f"revendre_{k}.mcfunction", R + FIN_RV)
w(A + "revendre_cap.mcfunction", [f"{S} set #rb c.t {CAP_PRIX}", f"{S} set #re c.t 0"] + FIN_RV)
for _k in SEAUX:
    w(A + f"revendre_seau{_k}.mcfunction", [f"{S} set #rb c.t {SEAUX[_k][4]}", f"{S} set #re c.t 0"] + FIN_RV)

# ---------------------------------------------------------------- les panneaux (8010)
PAN = [("[Privé]", "green", "Sur un coffre, un coffre piégé ou un tonneau : toi seul peux l’ouvrir (et seulement si personne d’autre n’est à moins de 8 blocs). S’il est cassé ou explose, il revient avec son contenu."),
       ("[Guilde]", "aqua", "Comme [Privé], mais tous les membres de ta guilde (Métiers) peuvent l’ouvrir."),
       ("[Vente]", "gold", "Ton magasin : tu choisis un prix à l’unité, les autres joueurs font clic droit sur le panneau pour acheter l’objet de la première case non vide. L’argent arrive sur ton compte."),
       ("[SELL]", "yellow", "Coffre de vente automatique : tout ce qui y entre (à la main ou par entonnoir) est vendu au marché chaque seconde, au prix du jour moins 10 %, même quand tu es déconnecté. Les objets renommés ou que le marché ne rachète pas restent dedans.")]
_txt = [T("Écris le mot sur la première ligne d’un panneau posé contre le coffre (ou dessus). Casse le panneau pour enlever l’effet.\\n\\n", "gray")]
for mot, col, d in PAN:
    _txt += [T(mot + "  ", col, True), T(d + "\\n\\n", "white")]
w(A + "panneaux.mcfunction", dlg(T("Les panneaux", "gold", True), [f'{{type:"minecraft:plain_message",width:320,contents:{L(*_txt)}}}'],
                                 [btn(T("Atelier", "white"), 8000, 150), btn(T("Commerce", "white"), 1, 150)]))
