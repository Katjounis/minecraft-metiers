# -*- coding: utf-8 -*-
# Parcelles (11/12/2026), exécuté par atelier.py. Triggers 8300..8399.
# Une dimension commune et vide (commerce:parcelles) découpée en 64 parcelles géantes de 16 x 16 chunks (256 x 256 blocs),
# rangées sur une grille de 8 x 8 avec 2 chunks d'allée entre deux parcelles. Chaque joueur achète sa parcelle (le chunk du
# centre, avec sa maison d'accueil, et son voisin à l'est sont offerts), puis débloque les autres chunks un par un, là où il se tient.
# Protection : dans cette dimension, on n'est en survie que sur ses chunks débloqués ; partout ailleurs (allées, chunks
# pas encore achetés, parcelles des voisins) on passe en aventure : on visite, on ne casse ni ne pose rien.
# Débloquer un chunk pose un sol d'herbe à la couche 63 (seulement là où il n'y a rien), le reste du monde est du vide.
# Scores : c.plot (numéro de parcelle, 1 à 64), c.pcn (chunks débloqués), c.pr0..c.pr15 (une ligne de chunks par score,
# un bit par colonne), c.prx/c.pry/c.prz/c.prd (où te ramener quand tu rentres).
PA = F + "parcelle/"
DIM = f"{NS}:parcelles"
PAS = 288                      # 16 chunks de parcelle + 2 d'allée
PRIX_PARCELLE = 1000000       # 11/12/2026 : entrée accessible, ce sont les chunks qui montent en flèche
# prix d'un chunk, n = chunks déjà débloqués : 250 000 + 40 000 n + 1 500 n² (crescendo : 0,3 M, puis 0,8 M au 10e, 6 M au 50e,
# 19 M au 100e, 108 M au dernier)
CH_BASE, CH_PAS, CH_CARRE = 250000, 40000, 1500
def ptxt(n):
    return f"{n:,}".replace(",", " ")
wj(f"data/{NS}/dimension/parcelles.json", {"type": "minecraft:overworld", "generator": {"type": "minecraft:flat", "settings": {
    "biome": "minecraft:the_void", "features": False, "lakes": False, "layers": [], "structure_overrides": []}}})
OBJ_P = ["c.plot", "c.pcn", "c.pacc", "c.prx", "c.pry", "c.prz", "c.prd"] + [f"c.pr{i}" for i in range(16)]
w(PA + "load.mcfunction", [f"scoreboard objectives add {o} dummy" for o in OBJ_P] +
  [f"scoreboard players set #p{i} c.g {2 ** i}" for i in range(16)] +
  ["scoreboard players set #2 c.g 2", "scoreboard players set #288 c.g 288", "scoreboard players set #16 c.g 16", "scoreboard players set #8 c.g 8", "scoreboard players add #nplot c.g 0"])

# ---------------------------------------------------------------- où est-on ? (#q parcelle, #lx #lz chunk dans la parcelle, #in 1 si dans une parcelle)
w(PA + "situer.mcfunction", [
    "scoreboard players set #in c.t 0",
    "execute store result score #x c.t run data get entity @s Pos[0]", "execute store result score #z c.t run data get entity @s Pos[2]",
    "execute if score #x c.t matches ..-1 run return 0", "execute if score #z c.t matches ..-1 run return 0",
    "scoreboard players operation #px c.t = #x c.t", "scoreboard players operation #px c.t /= #288 c.g",
    "scoreboard players operation #pz c.t = #z c.t", "scoreboard players operation #pz c.t /= #288 c.g",
    "execute if score #px c.t matches 8.. run return 0", "execute if score #pz c.t matches 8.. run return 0",
    "scoreboard players operation #lx c.t = #x c.t", "scoreboard players operation #lx c.t %= #288 c.g", "scoreboard players operation #lx c.t /= #16 c.g",
    "scoreboard players operation #lz c.t = #z c.t", "scoreboard players operation #lz c.t %= #288 c.g", "scoreboard players operation #lz c.t /= #16 c.g",
    "execute if score #lx c.t matches 16.. run return 0", "execute if score #lz c.t matches 16.. run return 0",
    "scoreboard players operation #q c.t = #pz c.t", "scoreboard players operation #q c.t *= #8 c.g",
    "scoreboard players operation #q c.t += #px c.t", "scoreboard players add #q c.t 1",
    "scoreboard players set #in c.t 1"])
