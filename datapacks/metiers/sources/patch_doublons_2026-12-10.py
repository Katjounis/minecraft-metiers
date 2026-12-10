import zipfile, shutil, sys
SRC = '/home/claude/minecraft-metiers/datapacks/metiers/metiers.zip'
F = 'data/metiers/function/'
Y0 = 'if predicate {type:"minecraft:location_check",predicate:{position:{y:{max:0}}}}'
R = {}   # fichier -> [(ancien, nouveau)]
def r(f, a, b): R.setdefault(F + f if not f.startswith('data/') else f, []).append((a, b))
ALL = []  # remplacements texte sur tous les fichiers .mcfunction
def t(a, b): ALL.append((a, b))

# --- Chasseur c6 Prédateur : un niveau au-dessus de Chasse nocturne
r('bonus.mcfunction', 'distance=..8] run effect give @s minecraft:strength 2 0 true', 'distance=..8] run effect give @s minecraft:strength 2 1 true')
r('bonus.mcfunction', 'distance=..8] run effect give @s minecraft:speed 2 0 true', 'distance=..8] run effect give @s minecraft:speed 2 1 true')
t("Force I et Vitesse I près d'un monstre, chaque monstre tué rend 2 cœurs.", "Force II et Vitesse II près d'un monstre (un cran au-dessus de Chasse nocturne), chaque monstre tué rend 2 cœurs.")
# --- Chasseur c10 Esquive : Vitesse III
r('comp/touche.mcfunction', 'effect give @s minecraft:speed 2 1 true', 'effect give @s minecraft:speed 2 2 true')
t('avec Vitesse II 2 s.', 'avec Vitesse III 2 s.')
# --- Explorateur x6 Grand voyageur : plus de Respiration aquatique (laissée au Pêcheur)
r('bonus.mcfunction', 'execute if entity @s[tag=metiers.sk.x6,tag=!metiers.skoff.x6] run effect give @s minecraft:water_breathing 3 0 true\n',
  'execute if entity @s[tag=metiers.sk.x6,tag=!metiers.skoff.x6] run attribute @s minecraft:max_health modifier add metiers:x6_vie 4 add_value\n'
  'execute unless entity @s[tag=metiers.sk.x6,tag=!metiers.skoff.x6] run attribute @s minecraft:max_health modifier remove metiers:x6_vie\n')
t('Résistance au feu et Respiration aquatique en permanence.', 'Résistance au feu en permanence et +2 cœurs.')
# --- Bûcheron b10 Sève : soin au lieu d'Absorption
r('comp/b_seve.mcfunction', 'effect give @s minecraft:absorption 60 0 true', 'effect give @s minecraft:regeneration 6 1 true')
t('Manger une pomme rend 3 cœurs et donne Absorption I pendant 1 min.', 'Manger une pomme rend 3 cœurs et donne Régénération II pendant 6 s.')
# --- Mineur m17 Lave apprivoisée : en plus, Régénération II
r('comp/m_lave.mcfunction', 'effect give @s minecraft:fire_resistance 15 0 true', 'effect give @s minecraft:fire_resistance 15 0 true\neffect give @s minecraft:regeneration 5 1 true')
r('comp/m_lave.mcfunction', 'Lave apprivoisée : 15 s de résistance au feu', 'Lave apprivoisée : 15 s de résistance au feu, Régénération II')
t('Toucher la lave donne 15 s de Résistance au feu (recharge 2 min).', 'Toucher la lave donne 15 s de Résistance au feu et 5 s de Régénération II (recharge 2 min).')
# --- Mineur m6 Cœur de la montagne : Résistance II sous la couche 0 (au-dessus de l'Architecte)
r('bonus.mcfunction', 'execute if entity @s[tag=metiers.sk.m6,tag=!metiers.skoff.m6,y=-64,dy=64] run effect give @s minecraft:resistance 2 0 true', 'execute if entity @s[tag=metiers.sk.m6,tag=!metiers.skoff.m6,y=-64,dy=64] run effect give @s minecraft:resistance 2 1 true')
t('Célérité III avec une pioche et Résistance I sous la couche 0.', 'Célérité III avec une pioche et Résistance II sous la couche 0.')
# --- Pêcheur p18 Tempête : bonus en attributs (s'ajoutent aux autres)
r('comp/joueur.mcfunction',
  'execute if entity @s[tag=metiers.sk.p18,tag=!metiers.skoff.p18] if predicate metiers:pluie run effect give @s minecraft:strength 2 0 true\n'
  'execute if entity @s[tag=metiers.sk.p18,tag=!metiers.skoff.p18] if predicate metiers:pluie run effect give @s minecraft:speed 2 0 true\n',
  'execute unless entity @s[tag=metiers.sk.p18,tag=!metiers.skoff.p18] run attribute @s minecraft:attack_damage modifier remove metiers:k_p18f\n'
  'execute unless predicate metiers:pluie run attribute @s minecraft:attack_damage modifier remove metiers:k_p18f\n'
  'execute unless entity @s[tag=metiers.sk.p18,tag=!metiers.skoff.p18] run attribute @s minecraft:movement_speed modifier remove metiers:k_p18v\n'
  'execute unless predicate metiers:pluie run attribute @s minecraft:movement_speed modifier remove metiers:k_p18v\n'
  'execute if entity @s[tag=metiers.sk.p18,tag=!metiers.skoff.p18] if predicate metiers:pluie run attribute @s minecraft:attack_damage modifier add metiers:k_p18f 2 add_value\n'
  'execute if entity @s[tag=metiers.sk.p18,tag=!metiers.skoff.p18] if predicate metiers:pluie run attribute @s minecraft:movement_speed modifier add metiers:k_p18v 0.15 add_multiplied_base\n')
