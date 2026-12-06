# -*- coding: utf-8 -*-
# Atelier (06/12/2026) : objets utiles achetés en Écus, 7e case du menu G (à la place d'Industrie).
# Exécuté par datapack.py (partage w, F, NS, S, T, L, say, btn, dlg, SOLDE, SOLDE_TXT, spr, VIDE).
#
#   Entonnoir aspirateur : un entonnoir qui attire à lui tous les objets au sol de son chunk (toutes les 10 ticks).
#   Lanterne anti-monstres : aucun monstre ne reste dans un rayon de 24 blocs (il disparaît sans butin), sauf les
#                            boss, créatures nommées ou de spawner (tout ce qui a PersistenceRequired).
#   Chargeur de chunk : garde son chunk chargé même sans joueur (fours, entonnoirs, redstone). 2 par joueur au plus.
#
# Pose : même méthode que les spawners. Chaque tick on retient quel objet de l'Atelier le joueur tient ; quand la
# statistique « used » du bloc augmente, on suit son regard jusqu'au bloc posé et on y met un marqueur. Si le bloc
# disparaît (cassé, explosion), le bloc ordinaire lâché est retiré et l'objet de l'Atelier revient à sa place :
# impossible de le perdre, ou de le casser pour récupérer une magnétite ou un entonnoir normal.
import textwrap as _tw
A = F + "atelier/"
ATL = "type=minecraft:marker,tag=commerce.atl"
MAX_CHARGEURS = 2
#        k, bloc, nom, couleur, prix en Écus, éclats, description
GADGETS = [(1, "hopper", "Entonnoir aspirateur", "gold", 20000, 0,
            "Attire tous les objets au sol de son chunk et les avale. Pratique sous une ferme ou une zone de minage."),
           (2, "lodestone", "Chargeur de chunk", "aqua", 80000, 5,
            f"Garde son chunk chargé même quand personne n'est là : fours, entonnoirs et redstone continuent. {MAX_CHARGEURS} par joueur."),
           (3, "lantern", "Lanterne anti-monstres", "yellow", 15000, 0,
            "Aucun monstre ne reste à moins de 24 blocs : il disparaît sans butin. Les boss et les monstres de spawner ne sont pas touchés.")]
COMPO = {}
for k, bloc, nom, col, prix, ecl, desc in GADGETS:
    lore = [f'{{text:"{ligne}",color:"gray",italic:false}}' for ligne in _tw.wrap(desc, 42)]
    COMPO[k] = (f'"minecraft:custom_name":{{text:"{nom}",color:"{col}",italic:false}},"minecraft:lore":[{",".join(lore)}],'
                f'"minecraft:custom_data":{{atelier:{k}}},"minecraft:enchantment_glint_override":true')
GIVE = {k: "give @s minecraft:{b}[{c}]".format(b=b, c=COMPO[k].replace('"minecraft:', "minecraft:").replace('":', "=")) for k, b, *_ in GADGETS}
ITEM = {k: f'{{id:"minecraft:{b}",count:1,components:{{{COMPO[k]}}}}}' for k, b, *_ in GADGETS}
TENU = {k: f"minecraft:{b}[minecraft:custom_data~{{atelier:{k}}}]" for k, b, *_ in GADGETS}

# entités chassées par la lanterne
MONSTRES = ["zombie", "husk", "drowned", "zombie_villager", "skeleton", "stray", "bogged", "spider", "cave_spider", "creeper", "witch",
            "enderman", "slime", "phantom", "silverfish", "pillager", "vindicator", "magma_cube", "zombified_piglin", "piglin_brute",
            "hoglin", "blaze", "ghast", "wither_skeleton", "parched"]
wj(f"data/{NS}/tags/entity_type/atelier_monstres.json", {"values": [{"id": f"minecraft:{m}", "required": False} for m in MONSTRES]})

w(A + "load.mcfunction", [f"scoreboard objectives add c.atl dummy", "scoreboard objectives add c.atx dummy", "scoreboard objectives add c.atz dummy"] +
  [f"scoreboard objectives add c.au{k} minecraft.used:minecraft.{b}" for k, b, *_ in GADGETS])

