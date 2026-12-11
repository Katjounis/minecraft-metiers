# Fermier : Labour large (11/12/2026). Avec Semeur (f2), labourer à la houe laboure aussi la terre en 9x9 autour
# (même hauteur, seulement si le dessus est libre). Accroupi : un seul bloc, comme d'habitude.
import zipfile, shutil, sys
SRC = '/home/claude/minecraft-metiers/datapacks/metiers/metiers.zip'
F = 'data/metiers/function/f/'
NEW = {}
NEW['data/metiers/tags/block/labourable.json'] = '{\n  "values": ["minecraft:dirt", "minecraft:grass_block", "minecraft:dirt_path"]\n}\n'
NEW[F + 'labour_large.mcfunction'] = '\n'.join([
    'execute if predicate metiers:accroupi run return 0',
    'scoreboard players set #lr m.tmp 0',
    'execute anchored eyes positioned ^ ^ ^ run function metiers:f/labour_rayon']) + '\n'
NEW[F + 'labour_rayon.mcfunction'] = '\n'.join([
    'scoreboard players add #lr m.tmp 1',
    'execute if block ~ ~ ~ minecraft:farmland align xyz run return run function metiers:f/labour_zone',
    'execute if score #lr m.tmp matches ..60 positioned ^ ^ ^0.1 run function metiers:f/labour_rayon']) + '\n'
Z = []
for dx in range(-4, 5):
    for dz in range(-4, 5):
        if dx == 0 and dz == 0: continue
        Z.append(f'execute positioned ~{dx} ~ ~{dz} if block ~ ~ ~ #metiers:labourable if block ~ ~1 ~ #minecraft:air run setblock ~ ~ ~ minecraft:farmland')
Z += ['playsound minecraft:item.hoe.till block @a ~ ~ ~ 1 0.8', 'particle minecraft:block{block_state:"minecraft:dirt"} ~0.5 ~1 ~0.5 3 0.1 3 0 60']
NEW[F + 'labour_zone.mcfunction'] = '\n'.join(Z) + '\n'
OLD_T = 'Planter une graine plante aussi la terre labourée libre en 3x3 autour.'
NEW_T = 'Planter une graine plante aussi la terre labourée libre en 3x3 autour. Labourer à la houe laboure 9x9 autour (accroupi : un seul bloc).'
z = zipfile.ZipFile(SRC); out = zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED); nt = 0; nl = 0
for i in z.infolist():
    d = z.read(i.filename)
    if i.filename.endswith(('.mcfunction', '.json')):
        s = d.decode('utf-8')
        if OLD_T in s: nt += s.count(OLD_T); s = s.replace(OLD_T, NEW_T)
        if i.filename == F + 'laboure.mcfunction':
            s = s.rstrip('\n') + '\nexecute if entity @s[tag=metiers.sk.f2,tag=!metiers.skoff.f2] run function metiers:f/labour_large\n'; nl += 1
        d = s.encode('utf-8')
    out.writestr(i, d)
for n, t in NEW.items(): out.writestr(n, t)
out.close(); print('textes', nt, 'laboure', nl)
