# -*- coding: utf-8 -*-
# Carrière (07/12/2026), objet de l'Atelier n° 4 (pose, casse et limite de 4 par joueur depuis le 11/12/2026 : atelier.py).
# Elle creuse sa zone couche par couche, depuis le point le plus haut repéré (13/12/2026) jusqu'au fond du monde, et range
# ce que donnerait une pioche (sans Toucher de soie ni Fortune) dans le coffre ou le tonneau posé sur elle.
#   - 4 blocs par seconde, 8 au niveau 2, 16 au niveau 3 (amélioration achetée par le joueur, gardée s'il la déplace).
#   - Filtre comme l'entonnoir (data.m, data.f du marqueur) : ce qui n'est pas gardé est détruit.
#   - Jamais touchés : bedrock et blocs incassables, blocs avec un contenu (coffres, fours, spawners...), blocs portant
#     un marqueur (objets de l'Atelier, coffres [Privé]). L'eau et la lave (et celles des 6 cases autour, même hors du chunk) sont bouchées à la pierre.
#   - Coffre absent ou plein (dernière case occupée) : elle attend.
#   - Cassée puis reposée dans le même chunk, elle reprend où elle en était (stockage commerce:q c).
#   - Elle ne tourne que si son chunk est chargé (joueur à côté, ou Chargeur de chunk).
#   - 13/12/2026 : zone sur mesure, sans limite de taille. Le joueur pose deux Cibles (bloc « target ») aux deux coins
#     opposés de la zone : chaque Cible posée est notée sur lui (les deux dernières comptent, où qu'elles soient). La
#     Carrière qu'il pose ensuite creuse le rectangle entre les deux (bornes comprises), puis les Cibles notées sont oubliées.
#     Sans Cibles notées, elle creuse son chunk. Un chunk de la zone pas chargé : elle le charge elle-même (un seul à la fois),
#     il suffit donc que la Carrière elle-même soit chargée (joueur à côté ou Chargeur de chunk). Une seule par joueur.
# Exécuté par atelier.py (partage w, wj, F, NS, S, A, ATL, say, GIVE).
Q = F + "carriere/"
NQ = f"{NS}:carriere/"
# 13/12/2026 : niveaux 4 à 10 (jusqu'à 2 048 blocs par seconde) pour les grandes zones ; elle tourne 4 fois par seconde
PRIX_NIV = {2: (60000, 0), 3: (180000, 10), 4: (500000, 20), 5: (1500000, 30), 6: (4000000, 50), 7: (10000000, 80),
            8: (25000000, 120), 9: (60000000, 200), 10: (150000000, 300)}
VITESSE = {1: 4, 2: 8, 3: 16, 4: 32, 5: 64, 6: 128, 7: 256, 8: 512, 9: 1024, 10: 2048}
NMAX = max(VITESSE)
def _fmtq(n):
    return f"{n:,}".replace(",", " ")
BORNE = "minecraft:target"

wj(f"data/{NS}/tags/block/carriere_coffres.json", {"values": ["minecraft:chest", "minecraft:trapped_chest", "minecraft:barrel"]})
wj(f"data/{NS}/tags/block/carriere_vide.json", {"values": ["minecraft:air", "minecraft:cave_air", "minecraft:void_air"]})
wj(f"data/{NS}/tags/block/carriere_fluides.json", {"values": ["minecraft:water", "minecraft:lava", "minecraft:bubble_column",
    "minecraft:seagrass", "minecraft:tall_seagrass", "minecraft:kelp", "minecraft:kelp_plant"]})
# 11/12/2026 : blocs naturels qui peuvent contenir de l'eau (elle s'en échappe dans le trou) : bouchés s'ils sont mouillés
wj(f"data/{NS}/tags/block/carriere_mouilles.json", {"values": [
    "minecraft:glow_lichen", "minecraft:pointed_dripstone", "minecraft:small_amethyst_bud", "minecraft:medium_amethyst_bud",
    "minecraft:large_amethyst_bud", "minecraft:amethyst_cluster", "minecraft:sculk_vein", "minecraft:hanging_roots",
    "minecraft:big_dripleaf", "minecraft:big_dripleaf_stem", "minecraft:small_dripleaf", "minecraft:mangrove_roots", "minecraft:sea_pickle"]})
wj(f"data/{NS}/tags/block/carriere_jamais.json", {"values": [
    "minecraft:bedrock", "minecraft:barrier", "minecraft:light", "minecraft:structure_void", "minecraft:reinforced_deepslate",
    "minecraft:end_portal_frame", "minecraft:end_portal", "minecraft:end_gateway", "minecraft:nether_portal", "minecraft:obsidian",
    "minecraft:crying_obsidian", "minecraft:respawn_anchor", "minecraft:budding_amethyst", "minecraft:dragon_egg",
    "minecraft:moving_piston", "minecraft:piston_head", "minecraft:fire", "minecraft:soul_fire", "#minecraft:portals"]})

