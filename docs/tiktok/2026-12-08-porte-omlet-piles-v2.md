---
date: 2026-12-08
projet: mespoulesaujardin
canal: TikTok
video: "Petit entretien du jour dans le poulailler : piles de la porte automatique Omlet"
publiee: 2026-10-01
tags: [tiktok, montage, omlet, porte-automatique, analyse-stats]
---

# TikTok : porte Omlet, piles rechargées (v2 remontée)

## Stats de la v1 (au 07/12/2026)

| Indicateur | Valeur | Lecture |
|---|---|---|
| Vues | 964 | 71 % via « Pour toi » : l'algorithme l'a testée |
| Durée | 29,8 s | trop longue pour un tuto aussi simple |
| Visionnage moyen | 8,22 s (28 %) | décrochage massif |
| Vue en entier | 5,2 % | faible ; la fin CapCut noire (2 s) n'aide pas |
| Décrochage | 0:02 | l'accroche « Aujourd'hui, petit entretien… » ne retient pas |
| J'aime / commentaires | 46 / 23 | très bon taux de commentaires (2,4 %) |
| Mot le plus fréquent dans les commentaires | « panneau solaire » (3) | le public veut comparer piles et solaire |
| Audience | 65 % femmes, 25-54 ans, 86 % France | |

## Diagnostic

1. **Accroche faible** : les 2,7 premières secondes n'annoncent ni problème ni promesse. La meilleure phrase de la vidéo (« une porte automatique sans batterie, ça devient beaucoup moins automatique ») arrivait seulement à 4 s.
2. **Blancs** entre les phrases (0,3 à 0,6 s chacun).
3. **Fin inutile** : « abonne-toi pour d'autres vidéos, à bientôt » suivi de l'écran noir CapCut (environ 3,5 s), ce qui tue la boucle et le taux de visionnage complet.
4. **Numérotation incohérente** : on passe de « 1 J'ouvre le boîtier » à « 4 Je vérifie les réglages ».
5. **Occasion manquée** : le sujet « panneau solaire » ressort spontanément en commentaire.

## Ce que fait la v2 (18,1 s au lieu de 29,8 s)

- **0-2,5 s, nouvelle accroche** : carton « TA PORTE AUTO NE S'OUVRE PLUS ? » sur les poules et le tournevis. La voix démarre directement sur « Porte automatique sans batterie, ça devient beaucoup moins automatique ». Les anciens sous-titres sont floutés et remplacés.
- Tous les blancs entre les phrases sont coupés.
- Vitesse ×1,08, voix non déformée (atempo).
- « 4 » remplacé par « 3 » (suivi image par image, animation de sortie comprise).
- Fin sur la question, avec le carton « PILES OU PANNEAU SOLAIRE ? » et « Dis-le-moi en commentaire ». Plus de « abonne-toi » ni d'écran CapCut : la vidéo boucle directement sur l'accroche.
- Son normalisé à -14 LUFS (standard TikTok), image en 1080×1920.

Fichiers :
- montage : [scripts/2026-10-01-porte-omlet-v2-render.sh](scripts/2026-10-01-porte-omlet-v2-render.sh) (ffmpeg)
- suivi du « 4 » → « 3 » : [scripts/2026-10-01-porte-omlet-v2-track-keycap.py](scripts/2026-10-01-porte-omlet-v2-track-keycap.py)

## Couverture

1080×1920. Fond : la première image de la vidéo (poules et tournevis, sans texte incrusté). Médaillon : les piles rechargées. Textes : « TUTO PORTE OMLET », « PORTE AUTO EN PANNE ? », « JUSTE LES PILES ! et c'est reparti ! ».
Tout le texte tient dans la zone visible de la grille du profil (recadrage 3:4 au centre, y de 240 à 1680).
Script : [scripts/2026-10-01-porte-omlet-v2-cover.py](scripts/2026-10-01-porte-omlet-v2-cover.py)

## Légende proposée pour la republication

> Porte automatique qui ne s'ouvre plus ? 🔋 Neuf fois sur dix, ce sont juste les piles. 3 vis, des piles rechargées, on vérifie les réglages, et c'est reparti 🐔
> Et vous : piles ou panneau solaire ? 👇
>
> #poules #poulailler #porteautomatique #omlet #pouleauxjardin #astucepoulailler

(Retiré : #omelette (hors sujet) et #sécurité (trop générique).)

## Conseils de publication

- Republier en **nouvelle vidéo** (pas en remplacement), à un autre jour, et garder la v1 en ligne.
- Épingler un commentaire : « Team piles ou team panneau solaire ? »
- **Vidéo suivante toute trouvée** : répondre en vidéo au commentaire « panneau solaire » (piles vs solaire sur la porte Omlet, autonomie, coût). C'est le sujet qui fait réagir.
- Pour les prochains tournages : commencer par le problème ou le résultat (la porte qui s'ouvre) dès la première seconde, et finir sans écran de sortie CapCut.

## Limites

- La voix d'origine est conservée, sans réenregistrement. L'accroche réutilise la phrase « porte automatique sans batterie… » prise plus loin dans la vidéo.
- Les sous-titres d'origine sont incrustés dans l'image : les coupes ont été calées sur leur affichage.
