# -*- coding: utf-8 -*-
# Capsule de capture (08/12/2026) : objet de l'Atelier (8090 achat). Exécuté par atelier.py.
#
# C'est une carotte sur un bâton déguisée (modèle de laisse vide, œuf de la créature une fois pleine) :
#   clic droit sur un animal ou un villageois : il entre dans la capsule (toutes ses données : nom, métier, échanges,
#     propriétaire, couleur, inventaire du cheval...) ; clic droit sur un bloc : il ressort à cet endroit.
# Deux façons de détecter le clic : la statistique « used » de la carotte sur un bâton (clic dans le vide ou sur une
# créature qui ne réagit pas), et le progrès player_interacted_with_entity (créature qui réagit au clic : villageois
# qui ouvre ses échanges, cheval qu'on monte...).
# Refus : créature portée par un pack (tags : boss, compagnons, spawners...), avec un passager ou montée, animal
# apprivoisé par un autre joueur, créature relâchée par un autre joueur (tag commerce.cap + c.capo).
# La créature capturée est envoyée sous le monde puis tuée : son équipement (selle, coffre) tombe dans le vide,
# il n'y a donc pas de copie.
CP = F + "capture/"
CAPS = {"allay": "Allay", "armadillo": "Tatou", "axolotl": "Axolotl", "bat": "Chauve-souris", "bee": "Abeille", "camel": "Dromadaire",
        "cat": "Chat", "chicken": "Poulet", "cod": "Morue", "copper_golem": "Golem de cuivre", "cow": "Vache", "dolphin": "Dauphin",
        "donkey": "Âne", "fox": "Renard", "frog": "Grenouille", "glow_squid": "Poulpe luisant", "goat": "Chèvre",
        "happy_ghast": "Ghast heureux", "horse": "Cheval", "iron_golem": "Golem de fer", "llama": "Lama", "mooshroom": "Champimeuh",
        "mule": "Mule", "nautilus": "Nautile", "ocelot": "Ocelot", "panda": "Panda", "parrot": "Perroquet", "pig": "Cochon",
        "polar_bear": "Ours polaire", "pufferfish": "Poisson-globe", "rabbit": "Lapin", "salmon": "Saumon", "sheep": "Mouton",
        "skeleton_horse": "Cheval squelette", "sniffer": "Renifleur", "snow_golem": "Golem de neige", "squid": "Poulpe",
        "strider": "Arpenteur", "tadpole": "Têtard", "trader_llama": "Lama de marchand", "tropical_fish": "Poisson tropical",
        "turtle": "Tortue", "villager": "Villageois", "wandering_trader": "Marchand ambulant", "wolf": "Loup",
        "zombie_horse": "Cheval zombie"}
wj(f"data/{NS}/tags/entity_type/capturables.json", {"values": [{"id": f"minecraft:{m}", "required": False} for m in CAPS]})
VIDE_CAP = '{commerce_cap:{}}'
PLEIN = "minecraft:carrot_on_a_stick[minecraft:custom_data~{commerce_cap:{plein:1b}}]"
CAPSULE = "minecraft:carrot_on_a_stick[minecraft:custom_data~{commerce_cap:{}}]"
LORE_VIDE = ('[{text:"Vide.",color:"gray",italic:false},{text:"Clic droit sur un animal ou un villageois pour l’attraper.",color:"dark_gray",italic:false}]')
COMPO_CAP = ('minecraft:custom_name={text:"Capsule de capture",color:"green",italic:false},minecraft:item_model="minecraft:lead",'
             f'minecraft:lore={LORE_VIDE},minecraft:custom_data={VIDE_CAP},minecraft:enchantment_glint_override=true,minecraft:unbreakable={{}},'
             'minecraft:tooltip_display={hidden_components:["minecraft:unbreakable"]}')
SC = f"{NS}:cap"

w(CP + "load.mcfunction", ["scoreboard objectives add c.capu minecraft.used:minecraft.carrot_on_a_stick", "scoreboard objectives add c.capo dummy"])
w(CP + "tick.mcfunction", [f"execute as @a[scores={{c.capu=1..}}] at @s run function {NS}:capture/clic"])
w(CP + "clic.mcfunction", [
    "scoreboard players set @s c.capu 0",
    f"execute unless items entity @s weapon.mainhand {CAPSULE} run return 0",
    f"execute if items entity @s weapon.mainhand {PLEIN} run return run function {NS}:capture/lacher",
    "tag @s add commerce.capj", f"{S} set #ray c.t 0", f"{S} set #cok c.t 0",
    f"execute anchored eyes positioned ^ ^ ^ run function {NS}:capture/rayon",
    "tag @s remove commerce.capj",
    "execute if score #cok c.t matches 0 run " + say("Vise un animal ou un villageois, à 4 blocs au plus.", "gray")])
w(CP + "rayon.mcfunction", [
    f"execute positioned ~-0.4 ~-0.4 ~-0.4 as @e[type=#{NS}:capturables,dx=0,dy=0,dz=0,limit=1] at @s run return run function {NS}:capture/prendre",
    f"execute unless block ~ ~ ~ #{NS}:capture_vide run return 0",
    f"{S} add #ray c.t 1", f"execute if score #ray c.t matches ..22 positioned ^ ^ ^0.2 run function {NS}:capture/rayon"])