add_obj = ["scoreboard objectives add c.qy dummy", "scoreboard objectives add c.qi dummy", "scoreboard objectives add c.qfin dummy",
           "scoreboard objectives add c.qlv dummy", "scoreboard objectives add c.qmsg dummy",
           "scoreboard objectives add c.ql dummy", "scoreboard objectives add c.qn dummy", "scoreboard objectives add c.qfl dummy",
           "scoreboard objectives add c.qph dummy", "scoreboard objectives add c.qatt dummy"] + [
           f"scoreboard objectives add c.{o} dummy" for o in ("qk", "qen", "qac", "qlx", "qlz", "qa0", "qa1", "qb0", "qb1", "qx1", "qx2", "qz1", "qz2")] + [ "scoreboard objectives add c.qrc dummy", "scoreboard objectives add c.qcx dummy",
           "scoreboard objectives add c.qcz dummy", "scoreboard objectives add c.qcl dummy", "scoreboard objectives add c.qcn dummy",
           "scoreboard objectives add c.cib minecraft.used:minecraft.target", "scoreboard objectives add c.cbn dummy"] + [
           f"scoreboard objectives add c.cb{n}{a} dummy" for n in (1, 2) for a in "xyz"] + ["scoreboard objectives add c.qyb dummy", "scoreboard objectives add c.qyh dummy"]
w(Q + "load.mcfunction", add_obj)

# ---------------------------------------------------------------- pose (exécuté comme le marqueur, à sa position)
w(Q + "installer.mcfunction", [
    "execute store result score #y c.t run data get entity @s Pos[1]",
    "execute store result entity @s data.px int 1 run data get entity @s Pos[0]",
    "execute store result entity @s data.py int 1 run scoreboard players get #y c.t",
    "execute store result entity @s data.pz int 1 run data get entity @s Pos[2]",
    f"{S} add #y c.t 1", "execute store result entity @s data.cy int 1 run scoreboard players get #y c.t",
    f"{S} remove #y c.t 2", "scoreboard players operation @s c.qy = #y c.t",
    f"{S} set @s c.qi 0", f"{S} set @s c.qfin 0", f"{S} set @s c.qlv 1",
    "data modify entity @s data.m set value 0", "data modify entity @s data.f set value []",
    f"{S} set @s c.ql 16", f"{S} set @s c.qn 256",
    f"{S} set @s c.qyb -64", f"{S} set @s c.qyh 320",
    f"function {NQ}bornes",
    # 13/12/2026 : repérage d'abord (point le plus haut de la zone), puis couche par couche depuis le haut
    f"{S} set @s c.qph 0", f"{S} set @s c.qrc 0", f"{S} set @s c.qy -65", f"{S} set @s c.qk 0", f"{S} set @s c.qen 1", f"{S} set @s c.qac 0",
    "data modify entity @s data.h set value []", f"function {NQ}zone_chunks",
    f"function {NQ}reprendre with entity @s data",
    f"execute if score #nb c.t matches 2 run function {NQ}dire_zone with storage {NS}:t qz",
    f"execute unless score #nb c.t matches 2.. run " + say("Carrière posée. Mets un coffre ou un tonneau dessus : elle creuse son chunk en dessous. Pour choisir une autre zone (de la taille que tu veux) : pose deux Cibles aux coins opposés, puis casse et repose la Carrière.", "light_purple", "@p")])
# ---------------------------------------------------------------- Cibles : notées à la pose, lues par la Carrière
w(Q + "tick.mcfunction", [f"execute as @a[scores={{c.cib=1..}}] at @s run function {NQ}cible_posee",
                          f"{S} add #qtk c.g 1", f"execute if score #qtk c.g matches 5.. run {S} set #qtk c.g 0",
                          f"execute as @e[{ATL},tag=commerce.atl4] at @s run function {NQ}une_info"])
# 13/12/2026 : panneau d'état au-dessus de la Carrière (mis à jour 4 fois par seconde)
w(Q + "une_info.mcfunction", [f"{S} set @s c.qatt 0", f"function {NQ}une", f"execute if score #qtk c.g matches 0 run function {NQ}info"])
w(Q + "info.mcfunction", [
    "execute unless entity @e[type=minecraft:text_display,tag=commerce.qinfo,distance=..2.5] run summon minecraft:text_display ~ ~2.25 ~ "
    "{Tags:[\"commerce.qinfo\"],billboard:\"center\",background:1342177280,see_through:0b,shadow:1b,line_width:220,"
    "transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.6f,0.6f,0.6f]},text:{text:\"Carrière\"}}",
    f"execute store result storage {NS}:t qi.y int 1 run {S} get @s c.qy",
    f"{S} operation #p c.t = @s c.qk", f"{S} set #k100 c.t 100", f"{S} operation #p c.t *= #k100 c.t", f"{S} operation #p c.t /= @s c.qcn",
    f"execute store result storage {NS}:t qi.p int 1 run {S} get #p c.t",
    f"execute store result storage {NS}:t qi.rc int 1 run {S} get @s c.qrc",
    f"execute store result storage {NS}:t qi.cn int 1 run {S} get @s c.qcn",
    f"execute store result storage {NS}:t qi.lx int 1 run {S} get @s c.ql",
    f"{S} operation #lz c.t = @s c.qn", f"{S} operation #lz c.t /= @s c.ql",
    f"execute store result storage {NS}:t qi.lz int 1 run {S} get #lz c.t",
    f"execute store result storage {NS}:t qi.lv int 1 run {S} get @s c.qlv",
    f'data modify storage {NS}:t qi.v set value "4"'] +
    [f'execute if score @s c.qlv matches {n} run data modify storage {NS}:t qi.v set value "{_fmtq(v)}"' for n, v in VITESSE.items()] + [
    f'data modify storage {NS}:t qi.att set value ""',
    f"execute if score @s c.qatt matches 1 run data modify storage {NS}:t qi.att set from entity @s data.att",
    f"execute if score @s c.qfin matches 1 run return run function {NQ}info_fin",
    f"execute if score @s c.qatt matches 1 run return run function {NQ}info_att with storage {NS}:t qi",
    f"execute if score @s c.qph matches 0 run return run function {NQ}info_rep with storage {NS}:t qi",
    f"function {NQ}info_m with storage {NS}:t qi"])
