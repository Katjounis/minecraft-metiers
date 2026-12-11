# -*- coding: utf-8 -*-
"""Moteur de construction de la dimension casino:casino.

À partir d'un Monde rempli (monde.py) :
  - découpe la grille en tuiles TUILE x TUILE (x, z) sur la hauteur utile de chaque tuile ;
  - écrit un fichier structure .nbt (gzip) par tuile non vide : data/casino/structure/tuile_I_J.nbt ;
  - écrit la pose progressive : une machine à états (scores #vt / #vph / #vw ca.t) qui, tuile par tuile,
    charge la zone (forceload), attend qu'elle soit chargée, la vide (fill air par tranches de 32 de haut),
    tue les entités casino.e de la zone, pose la tuile (place template), invoque les entités M.DEC de la zone,
    puis libère la zone. Barre de progression (bossbar casino:ville) visible de tous.
API :
  ecrire(M, root, ns, fn, dim, data_version) -> (version, nb_tuiles)
     root : dossier du datapack décompressé ; fn(nom, lignes) : écrit data/<ns>/function/<nom>.mcfunction.
     version : entier positif (empreinte du contenu) ; la ville se reconstruit quand il change.
Fonctions créées : <ns>:ville/preparer (lance la pose), <ns>:ville/pas (un pas, appelé par ville/tick),
<ns>:ville/tick, <ns>:ville/t/<k> (pose de la tuile k), <ns>:ville/fl/<k> (chargement), <ns>:ville/fin.
"""
import gzip, io, os, struct, zlib
import numpy as np
import monde

TUILE = 32


# ------------------------------------------------------------------ écriture NBT (big endian, gzip)
def _s(t):
    b = t.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _tag_nom(tid, nom):
    return bytes([tid]) + _s(nom)


def _compound_etat(nom, props):
    """Entrée de palette : {Name:"...", Properties:{k:"v"}}."""
    out = _tag_nom(8, "Name") + _s(nom)
    if props:
        out += _tag_nom(10, "Properties")
        for k, v in props:
            out += _tag_nom(8, k) + _s(v)
        out += b"\x00"
    return out + b"\x00"


def _decouper(b):
    if "[" in b:
        nom, reste = b.split("[", 1)
        props = [tuple(p.split("=", 1)) for p in reste.rstrip("]").split(",") if p]
    else:
        nom, props = b, []
    if "{" in nom:
        raise ValueError(f"données de bloc (NBT) non gérées par le moteur : {b}")
    return nom, props


def structure_nbt(size, palette, pos, etats, data_version):
    """size (sx,sy,sz) ; palette : liste de chaînes bloc ; pos : array (n,3) int ; etats : array (n,) int."""
    out = io.BytesIO()
    out.write(_tag_nom(10, ""))
    out.write(_tag_nom(3, "DataVersion") + struct.pack(">i", data_version))
    out.write(_tag_nom(9, "size") + bytes([3]) + struct.pack(">i", 3) + struct.pack(">3i", *size))
    out.write(_tag_nom(9, "palette") + bytes([10]) + struct.pack(">i", len(palette)))
    for b in palette:
        out.write(_compound_etat(*_decouper(b)))
    out.write(_tag_nom(9, "entities") + bytes([10]) + struct.pack(">i", 0))
    n = len(etats)
    out.write(_tag_nom(9, "blocks") + bytes([10]) + struct.pack(">i", n))
    if n:
        # enregistrement fixe : pos (liste de 3 int) + state (int) + fin de compound
        rec = np.dtype([("t1", "u1"), ("l1", ">u2"), ("n1", "S3"), ("lt", "u1"), ("ln", ">i4"), ("p", ">i4", (3,)),
                        ("t2", "u1"), ("l2", ">u2"), ("n2", "S5"), ("s", ">i4"), ("end", "u1")])
        a = np.zeros(n, dtype=rec)
        a["t1"] = 9; a["l1"] = 3; a["n1"] = b"pos"; a["lt"] = 3; a["ln"] = 3; a["p"] = pos
        a["t2"] = 3; a["l2"] = 5; a["n2"] = b"state"; a["s"] = etats; a["end"] = 0
        out.write(a.tobytes())
    out.write(b"\x00")
    return gzip.compress(out.getvalue(), mtime=0)