t('Sous la pluie : Force I et Vitesse I.', 'Sous la pluie : +2 dégâts et +15 % de vitesse, en plus de tes autres bonus.')
# --- Régénérations rafraîchies : on ne relance que si l'effet est fini (sinon elles ne soignaient jamais)
r('comp/joueur.mcfunction', 'if items entity @s weapon.mainhand #minecraft:axes run effect give @s minecraft:regeneration 2 0 true',
  'if items entity @s weapon.mainhand #minecraft:axes unless predicate metiers:regen run effect give @s minecraft:regeneration 3 0 true')
r('comp/joueur.mcfunction', 'if block ~ ~-0.2 ~ minecraft:farmland run effect give @s minecraft:regeneration 2 0 true',
  'if block ~ ~-0.2 ~ minecraft:farmland unless predicate metiers:regen run effect give @s minecraft:regeneration 3 0 true')
r('comp/joueur.mcfunction', 'if block ~ ~ ~ #minecraft:crops run effect give @s minecraft:regeneration 2 0 true',
  'if block ~ ~ ~ #minecraft:crops unless predicate metiers:regen run effect give @s minecraft:regeneration 3 0 true')
# --- Enchanteur n10 Réserve arcanique : ne retire plus l'absorption des autres sources
r('comp/n_reserve.mcfunction', 'execute if score #l m.tmp matches 30.. unless predicate metiers:absorption run effect give @s minecraft:absorption infinite 0 true',
  'execute if score #l m.tmp matches 30.. unless predicate metiers:absorption run tag @s add metiers.nres\nexecute if score #l m.tmp matches 30.. unless predicate metiers:absorption run effect give @s minecraft:absorption infinite 0 true')
r('comp/n_reserve.mcfunction', 'execute if score #l m.tmp matches 50.. run effect give @s minecraft:absorption infinite 1 true',
  'execute if score #l m.tmp matches 50.. run tag @s add metiers.nres\nexecute if score #l m.tmp matches 50.. run effect give @s minecraft:absorption infinite 1 true')
r('comp/n_reserve.mcfunction', 'execute if score #l m.tmp matches ..29 run effect clear @s minecraft:absorption',
  'execute if score #l m.tmp matches ..29 if entity @s[tag=metiers.nres] run effect clear @s minecraft:absorption\nexecute if score #l m.tmp matches ..29 run tag @s remove metiers.nres')
