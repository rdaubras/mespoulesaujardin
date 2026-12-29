# Vidéo — Mon astuce à 0 € pour occuper mes poules

Format vertical 1080×1920, 30 i/s, **20 s**, H.264 + AAC, environ −14 LUFS (niveau TikTok/Reels/Shorts).
Le MP4 final (≈ 42 Mo) n'est pas versionné : on le régénère avec `render.sh`.

## Montage

| Temps | Plan (rush `20261229_114720.mp4`) | Voix off |
|---|---|---|
| 0–2 s | Tenders qui fouille dans les feuilles (19,8–21,8 s) | « Pas besoin de dépenser de l'argent… » |
| 2–5 s | Mains + seau de feuilles, léger ralenti (0–2 s) | « …pour occuper mes poules ! Au lieu d'acheter… » |
| 5–9 s | Dépôt des feuilles (2–6 s) | « …des accessoires… des feuilles mortes… » |
| 9–15 s | Réactions : arrivée, grattage, regard caméra (7,6 / 22,2 / 14,0 / 28,4 s) | « Regardez comme elles aiment gratter… Et ça ne m'a rien coûté » |
| 15–20 s | Meilleur gros plan, ralenti ×0,5 sur la fin (39,3 / 40,9–42,95 s) + CTA | « Abonne-toi pour découvrir mes astuces gratuites au poulailler » |

- Pas d'intro ni de logo : la vidéo démarre sur l'action.
- Son naturel conservé (feuilles, grattage), abaissé automatiquement sous la voix puis remonté à la fin.
- Compteur « COÛT : 0 € » en haut, qui pulse sur « dépenser », « acheter » et « accessoires ». Gros « 0 € DÉPENSÉ » qui surgit sur « rien coûté ».
- Sous-titres dynamiques mot par mot (mot prononcé en miel, mots-clés en vert menthe), en Nunito Black, aux couleurs de la charte (`docs/IRIS-design-system.md`).
- CTA final « ABONNE-TOI » dans une pastille vert forêt.

## Couverture

`couverture-astuce-0-euro.jpg` : image tirée du rush à 23,0 s (poule rousse de face, feuilles derrière), texte « MON ASTUCE À 0 € ». Le texte reste dans la zone 3:4 de la grille de profil.

## Régénérer

Prérequis : ffmpeg avec libass, et Nunito Black en statique (instanciée depuis la police variable Google Fonts : `fonttools varLib.instancer "Nunito[wght].ttf" wght=900 -o Nunito-Black.ttf --update-name-table`).

```bash
python3 make_subs.py vo_words.json 0.55 subs.ass
```

```bash
./render.sh RUSH.mp4 VOIX_OFF.m4a subs.ass DOSSIER_POLICES DOSSIER_SORTIE
```

`vo_words.json` contient les horodatages mot par mot de la voix off (transcription faster-whisper « small »). La valeur 0,55 s retire le blanc du début, pour que la voix démarre à 0,25 s.
