# -*- coding: utf-8 -*-
# Seaux infinis (11/12/2026) : objets de l'Atelier, 8093 seau d'eau, 8094 seau de lave. Exécuté par atelier.py.
#
# Un seau vidé redevient un seau vide ordinaire (le jeu perd tous ses composants). On retient donc à chaque tick ce que
# le joueur tient (c.seau : 1 eau en main, 2 lave en main, 11 eau en main gauche, 12 lave en main gauche) ; quand la
# statistique « seau d'eau / de lave utilisé » bouge, le seau vide qui est à cette place redevient le seau infini.
SE = F + "seau/"
SEAUX = {1: ("water_bucket", "eau", "Seau d’eau infini", "aqua", 25000, "Pose de l’eau autant que tu veux : il ne se vide jamais."),
         2: ("lava_bucket", "lave", "Seau de lave infini", "gold", 60000, "Pose de la lave autant que tu veux : il ne se vide jamais.")}
def compo_seau(k):
    b, cle, nom, col, prix, desc = SEAUX[k]
    return (f'minecraft:custom_name={{text:"{nom}",color:"{col}",italic:false}},minecraft:enchantment_glint_override=true,'
            f'minecraft:max_stack_size=1,minecraft:custom_data={{commerce_seau:"{cle}"}},'
            f'minecraft:lore=[{{text:"{desc}",color:"gray",italic:false}},{{text:"Objet de l’Atelier",color:"dark_gray",italic:false}}]')
SEAU_SEL = {k: f'minecraft:{SEAUX[k][0]}[minecraft:custom_data~{{commerce_seau:"{SEAUX[k][1]}"}}]' for k in SEAUX}
w(SE + "load.mcfunction", ["scoreboard objectives add c.seau dummy",
                           "scoreboard objectives add c.useau minecraft.used:minecraft.water_bucket",
                           "scoreboard objectives add c.ulave minecraft.used:minecraft.lava_bucket"])
w(SE + "tick.mcfunction", [
    f"execute as @a[scores={{c.useau=1..}}] run function {NS}:seau/apres",
    f"execute as @a[scores={{c.ulave=1..}}] run function {NS}:seau/apres",
    f"execute as @a run function {NS}:seau/memo"])
w(SE + "memo.mcfunction", [f"{S} set @s c.seau 0"] + [
    f"execute if items entity @s weapon.mainhand {SEAU_SEL[k]} run return run {S} set @s c.seau {k}" for k in SEAUX] + [
    f"execute if items entity @s weapon.offhand {SEAU_SEL[k]} run return run {S} set @s c.seau {10 + k}" for k in SEAUX])
w(SE + "apres.mcfunction", [
    f"execute if score @s c.seau matches {k} if items entity @s weapon.mainhand minecraft:bucket run item replace entity @s weapon.mainhand with minecraft:{SEAUX[k][0]}[{compo_seau(k)}]"
    for k in SEAUX] + [
    f"execute if score @s c.seau matches {10 + k} if items entity @s weapon.offhand minecraft:bucket run item replace entity @s weapon.offhand with minecraft:{SEAUX[k][0]}[{compo_seau(k)}]"
    for k in SEAUX] + [f"{S} set @s c.useau 0", f"{S} set @s c.ulave 0"])
for k, (b, cle, nom, col, prix, desc) in SEAUX.items():
    ptxt = f"{prix:,}".replace(",", " ") + " Écus"
    w(SE + f"acheter_{k}.mcfunction", [
        f"execute unless score @s c.ecus matches {prix}.. run return run " + say(f"Il te faut {ptxt} pour le {nom}.", "red"),
        f"{S} remove @s c.ecus {prix}", f"{S} add @s c.ta {prix}",
        f"give @s minecraft:{b}[{compo_seau(k)}]",
        "playsound minecraft:entity.villager.yes master @s ~ ~ ~ 0.8 1.2",
        say(f"Acheté : {nom}.", "green"), f"function {NS}:atelier/page"])
w(SE + "entree.mcfunction", [f"execute if score #v c.t matches {8092 + k} run return run function {NS}:seau/acheter_{k}" for k in SEAUX])