# le chunk (#lx, #lz) est-il débloqué pour @s ? -> #own
w(PA + "bit.mcfunction", ["scoreboard players set #own c.t 0", "scoreboard players set #row c.t 0"] +
  [f"execute if score #lz c.t matches {i} run scoreboard players operation #row c.t = @s c.pr{i}" for i in range(16)] +
  [f"execute if score #lx c.t matches {i} run scoreboard players operation #row c.t /= #p{i} c.g" for i in range(16)] +
  ["scoreboard players operation #own c.t = #row c.t", "scoreboard players operation #own c.t %= #2 c.g"])
# chaque tick, pour les joueurs dans la dimension : survie chez soi, aventure ailleurs
w(PA + "mode.mcfunction", [
    "execute if entity @s[gamemode=creative] run return 0", "execute if entity @s[gamemode=spectator] run return 0",
    f"function {NS}:parcelle/situer", "scoreboard players set #own c.t 0",
    f"execute if score #in c.t matches 1 if score #q c.t = @s c.plot run function {NS}:parcelle/bit",
    "execute if score #own c.t matches 1 if entity @s[gamemode=adventure,tag=commerce.pmode] run gamemode survival @s",
    "execute if score #own c.t matches 0 if entity @s[gamemode=survival] run tag @s add commerce.pmode",
    "execute if score #own c.t matches 0 if entity @s[gamemode=survival] run gamemode adventure @s"])
w(PA + "tick.mcfunction", [
    f"execute as @a[tag=commerce.psol] at @s if dimension {DIM} run function {NS}:parcelle/sol_centre",
    f"execute as @a at @s if dimension {DIM} run function {NS}:parcelle/mode",
    f"execute as @a[tag=commerce.pmode] at @s unless dimension {DIM} run function {NS}:parcelle/sortie"])
w(PA + "sortie.mcfunction", ["execute if entity @s[gamemode=adventure] run gamemode survival @s", "tag @s remove commerce.pmode"])

# ---------------------------------------------------------------- sol d'un chunk et coin de parcelle
w(PA + "sol.mcfunction", [  # macro : $(x) $(z) coin du chunk
    f"$execute in {DIM} run fill $(x) 62 $(z) $(x2) 62 $(z2) minecraft:dirt replace minecraft:air",
    f"$execute in {DIM} run fill $(x) 63 $(z) $(x2) 63 $(z2) minecraft:grass_block replace minecraft:air"])
w(PA + "chunk_xz.mcfunction", [  # #q -> coin de la parcelle ; + #lx #lz -> coin du chunk dans storage pa
    "scoreboard players operation #ox c.t = #q c.t", "scoreboard players remove #ox c.t 1",
    "scoreboard players operation #oz c.t = #ox c.t", "scoreboard players operation #ox c.t %= #8 c.g", "scoreboard players operation #oz c.t /= #8 c.g",
    "scoreboard players operation #ox c.t *= #288 c.g", "scoreboard players operation #oz c.t *= #288 c.g",
    "scoreboard players operation #cx c.t = #lx c.t", "scoreboard players operation #cx c.t *= #16 c.g", "scoreboard players operation #cx c.t += #ox c.t",
    "scoreboard players operation #cz c.t = #lz c.t", "scoreboard players operation #cz c.t *= #16 c.g", "scoreboard players operation #cz c.t += #oz c.t",
    f"execute store result storage {NS}:pa x int 1 run scoreboard players get #cx c.t",
    f"execute store result storage {NS}:pa z int 1 run scoreboard players get #cz c.t",
    "scoreboard players add #cx c.t 15", "scoreboard players add #cz c.t 15",
    f"execute store result storage {NS}:pa x2 int 1 run scoreboard players get #cx c.t",
    f"execute store result storage {NS}:pa z2 int 1 run scoreboard players get #cz c.t",
    "scoreboard players remove #cx c.t 7", "scoreboard players remove #cz c.t 7",
    f"execute store result storage {NS}:pa cx int 1 run scoreboard players get #cx c.t",
    f"execute store result storage {NS}:pa cz int 1 run scoreboard players get #cz c.t"])
