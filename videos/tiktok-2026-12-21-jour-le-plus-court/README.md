# TikTok du 21 décembre : « le jour le plus court »

- **Fichier** : `tiktok-jour-le-plus-court.mp4` (1080×1920, 9:16, 30 i/s, 22,5 s, H.264 + AAC)
- **Source** : `lv_0_20261221180858.mp4` (rush de 27 s avec la voix off)
- **Aperçu** : `apercu-planche.png`

## Découpage

| Temps | Plan (source) | Voix off |
|---|---|---|
| 0,0 – 2,4 s | Poules en mouvement, zoom rapide d'accroche (0,0 s) | Bonne nouvelle si tes poules ne pondent plus ! |
| 2,4 – 5,0 s | Le poulailler (3,9 s) | Aujourd'hui, c'est le 21 décembre… |
| 5,0 – 7,5 s | Poule qui marche (16,5 s), fondu | Mais à partir de maintenant… |
| 7,5 – 10,0 s | Ouverture du pondoir (6,6 s) | La **lumière** naturelle stimule les hormones… |
| 10,0 – 12,5 s | Nid de paille (9,0 s), fondu | …de la **ponte** chez la poule. |
| 12,5 – 15,2 s | Nid vide, on referme (12,8 s) | Il faudra encore patienter… d'**œufs**. |
| 15,2 – 17,4 s | La poule arrive (19,7 s), fondu | Carte « Et chez toi, ça pond encore ? » |
| 17,4 – 22,5 s | Gros plan de Nuggets (21,9 s) | Abonne-toi… puis bouton « Abonne-toi 🐔 » |

## Choix techniques

- Voix off avancée de 0,9 s pour démarrer sans blanc. Normalisée à −14 LUFS pour TikTok.
- Musique douce générée par `scripts/music.py` (do–sol–lam–fa, 100 BPM, sans droits). Elle reste environ 16 dB sous la voix, avec un léger effacement quand la voix parle.
- Sous-titres en Poppins ExtraBold, blancs avec contour noir. « lumière », « ponte » et « œufs » sont en jaune.
- Zones de sécurité TikTok : tous les textes restent entre x 130 et 930 px, et entre y 860 et 1420 px. Ils évitent le haut (160 px), le bas (380 px) et les boutons de droite (130 px).

## Refaire le rendu

```bash
python3 -I scripts/music.py music_raw.wav 22.5
python3 -I scripts/render.py SOURCE.mp4 DOSSIER_POLICES video_noaudio.mp4
```
Ensuite, le mixage ffmpeg (voix + musique avec sidechain) se fait comme pendant la session.
Il faut : ffmpeg, numpy, opencv-python-headless, Pillow, Poppins (Google Fonts) et Noto Color Emoji.