_TD = "data merge entity @e[type=minecraft:text_display,tag=commerce.qinfo,distance=..2.5,limit=1] {text:"
w(Q + "info_m.mcfunction", "$" + _TD + '[{text:"Carrière",color:"light_purple",bold:true},{text:"  niveau $(lv) · $(v) blocs/s\\n",color:"gray"},'
                                      '{text:"Couche $(y)",color:"gold",bold:true},{text:"   $(p) % de la couche\\n",color:"white"},'
                                      '{text:"zone $(lx) x $(lz) · de haut en bas",color:"gray"}]}')
w(Q + "info_rep.mcfunction", "$" + _TD + '[{text:"Carrière",color:"light_purple",bold:true},{text:"  repérage du point le plus haut\\n",color:"gray"},'
                                        '{text:"chunk $(rc) / $(cn)",color:"gold",bold:true},{text:"   zone $(lx) x $(lz)",color:"gray"}]}')
w(Q + "info_att.mcfunction", "$" + _TD + '[{text:"Carrière",color:"light_purple",bold:true},{text:"  en pause (couche $(y))\\n",color:"gray"},'
                                        '{text:"$(att)",color:"red"}]}')
w(Q + "info_old.mcfunction", "$" + _TD + '[{text:"Carrière (ancienne méthode)",color:"light_purple",bold:true},{text:"  couche $(y)\\n",color:"gray"},'
                                        '{text:"Elle creuse sous elle. Casse-la et repose-la pour qu’elle parte du haut.",color:"red"}]}')
w(Q + "info_fin.mcfunction", _TD + '[{text:"Carrière",color:"light_purple",bold:true},{text:"\\nZone entièrement creusée.",color:"green"}]}')
w(Q + "cible_posee.mcfunction", [f"{S} set @s c.cib 0", f"{S} set #ray c.t 0", f"execute anchored eyes positioned ^ ^ ^ run function {NQ}cible_rayon"])
w(Q + "cible_rayon.mcfunction", [
    f"execute if block ~ ~ ~ {BORNE} align xyz run return run function {NQ}cible_noter",
    f"{S} add #ray c.t 1",
    f"execute if score #ray c.t matches ..70 positioned ^ ^ ^0.1 run function {NQ}cible_rayon"])
w(Q + "cible_noter.mcfunction", [
    'summon minecraft:marker ~ ~ ~ {Tags:["commerce.cibt"]}',
    "execute store result score #nx c.t run data get entity @e[type=minecraft:marker,tag=commerce.cibt,limit=1] Pos[0]",
    "execute store result score #nz c.t run data get entity @e[type=minecraft:marker,tag=commerce.cibt,limit=1] Pos[2]",
    "execute store result score #ny c.t run data get entity @e[type=minecraft:marker,tag=commerce.cibt,limit=1] Pos[1]",
    "kill @e[type=minecraft:marker,tag=commerce.cibt]",
    # même case que la dernière : rien
    "execute if score @s c.cbn matches 1.. if score #nx c.t = @s c.cb1x if score #nz c.t = @s c.cb1z run return 0",
    f"{S} operation @s c.cb2x = @s c.cb1x", f"{S} operation @s c.cb2z = @s c.cb1z", f"{S} operation @s c.cb2y = @s c.cb1y",
    f"{S} operation @s c.cb1x = #nx c.t", f"{S} operation @s c.cb1z = #nz c.t", f"{S} operation @s c.cb1y = #ny c.t",
    f"execute unless score @s c.cbn matches 2.. run {S} add @s c.cbn 1",
    "particle minecraft:happy_villager ~0.5 ~1.2 ~0.5 0.2 0.3 0.2 0 12", "playsound minecraft:block.note_block.bell master @s ~ ~ ~ 0.6 1.5",
    "execute if score @s c.cbn matches 1 run " + say("Cible n° 1 notée pour ta Carrière. Pose la seconde au coin opposé de la zone à creuser : la plus haute des deux fixe la première couche, la plus basse la dernière.", "light_purple"),
    f"execute if score @s c.cbn matches 2 run function {NQ}cible_zone"])
w(Q + "cible_zone.mcfunction", [
    f"{S} set #m1 c.t -1",
    f"{S} operation #lx c.t = @s c.cb1x", f"{S} operation #lx c.t -= @s c.cb2x",
    "execute if score #lx c.t matches ..-1 run scoreboard players operation #lx c.t *= #m1 c.t",
    f"{S} add #lx c.t 1",
    f"{S} operation #lz c.t = @s c.cb1z", f"{S} operation #lz c.t -= @s c.cb2z",
    "execute if score #lz c.t matches ..-1 run scoreboard players operation #lz c.t *= #m1 c.t",
    f"{S} add #lz c.t 1",
    "execute store result storage commerce:t qz.lx int 1 run scoreboard players get #lx c.t",
    "execute store result storage commerce:t qz.lz int 1 run scoreboard players get #lz c.t",
    f"function {NQ}cible_zone_m with storage {NS}:t qz"])