# poser le bit (#lx, #lz) de @s
w(PA + "poser_bit.mcfunction", [f"execute if score #lz c.t matches {i} if score #lx c.t matches {j} run scoreboard players add @s c.pr{i} {2 ** j}"
                                 for i in range(16) for j in range(16)] + ["scoreboard players add @s c.pcn 1"])

# ---------------------------------------------------------------- achats et voyages
w(PA + "acheter_parcelle.mcfunction", [
    "execute if score @s c.plot matches 1.. run return run " + say("Tu as déjà ta parcelle.", "gray"),
    "execute if score #nplot c.g matches 64.. run return run " + say("Toutes les parcelles sont prises.", "red"),
    f"execute unless score @s c.ecus matches {PRIX_PARCELLE}.. run return run " + say(f"Ta parcelle coûte {ptxt(PRIX_PARCELLE)} Écus.", "red"),
    f"scoreboard players remove @s c.ecus {PRIX_PARCELLE}", f"scoreboard players add @s c.ta {PRIX_PARCELLE}",
    "scoreboard players add #nplot c.g 1", "scoreboard players operation @s c.plot = #nplot c.g",
    *[f"scoreboard players set @s c.pr{i} 0" for i in range(16)], "scoreboard players set @s c.pcn 0",
    "scoreboard players operation #q c.t = @s c.plot", "scoreboard players set #lx c.t 8", "scoreboard players set #lz c.t 8",
    f"function {NS}:parcelle/poser_bit", "scoreboard players set #lx c.t 9", f"function {NS}:parcelle/poser_bit",
    "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1",
    say("Parcelle achetée ! Ses deux chunks de départ sont à toi (le central avec ta maison, et celui à l’est). Va-y avec « Aller à ma parcelle ».", "green"),
    f"function {NS}:parcelle/page"])
w(PA + "aller.mcfunction", [
    "execute unless score @s c.plot matches 1.. run return run " + say("Achète d’abord ta parcelle.", "red"),
    f"execute unless dimension {DIM} run function {NS}:parcelle/sauver",
    "scoreboard players operation #q c.t = @s c.plot", "scoreboard players set #lx c.t 8", "scoreboard players set #lz c.t 8",
    f"function {NS}:parcelle/chunk_xz", f"function {NS}:parcelle/aller_m with storage {NS}:pa",
    # le sol du chunk central est posé au tick suivant, une fois le chunk chargé (on tombe au ralenti d'ici là)
    "effect give @s minecraft:slow_falling 5 0 true", "tag @s add commerce.psol",
    "playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 0.8 1"])
w(PA + "sol_centre.mcfunction", ["tag @s remove commerce.psol", "scoreboard players operation #q c.t = @s c.plot",
                                 "scoreboard players set #lx c.t 8", "scoreboard players set #lz c.t 8",
                                 f"function {NS}:parcelle/chunk_xz", f"function {NS}:parcelle/sol with storage {NS}:pa",
                                 f"execute unless score @s c.pacc matches 3.. run function {NS}:parcelle/accueil with storage {NS}:pa",
                                 f"execute unless score @s c.pacc matches 3.. run function {NS}:parcelle/offrir_est",
                                 "scoreboard players set @s c.pacc 3",
                                 # le chunk offert à l'est reçoit son sol à chaque arrivée (sans rien écraser), au cas où il n'était pas chargé
                                 "scoreboard players set #lx c.t 9", "scoreboard players set #lz c.t 8",
                                 f"function {NS}:parcelle/chunk_xz", f"function {NS}:parcelle/sol with storage {NS}:pa"])
