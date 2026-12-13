# -*- coding: utf-8 -*-
# Coffre [SELL] (06/12/2026) : un panneau « [SELL] » posé sur un coffre, un coffre piégé ou un tonneau le protège
# comme un coffre [Privé] (prive.py), et tout ce qui y entre (à la main ou par un entonnoir) est vendu au marché
# chaque seconde, au prix du jour moins 10 % de commission (bonus de métier compris, comme une vente à la main).
# 09/12/2026 : vend aussi quand le propriétaire est déconnecté (il faut juste qu'un joueur soit là pour que le monde tourne). Les objets renommés, enchantés
# ou spéciaux (composants), et ceux que le marché ne rachète pas, restent dans le coffre.
# Exécuté par datapack.py (partage w, F, NS, S, ITL, GARDES, T, L, say).
V = F + "vc/"
PAR_SECONDE = 54         # piles vendues à chaque passage (13/12/2026 : tout le coffre, 5 passages par seconde)

w(V + "seconde.mcfunction", [f"execute as @e[type=minecraft:marker,tag=commerce.sell] at @s run function {NS}:vc/coffre"])
w(V + "passe.mcfunction", ["scoreboard players set #vct c.g 0", f"function {NS}:vc/seconde"])
# 09/12/2026 : vente même quand le propriétaire est déconnecté. La vente se fait au nom du marqueur (il prend une copie des
# niveaux de métier du propriétaire pour le bonus), puis les Écus passent sur le compte du propriétaire par son nom
# (registre commerce:j), ce qui marche aussi hors ligne.
COPIE = [f"m.{j}_lvl" for j in "bfmcpenxtk"] + ["m.syn", "m.tmb", "c.gn"]
PAIE = ["c.ecus", "c.tv", "c.cts"]      # c.a_com (journal) suit c.ecus tout seul
w(V + "coffre.mcfunction", [
    f"{S} operation #o c.t = @s c.own",
    f"data modify storage {NS}:t vo set value {{}}",
    f"execute store result storage {NS}:t vo.id int 1 run {S} get @s c.own",
    f"function {NS}:vc/nom with storage {NS}:t vo",
    f"execute unless data storage {NS}:t vo.n run return 0",
    f"execute as @a if score @s m.id = #o c.t run tag @s add commerce.sellj",
    f"data modify storage {NS}:t SW set value []",
    f"data modify storage {NS}:t SW set from block ~ ~ ~ Items",
    f"execute unless data storage {NS}:t SW[0] run return run tag @a remove commerce.sellj",
    f"{S} set #sn c.t 0", f"{S} set #ssum c.t 0",
    f"function {NS}:vc/copier with storage {NS}:t vo",
    f"function {NS}:vc/boucle",
    # 11/12/2026 : propriétaire déconnecté -> il ne touche que 10 % de la vente (sinon les fermes tournent en continu sans lui)
    f"execute unless entity @a[tag=commerce.sellj] run function {NS}:vc/dixieme",
    f"function {NS}:vc/payer with storage {NS}:t vo",
    f"execute if score #ssum c.t matches 1.. as @a[tag=commerce.sellj,limit=1] run function {NS}:vc/annonce",
    "tag @a remove commerce.sellj"])
w(V + "dixieme.mcfunction", [
    f"{S} operation #dx c.t = @s c.ecus", f"{S} operation #dx c.t *= #100 c.g", f"{S} operation #dx c.t += @s c.cts",
    f"{S} operation #dx c.t /= #10 c.g",
    f"{S} operation @s c.ecus = #dx c.t", f"{S} operation @s c.ecus /= #100 c.g",
    f"{S} operation @s c.cts = #dx c.t", f"{S} operation @s c.cts %= #100 c.g",
    f"{S} operation @s c.tv /= #10 c.g"])
w(V + "nom.mcfunction", f"$data modify storage {NS}:t vo.n set from storage {NS}:j l[{{id:$(id)}}].nom")
w(V + "copier.mcfunction", [f"{S} set @s {o} 0" for o in COPIE] + [f"${S} operation @s {o} = $(n) {o}" for o in COPIE] +
  [f"{S} set @s {o} 0" for o in PAIE])