wj(f"data/{NS}/tags/block/capture_vide.json", {"values": ["#minecraft:air", "minecraft:water", "#minecraft:replaceable", "minecraft:light",
                                                         "#minecraft:flowers", "#minecraft:saplings", "minecraft:short_grass", "minecraft:fern"]})
# clic sur une créature qui réagit (villageois, cheval...) : progrès
wj(f"data/{NS}/advancement/capture_clic.json", {"criteria": {"c": {"trigger": "minecraft:player_interacted_with_entity", "conditions": {
    # pas de condition sur la créature (format refusé en 26.x) : la fonction vérifie elle-même le type
    "item": {"items": "minecraft:carrot_on_a_stick", "predicates": {"minecraft:custom_data": "{commerce_cap:{}}"}}}}},
    "rewards": {"function": f"{NS}:capture/clic_creature"}})
w(CP + "clic_creature.mcfunction", [
    f"advancement revoke @s only {NS}:capture_clic",
    "scoreboard players set @s c.capu 0",
    f"execute unless items entity @s weapon.mainhand {CAPSULE} run return 0",
    f"execute if items entity @s weapon.mainhand {PLEIN} run return run " + say("Ta capsule est déjà pleine : clic droit sur un bloc pour la vider.", "gray"),
    # un cheval ou un cochon sellé vient de nous prendre sur son dos : on redescend avant de l'attraper
    "ride @s dismount",
    "tag @s add commerce.capj", f"{S} set #cok c.t 0",
    f"execute anchored eyes positioned ^ ^ ^ as @e[type=#{NS}:capturables,distance=..6,sort=nearest,limit=1] at @s run function {NS}:capture/prendre",
    "tag @s remove commerce.capj"])

# ---------------------------------------------------------------- attraper (exécuté par la créature)
P = "@p[tag=commerce.capj]"
NON = lambda m: f"return run tellraw {P} " + L(PREFIX, T(m, "red"))
PR = [f"{S} set #cok c.t 1",
      f"{S} set #pas c.t 0",
      f"execute on passengers run {S} set #pas c.t 1", f"execute on vehicle run {S} set #pas c.t 1",
      "execute if score #pas c.t matches 1 run " + NON("Elle porte quelqu’un ou elle est montée : descends d’abord."),
      # créature d'un pack (boss, compagnon, spawner...) : refus, sauf si c'est une créature relâchée par ce joueur
      f"execute if entity @s[tag=commerce.cap] unless score @s c.capo = {P} m.id run " + NON("Un autre joueur l’a relâchée : lui seul peut la reprendre."),
      "execute if entity @s[tag=!commerce.cap] if data entity @s Tags[0] run " + NON("Cette créature ne peut pas être capturée."),
      f"data remove storage {SC} o",
      f"data modify storage {SC} o set from entity @s Owner",
      f"execute if data storage {SC} o store success score #diff c.t run data modify storage {SC} o set from entity {P} UUID",
      f"execute if data storage {SC} o if score #diff c.t matches 1 run " + NON("Cet animal est apprivoisé par un autre joueur."),
      f"data modify storage {SC} c set value {{plein:1b}}",
      f"data modify storage {SC} c.e set from entity @s"]
for champ in ("UUID", "Pos", "Motion", "Rotation", "FallDistance", "fall_distance", "Fire", "Air", "OnGround", "PortalCooldown", "leash",
              "Brain", "HurtTime", "HurtByTimestamp", "DeathTime", "Passengers", "sleeping_pos", "AngerTime", "AngryAt", "anger_end_time",
              "angry_at", "home_pos", "home_radius"):
    PR.append(f"data remove storage {SC} c.e.{champ}")
PR += [f'execute if entity @s[type=minecraft:{m}] run data modify storage {SC} c.id set value "{m}"' for m in CAPS]
PR += [f'execute if entity @s[type=minecraft:{m}] run data modify storage {SC} c.nom set value "{n}"' for m, n in CAPS.items()]
PR += [f"function {NS}:capture/remplir with storage {SC} c",
       "particle minecraft:reverse_portal ~ ~0.6 ~ 0.4 0.5 0.4 0.05 40",
       f"playsound minecraft:entity.enderman.teleport player @a[distance=..16] ~ ~ ~ 0.6 1.6",
       # sortie silencieuse : plus de propriétaire ni de nom (pas de message de mort), équipement perdu sous le monde
       "data remove entity @s Owner", "data remove entity @s CustomName", 'data merge entity @s {DeathLootTable:"minecraft:empty",Silent:1b}',
       "tp @s ~ -400 ~", "kill @s",
       f"tellraw {P} " + L(PREFIX, T("Capturé ! Clic droit sur un bloc pour le relâcher.", "green"))]
