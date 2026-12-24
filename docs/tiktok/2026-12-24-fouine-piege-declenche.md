---
date: 2026-12-24
type: tiktok
sujet: fouine
statut: monté, à publier
tags: [tiktok, fouine, piège, montage]
---

# TikTok — « Le piège s'est déclenché… mais elle s'est échappée » (24/12/2026)

Suite de la vidéo du 19/12/2026 (« Elle a attendu 21 jours… pour un os de jambonneau 🦴😳 »).

## Rush

- Caméra IR du jardin, 24/12/2026 à 01:18:09 → 01:18:19 (10,3 s, 1920x1080, 25 i/s).
- 0 → 6,7 s : la fouine renifle, s'approche de la cage-piège.
- 7,0 s : tête dans la cage. 7,12 s : la trappe se déclenche, la cage pivote.
- 7,12 → 7,36 s : elle recule et sort du champ (≈ 0,2 s). Le bruit du claquement arrive ~0,15 s après l'image.
- 7,4 → 10,3 s : la cage fermée et vide.

## Ce que disent les stats de la vidéo précédente

| Indicateur | Valeur | Conséquence pour le montage |
|---|---|---|
| Vues | 37K, dont 99,3 % via « Pour toi » | L'algorithme pousse le sujet : enchaîner avec la suite rapidement |
| Décrochage | la plupart à 0:02 | Accroche dès la 1re seconde : fouine visible + gros texte |
| Vue complète | 48,4 %, temps moyen 9,8 s pour 8 s | Les gens revoient : garder la vidéo courte (~12 s) |
| Non-abonnés | 98 %, seulement 11 nouveaux abonnés | Ajouter un appel clair à s'abonner + effet « série » |
| Recherches | « mes poules au jardin » 28,6 %, « fouine » / « fouine attaque de poule » | Nom de la marque à l'écran + ces mots dans la légende |
| Public | 86 % France, 60 % de 45 ans et plus, 76 % d'hommes | Textes en français, gros et lisibles |

## Montage (11,8 s, 1080x1920)

| Temps | Plan | Texte |
|---|---|---|
| 0,0 – 1,9 | Approche accélérée ×1,3, zoom lent | ELLE EST REVENUE 😳 / cette nuit, 1h18… |
| 1,9 – 3,6 | idem | Le piège est tendu 🪤 |
| 3,6 – 5,2 | idem | Allez… rentre 🤞 |
| 5,2 – 6,6 | Ralenti ×0,3, zoom serré sur l'entrée de la cage, battements de cœur | ENCORE UN PEU… |
| 6,6 – 6,8 | Vitesse réelle, flash blanc, secousse, boum | CLAC ! |
| 6,8 – 7,8 | Ralenti ×0,3 de l'évasion, son grave | ⏪ RALENTI ×0,3 / …ET ELLE S'ÉCHAPPE 😱 |
| 7,8 – 8,8 | Arrêt sur image, cercle rouge sur la tête | 0,2 SECONDE. / trop rapide 😤 |
| 8,8 – 10,2 | Cage vide, zoom lent | Piège déclenché… cage vide 😩 |
| 10,2 – 11,8 | idem | LA REVANCHE CE SOIR ? 🥊 / abonne-toi pour la suite 🐔 |

Logo « 🐔 Mes Poules au Jardin » en bas pendant toute la vidéo. Son de la caméra conservé, normalisé à -14 LUFS.

Pour refaire le montage : `tiktok/montage/overlays.js` (textes en PNG via Playwright) puis `tiktok/montage/render.py` (image, son, encodage). Polices : `@fontsource/montserrat` et `@fontsource/anton` (npm).

## Couverture

![[2026-12-24-couverture-fouine.jpg]]

Image à 7,12 s : la fouine recule, l'œil brille, la cage bascule. Textes : « CAMÉRA DE NUIT · 1H18 », « LE PIÈGE A SAUTÉ… 🪤 », bandeau rouge « MAIS ELLE… », « s'échappe en 0,2 s 😱 ». Les textes restent dans la zone centrale 3:4 visible dans la grille du profil.

Pour la refaire : extraire l'image (`ffmpeg -ss 7.12 -frames:v 1`), recadrer x=330 sur 608x1080, agrandir en 1080x1920 avec contraste et vignette, puis `node tiktok/montage/cover.js FONTS bg.png sortie.jpg`.

## Publication

**Légende proposée :**
> Le piège s'est déclenché cette nuit… et la fouine s'est échappée en 0,2 seconde 😤🪤 Ce soir, la revanche. Abonne-toi pour voir la suite 🐔
> #fouine #fouineattaque #poules #poulesaujardin #mespoulesaujardin #poulailler #piege #cameradesurveillance #nature

- Publier **aujourd'hui** : le texte final dit « ce soir ».
- Mettre un son tendance en fond dans TikTok à 10–20 % du volume, en gardant le son d'origine (le claquement).
- Épingler un commentaire avec le lien vers l'épisode précédent ; répondre aux commentaires en vidéo.
- Réglementation du piégeage de la fouine (déclaration en mairie, visite quotidienne de la cage, statut ESOD selon le département) : à vérifier avant d'en parler dans les commentaires.
