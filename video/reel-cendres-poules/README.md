---
date: 2026-11-29
type: reel
theme: cendres de poêle à bois & poules
tags: [reel, video, astuce, hiver, bain-de-poussiere]
---

# Reel : « Ne jette plus les cendres de ton poêle à bois si tu as des poules ! »

Format : vertical 1080×1920, 30 i/s, 24 s, H.264 + AAC. Fichier : `reel-cendres-poules.mp4`.
Couleurs et police (Nunito) tirées de la charte (`docs/IRIS-design-system.md`).

## Déroulé

| Temps | Plan | Texte à l'écran |
|---|---|---|
| 0:00–0:01 | Nuage de cendres versé (flash-forward) | Ne jette PLUS les cendres de ton poêle 🔥 |
| 0:01–0:04 | Pelle dans le poêle | …si tu as des poules ! 🐔 |
| 0:04–0:07 | Cendres dans le seau | ① Récupère les cendres bien FROIDES (attends 48 h : zéro braise !) |
| 0:07–0:11 | Gros plan cendres | ⚠️ Bois NON traité uniquement (pas de charbon, ni allume-feu, ni bois peint ou vernis) |
| 0:11–0:14 | Vers le poulailler, poule en fond | ② Direction le poulailler |
| 0:14–0:18 | On verse sur la terre | ③ Verse-les dans leur bain de poussière (mélange avec de la terre ou du sable) |
| 0:18–0:21 | Les poules | Elles s'y roulent = adieu poux rouges & parasites ✨ |
| 0:21–0:24 | Fond flouté | ✅ Gratuit ✅ Écolo ✅ Parfait en hiver · 📌 Enregistre l'astuce & envoie-la à un ami qui a des poules ! |

Le son d'origine (ambiance) est gardé et normalisé à bas niveau : ajouter un **son tendance** directement dans Instagram/TikTok, ce qui aide la portée.

## Légende proposée

> Ne jette plus les cendres de ton poêle à bois 🔥 tes poules vont t'en remercier 🐔
>
> En hiver, c'est l'astuce gratuite pour leur bain de poussière : les poules s'y roulent et ça les aide à se débarrasser des poux rouges et autres parasites.
>
> ✅ Cendres bien froides (48 h minimum)
> ✅ Bois NON traité uniquement : pas de charbon, de briquettes, d'allume-feu ni de bois peint
> ✅ Mélange-les avec de la terre ou du sable, dans un coin abrité de la pluie
>
> 📌 Enregistre ce post pour cet hiver et envoie-le à quelqu'un qui a des poules !
>
> #poules #poulesaujardin #poulailler #astucejardin #poeleabois #cendres #zerodechet #bainsdepoussiere #pouxrouges #eleverdespoules #jardinageecologique #astuceeco

Accroche alternative (tests A/B) : « 90 % des gens jettent ça… alors que leurs poules en raffolent 🐔 »

## Refaire le rendu

```bash
python3 overlays.py <dossier_sortie_overlays> <dossier_polices_nunito>
bash render.sh <sortie.mp4>
```

Les chemins des rushes sont en haut de `render.sh`. Nunito vient du paquet npm `@fontsource/nunito@5.0.17`.