w(Q + "cible_zone_m.mcfunction", "$" + say("Zone notée : $(lx) x $(lz) blocs entre tes deux dernières Cibles. Pose maintenant ta Carrière (n’importe où) : elle creusera cette zone.", "light_purple"))
# à la pose de la Carrière (comme le marqueur) : zone du propriétaire s'il a deux Cibles notées
w(Q + "bornes.mcfunction", [
    f"{S} set #nb c.t 0", f"{S} operation #o c.t = @s c.own",
    f"execute as @a if score @s m.id = #o c.t if score @s c.cbn matches 2.. run function {NQ}bornes_lire",
    "execute unless score #nb c.t matches 2 run return 0",
    f"{S} operation #x1 c.t = #b1x c.t", f"{S} operation #x1 c.t < #b2x c.t",
    f"{S} operation #x2 c.t = #b1x c.t", f"{S} operation #x2 c.t > #b2x c.t",
    f"{S} operation #z1 c.t = #b1z c.t", f"{S} operation #z1 c.t < #b2z c.t",
    f"{S} operation #z2 c.t = #b1z c.t", f"{S} operation #z2 c.t > #b2z c.t",
    f"{S} operation #lx c.t = #x2 c.t", f"{S} operation #lx c.t -= #x1 c.t", f"{S} add #lx c.t 1",
    f"{S} operation #lz c.t = #z2 c.t", f"{S} operation #lz c.t -= #z1 c.t", f"{S} add #lz c.t 1",
    "execute store result entity @s data.x int 1 run scoreboard players get #x1 c.t",
    "execute store result entity @s data.z int 1 run scoreboard players get #z1 c.t",
    f"{S} operation @s c.ql = #lx c.t",
    f"{S} operation @s c.qn = #lx c.t", f"{S} operation @s c.qn *= #lz c.t",
    "execute store result storage commerce:t qz.lx int 1 run scoreboard players get #lx c.t",
    "execute store result storage commerce:t qz.lz int 1 run scoreboard players get #lz c.t",
    f"{S} operation @s c.qyb = #yb c.t", f"{S} operation @s c.qyh = #yh c.t",
    "execute store result storage commerce:t qz.yh int 1 run scoreboard players get #yh c.t",
    "execute store result storage commerce:t qz.yb int 1 run scoreboard players get #yb c.t"])
w(Q + "bornes_lire.mcfunction", [
    f"{S} operation #b1x c.t = @s c.cb1x", f"{S} operation #b1z c.t = @s c.cb1z",
    f"{S} operation #b2x c.t = @s c.cb2x", f"{S} operation #b2z c.t = @s c.cb2z",
    # 13/12/2026 : la Cible la plus basse fixe la dernière couche creusée (elle comprise)
    f"{S} operation #yb c.t = @s c.cb1y", f"{S} operation #yb c.t < @s c.cb2y",
    # et la plus haute, la première couche creusée (pour creuser sous terre sans toucher à la surface)
    f"{S} operation #yh c.t = @s c.cb1y", f"{S} operation #yh c.t > @s c.cb2y",
    f"{S} set #nb c.t 2", f"{S} set @s c.cbn 0"])
w(Q + "dire_zone.mcfunction", "$" + say("Carrière posée : elle creuse la zone de $(lx) x $(lz) blocs entre tes deux Cibles, de la couche $(yh) à la couche $(yb) (tes deux Cibles comprises). Mets un coffre ou un tonneau dessus. Tu peux casser les Cibles.", "light_purple", "@p"))
# ---------------------------------------------------------------- reprise après casse (même zone) : avancement v:3 seulement
w(Q + "reprendre.mcfunction", [
    f"$execute unless data storage {NS}:q c[{{x:$(x),z:$(z),v:3}}] run return run data remove storage {NS}:q c[{{x:$(x),z:$(z)}}]",
    f"$data modify storage {NS}:t qr set from storage {NS}:q c[{{x:$(x),z:$(z),v:3}}]",
    f"$data remove storage {NS}:q c[{{x:$(x),z:$(z)}}]",
    f"execute store result score @s c.qy run data get storage {NS}:t qr.y",
    f"execute store result score @s c.qk run data get storage {NS}:t qr.k",
    f"execute store result score @s c.qph run data get storage {NS}:t qr.ph",
    f"execute store result score @s c.qrc run data get storage {NS}:t qr.rc",
    f"data modify entity @s data.h set from storage {NS}:t qr.h",
    f"data modify entity @s data.m set from storage {NS}:t qr.m", f"data modify entity @s data.f set from storage {NS}:t qr.f",
    f"{S} set @s c.qen 1",
    say("Elle reprend là où elle s’était arrêtée dans cette zone.", "gray", "@p")])
w(Q + "sauver.mcfunction", [
    "kill @e[type=minecraft:text_display,tag=commerce.qinfo,distance=..3]",
    f"function {NQ}liberer",
    f"execute unless data storage {NS}:q c run data modify storage {NS}:q c set value []",
    f"data modify storage {NS}:t qs set value {{v:3}}",
    f"data modify storage {NS}:t qs.x set from entity @s data.x", f"data modify storage {NS}:t qs.z set from entity @s data.z",
    f"execute store result storage {NS}:t qs.y int 1 run {S} get @s c.qy",
    f"execute store result storage {NS}:t qs.k int 1 run {S} get @s c.qk",
    f"execute store result storage {NS}:t qs.ph int 1 run {S} get @s c.qph",
    f"execute store result storage {NS}:t qs.rc int 1 run {S} get @s c.qrc",
    f"data modify storage {NS}:t qs.h set from entity @s data.h",
    f"data modify storage {NS}:t qs.m set from entity @s data.m", f"data modify storage {NS}:t qs.f set from entity @s data.f",
    f"function {NQ}sauver_m with storage {NS}:t qs",
    f"data modify storage {NS}:q c append from storage {NS}:t qs"])
