# Usine à datapacks Minecraft

Ce dépôt sert à fabriquer des datapacks pour Minecraft Java 26.x (vanilla, sans mod ni plugin). Il réunit les sources de chaque pack et un **labo**, c'est-à-dire un serveur local de test.

## Organisation

| Dossier | Contenu |
|---|---|
| `datapacks/<nom>/` | Un pack : ses sources, sa doc et le zip à installer |
| `datapacks/metiers/` | **Métiers** : niveaux, compétences, menus, défis, boss. Voir son [README](datapacks/metiers/README.md) |
| `datapacks/commerce/` | **Commerce** : Écus, comptoirs, marché à prix dynamiques, bourse, fortunes, cristaux. Dépend de Métiers. Voir son [README](datapacks/commerce/README.md) |
| `datapacks/horreur/` | **Horreur** : créatures de cauchemar la nuit et bestiaire. Voir son [README](datapacks/horreur/README.md) |
| `datapacks/compagnons/` | **Compagnons** : 6 compagnons qui se battent et progressent avec le joueur, débloqués par Métiers. Voir son [README](datapacks/compagnons/README.md) |
| `datapacks/industrie_fin/` | **Fin d'Industrie** : Industrie est retiré du serveur (06/12/2026). Ce pack relève les machines de chaque île puis rembourse aux joueurs tout ce qu'ils y ont payé. Voir son [README](datapacks/industrie_fin/README.md). Les sources d'Industrie restent dans l'historique Git |
| `datapacks/boss/` | **Boss** : le Grimoire Vivant et le Corbeau-Épouvantail, boss de serveur modélisés et animés dans leurs propres arènes (dimensions), qui se réveillent toutes les 1 h 30, et 8 boss sauvages qui apparaissent dans le monde selon le biome. Voir son [README](datapacks/boss/README.md) |
| `datapacks/casino/` | **Casino** : une dimension casino où l'on joue ses Écus (machines à sous et jackpot, roulette, blackjack, pile ou face, dés, grattage). Dépend de Commerce. Voir son [README](datapacks/casino/README.md) |
| `labo/outils/badges.py` | Faces dessinées des boutons (essai du 24/11/2026), débranché à la demande de Samuel : plus appelé par les packs, gardé pour mémoire. |
| `metiers_resourcepack.zip` | Resource pack commun à tous les packs, car le serveur n'en impose qu'un. Il reste à la racine parce que son URL est utilisée par le serveur. `python labo\outils\fusion_rp.py` y verse les textures des autres packs (`build/<nom>_rp/`). Le décor des menus en jeu (paysage de nuit animé calculé par un shader à la place du flou, `decor_menu.fsh`) se pose avec `python datapacks\metiers\sources\resourcepack\fond_menus.py metiers_resourcepack.zip`. |
| `datapacks/metiers/sources/resourcepack/interface_finition.py` | Finition de l'interface « Forge », à relancer après `interface_forge.py` : briques ombrées sur la pierre des panneaux, cases creusées en dégradé, niche en dégradé à la place des aplats noirs, boutons pierre sombre et laiton, barre d'action et bossbars à embouts en laiton. S'applique directement au zip : `python datapacks\metiers\sources\resourcepack\interface_finition.py metiers_resourcepack.zip`. |
| `datapacks/metiers/sources/resourcepack/palette.py` | Palette commune des scripts d'interface depuis le 26/11/2026 au soir : briques de deepslate sombres, contours en cuivre, bandeaux clairs sous les titres des panneaux (le jeu y écrit en gris foncé). `interface_finition.py` repart des panneaux de `base_forge/` (sortie d'`interface_forge.py`), on peut donc la relancer autant de fois qu'on veut. |
| `datapacks/metiers/sources/resourcepack/interface_details.py` | Détails de l'interface, à relancer après `interface_finition.py` et avant `interface_animations.py` : cœurs en rubis taillé, gigots rôtis à papillote et plastrons en laiton dessinés dans `hud_icones.py`, infobulles pierre sombre et laiton, onglets, cases à cocher, curseurs, ascenseurs, boutons du tailleur de pierre, du métier à tisser, de la balise et du livre de recettes, lignes de la table d'enchantement. Demande le dossier `gui/sprites` vanilla : `python datapacks\metiers\sources\resourcepack\interface_details.py metiers_resourcepack.zip <vanilla>\assets\minecraft\textures\gui\sprites` |
| `datapacks/metiers/sources/resourcepack/interface_extras.py` | Écran des progrès, notifications, fonds des effets, styles d'infobulle `metiers:<métier>` et `metiers:legendaire` (posés par Métiers sur les outils de métier, cadre doré animé au palier 10) et clic en laiton des boutons (`sons/clic_laiton.ogg`, refait par `sons/sons_interface.py`). À lancer après `interface_details.py`, avec le même dossier vanilla en 2e argument. |
| `datapacks/metiers/sources/resourcepack/interface_animations.py` | Animations discrètes de l'interface, à relancer en dernier : bossbars haute définition (canal en pierre, graduations, reflet qui balaie la barre puis marque une pause), embouts à pierre taillée de la couleur de la barre (fer noirci et braise pour le rouge des boss), crans en laiton, barre d'expérience assortie, éclat lumineux sur le bouton survolé, sélection de la barre d'action qui pulse, flamme du four qui vacille. `python datapacks\metiers\sources\resourcepack\interface_animations.py metiers_resourcepack.zip` |
| `labo/` | Scripts du serveur de test. Voir [labo/LISEZMOI.md](labo/LISEZMOI.md) |

## Ajouter un pack

Créer `datapacks/<nom>/` avec l'une de ces deux formes :

- **Pack écrit à la main** : `datapacks/<nom>/datapack/` contient `pack.mcmeta` et `data/`. Le labo le zippe au déploiement en `<nom>.zip`.
- **Pack généré par script** : `datapacks/<nom>/sources/datapack.py` écrit le pack décompressé dans `datapacks/<nom>/build/<nom>_datapack/` et le zip dans `datapacks/<nom>/<nom>.zip`. C'est le cas de Métiers.

Le labo détecte les packs tout seul (`python labo\outils\labo.py packs`). Il les branche dans son monde par des jonctions : une modification des sources est visible après `lab-reload.bat`, sans zip à refaire.

## Démarrage rapide

```
copy labo\local.exemple.cmd labo\local.cmd    (puis adapter les chemins)
labo\installer.bat
labo\lab-start.bat                            (serveur sur localhost:25566)
labo\lab-reload.bat                           (après chaque modification)
```
