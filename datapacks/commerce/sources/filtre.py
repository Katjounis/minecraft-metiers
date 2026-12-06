# -*- coding: utf-8 -*-
# Filtre du « Tout vendre » (06/12/2026) : chaque joueur choisit des objets que « Tout vendre » ne vend jamais.
# Page 7400 (bouton « Mon filtre » de la confirmation) : on prend l'objet en main et on clique « Ajouter l'objet en
# main » (7401) ; un clic sur un objet du filtre le retire (7410 + rang) ; « Vider » (7402).
# Stockage : commerce:f J = [{id: m.id du joueur, l: [{i:"stone"}, ...]}]. Pendant un « Tout vendre », la liste du
# joueur est copiée dans commerce:t F et chaque objet du catalogue est sauté s'il y figure.
# Exécuté par datapack.py (partage w, F, NS, S, ITL, T, L, say, SOLDE, SOLDE_TXT).
FI = F + "filtre/"
MAXF = 48

# noms français pour l'affichage du filtre
_noms = ",".join(f'{it["id"]}:"{it["n"]}"' for it in ITL)
w(FI + "noms.mcfunction", f"data modify storage {NS}:noms N set value {{{_noms}}}")

w(FI + "charger.mcfunction", [
    f"data modify storage {NS}:t F set value []",
    f"execute store result storage {NS}:t fid.id int 1 run {S} get @s m.id",
    f"function {NS}:filtre/charger_m with storage {NS}:t fid"])
w(FI + "charger_m.mcfunction", f"$data modify storage {NS}:t F set from storage {NS}:f J[{{id:$(id)}}].l")
w(FI + "sauver.mcfunction", [
    f"execute store result storage {NS}:t fid.id int 1 run {S} get @s m.id",
    f"function {NS}:filtre/sauver_m with storage {NS}:t fid"])
w(FI + "sauver_m.mcfunction", [
    f"execute unless data storage {NS}:f J run data modify storage {NS}:f J set value []",
    f"$data remove storage {NS}:f J[{{id:$(id)}}]",
    f"$data modify storage {NS}:f J append value {{id:$(id),l:[]}}",
    f"$data modify storage {NS}:f J[{{id:$(id)}}].l set from storage {NS}:t F"])

# ---------------------------------------------------------------- page
w(FI + "page.mcfunction", [
    f"function {NS}:filtre/noms",
    f"function {NS}:filtre/charger",
    f"data modify storage {NS}:t pf set value {{A:[]}}",
    f"data modify storage {NS}:t W set from storage {NS}:t F",
    f"{S} set #fk c.t 7410",
    f"function {NS}:filtre/bouton_boucle",
    f"execute store result score #fn c.t run data get storage {NS}:t F",
    f'data modify storage {NS}:t pf.A append value {{label:{T("+ Ajouter l’objet en main", "green", True)},width:150,tooltip:{{text:"Prends en main l’objet à garder, puis clique ici."}},action:{{type:"run_command",command:"trigger commerce set 7401"}}}}',
    f'data modify storage {NS}:t pf.A append value {{label:{T("Vider le filtre", "red")},width:150,action:{{type:"run_command",command:"trigger commerce set 7402"}}}}',
    f'data modify storage {NS}:t pf.A append value {{label:{T("Tout vendre", "gold")},width:150,action:{{type:"run_command",command:"trigger commerce set 7990"}}}}',
    f'data modify storage {NS}:t pf.A append value {{label:{T("Marché", "white")},width:150,action:{{type:"run_command",command:"trigger commerce set 9"}}}}',
    f"execute store result storage {NS}:t pf.n int 1 run {S} get #fn c.t",
    f"function {NS}:filtre/page_d with storage {NS}:t pf"])