w(Q + "sauver_m.mcfunction", f"$data remove storage {NS}:q c[{{x:$(x),z:$(z)}}]")

# ---------------------------------------------------------------- zone : bornes absolues et grille des chunks
# c.qx1 c.qx2 c.qz1 c.qz2 = zone (bornes comprises) ; c.qcx c.qcz = premier chunk, c.qcl = chunks en x, c.qcn = total
w(Q + "zone_chunks.mcfunction", [
    "execute store result score @s c.qx1 run data get entity @s data.x", "execute store result score @s c.qz1 run data get entity @s data.z",
    f"{S} operation @s c.qx2 = @s c.qx1", f"{S} operation @s c.qx2 += @s c.ql", f"{S} remove @s c.qx2 1",
    f"{S} operation #lz c.t = @s c.qn", f"{S} operation #lz c.t /= @s c.ql",
    f"{S} operation @s c.qz2 = @s c.qz1", f"{S} operation @s c.qz2 += #lz c.t", f"{S} remove @s c.qz2 1",
    f"{S} set #16 c.t 16",
    f"{S} operation @s c.qcx = @s c.qx1", f"{S} operation @s c.qcx /= #16 c.t",
    f"{S} operation @s c.qcz = @s c.qz1", f"{S} operation @s c.qcz /= #16 c.t",
    f"{S} operation @s c.qcl = @s c.qx2", f"{S} operation @s c.qcl /= #16 c.t", f"{S} operation @s c.qcl -= @s c.qcx", f"{S} add @s c.qcl 1",
    f"{S} operation @s c.qcn = @s c.qz2", f"{S} operation @s c.qcn /= #16 c.t", f"{S} operation @s c.qcn -= @s c.qcz", f"{S} add @s c.qcn 1",
    f"{S} operation @s c.qcn *= @s c.qcl"])
# chunk n° #k -> coin (#X, #Z) et partie dans la zone (#a0..#a1 en x, #b0..#b1 en z, absolus)
w(Q + "chunk_k.mcfunction", [
    f"{S} set #16 c.t 16",
    f"{S} operation #X c.t = #k c.t", f"{S} operation #X c.t %= @s c.qcl", f"{S} operation #X c.t += @s c.qcx", f"{S} operation #X c.t *= #16 c.t",
    f"{S} operation #Z c.t = #k c.t", f"{S} operation #Z c.t /= @s c.qcl", f"{S} operation #Z c.t += @s c.qcz", f"{S} operation #Z c.t *= #16 c.t",
    f"{S} operation #a0 c.t = #X c.t", f"{S} operation #a0 c.t > @s c.qx1",
    f"{S} operation #a1 c.t = #X c.t", f"{S} add #a1 c.t 15", f"{S} operation #a1 c.t < @s c.qx2",
    f"{S} operation #b0 c.t = #Z c.t", f"{S} operation #b0 c.t > @s c.qz1",
    f"{S} operation #b1 c.t = #Z c.t", f"{S} add #b1 c.t 15", f"{S} operation #b1 c.t < @s c.qz2"])

# ---------------------------------------------------------------- repérage : un chunk par tick, hauteur exacte de chaque colonne de la zone
# data.h[k] = plus haut bloc du chunk k (dans la zone) ; c.qy = le plus haut de tous
w(Q + "reperage.mcfunction", [
    f"execute if score @s c.qrc >= @s c.qcn run return run function {NQ}reperage_fin",
    f"{S} operation #k c.t = @s c.qrc", f"function {NQ}chunk_k",
    f"execute store result storage {NS}:t q.x int 1 run {S} get #X c.t",
    f"execute store result storage {NS}:t q.z int 1 run {S} get #Z c.t",
    f"data modify storage {NS}:t q.y set value 0",
    f"function {NQ}charge with storage {NS}:t q",
    f"{S} operation #x c.t = #X c.t", f"{S} operation #z c.t = #Z c.t",
    f"execute if score #ch c.t matches 0 run return run function {NQ}charger_zone",
    # bornes relatives au coin du chunk
    f"{S} operation #a0 c.t -= #X c.t", f"{S} operation #a1 c.t -= #X c.t", f"{S} operation #b0 c.t -= #Z c.t", f"{S} operation #b1 c.t -= #Z c.t",
    f"{S} set #cm c.t -65",
    f"function {NQ}sonder_m with storage {NS}:t q",
    f"execute store result storage {NS}:t qh int 1 run {S} get #cm c.t",
    f"data modify entity @s data.h append from storage {NS}:t qh",
    f"{S} operation @s c.qy > #cm c.t",
    f"{S} add @s c.qrc 1"])
w(Q + "sonder_m.mcfunction", f"$execute positioned $(x) 0 $(z) run function {NQ}sonder")
SOND = ['summon minecraft:marker ~ ~ ~ {Tags:["commerce.qh"]}']
for dx in range(16):
    for dz in range(16):
        SOND.append(f"execute if score #a0 c.t matches ..{dx} if score #a1 c.t matches {dx}.. if score #b0 c.t matches ..{dz} if score #b1 c.t matches {dz}.. "
                    f"positioned ~{dx} ~ ~{dz} positioned over world_surface run function {NQ}sonde")
SOND.append("kill @e[type=minecraft:marker,tag=commerce.qh]")
w(Q + "sonder.mcfunction", SOND)
w(Q + "sonde.mcfunction", [
    "tp @e[type=minecraft:marker,tag=commerce.qh,limit=1] ~ ~ ~",
    "execute store result score #h c.t run data get entity @e[type=minecraft:marker,tag=commerce.qh,limit=1] Pos[1]",
    f"{S} remove #h c.t 1", "scoreboard players operation #cm c.t > #h c.t"])