# 2e chunk offert (celui à l'est du central), pour les parcelles achetées avant le 11/12/2026 13 h 40
w(PA + "offrir_est.mcfunction", ["scoreboard players set #lx c.t 9", "scoreboard players set #lz c.t 8", f"function {NS}:parcelle/bit",
                                 f"execute if score #own c.t matches 0 run function {NS}:parcelle/poser_bit"])
# Maison d'accueil, posée une fois sur le chunk central : voir parcelle_maison.py (v3 du 11/12/2026).
w(PA + "accueil.mcfunction", f"$execute in {DIM} positioned $(x) 63 $(z) run function {NS}:parcelle/accueil_b")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "sources", "parcelle_maison.py"), encoding="utf-8").read())
w(PA + "accueil_b.mcfunction", ACCUEIL)
# arrivée sur la place, face à la maison
w(PA + "aller_m.mcfunction", f"$execute in {DIM} positioned $(cx) 64 $(cz) run tp @s ~0.5 ~ ~2.5 180 0")
w(PA + "sauver.mcfunction", [
    "execute store result score @s c.prx run data get entity @s Pos[0] 10", "execute store result score @s c.pry run data get entity @s Pos[1] 10",
    "execute store result score @s c.prz run data get entity @s Pos[2] 10", "scoreboard players set @s c.prd 0",
    "execute if dimension minecraft:the_nether run scoreboard players set @s c.prd 1", "execute if dimension minecraft:the_end run scoreboard players set @s c.prd 2"])
w(PA + "rentrer.mcfunction", [
    f"execute unless dimension {DIM} run return run " + say("Tu n’es pas dans les parcelles.", "gray"),
    "execute unless score @s c.prx = @s c.prx run return run execute in minecraft:overworld run tp @s 0 100 0",
    f"execute store result storage {NS}:pa rx double 0.1 run scoreboard players get @s c.prx",
    f"execute store result storage {NS}:pa ry double 0.1 run scoreboard players get @s c.pry",
    f"execute store result storage {NS}:pa rz double 0.1 run scoreboard players get @s c.prz",
    f'data modify storage {NS}:pa rd set value "minecraft:overworld"',
    f'execute if score @s c.prd matches 1 run data modify storage {NS}:pa rd set value "minecraft:the_nether"',
    f'execute if score @s c.prd matches 2 run data modify storage {NS}:pa rd set value "minecraft:the_end"',
    f"function {NS}:parcelle/rentrer_m with storage {NS}:pa",
    "playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 0.8 1"])
w(PA + "rentrer_m.mcfunction", "$execute in $(rd) run tp @s $(rx) $(ry) $(rz)")
# prix du prochain chunk -> #px
w(PA + "prix.mcfunction", ["scoreboard players operation #nn c.t = @s c.pcn", "scoreboard players remove #nn c.t 1",
                            "scoreboard players operation #n2 c.t = #nn c.t", "scoreboard players operation #n2 c.t *= #nn c.t",
                            f"scoreboard players set #k c.t {CH_CARRE}", "scoreboard players operation #n2 c.t *= #k c.t",
                            "scoreboard players operation #px c.t = #nn c.t", f"scoreboard players set #k c.t {CH_PAS}",
                            "scoreboard players operation #px c.t *= #k c.t", f"scoreboard players add #px c.t {CH_BASE}",
                            "scoreboard players operation #px c.t += #n2 c.t"])
