# Veine (Mineur) et Filon : parcours en largeur (les blocs les plus proches d'abord) au lieu d'un parcours en profondeur
# qui partait en serpent. Veine (pierres) : 6 faces seulement ; Filon (minerais) : 26 voisins (veines en diagonale).
import zipfile, shutil, re, sys
SRC = '/home/claude/minecraft-metiers/datapacks/metiers/metiers.zip'
P = 'data/metiers/function/m/'
z = zipfile.ZipFile(SRC)
files = {n: z.read(n).decode() for n in z.namelist() if n.startswith(P) and re.match(r'.*/(veine|filon)_.*_(voisins|bloc)\.mcfunction$', n)}
NEW = {}; CH = {}
kinds = set()
for n in files:
    m = re.match(r'.*/(veine|filon)_(.*)_(voisins|bloc)\.mcfunction$', n); kinds.add((m.group(1), m.group(2)))
for fam, k in sorted(kinds):
    base = f'{P}{fam}_{k}'
    vois = files[base + '_voisins.mcfunction'].splitlines(); bloc = files[base + '_bloc.mcfunction'].splitlines()
    assert bloc[-1].strip() == f'function metiers:m/{fam}_{k}_voisins', bloc[-1]
    # bloc sans la récursion : on pose un marqueur pour la couche suivante
    NEW[base + '_b2.mcfunction'] = '\n'.join(bloc[:-1] + ['summon minecraft:marker ~ ~ ~ {Tags:["metiers.vfn"]}']) + '\n'
    V = []
    for l in vois:
        mm = re.search(r'positioned ~(-?\d+) ~(-?\d+) ~(-?\d+)', l)
        nz = sum(1 for g in mm.groups() if g != '0')
        if fam == 'veine' and nz != 1: continue          # pierres : faces seulement
        V.append(l.replace(f'function metiers:m/{fam}_{k}_bloc', f'function metiers:m/{fam}_{k}_b2'))
    NEW[base + '_v2.mcfunction'] = '\n'.join(V) + '\n'
    NEW[base + '_couche.mcfunction'] = '\n'.join([
        'tag @e[type=minecraft:marker,tag=metiers.vfn] add metiers.vfc',
        'tag @e[type=minecraft:marker,tag=metiers.vfc] remove metiers.vfn',
        f'execute at @e[type=minecraft:marker,tag=metiers.vfc] run function metiers:m/{fam}_{k}_v2',
        'kill @e[type=minecraft:marker,tag=metiers.vfc]',
        f'execute if score #fn m.tmp < #fmax m.tmp if entity @e[type=minecraft:marker,tag=metiers.vfn] run function metiers:m/{fam}_{k}_couche']) + '\n'
    NEW[base + '_bfs.mcfunction'] = '\n'.join([
        'kill @e[type=minecraft:marker,tag=metiers.vfn]', 'kill @e[type=minecraft:marker,tag=metiers.vfc]',
        'summon minecraft:marker ~ ~ ~ {Tags:["metiers.vfn"]}',
        f'function metiers:m/{fam}_{k}_couche',
        'kill @e[type=minecraft:marker,tag=metiers.vfn]', 'kill @e[type=minecraft:marker,tag=metiers.vfc]']) + '\n'
o = sys.argv[1]; out = zipfile.ZipFile(o, 'w', zipfile.ZIP_DEFLATED); nrep = 0
for i in z.infolist():
    d = z.read(i.filename)
    if i.filename in (P + 'veine_depart.mcfunction', P + 'filon_depart.mcfunction'):
        s = d.decode(); s2 = re.sub(r'run function metiers:m/(veine|filon)_([a-z_]+)_voisins', r'run function metiers:m/\1_\2_bfs', s)
        nrep += s.count('_voisins') - s2.count('_voisins'); d = s2.encode()
    out.writestr(i, d)
for n, t in NEW.items(): out.writestr(n, t)
out.close(); print(len(kinds), 'types,', nrep, 'appels remplacés,', len(NEW), 'fichiers ajoutés')