w(Q + "reperage_fin.mcfunction", [
    f"function {NQ}liberer",
    f"{S} operation @s c.qy < @s c.qyh",
    f"{S} set @s c.qph 1", f"{S} set @s c.qk 0", f"{S} set @s c.qen 1",
    f"execute if score @s c.qy < @s c.qyb run return run function {NQ}fini",
    f"execute store result storage {NS}:t qz.y int 1 run {S} get @s c.qy",
    f"function {NQ}reperage_dire with storage {NS}:t qz"])
w(Q + "reperage_dire.mcfunction", "$execute as @a if score @s m.id = #o c.t run " + say("Ta Carrière a repéré sa zone : elle commence à la couche $(y), la plus haute, et descend couche par couche.", "light_purple"))
# carrières posées avant ce système : elles repartent d'elles-mêmes par un repérage
w(Q + "migrer.mcfunction", [f"{S} set @s c.qph 0", f"{S} set @s c.qrc 0", f"{S} set @s c.qy -65", "data modify entity @s data.h set value []",
                            f"function {NQ}zone_chunks"])
w(Q + "seconde.mcfunction", [])

# ---------------------------------------------------------------- chaque tick
w(Q + "une.mcfunction", [
    "execute if score @s c.qfin matches 1 run return 0",
    f"execute unless score @s c.ql matches 1.. run {S} set @s c.qn 256",
    f"execute unless score @s c.ql matches 1.. run {S} set @s c.ql 16",
    f"execute unless score @s c.qyb = @s c.qyb run {S} set @s c.qyb -64",
    f"execute unless score @s c.qyh = @s c.qyh run {S} set @s c.qyh 320",
    f"execute unless score @s c.qen matches 0.. run function {NQ}migrer",
    # niveau : celui du propriétaire s'il est là (gardé sur le marqueur sinon)
    f"{S} operation #o c.t = @s c.own", f"{S} operation #lv c.t = @s c.qlv",
    f"execute as @a if score @s m.id = #o c.t if score @s c.qlv matches 2.. run {S} operation #lv c.t = @s c.qlv",
    f"{S} operation @s c.qlv = #lv c.t",
    f"execute unless block ~ ~1 ~ #{NS}:carriere_coffres run return run function {NQ}attente {{m:\"Pose un coffre ou un tonneau sur ta Carrière.\"}}",
    f"execute if items block ~ ~1 ~ container.26 * run return run function {NQ}attente {{m:\"Le coffre de ta Carrière est plein.\"}}",
    f"{S} set @s c.qmsg 0",
    f"execute if score @s c.qph matches 0 run return run function {NQ}reperage",
    # blocs à creuser ce tick : vitesse / 20, le reste est gardé (c.qac) -> les blocs partent un par un, régulièrement
    f"{S} set #v c.t 4"] + [f"execute if score #lv c.t matches {n} run {S} set #v c.t {v}" for n, v in VITESSE.items() if n > 1] + [
    f"{S} operation @s c.qac += #v c.t", f"{S} operation #q c.t = @s c.qac", f"{S} set #k20 c.t 20",
    f"{S} operation #q c.t /= #k20 c.t", f"{S} operation @s c.qac %= #k20 c.t",
    # opérations au plus ce tick (air, rangées et chunks vides comptent 1)
    f"{S} operation #chk c.t = #q c.t", f"{S} set #k8 c.t 8", f"{S} operation #chk c.t *= #k8 c.t", f"{S} add #chk c.t 400",
    "execute store result score #qm c.t run data get entity @s data.m",
    f"data modify storage {NS}:t QF set value []", f"data modify storage {NS}:t QF set from entity @s data.f",
    f"data modify storage {NS}:t q set value {{}}",
    f"data modify storage {NS}:t q.px set from entity @s data.px", f"data modify storage {NS}:t q.pz set from entity @s data.pz",
    f"data modify storage {NS}:t q.cy set from entity @s data.cy",
    f"data modify storage {NS}:t q.ref set value 319", f"execute unless dimension minecraft:overworld run data modify storage {NS}:t q.ref set value 255",
    f"function {NQ}pas"])
# message au propriétaire une fois par minute au plus
w(Q + "attente.mcfunction", [
    f"{S} set @s c.qatt 1", '$data modify entity @s data.att set value "$(m)"',
    f"{S} add @s c.qmsg 1", "execute if score @s c.qmsg matches 1201.. run scoreboard players set @s c.qmsg 1",
    "execute unless score @s c.qmsg matches 1 run return 0",
    f"$execute as @a if score @s m.id = #o c.t run title @s actionbar {{text:\"$(m)\",color:\"light_purple\"}}"])