w(PA + "acheter_chunk.mcfunction", [
    f"execute unless dimension {DIM} run return run " + say("Va sur ta parcelle (« Aller à ma parcelle ») et place-toi dans le chunk à débloquer.", "red"),
    f"function {NS}:parcelle/situer",
    "execute unless score #in c.t matches 1 run return run " + say("Tu es dans une allée : place-toi dans un chunk de ta parcelle.", "red"),
    "execute unless score #q c.t = @s c.plot run return run " + say("Ce chunk est dans la parcelle d’un voisin.", "red"),
    f"function {NS}:parcelle/bit",
    "execute if score #own c.t matches 1 run return run " + say("Ce chunk est déjà à toi.", "gray"),
    f"function {NS}:parcelle/prix",
    "execute unless score @s c.ecus >= #px c.t run return run " + say("Pas assez d’Écus pour ce chunk (prix sur le bouton).", "red"),
    "scoreboard players operation @s c.ecus -= #px c.t", "scoreboard players operation @s c.ta += #px c.t",
    f"function {NS}:parcelle/poser_bit", f"function {NS}:parcelle/chunk_xz", f"function {NS}:parcelle/sol with storage {NS}:pa",
    "playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.3",
    "tellraw @s " + L(PREFIX, T("Chunk débloqué ! Tu en as ", "green"), '{score:{name:"@s",objective:"c.pcn"},color:"white"}', T(" sur 256.", "green")),
    f"function {NS}:parcelle/page"])

# ---------------------------------------------------------------- page
w(PA + "page.mcfunction", SOLDE(f"{NS}:pp") + [
    f"function {NS}:parcelle/prix",
    f"execute store result storage {NS}:pp px int 1 run scoreboard players get #px c.t",
    f"execute store result storage {NS}:pp n int 1 run scoreboard players get @s c.pcn",
    f"execute store result storage {NS}:pp q int 1 run scoreboard players get @s c.plot",
    f"execute unless score @s c.plot matches 1.. run return run function {NS}:parcelle/page_achat with storage {NS}:pp",
    f"function {NS}:parcelle/page_d with storage {NS}:pp"])
INTRO = ("Une dimension vide, rien qu’à nous : 64 parcelles géantes de 16 x 16 chunks, tous voisins. Ta parcelle coûte "
         f"{ptxt(PRIX_PARCELLE)} Écus avec 2 chunks de départ (le central, avec une maison d’accueil toute prête, et celui à l’est), puis chaque chunk se débloque à part, de plus en plus cher (290 000 Écus le premier, puis 800 000 vers le 10e, 6 M vers le 50e, 19 M vers le 100e). "
         "Tu n’es en survie que sur tes chunks : ailleurs tu visites en aventure, sans rien casser ni poser.")
w(PA + "page_achat.mcfunction", "$" + dlg(T("Parcelles", "dark_green", True),
    [f'{{type:"minecraft:plain_message",width:310,contents:{L(SOLDE_TXT, T("\\\\n" + INTRO, "gray"))}}}'],
    [btn(T(f"Acheter ma parcelle ({PRIX_PARCELLE // 1000000} M)", "green", True), 8301, 310), btn(T("Atelier", "white"), 8000, 150), btn(T("Rentrer", "white"), 8304, 150)], cols=2))
w(PA + "page_d.mcfunction", "$" + dlg(T("Ma parcelle", "dark_green", True),
    [f'{{type:"minecraft:plain_message",width:310,contents:{L(SOLDE_TXT, T("\\\\nParcelle n° $(q) · $(n) chunks sur 256. Pour débloquer un chunk, tiens-toi dedans (F3 + G montre les bords) et clique sur Débloquer.", "gray"))}}}'],
    [btn(T("Aller à ma parcelle", "green", True), 8302, 150), btn(T("Rentrer", "white"), 8304, 150),
     btn(L(T("Débloquer ce chunk", "gold", True), T("  $(px) Écus", "gray")), 8303, 310, "Débloque le chunk où tu te tiens, dans ta parcelle."),
     btn(T("Atelier", "white"), 8000, 150), btn(T("Actualiser", "gray"), 8300, 150)], cols=2))
w(PA + "entree.mcfunction", [f"execute if score #v c.t matches 8300 run return run function {NS}:parcelle/page",
                             f"execute if score #v c.t matches 8301 run return run function {NS}:parcelle/acheter_parcelle",
                             f"execute if score #v c.t matches 8302 run return run function {NS}:parcelle/aller",
                             f"execute if score #v c.t matches 8303 run return run function {NS}:parcelle/acheter_chunk",
                             f"execute if score #v c.t matches 8304 run return run function {NS}:parcelle/rentrer"])
