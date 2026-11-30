---
date: 2026-11-30
type: video-tiktok
tags: [tiktok, bilan-ponte, novembre-2026]
---

# Vidéo TikTok : bilan de novembre 2026

Fichier : `bilan-novembre-2026.mp4` (1080x1920, 28 s, 30 fps, avec voix off).
Régénérer : `python3 render.py sources bilan-novembre-2026.mp4 /tmp sources/voix-off.m4a`

La voix off (`sources/voix-off.m4a`) est montée à partir de 3 morceaux (`VO_KEEP` dans `render.py`). Cela supprime le blanc de tête, le faux départ « 10 œufs de moins… » (~17,6 s) et le « mais 387 œufs » dit deux fois (~23 s). Le son est normalisé à -14 LUFS.

Vidéos : les plans viennent de `sources/rushs-A.mp4` et `sources/rushs-B.mp4`, deux exports CapCut non versionnés car trop lourds. Le découpage par scène est dans `SCENE_CLIPS` (`render.py`) :
- accroche : l'œuf au nid, puis la main qui le prend ;
- Tenders : A 14,6–17,6 s et B 2,0–3,8 s ;
- Bouton d'Or : A 18,0–21,6 s ;
- Nuggets : A 11,4–14,2 s, au ralenti ;
- fin : œuf en main avec les poules derrière.

## Chiffres

| Poule | Nov. | Oct. | Sept. | Commentaire |
|---|---|---|---|---|
| Tenders | 30 | 27 | 23 | progression constante |
| Bouton d'Or | 2 | 15 | 15 | en mue |
| Nuggets | 0 | 0 | 0 | n'a jamais pondu en 1 an (vieille poule) |
| **Total** | **32** | **42** | **38** | -24 % vs octobre |

Cumul depuis novembre 2025 : 387 œufs.

> ⚠️ Dans le tableur, la ligne TOTAL affiche une valeur de 156,50 €. Pourtant la somme des valeurs mensuelles (387 œufs × 0,50 €) donne 193,50 €. La formule exclut probablement certaines lignes. La vidéo n'affiche donc aucun montant en euros.

## Ce qu'on a appris de la vidéo d'octobre

- 1 144 vues, dont 80 % depuis « Pour toi » : l'algorithme a bien diffusé la vidéo.
- La plupart des spectateurs ont décroché à 0:02. Temps moyen de visionnage : 10 s. Seuls 5,6 % ont vu la vidéo jusqu'au bout.
- Les vues sont arrivées quasiment toutes le jour J (~800), puis presque plus rien.

## Choix de montage qui en découlent

1. **Accroche dès la 1re seconde** : « 32 ŒUFS… dont 30 pondus par UNE SEULE POULE 🤯 ». Le chiffre et le mystère arrivent avant 0:02.
2. **Vidéo courte (~30 s)** : un taux de visionnage complet plus élevé.
3. **Une scène par poule (~4 s)**, avec un compteur animé : chaque scène relance l'attention.
4. **Barre de progression en haut** : le spectateur voit que la fin approche.
5. **Fin avec une question** (« Et toi, combien d'œufs en novembre ? 👇 ») pour faire monter les commentaires (26 en octobre).

## À faire dans TikTok avant de publier

- La voix off est intégrée. Si tu ajoutes un son tendance, mets-le autour de 15–20 % du volume.
- Couverture : importer `couverture-bilan-novembre-2026.jpg` (« Modifier la couverture » → « Importer »). Elle est générée par `python3 cover.py sources/cover-fond.png couverture-bilan-novembre-2026.jpg`.
- Légende proposée :

> 🥚 BILAN DE NOVEMBRE : 32 œufs ! Tenders a pondu 30 œufs à elle seule 🏆, Bouton d'Or est en pleine mue 🪶 et Nuggets… est toujours à la retraite 👵 Et chez vous, ça pond encore en novembre ? 👇
> #poules #poulespondeuses #poulailler #oeufsfrais #bilanponte #muepoule #poulesaujardin #jardin #viealacampagne

## Pistes pour décembre

- Filmer 4–5 s de plus sur Nuggets : son plan est ralenti faute de longueur.
- Faire une vidéo dédiée à la mue de Bouton d'Or (sujet très recherché en hiver).

## Script de la voix off

1. « 32 œufs ce mois-ci… et 30 viennent d'une seule poule ! »
2. « Tenders, c'est la machine : 23 en septembre, 27 en octobre… et 30 en novembre ! »
3. « Bouton d'Or, elle, seulement 2… normal, elle est en pleine mue. »
4. « Et Nuggets… zéro. Depuis un an ! C'est ma petite retraitée, mais c'est la plus chouchoutée. »
5. « 10 œufs de moins qu'en octobre : les jours raccourcissent et la mue passe par là. Mais 387 œufs en un an, quand même ! »
6. « Et chez toi, ça pond encore ? Dis-le-moi en commentaire, et abonne-toi pour le bilan de décembre ! »