w(Q + "pas.mcfunction", [
    "execute unless score #chk c.t matches 1.. run return 0",
    f"execute if score @s c.qy < @s c.qyb run return run function {NQ}fini",
    f"{S} remove #chk c.t 1",
    # fin de couche
    f"execute if score @s c.qk >= @s c.qcn run {S} remove @s c.qy 1",
    f"execute if score @s c.qk >= @s c.qcn run {S} set @s c.qen 1",
    f"execute if score @s c.qk >= @s c.qcn run {S} set @s c.qk 0",
    # entrée dans un chunk : sauté d'un coup s'il n'a rien à cette hauteur (repérage)
    f"{S} set #saute c.t 0",
    f"execute if score @s c.qen matches 1 run function {NQ}entrer_chunk",
    f"execute if score #saute c.t matches 1 run return run function {NQ}pas",
    f"{S} operation #x c.t = @s c.qlx", f"{S} operation #z c.t = @s c.qlz",
    f"execute store result storage {NS}:t q.x int 1 run {S} get #x c.t",
    f"execute store result storage {NS}:t q.y int 1 run {S} get @s c.qy",
    f"execute store result storage {NS}:t q.z int 1 run {S} get #z c.t",
    f"function {NQ}charge with storage {NS}:t q",
    f"execute if score #ch c.t matches 0 run return run function {NQ}charger_zone",
    # début de rangée : rangée vide (comparée au ciel) -> sautée d'un coup
    f"{S} set #vide c.t 0",
    f"execute if score @s c.qlx = @s c.qa0 run function {NQ}rangee_vide",
    f"execute if score #vide c.t matches 1 run return run function {NQ}pas",
    # case : l'air passe sans rien coûter ; un bloc attend le tick suivant s'il ne reste plus de place ce tick
    f"function {NQ}air with storage {NS}:t q",
    f"execute if score #air c.t matches 0 if score #q c.t matches ..0 run return run {S} add #chk c.t 1",
    f"execute if score #air c.t matches 0 run function {NQ}miner with storage {NS}:t q",
    f"function {NQ}avancer",
    f"function {NQ}pas"])
w(Q + "air.mcfunction", [f"{S} set #air c.t 0", f"$execute if block $(x) $(y) $(z) #{NS}:carriere_vide run {S} set #air c.t 1"])
w(Q + "avancer.mcfunction", [
    f"{S} add @s c.qlx 1",
    f"execute if score @s c.qlx > @s c.qa1 run {S} add @s c.qlz 1",
    f"execute if score @s c.qlx > @s c.qa1 run {S} operation @s c.qlx = @s c.qa0",
    f"execute if score @s c.qlz > @s c.qb1 run {S} add @s c.qk 1",
    f"execute if score @s c.qlz > @s c.qb1 run {S} set @s c.qen 1"])
w(Q + "entrer_chunk.mcfunction", [
    f"{S} set #saute c.t 0",
    f"{S} operation #k c.t = @s c.qk", f"function {NQ}chunk_k",
    f"{S} set #hm c.t 999",
    f"execute store result storage {NS}:t qe.k int 1 run {S} get @s c.qk",
    f"function {NQ}lire_h with storage {NS}:t qe",
    f"execute if score #hm c.t < @s c.qy run {S} add @s c.qk 1",
    f"execute if score #hm c.t < @s c.qy run return run {S} set #saute c.t 1",
    f"{S} operation @s c.qa0 = #a0 c.t", f"{S} operation @s c.qa1 = #a1 c.t", f"{S} operation @s c.qb0 = #b0 c.t", f"{S} operation @s c.qb1 = #b1 c.t",
    f"{S} operation @s c.qlx = #a0 c.t", f"{S} operation @s c.qlz = #b0 c.t", f"{S} set @s c.qen 0"])
w(Q + "lire_h.mcfunction", "$execute store result score #hm c.t run data get entity @s data.h[$(k)]")
# rangée entière de la zone dans ce chunk, comparée d'un coup au ciel (même x, z, tout en haut)
w(Q + "rangee_vide.mcfunction", [f"execute store result storage {NS}:t q.x2 int 1 run {S} get @s c.qa1", f"function {NQ}vide_seg with storage {NS}:t q",
                                 f"execute if score #vide c.t matches 1 run {S} add @s c.qlz 1",
                                 f"execute if score #vide c.t matches 1 if score @s c.qlz > @s c.qb1 run {S} add @s c.qk 1",
                                 f"execute if score #vide c.t matches 1 if score @s c.qlz > @s c.qb1 run {S} set @s c.qen 1"])
w(Q + "vide_seg.mcfunction", f"$execute if blocks $(x) $(y) $(z) $(x2) $(y) $(z) $(x) $(ref) $(z) all run {S} set #vide c.t 1")
w(Q + "charger_zone.mcfunction", [
    f"function {NQ}liberer",
    f"{S} operation #fx c.t = #x c.t", f"{S} operation #fz c.t = #z c.t",
    f"{S} set #16 c.t 16",
    f"{S} operation #fx c.t /= #16 c.t", f"{S} operation #fx c.t *= #16 c.t",
    f"{S} operation #fz c.t /= #16 c.t", f"{S} operation #fz c.t *= #16 c.t",
    "execute store result entity @s data.fx int 1 run scoreboard players get #fx c.t",
    "execute store result entity @s data.fz int 1 run scoreboard players get #fz c.t",
    f"{S} set @s c.qfl 1",
    f"function {NQ}forceload_m with entity @s data"])
w(Q + "forceload_m.mcfunction", ["$forceload add $(fx) $(fz)"])
# libère le chunk qu'elle avait chargé, sauf s'il est dans la zone d'un Chargeur de chunk (3 x 3 chunks autour de lui)
w(Q + "liberer.mcfunction", [
    "execute unless score @s c.qfl matches 1 run return 0",
    f"{S} set @s c.qfl 0",
    f"function {NQ}liberer_m with entity @s data"])
w(Q + "liberer_m.mcfunction", [
    f"$execute positioned $(fx) -64 $(fz) positioned ~-16 ~ ~-16 if entity @e[{ATL},tag=commerce.atl2,dx=47,dy=400,dz=47] run return 0",
    "$forceload remove $(fx) $(fz)"])