# ------------------------------------------------------------------ lecture NBT (contrôle)
def lire_nbt(data):
    b = gzip.decompress(data)
    i = [0]

    def u(fmt):
        v = struct.unpack_from(fmt, b, i[0]); i[0] += struct.calcsize(fmt); return v[0]

    def chaine():
        n = u(">H"); s = b[i[0]:i[0] + n].decode("utf-8"); i[0] += n; return s

    def val(t):
        if t == 1: return u(">b")
        if t == 2: return u(">h")
        if t == 3: return u(">i")
        if t == 4: return u(">q")
        if t == 5: return u(">f")
        if t == 6: return u(">d")
        if t == 8: return chaine()
        if t == 9:
            et = u(">B"); n = u(">i"); return [val(et) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = u(">B")
                if tt == 0: return d
                k = chaine(); d[k] = val(tt)
        raise ValueError(t)
    t = u(">B"); chaine()
    return val(t)


# ------------------------------------------------------------------ découpage et fonctions
def ecrire(M, root, ns, fn, dim, data_version):
    g = M.g
    sx, sy, sz = g.shape
    dossier = os.path.join(root, "data", ns, "structure")
    os.makedirs(dossier, exist_ok=True)
    tuiles = []          # (k, i, j, x0, z0, ylo, yhi, nom ou None)
    empreinte = zlib.crc32(b"casino")
    dec_par = {}
    # 12/12/2026 : l'eau est posée à part, en dernier, quand toute la ville est en place (sinon elle coule dans les tuiles
    # pas encore posées et déborde sur les sols)
    eau_ids = np.array([k for k, b in enumerate(M.pal) if b and b.split("[")[0] in ("minecraft:water", "minecraft:bubble_column")], dtype=np.uint16)
    eaux = []
    for (x, z, cmd) in M.DEC:
        i = min(max((int(x) - monde.X0) // TUILE, 0), (sx - 1) // TUILE)
        j = min(max((int(z) - monde.Z0) // TUILE, 0), (sz - 1) // TUILE)
        dec_par.setdefault((i, j), []).append(cmd)
    for i in range((sx + TUILE - 1) // TUILE):
        for j in range((sz + TUILE - 1) // TUILE):
            bloc_tout = g[i * TUILE:(i + 1) * TUILE, :, j * TUILE:(j + 1) * TUILE]
            m_eau = np.isin(bloc_tout, eau_ids)
            bloc = np.where(m_eau, 0, bloc_tout).astype(np.uint16)
            if m_eau.any():
                eaux.append((i, j, np.where(m_eau, bloc_tout, 0).astype(np.uint16)))
            nz = np.nonzero(bloc)
            dec = dec_par.get((i, j), [])
            if len(nz[0]) == 0 and not dec:
                continue
            x0, z0 = monde.X0 + i * TUILE, monde.Z0 + j * TUILE
            nom = None
            ylo = yhi = monde.Y0
            if len(nz[0]):
                ylo_i, yhi_i = int(nz[1].min()), int(nz[1].max())
                ids = bloc[nz]
                uniq, inv = np.unique(ids, return_inverse=True)
                palette = [M.pal[int(u)] for u in uniq]
                pos = np.stack([nz[0], nz[1] - ylo_i, nz[2]], axis=1).astype(np.int32)
                size = (bloc.shape[0], yhi_i - ylo_i + 1, bloc.shape[2])
                data = structure_nbt(size, palette, pos, inv.astype(np.int32), data_version)
                nom = f"tuile_{i}_{j}"
                open(os.path.join(dossier, nom + ".nbt"), "wb").write(data)
                empreinte = zlib.crc32(data, empreinte)
                ylo, yhi = monde.Y0 + ylo_i, monde.Y0 + yhi_i
            for c in dec:
                empreinte = zlib.crc32(c.encode("utf-8"), empreinte)
            tuiles.append((len(tuiles), i, j, x0, z0, ylo, yhi, nom, dec))
    for i, j, bloc in eaux:
        nz = np.nonzero(bloc)
        ylo_i, yhi_i = int(nz[1].min()), int(nz[1].max())
        uniq, inv = np.unique(bloc[nz], return_inverse=True)
        palette = [M.pal[int(u)] for u in uniq]
        pos = np.stack([nz[0], nz[1] - ylo_i, nz[2]], axis=1).astype(np.int32)
        data = structure_nbt((bloc.shape[0], yhi_i - ylo_i + 1, bloc.shape[2]), palette, pos, inv.astype(np.int32), data_version)
        nom = f"eau_{i}_{j}"
        open(os.path.join(dossier, nom + ".nbt"), "wb").write(data)
        empreinte = zlib.crc32(data, empreinte)
        tuiles.append((len(tuiles), i, j, monde.X0 + i * TUILE, monde.Z0 + j * TUILE, monde.Y0 + ylo_i, monde.Y0 + yhi_i, nom, "eau"))
    version = (empreinte & 0x3FFFFFFF) + 1
    n = len(tuiles)
    S = "scoreboard players"
    for k, i, j, x0, z0, ylo, yhi, nom, dec in tuiles:
        x1, z1 = x0 + TUILE - 1, z0 + TUILE - 1
        fn(f"ville/fl/{k}", [f"forceload add {x0} {z0} {x1} {z1}"])
        if dec == "eau":
            fn(f"ville/t/{k}", [f"forceload add {x0} {z0} {x1} {z1}", f"place template {ns}:{nom} {x0} {ylo} {z0}",
                                f"forceload remove {x0} {z0} {x1} {z1}"])
            fn(f"ville/ok/{k}", [f"execute if loaded {x0} {monde.Y0} {z0} if loaded {x1} {monde.Y0} {z1} run {S} set #vok ca.t 1"])
            continue
        T = [f"forceload add {x0} {z0} {x1} {z1}",
             f"kill @e[tag=casino.e,x={x0},y={monde.Y0},z={z0},dx={TUILE - 1},dy={monde.Y1 - monde.Y0},dz={TUILE - 1}]"]
        for y in range(monde.Y0, monde.Y1 + 1, 32):
            T.append(f"fill {x0} {y} {z0} {x1} {min(y + 31, monde.Y1)} {z1} minecraft:air")
        if nom:
            T.append(f"place template {ns}:{nom} {x0} {ylo} {z0}")
        T += list(dec)
        T.append(f"forceload remove {x0} {z0} {x1} {z1}")
        fn(f"ville/t/{k}", T)
        # coin témoin pour savoir si la zone est chargée
        fn(f"ville/ok/{k}", [f"execute if loaded {x0} {monde.Y0} {z0} if loaded {x1} {monde.Y0} {z1} run {S} set #vok ca.t 1"])
    fn("ville/preparer", [
        f"{S} set #vt ca.t 0", f"{S} set #vph ca.t 0", f"{S} set #vw ca.t 0", f"{S} set #vb ca.t 1",
        f"{S} set #vn ca.t {n}",
        'bossbar add casino:ville {text:"Construction du casino",color:"light_purple"}',
        "bossbar set casino:ville color purple", f"bossbar set casino:ville max {max(n, 1)}", "bossbar set casino:ville value 0",
        "bossbar set casino:ville players @a", "bossbar set casino:ville visible true",
        f"execute in {dim} run forceload remove all"])
    fn("ville/reconstruire", [f"{S} set #salle ca.ver 0", f"function {ns}:ville/preparer"])
    # un pas par tick : phase 0 = charger la tuile, phase 1 = attendre qu'elle soit chargée, puis poser
    fn("ville/tick", [f"execute if score #vb ca.t matches 1 run function {ns}:ville/pas"])
    fn("ville/pas", [
        f"execute if score #vt ca.t >= #vn ca.t run return run function {ns}:ville/fin",
        f"execute store result storage {ns}:t vk int 1 run {S} get #vt ca.t",
        f"execute if score #vph ca.t matches 0 run {S} set #vw ca.t 0",
        f"execute if score #vph ca.t matches 0 in {dim} run function {ns}:ville/fl_m with storage {ns}:t",
        f"execute if score #vph ca.t matches 0 run return run {S} set #vph ca.t 1",
        f"{S} add #vw ca.t 1",
        f"{S} set #vok ca.t 0",
        f"execute in {dim} run function {ns}:ville/ok_m with storage {ns}:t",
        # au bout de 100 ticks sans chargement, on pose quand même (place template dira si ça rate)
        f"execute if score #vok ca.t matches 0 if score #vw ca.t matches ..100 run return 0",
        f"execute in {dim} run function {ns}:ville/t_m with storage {ns}:t",
        f"{S} add #vt ca.t 1", f"{S} set #vph ca.t 0",
        "execute store result bossbar casino:ville value run scoreboard players get #vt ca.t"])
    fn("ville/fl_m", [f"$function {ns}:ville/fl/$(vk)"])
    fn("ville/ok_m", [f"$function {ns}:ville/ok/$(vk)"])
    fn("ville/t_m", [f"$function {ns}:ville/t/$(vk)"])
    fn("ville/fin", [f"{S} set #vb ca.t 0", f"{S} set #salle ca.ver {version}", "bossbar remove casino:ville",
                     f"execute in {dim} run forceload remove all",
                     f"execute as @a at @s if dimension {dim} run function {ns}:arrivee_tp",
                     'tellraw @a [{text:"[Casino] ",color:"light_purple",bold:true},{text:"La ville du casino est prête. Commerce > Plus > Casino.",color:"gray",bold:false}]'])
    return version, n
