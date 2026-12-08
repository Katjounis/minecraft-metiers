# -*- coding: utf-8 -*-
# Objets de la 26.2 (« Chaos Cubed », grottes de soufre) absents de donnees_26.1.json (08/12/2026).
# Ils s'ajoutent aux listes d'objets et de blocs de la 26.1 partout où elles sont lues (ajouts.py, coherence.py,
# datapack.py). Ids d'après le journal des modifications et le wiki de la 26.2 (le serveur tourne en 26.3).
SETS = []
for base in ("sulfur", "cinnabar"):
    SETS += [base, f"{base}_stairs", f"{base}_slab", f"{base}_wall",
             f"polished_{base}", f"polished_{base}_stairs", f"polished_{base}_slab", f"polished_{base}_wall",
             f"{base}_bricks", f"{base}_brick_stairs", f"{base}_brick_slab", f"{base}_brick_wall",
             f"chiseled_{base}"]
BLOCS_262 = SETS + ["potent_sulfur", "sulfur_spike"]
ITEMS_262 = BLOCS_262 + ["music_disc_bounce", "sulfur_cube_bucket"]