w(Q + "charge.mcfunction", [f"{S} set #ch c.t 0", f"$execute if loaded $(x) $(y) $(z) run {S} set #ch c.t 1"])
w(Q + "miner.mcfunction", f"$execute positioned $(x) $(y) $(z) run function {NQ}bloc with storage {NS}:t q")
# 11/12/2026 : avant de regarder une case, on bouche à la pierre l'eau et la lave des 6 cases qui la touchent, y compris
# celles juste en dehors du chunk (sinon une source au bord coulait dans tout le trou).
w(Q + "sceller.mcfunction", [
    f"execute if block ~ ~ ~ #{NS}:carriere_fluides run return run setblock ~ ~ ~ minecraft:cobblestone",
    f"execute if block ~ ~ ~ #{NS}:carriere_mouilles[waterlogged=true] run setblock ~ ~ ~ minecraft:cobblestone"])
w(Q + "bloc.mcfunction", [
    f"execute if block ~ ~ ~ #{NS}:carriere_vide run return 0",
    f"execute if block ~ ~ ~ #{NS}:carriere_jamais run return 0"] +
    [f"execute positioned ~{dx} ~{dy} ~{dz} run function {NQ}sceller" for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))] + [
    f"execute if block ~ ~ ~ #{NS}:carriere_vide run return 0",
    f"execute if block ~ ~ ~ #{NS}:carriere_jamais run return 0",
    "execute if data block ~ ~ ~ x run return 0",
    "execute align xyz positioned ~0.5 ~0.5 ~0.5 if entity @e[type=minecraft:marker,distance=..0.6] run return 0",
    f"execute if block ~ ~ ~ #{NS}:carriere_fluides run return run setblock ~ ~ ~ minecraft:cobblestone",
    f"{S} remove #q c.t 1",
    f"{S} set #garde c.t 1",
    f"execute unless score #qm c.t matches 0 run function {NQ}tri",
    "$execute if score #garde c.t matches 1 run loot insert $(px) $(cy) $(pz) mine ~ ~ ~ minecraft:netherite_pickaxe",
    "setblock ~ ~ ~ minecraft:air",
    "particle minecraft:cloud ~0.5 ~0.5 ~0.5 0.2 0.2 0.2 0 1"])
# filtre : on regarde ce que lâcherait le bloc (première pile)
w(Q + "tri.mcfunction", [
    'summon minecraft:item_display ~0.5 ~0.5 ~0.5 {Tags:["commerce.qloot"]}',
    'loot replace entity @e[type=minecraft:item_display,tag=commerce.qloot,limit=1] contents mine ~ ~ ~ minecraft:netherite_pickaxe',
    f"data modify storage {NS}:t qd set value {{i:\"\"}}",
    f"data modify storage {NS}:t qd.i set string entity @e[type=minecraft:item_display,tag=commerce.qloot,limit=1] item.id 10",
    "kill @e[type=minecraft:item_display,tag=commerce.qloot]",
    f"{S} set #in c.t 0", f"function {NQ}tri_m with storage {NS}:t qd",
    f"execute if score #qm c.t matches 1 if score #in c.t matches 0 run {S} set #garde c.t 0",
    f"execute if score #qm c.t matches 2 if score #in c.t matches 1 run {S} set #garde c.t 0"])
w(Q + "tri_m.mcfunction", f'$execute if data storage {NS}:t QF[{{i:"$(i)"}}] run scoreboard players set #in c.t 1')
w(Q + "fini.mcfunction", [
    f"{S} set @s c.qfin 1", f"function {NQ}liberer",
    f"execute as @a if score @s m.id = #o c.t run " + say("Ta Carrière a creusé toute sa zone. Casse-la et pose-la ailleurs.", "light_purple")])
# ---------------------------------------------------------------- amélioration (8005, exécuté comme le joueur)
AM = [f"execute unless score @s c.qlv matches 1.. run {S} set @s c.qlv 1",
      f"execute if score @s c.qlv matches {NMAX}.. run return run " + say(f"Ta Carrière est déjà au niveau maximal ({_fmtq(VITESSE[NMAX])} blocs par seconde).", "yellow")]
for n, (prix, ecl) in PRIX_NIV.items():
    cond = f"execute if score @s c.qlv matches {n - 1}"
    AM.append(f"{cond} unless score @s c.ecus matches {prix}.. run return run " + say(f"Le niveau {n} coûte {_fmtq(prix)} Écus" + (f" et {ecl} éclats de boss." if ecl else "."), "red"))
    if ecl:
        AM.append(f"{cond} unless score @s m.ecl matches {ecl}.. run return run " + say(f"Le niveau {n} coûte aussi {ecl} éclats de boss.", "red"))
    AM.append(f"{cond} run return run function {NQ}niveau_{n}")
    w(Q + f"niveau_{n}.mcfunction", [f"{S} remove @s c.ecus {prix}", f"{S} add @s c.ta {prix}"] + ([f"{S} remove @s m.ecl {ecl}"] if ecl else []) + [
        f"{S} set @s c.qlv {n}", "playsound minecraft:block.anvil.use master @s ~ ~ ~ 0.8 1.2",
        say(f"Carrière niveau {n} : {_fmtq(VITESSE[n])} blocs par seconde (aussi si tu la déplaces)." + (f" Niveau suivant : {_fmtq(PRIX_NIV[n + 1][0])} Écus et {PRIX_NIV[n + 1][1]} éclats." if n < NMAX else ""), "green"), f"function {NS}:atelier/page"])
w(Q + "ameliorer.mcfunction", AM)