w(FI + "bouton_boucle.mcfunction", [
    f"execute unless data storage {NS}:t W[0] run return 0",
    f"data modify storage {NS}:t fe set value {{}}",
    f"data modify storage {NS}:t fe.i set from storage {NS}:t W[0].i",
    f"data modify storage {NS}:t fe.n set from storage {NS}:t W[0].i",
    f"execute store result storage {NS}:t fe.c int 1 run {S} get #fk c.t",
    f"function {NS}:filtre/bouton_nom with storage {NS}:t fe",
    f"function {NS}:filtre/bouton with storage {NS}:t fe",
    f"{S} add #fk c.t 1", f"data remove storage {NS}:t W[0]", f"function {NS}:filtre/bouton_boucle"])
w(FI + "bouton_nom.mcfunction", f"$execute if data storage {NS}:noms N.$(i) run data modify storage {NS}:t fe.n set from storage {NS}:noms N.$(i)")
w(FI + "bouton.mcfunction",
  f'$data modify storage {NS}:t pf.A append value {{label:{{text:"$(n)",color:"white"}},width:150,tooltip:{{text:"Clique pour le retirer du filtre."}},action:{{type:"run_command",command:"trigger commerce set $(c)"}}}}')
w(FI + "page_d.mcfunction",
  '$dialog show @s {type:"minecraft:multi_action",title:' + T("Mon filtre", "aqua", True) + ',can_close_with_escape:true,pause:false,'
  'body:[{type:"minecraft:plain_message",width:310,contents:' + L(
      T("Ces objets ne sont jamais vendus par Tout vendre ($(n)/" + str(MAXF) + "). ", "white"),
      T("Prends un objet en main et clique sur Ajouter ; clique sur un objet de la liste pour le retirer.", "gray")) + '}],'
  'actions:$(A),columns:2}')

# ---------------------------------------------------------------- actions
w(FI + "entree.mcfunction", [
    f"execute if score #v c.t matches 7400 run return run function {NS}:filtre/page",
    f"execute if score #v c.t matches 7401 run return run function {NS}:filtre/ajouter",
    f"execute if score #v c.t matches 7402 run return run function {NS}:filtre/vider",
    f"execute if score #v c.t matches 7410..{7410 + MAXF - 1} run return run function {NS}:filtre/retirer"])
w(FI + "ajouter.mcfunction", [
    "execute unless data entity @s SelectedItem run return run " + say("Prends en main l’objet à mettre dans le filtre.", "red"),
    f"function {NS}:filtre/charger",
    f"execute store result score #fn c.t run data get storage {NS}:t F",
    f"execute if score #fn c.t matches {MAXF}.. run return run " + say(f"Ton filtre est plein ({MAXF} objets).", "red"),
    f"data modify storage {NS}:t fa set value {{}}",
    f"data modify storage {NS}:t fa.i set string entity @s SelectedItem.id 10",
    f"function {NS}:filtre/ajouter_m with storage {NS}:t fa",
    f"function {NS}:filtre/sauver", f"function {NS}:filtre/page"])
w(FI + "ajouter_m.mcfunction", [
    f'$execute if data storage {NS}:t F[{{i:"$(i)"}}] run return run ' + say("Cet objet est déjà dans ton filtre.", "yellow"),
    f'$data modify storage {NS}:t F append value {{i:"$(i)"}}',
    "playsound minecraft:ui.button.click master @s ~ ~ ~ 0.6 1.4"])
w(FI + "vider.mcfunction", [f"data modify storage {NS}:t F set value []", f"function {NS}:filtre/sauver",
                            say("Filtre vidé : Tout vendre vend de nouveau tout ce que le marché rachète.", "yellow"),
                            f"function {NS}:filtre/page"])
w(FI + "retirer.mcfunction", [
    f"function {NS}:filtre/charger",
    "scoreboard players operation #k c.t = #v c.t", "scoreboard players remove #k c.t 7410",
    f"execute store result storage {NS}:t fr.k int 1 run {S} get #k c.t",
    f"function {NS}:filtre/retirer_m with storage {NS}:t fr",
    f"function {NS}:filtre/sauver", f"function {NS}:filtre/page"])
w(FI + "retirer_m.mcfunction", f"$data remove storage {NS}:t F[$(k)]")