w(V + "payer.mcfunction", [f"${S} add $(n) {o} 0" for o in PAIE] + [f"${S} operation $(n) {o} += @s {o}" for o in PAIE] + [
    f"$execute if score $(n) c.cts matches 100.. run {S} add $(n) c.ecus 1",
    f"$execute if score $(n) c.cts matches 100.. run {S} remove $(n) c.cts 100"] + [f"{S} set @s {o} 0" for o in PAIE + ["c.a_com"]])
w(V + "boucle.mcfunction", [
    f"execute unless data storage {NS}:t SW[0] run return 0",
    f"execute if score #sn c.t matches {PAR_SECONDE}.. run return 0",
    f"execute unless data storage {NS}:t SW[0].components run function {NS}:vc/un",
    f"data remove storage {NS}:t SW[0]",
    f"function {NS}:vc/boucle"])
w(V + "un.mcfunction", [
    f"data modify storage {NS}:t sv set value {{}}",
    f"data modify storage {NS}:t sv.id set string storage {NS}:t SW[0].id 10",
    f"data modify storage {NS}:t sv.s set from storage {NS}:t SW[0].Slot",
    f"data modify storage {NS}:t sv.q set from storage {NS}:t SW[0].count",
    f"function {NS}:vc/un_m with storage {NS}:t sv"])
# un objet hors catalogue n'a pas de fonction vc/i/<id> : la macro échoue et l'objet reste dans le coffre
w(V + "un_m.mcfunction", ["$scoreboard players set #q c.t $(q)", f"$function {NS}:vc/i/$(id)"])
for it in ITL:
    if it["id"] in GARDES:
        continue
    w(V + f"i/{it['id']}.mcfunction", [f"{S} set #i c.t {it['i']}", f"function {NS}:vc/vendre"])
w(V + "vendre.mcfunction", [
    f"function {NS}:item/charger",
    "scoreboard players operation #d c.t = #q c.t", "scoreboard players operation #d c.t *= #1000 c.g",
    "scoreboard players operation #d c.t /= #V c.t", "scoreboard players set #d c.t 0",   # 08/12/2026 : vente illimitée
    f"function {NS}:prix/mid", f"function {NS}:prix/bonus", f"function {NS}:prix/vente",
    "scoreboard players operation #tot c.t = #u c.t", "scoreboard players operation #tot c.t *= #q c.t",
    # commission de 10 %
    f"{S} set #9 c.t 9", "scoreboard players operation #tot c.t *= #9 c.t", "scoreboard players operation #tot c.t /= #10 c.g",
    f"function {NS}:vc/vider with storage {NS}:t sv",
    "scoreboard players operation #p c.t += #d c.t",
    "execute if score #p c.t matches 501.. run scoreboard players set #p c.t 500",
    "scoreboard players operation #vs c.t += #q c.t",
    f"function {NS}:item/sauver", f"function {NS}:op/crediter", f"function {NS}:stat/vente with storage {NS}:t it",
    "scoreboard players operation #ssum c.t += #tot c.t", f"{S} add #sn c.t 1"])
w(V + "vider.mcfunction", "$item replace block ~ ~ ~ container.$(s) with minecraft:air")
# 08/12/2026 : on cumule les ventes (en centimes, c.sacc) et on n'affiche qu'à partir de 100 Écus, puis on repart de zéro
w(V + "annonce.mcfunction", [
    "scoreboard players operation @s c.sacc += #ssum c.t",
    "execute if score @s c.sacc matches ..9999 run return 0",
    "scoreboard players operation #ssum c.t = @s c.sacc", "scoreboard players set @s c.sacc 0",
    "scoreboard players operation #ssum c.t /= #100 c.g",
    f'title @s actionbar {L(T("[SELL] ", "gold", True), T("+", "yellow", True), "{score:{name:\"#ssum\",objective:\"c.t\"},color:\"yellow\",bold:true}", T(" Écus vendus", "gold"))}',
    "playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 0.4 1.6"])

# panneau [SELL] : reconnu par prive/panneau (#pv = 4), puis toutes les moitiés du coffre passent en vente
w(F + "prive/sell.mcfunction", [
    "execute as @e[type=minecraft:marker,tag=commerce.prive_c] if score @s c.grp = #gid c.g run tag @s add commerce.sell",
    say("Coffre [SELL] : tout ce qui y entre est vendu au marché en continu, 5 fois par seconde (prix du jour moins 10 %). Quand tu es déconnecté, tu n’en touches que 10 %. Toi seul peux l’ouvrir. Casse le panneau pour l’arrêter.", "green")])
