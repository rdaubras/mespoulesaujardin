# Reel : « Ne jette plus les cendres de ton poêle à bois si tu as des poules ! »

Format : vertical 1080×1920, 30 i/s, 24 s, H.264 + AAC, avec voix off (-14 LUFS). Fichier : `reel-cendres-poules.mp4`.
Couleurs et police (Nunito) tirées de la charte (`docs/IRIS-design-system.md`).

## Déroulé (calé sur la voix off)

| Temps | Plan | Voix off | Texte à l'écran |
|---|---|---|---|
| 0:00–0:01 | Nuage de cendres (flash-forward) | « Stop ! Ne jette plus les cendres de ton poêle… » | Ne jette PLUS les cendres de ton poêle 🔥 |
| 0:01–0:04 | Pelle dans le poêle | « …si tu as des poules ! » | …si tu as des poules ! 🐔 (apparaît sur la phrase) |
| 0:04–0:07 | Cendres dans le seau | « Récupère-les bien froides : attends au moins 48 heures. » | ① Récupère les cendres bien FROIDES |
| 0:07–0:11 | Gros plan cendres | « Seulement du bois non traité. Pas de charbon, ni de bois peint. » | ⚠️ Bois NON traité uniquement |
| 0:11–0:13 | Vers le poulailler | « Ensuite, direction le poulailler. » | ② Direction le poulailler |
| 0:13–0:16 | On verse | « Verse-les dans leur coin de bain de poussière, avec un peu de terre. » | ③ Verse-les dans leur bain de poussière |
| 0:16–0:19 | Les poules | « Elles vont s'y rouler, et ça les aide contre les poux rouges. » | Elles s'y roulent = stop aux poux rouges & parasites ✨ |
| 0:19–0:24 | Fond flouté | « Gratuit, écolo, parfait en hiver. Enregistre l'astuce ! » | ✅ Gratuit / ✅ Écolo / ✅ Parfait en hiver apparaissent au fil de la voix, puis 📌 Enregistre l'astuce… |

Voix : prise 1 jusqu'à « poux rouges », puis 2e prise de la fin (elle était enregistrée deux fois). Débruitage léger, compression et normalisation ; l'ambiance d'origine reste en fond, très bas. Une musique tendance peut être ajoutée à faible volume dans l'appli.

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

Les chemins des rushes et de la voix off sont en haut de `render.sh`. Nunito vient du paquet npm `@fontsource/nunito@5.0.17`.