# --- Armure des Guildes : bonus en attributs (s'ajoutent aux compétences au lieu de faire doublon)
ARM = ['scoreboard players set #ga m.tmp 0',
       'execute if items entity @s armor.head *[minecraft:custom_data~{metiers_armure:1b}] if items entity @s armor.chest *[minecraft:custom_data~{metiers_armure:1b}] if items entity @s armor.legs *[minecraft:custom_data~{metiers_armure:1b}] if items entity @s armor.feet *[minecraft:custom_data~{metiers_armure:1b}] run scoreboard players operation #ga m.tmp = @s m.arm']
for lv, (attr, mid, val, op) in {3: ('block_break_speed', 'g_hate', 0.2, 'add_multiplied_base'), 5: ('movement_speed', 'g_vit', 0.1, 'add_multiplied_base'),
                                 7: ('max_health', 'g_coeur7', 2, 'add_value'), 9: ('max_health', 'g_coeur9', 2, 'add_value'),
                                 11: ('attack_damage', 'g_force', 2, 'add_value')}.items():
    ARM += [f'execute unless score #ga m.tmp matches {lv}.. run attribute @s minecraft:{attr} modifier remove metiers:{mid}',
            f'execute if score #ga m.tmp matches {lv}.. run attribute @s minecraft:{attr} modifier add metiers:{mid} {val} {op}']
NEW = {F + 'armure/bonus.mcfunction': '\n'.join(ARM) + '\n'}
t('"Set complet : Célérité I, Vitesse I, Résistance I, Régénération I, Force I"', '"Set complet : minage +20 %, vitesse +10 %, +2 cœurs, +2 dégâts"')
t('"Set complet : Célérité I, Vitesse I, Résistance I, Régénération I"', '"Set complet : minage +20 %, vitesse +10 %, +2 cœurs"')
t('"Set complet : Célérité I, Vitesse I, Résistance I"', '"Set complet : minage +20 %, vitesse +10 %, +1 cœur"')
t('"Set complet : Célérité I, Vitesse I"', '"Set complet : minage +20 %, vitesse +10 %"')
t('"Set complet : Célérité I"', '"Set complet : minage +20 %"')
# --- Prestige Explorateur Pas léger : vitesse en attribut (+10 %, puis +20 %), qui s'ajoute aux compétences
r('refonte/joueur.mcfunction', 'execute if entity @s[tag=metiers.sk.px5] run effect give @s minecraft:speed infinite 1 true\nexecute if entity @s[tag=metiers.sk.px1,tag=!metiers.sk.px5] run effect give @s minecraft:speed infinite 0 true',
  'execute unless entity @s[tag=metiers.vfix] run effect clear @s minecraft:speed\ntag @s add metiers.vfix\n'
  'execute unless entity @s[tag=metiers.sk.px1] run attribute @s minecraft:movement_speed modifier remove metiers:px_vit1\n'
  'execute unless entity @s[tag=metiers.sk.px5] run attribute @s minecraft:movement_speed modifier remove metiers:px_vit5\n'
  'execute if entity @s[tag=metiers.sk.px1] run attribute @s minecraft:movement_speed modifier add metiers:px_vit1 0.1 add_multiplied_base\n'
  'execute if entity @s[tag=metiers.sk.px5] run attribute @s minecraft:movement_speed modifier add metiers:px_vit5 0.1 add_multiplied_base')
t('Pas léger : Vitesse I, puis plus aucun dégât de chute, puis Vitesse II.', 'Pas léger : +10 % de vitesse, puis plus aucun dégât de chute, puis +20 % (en plus de tes compétences).')
# --- Prestige Marchand Négociant : un cran au-dessus de Magnat
r('refonte/joueur.mcfunction', 'execute if entity @s[tag=metiers.sk.pt5] run effect give @s minecraft:hero_of_the_village infinite 4 true', 'execute if entity @s[tag=metiers.sk.pt5] run effect give @s minecraft:hero_of_the_village infinite 7 true')
r('refonte/joueur.mcfunction', 'execute if entity @s[tag=metiers.sk.pt3,tag=!metiers.sk.pt5] run effect give @s minecraft:hero_of_the_village infinite 2 true', 'execute if entity @s[tag=metiers.sk.pt3,tag=!metiers.sk.pt5] run effect give @s minecraft:hero_of_the_village infinite 6 true')
r('refonte/joueur.mcfunction', 'execute if entity @s[tag=metiers.sk.pt1,tag=!metiers.sk.pt3] run effect give @s minecraft:hero_of_the_village infinite 0 true', 'execute if entity @s[tag=metiers.sk.pt1,tag=!metiers.sk.pt3] run effect give @s minecraft:hero_of_the_village infinite 5 true')
t('Négociant : effet Héros du village I en permanence, puis III, puis V.', 'Négociant : Héros du village VI en permanence, puis VII, puis VIII (au-dessus de Magnat).')
# --- Synergies
r('synergie/tick.mcfunction', f'execute if entity @s[tag=metiers.sk.ymx] {Y0} run effect give @s minecraft:night_vision 15 0 true',
  f'execute if entity @s[tag=metiers.sk.ymx] {Y0} unless entity @s[tag=metiers.sk.m3,tag=!metiers.skoff.m3] run effect give @s minecraft:night_vision 15 0 true')