w(CP + "prendre.mcfunction", PR)
w(CP + "remplir.mcfunction",
  f'$item modify entity {P} weapon.mainhand [{{function:"minecraft:copy_custom_data",type:"minecraft:copy_custom_data",source:{{type:"minecraft:storage",source:"{SC}"}},'
  'ops:[{source:"c",target:"commerce_cap",op:"replace"}]},'
  '{function:"minecraft:set_components",type:"minecraft:set_components",components:{"minecraft:item_model":"minecraft:$(id)_spawn_egg",'
  '"minecraft:lore":[{text:"Contient : $(nom)",color:"green",italic:false},{text:"Clic droit sur un bloc pour la relâcher.",color:"dark_gray",italic:false}]}}]')

# ---------------------------------------------------------------- relâcher (exécuté par le joueur)
w(CP + "lacher.mcfunction", [
    f"data remove storage {SC} r",
    # 08/12/2026 : SelectedItem n'est plus lisible sur le joueur en 26.x ; on recopie l'objet tenu dans un item_display
    # temporaire et on lit ses données là.
    'summon minecraft:item_display ~ ~ ~ {Tags:["commerce.capd"]}',
    "item replace entity @n[type=minecraft:item_display,tag=commerce.capd] contents from entity @s weapon.mainhand",
    f'data modify storage {SC} r set from entity @n[type=minecraft:item_display,tag=commerce.capd] item.components."minecraft:custom_data".commerce_cap',
    "kill @e[type=minecraft:item_display,tag=commerce.capd]",
    f"execute unless data storage {SC} r.id run return run tellraw @s " + L(PREFIX, T("Capsule illisible : signale-le à un admin.", "red")),
    f"{S} set #ray c.t 0", "tag @s add commerce.capj",
    f"execute anchored eyes positioned ^ ^ ^ run function {NS}:capture/viser",
    "tag @s remove commerce.capj"])
# avance jusqu'au premier bloc plein (5 blocs), puis recule d'un cran : c'est là qu'elle sort
w(CP + "viser.mcfunction", [
    f"execute unless block ~ ~ ~ #{NS}:capture_vide positioned ^ ^ ^-0.3 align xz positioned ~0.5 ~ ~0.5 run return run function {NS}:capture/sortir",
    f"{S} add #ray c.t 1",
    f"execute if score #ray c.t matches ..25 positioned ^ ^ ^0.2 run return run function {NS}:capture/viser",
    "tellraw @s " + L(PREFIX, T("Vise un bloc (à 5 blocs au plus) pour la relâcher.", "gray"))])
w(CP + "sortir.mcfunction", [
    f"execute unless block ~ ~ ~ #{NS}:capture_vide run return run tellraw @s " + L(PREFIX, T("Pas de place ici.", "red")),
    # 08/12/2026 : on n'injecte plus toutes les données dans la commande summon (une seule donnée refusée et rien ne
    # sortait) : on invoque une créature neuve puis on lui recopie ses données avec data modify ... merge.
    f"function {NS}:capture/invoquer with storage {SC} r",
    f"execute unless entity @e[type=#{NS}:capturables,tag=commerce.capn,distance=..2] run return run tellraw @s " + L(PREFIX, T("Impossible de la faire sortir ici.", "red")),
    f"execute as @e[type=#{NS}:capturables,tag=commerce.capn,distance=..2,limit=1] run function {NS}:capture/marquer",
    "particle minecraft:portal ~ ~0.6 ~ 0.4 0.5 0.4 0.3 40",
    "playsound minecraft:entity.enderman.teleport player @a[distance=..16] ~ ~ ~ 0.6 1.2",
    f"item modify entity @s weapon.mainhand {{function:\"minecraft:set_components\",type:\"minecraft:set_components\",components:{{\"minecraft:custom_data\":{VIDE_CAP},"
    f"\"minecraft:item_model\":\"minecraft:lead\",\"minecraft:lore\":{LORE_VIDE}}}}}",
    "tellraw @s " + L(PREFIX, T("Relâché.", "green"))])
w(CP + "invoquer.mcfunction", '$summon minecraft:$(id) ~ ~ ~ {Tags:["commerce.capn"]}')
w(CP + "marquer.mcfunction", [
    f"data modify entity @s {{}} merge from storage {SC} r.e",
    "tag @s remove commerce.capn", "tag @s add commerce.cap",
    f"scoreboard players operation @s c.capo = @p[tag=commerce.capj] m.id"])

# ---------------------------------------------------------------- achat (8090)
w(CP + "acheter.mcfunction", [
    f"execute unless score @s c.ecus matches {CAP_PRIX}.. run return run " + say(f"Il te faut {CAP_PRIX_TXT} pour la Capsule de capture.", "red"),
    f"{S} remove @s c.ecus {CAP_PRIX}", f"{S} add @s c.ta {CAP_PRIX}",
    f"give @s minecraft:carrot_on_a_stick[{COMPO_CAP}]",
    "playsound minecraft:entity.villager.yes master @s ~ ~ ~ 0.8 1.2",
    say("Acheté : Capsule de capture. Clic droit sur un animal ou un villageois pour l’attraper.", "green"),
    f"function {NS}:atelier/page"])
w(CP + "entree.mcfunction", [f"execute if score #v c.t matches 8090 run return run function {NS}:capture/acheter"])
