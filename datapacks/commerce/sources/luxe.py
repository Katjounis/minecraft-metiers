# -*- coding: utf-8 -*-
# Grosses dépenses (11/12/2026), exécuté par atelier.py. Triggers 8200..8299.
#   Forge d'enchantements (8200 page, 8201.. un enchantement) : monte un enchantement de l'objet en main AU-DELÀ du
#     maximum du jeu, un niveau par clic. Il faut d'abord l'avoir au maximum normal (table, enclume). Prix qui double à
#     chaque niveau : base x 2^(niveau visé - max normal - 1).
#   Invocations (8250 page, 8251.. un boss) : réveille tout de suite un boss du pack Boss, avec ses récompenses habituelles.
#     On ne paie que si le boss peut vraiment sortir (aucun événement en cours).
LX = F + "luxe/"
def ptxt(n):
    return f"{n:,}".replace(",", " ")
ENCH = [  # (id, nom, max normal, plafond, prix de base)
    ("sharpness", "Tranchant", 5, 10, 500000), ("smite", "Châtiment", 5, 10, 300000), ("efficiency", "Efficacité", 5, 10, 400000),
    ("unbreaking", "Solidité", 3, 10, 300000), ("fortune", "Fortune", 3, 6, 1000000), ("looting", "Butin", 3, 6, 1000000),
    ("protection", "Protection", 4, 8, 600000), ("feather_falling", "Chute amortie", 4, 8, 200000), ("power", "Puissance", 5, 10, 500000),
    ("sweeping_edge", "Affilage", 3, 6, 300000)]
ROM = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
ACT = []
for k, (eid, nom, vmax, cap, base) in enumerate(ENCH, 1):
    prix = {L: base * 2 ** (L - vmax - 1) for L in range(vmax + 1, cap + 1)}
    tip = f"{nom} {ROM[vmax + 1]} : {ptxt(prix[vmax + 1])} Écus, puis le prix double à chaque niveau, jusqu’à {ROM[cap]} ({ptxt(prix[cap])} Écus). Il faut d’abord {nom} {ROM[vmax]} sur l’objet en main."
    ACT.append(btn(L(T(nom + " +1", "light_purple", True), T(f"  {ROM[vmax + 1]} à {ROM[cap]}", "gray")), 8200 + k, 150, tip))
    E = [f'execute store result score #lv c.t run data get entity @s SelectedItem.components."minecraft:enchantments"."minecraft:{eid}"',
         f'execute if score #lv c.t matches 0 store result score #lv c.t run data get entity @s SelectedItem.components."minecraft:enchantments".levels."minecraft:{eid}"',
         "execute if score #lv c.t matches 0 run return run " + say(f"L’objet en main n’a pas {nom}.", "red"),
         f"execute if score #lv c.t matches ..{vmax - 1} run return run " + say(f"Monte d’abord {nom} à {ROM[vmax]} (table d’enchantement, enclume).", "red"),
         f"execute if score #lv c.t matches {cap}.. run return run " + say(f"{nom} est déjà au maximum de la forge ({ROM[cap]}).", "yellow")]
    E += [f"execute if score #lv c.t matches {L - 1} run scoreboard players set #px c.t {p}" for L, p in prix.items()]
    E += [f"execute if score #lv c.t matches {L - 1} unless score @s c.ecus matches {p}.. run return run " + say(f"{nom} {ROM[L]} coûte {ptxt(p)} Écus.", "red")
          for L, p in prix.items()]
    E += ["scoreboard players operation @s c.ecus -= #px c.t", "scoreboard players operation @s c.ta += #px c.t",
          f'item modify entity @s weapon.mainhand {{function:"minecraft:set_enchantments",type:"minecraft:set_enchantments",enchantments:{{"minecraft:{eid}":1}},add:true}}',
          "playsound minecraft:block.anvil.use master @s ~ ~ ~ 0.8 1.2", "playsound minecraft:block.enchantment_table.use master @s ~ ~ ~ 1 1",
          "particle minecraft:enchant ~ ~1.2 ~ 0.4 0.6 0.4 1 60"]
    E += [f"execute if score #lv c.t matches {L - 1} run " + say(f"Forgé : {nom} {ROM[L]} ({ptxt(p)} Écus).", "light_purple") for L, p in prix.items()]
    E += [f"function {NS}:luxe/forge"]
    w(LX + f"e_{k}.mcfunction", E)