# ---------------------------------------------------------------- chaque tick : pose, puis objet tenu
TK = [f"execute as @a[scores={{c.au{k}=1..}}] at @s run function {NS}:atelier/pose_{k}" for k, *_ in GADGETS]
TK += [f"execute as @a run function {NS}:atelier/memo",
       f"{S} add #at10 c.g 1", f"execute if score #at10 c.g matches 10.. run function {NS}:atelier/dix"]
w(A + "tick.mcfunction", TK)
MEMO = [f"{S} set @s c.atl 0"]
for k, b, *_ in GADGETS:
    MEMO.append(f"execute if items entity @s weapon.mainhand {TENU[k]} run return run {S} set @s c.atl {k}")
for k, b, *_ in GADGETS:
    # main gauche : seulement si la main droite ne tient pas un bloc du même type (sinon c'est lui qui est posé)
    MEMO.append(f"execute if items entity @s weapon.offhand {TENU[k]} unless items entity @s weapon.mainhand minecraft:{b} run return run {S} set @s c.atl {k}")
w(A + "memo.mcfunction", MEMO)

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
    if k == 2:
        INST += ["forceload add ~ ~"]
    INST += ["particle minecraft:enchant ~ ~0.5 ~ 0.4 0.4 0.4 0.5 30", "playsound minecraft:block.enchantment_table.use master @s ~ ~ ~ 0.8 1.4",
             say(f"{nom} posé. S'il est cassé, il te revient tel quel.", "green")]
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
    f"execute as @e[{ATL},tag=commerce.atl1] at @s run function {NS}:atelier/aspirer with entity @s data",
    f"execute as @e[{ATL},tag=commerce.atl3] at @s as @e[type=#{NS}:atelier_monstres,distance=..24,tag=!commerce.spm] unless data entity @s {{PersistenceRequired:1b}} run function {NS}:atelier/chasser"])
# les objets du chunk viennent se poser sur l'entonnoir (au-dessus, là où il aspire)
w(A + "aspirer.mcfunction", "$tp @e[type=minecraft:item,x=$(x),y=-64,z=$(z),dx=15,dy=448,dz=15,distance=1..] ~ ~0.7 ~")
w(A + "chasser.mcfunction", ["particle minecraft:poof ~ ~1 ~ 0.3 0.5 0.3 0.02 8", "tp @s ~ -400 ~", "kill @s"])

# ---------------------------------------------------------------- chaque seconde : le bloc est-il toujours là ?
w(A + "seconde.mcfunction", [f"execute as @e[{ATL},tag=commerce.atl{k}] at @s unless block ~ ~ ~ minecraft:{b} run function {NS}:atelier/casse_{k}"
                             for k, b, *_ in GADGETS])
for k, b, nom, *_ in GADGETS:
    w(A + f"casse_{k}.mcfunction", [
        f'kill @e[type=minecraft:item,distance=..2,nbt={{Item:{{id:"minecraft:{b}"}}}},nbt=!{{Item:{{components:{{"minecraft:custom_data":{{}}}}}}}},limit=1,sort=nearest]',
        f"summon minecraft:item ~ ~ ~ {{Item:{ITEM[k]},PickupDelay:10s}}"] + (["forceload remove ~ ~"] if k == 2 else []) + [
        "particle minecraft:smoke ~ ~0.5 ~ 0.3 0.3 0.3 0.02 10", "kill @s"])

# ---------------------------------------------------------------- page et achats (8000 à 8099)
ACTS = []
for k, b, nom, col, prix, ecl, desc in GADGETS:
    cout = f"{prix:,}".replace(",", " ") + " Écus" + (f" + {ecl} éclats de boss" if ecl else "")
    ACTS.append(f'{{label:{L(spr(b), T("  " + nom, col, True))},width:300,tooltip:{{text:"{desc}\\nPrix : {cout}"}},'
                f'action:{{type:"run_command",command:"trigger commerce set {8000 + k}"}}}}')
ACTS += [btn(T("Commerce", "white"), 1, 300)]
w(A + "page.mcfunction", SOLDE(f"{NS}:at") + [f"function {NS}:atelier/page_d with storage {NS}:at"])
w(A + "page_d.mcfunction", "$" + dlg(T("Atelier", "gold", True),
    [f'{{type:"minecraft:plain_message",width:310,contents:{L(SOLDE_TXT, T("\\nObjets utiles du serveur. Clique pour acheter, prix au survol. Cassés, ils te reviennent.", "gray"))}}}'],
    ACTS, cols=1))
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
w(A + "entree.mcfunction", ENT)