r('synergie/tick.mcfunction', f'execute if entity @s[tag=metiers.sk.ymx] {Y0} run effect give @s minecraft:resistance 3 0 true',
  f'execute unless entity @s[tag=metiers.sk.ymx] run attribute @s minecraft:max_health modifier remove metiers:ymx_vie\n'
  f'execute unless {Y0[3:]} run attribute @s minecraft:max_health modifier remove metiers:ymx_vie\n'
  f'execute if entity @s[tag=metiers.sk.ymx] {Y0} run attribute @s minecraft:max_health modifier add metiers:ymx_vie 4 add_value')
t('Vision nocturne et Résistance I sous la couche 0.', 'Sous la couche 0 : +2 cœurs, et Vision nocturne si tu n’as pas Nyctalope.')
r('synergie/tick.mcfunction', 'execute if entity @s[tag=metiers.sk.yfc] run effect give @s minecraft:saturation 1 0 true',
  'execute if entity @s[tag=metiers.sk.yfc] run attribute @s minecraft:max_health modifier add metiers:yfc_vie 2 add_value')
t('Saturation : la faim ne descend plus quand tu es rassasié.', '+1 cœur en permanence (la Saturation était déjà donnée par Estomac solide et Endurance).')

t('Set complet (4 pièces) : Force I"', 'Set complet (4 pièces) : +2 dégâts (et tous les bonus d’avant)"')
t('Set complet (4 pièces) : Célérité I"', 'Set complet (4 pièces) : minage +20 %"')
t('Set complet (4 pièces) : Vitesse I"', 'Set complet (4 pièces) : vitesse +10 %"')
t('Set complet (4 pièces) : Régénération I"', 'Set complet (4 pièces) : +1 cœur de plus"')
t('Set complet (4 pièces) : Résistance I"', 'Set complet (4 pièces) : +1 cœur"')
z = zipfile.ZipFile(SRC); o = sys.argv[1]; out = zipfile.ZipFile(o, 'w', zipfile.ZIP_DEFLATED)
vus = {k: [0] * len(v) for k, v in R.items()}; tvus = [0] * len(ALL)
for i in z.infolist():
    d = z.read(i.filename)
    if i.filename in NEW:
        d = NEW[i.filename].encode()
    elif i.filename.endswith(('.mcfunction', '.json')):
        s = d.decode('utf-8')
        for k, (a, b) in enumerate(R.get(i.filename, [])):
            if a in s: vus[i.filename][k] += 1; s = s.replace(a, b)
        for k, (a, b) in enumerate(ALL):
            if a in s: tvus[k] += s.count(a); s = s.replace(a, b)
        d = s.encode('utf-8')
    out.writestr(i, d)
out.writestr('data/metiers/predicate/regen.json', '{\n  "type": "minecraft:entity_properties",\n  "entity": "this",\n  "predicate": {\n    "effects": {\n      "minecraft:regeneration": {}\n    }\n  }\n}\n')
out.close()
ok = True
for f, v in vus.items():
    for k, n in enumerate(v):
        if n == 0: ok = False; print('MANQUÉ', f, R[f][k][0][:90])
for k, n in enumerate(tvus):
    print(n, ALL[k][0][:60]) if n == 0 or True else None
    if n == 0: ok = False
print('OK' if ok else 'ERREURS')