ACT += ['{label:' + T("Forge (Métiers)", "white") + ',width:150,action:{type:"run_command",command:"trigger metiers set 400"}}', btn(T("Invocations", "red"), 8250, 150)]
w(LX + "forge.mcfunction", SOLDE(f"{NS}:lx") + [f"function {NS}:luxe/forge_d with storage {NS}:lx"])
w(LX + "forge_d.mcfunction", "$" + dlg(T("Forge d’enchantements", "light_purple", True),
    [f'{{type:"minecraft:plain_message",width:310,contents:{L(SOLDE_TXT, T("\\\\nPrends l’objet en main, puis clique : +1 niveau au-delà du maximum du jeu. Il faut déjà avoir le maximum normal (table, enclume). Prix au survol, il double à chaque niveau.", "gray"))}}}'],
    ACT, cols=2))

# ---------------------------------------------------------------- invocations
ARENE = [("grimoire", "Le Grimoire Vivant", "light_purple", 3000000), ("corbeau", "Le Corbeau-Épouvantail", "dark_red", 3000000)]
SAUV = [("forge", "La Forge Colossale", "gold"), ("glace", "La Reine des Glaces", "aqua"), ("kraken", "Le Kraken des Abysses", "dark_aqua"),
        ("horloger", "L’Horloger fou", "yellow"), ("jungle", "Le Golem de la Jungle", "green"), ("pharaon", "Le Pharaon maudit", "gold"),
        ("dragon", "Le Dragon de cuivre", "red"), ("arbre", "L’Arbre-Mère corrompu", "dark_green")]
SAUV_PRIX = 1500000
IA = []
for k, (bid, nom, col, prix) in enumerate(ARENE, 1):
    IA.append(btn(L(T(nom, col, True), T(f"  {prix // 1000000} M", "gray")), 8250 + k, 150,
                  f"Réveille {nom} tout de suite : tout le serveur est prévenu et peut rejoindre l’arène. Prix : {ptxt(prix)} Écus."))
    w(LX + f"i_{k}.mcfunction", [
        f"execute unless score @s c.ecus matches {prix}.. run return run " + say(f"Il te faut {ptxt(prix)} Écus.", "red"),
        "execute unless score #etat bs.ev matches 0 run return run " + say("Un événement de boss est déjà en cours, réessaie après.", "red"),
        f"scoreboard players remove @s c.ecus {prix}", f"scoreboard players add @s c.ta {prix}",
        f"function boss:forcer_{bid}",
        "tellraw @a " + L(PREFIX, '{selector:"@s",color:"white"}', T(f" a payé pour réveiller {nom} !", col))])
for k, (sid, nom, col) in enumerate(SAUV, 11):
    IA.append(btn(L(T(nom, col, True), T(f"  {SAUV_PRIX / 1000000:.1f} M".replace(".", ","), "gray")), 8250 + k, 150,
                  f"Fait apparaître {nom} près de toi, avec ses récompenses habituelles. Prix : {ptxt(SAUV_PRIX)} Écus."))
    w(LX + f"i_{k}.mcfunction", [
        f"execute unless score @s c.ecus matches {SAUV_PRIX}.. run return run " + say(f"Il te faut {ptxt(SAUV_PRIX)} Écus.", "red"),
        "execute if score #id bs.w matches 1.. run return run " + say("Un boss sauvage est déjà en vie, finis-le d’abord.", "red"),
        f'execute store success score #ok c.t at @s run function boss:sauvage {{id:"{sid}"}}',
        "execute if score #ok c.t matches 0 run return run " + say("Pas de place pour le faire apparaître ici, essaie ailleurs.", "red"),
        f"scoreboard players remove @s c.ecus {SAUV_PRIX}", f"scoreboard players add @s c.ta {SAUV_PRIX}"])
IA += [btn(T("Retour", "white"), 23, 150), btn(T("Forge d’enchantements", "light_purple"), 8200, 150)]
w(LX + "invoc.mcfunction", SOLDE(f"{NS}:lx") + [f"function {NS}:luxe/invoc_d with storage {NS}:lx"])
w(LX + "invoc_d.mcfunction", "$" + dlg(T("Invocations", "red", True),
    [f'{{type:"minecraft:plain_message",width:310,contents:{L(SOLDE_TXT, T("\\\\nRéveille un boss quand tu veux, avec ses récompenses habituelles. Arènes : tout le serveur est prévenu. Sauvages : il apparaît près de toi. Tu ne paies que s’il sort vraiment.", "gray"))}}}'],
    IA, cols=2))
w(LX + "entree.mcfunction", [f"execute if score #v c.t matches 8200 run return run function {NS}:luxe/forge",
                             f"execute if score #v c.t matches 8250 run return run function {NS}:luxe/invoc"] +
  [f"execute if score #v c.t matches {8200 + k} run return run function {NS}:luxe/e_{k}" for k in range(1, len(ENCH) + 1)] +
  [f"execute if score #v c.t matches {8250 + k} run return run function {NS}:luxe/i_{k}" for k in list(range(1, len(ARENE) + 1)) + list(range(11, 11 + len(SAUV)))])
