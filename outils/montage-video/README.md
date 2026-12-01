# Montage vidéo — Calendrier de l'Avent des poules

Chaîne de montage des Reels/TikTok quotidiens (Nuggets, Bouton d'Or et Tenders + les 2 lutins farceurs).

## Règles pour TOUTES les vidéos

1. **Sous-titres obligatoires**, incrustés dans la vidéo et livrés aussi en `.srt`.
2. Format vertical 1080×1920, 30 i/s, H.264 + AAC, durée 30–40 s.
3. On ignore le son des rushes (souvent tournés en live) : la vidéo est muette jusqu'à la voix off.
4. Déroulé : on monte une version sans voix, on écrit le script calé sur les plans, la voix off est enregistrée, on recale le montage sur la voix.
5. Fin de chaque épisode : « À demain pour le Jour N+1 ! ».
6. Pas de musique incrustée : elle est ajoutée dans Instagram/TikTok (son tendance, volume ~10-15 %).

## Style

| Élément | Réglage |
|---|---|
| Sous-titres | Inter ExtraBold 72 px, blanc sur bandeau noir semi-transparent, centrés, bas du texte à 500 px du bas (au-dessus des boutons Instagram/TikTok), 1 à 2 lignes, morceaux courts (≤ ~30 caractères) |
| Textes d'accroche | Inter ExtraBold 80 px, blanc, contour rouge foncé `#7a0c12`, en haut (13 % de la hauteur), ne doivent pas répéter les sous-titres ni masquer un texte imprimé |
| Image | stabilisation vidstab, saturation +28 %, légère chaleur |
| Voix | passe-haut 80 Hz, débruitage, compression 3:1, normalisation -16 LUFS / -1,5 dBTP |

## Outils

- `sous_titres.py` : génère `.ass` + `.srt` depuis un fichier `jours/jourNN.json`.
  Chaque phrase du script y est décrite avec son passage dans l'enregistrement
  (`debut_rec`, `fin_rec`) et sa position dans la vidéo (`position_video`).
  Les morceaux sont recalés sur les pauses détectées dans la voix
  (pas besoin de transcription automatique, bloquée par le réseau de l'environnement cloud).
- `montage_jour01.py` : script complet du Jour 1 (stabilisation déjà faite en amont,
  coupes, cartes titre/lettre, voix, incrustation des sous-titres). Modèle pour les jours suivants.

```bash
python3 sous_titres.py jours/jour01.json /chemin/sortie/jour01
```

```bash
ffmpeg -i video.mp4 -vf "subtitles=/chemin/sortie/jour01.ass:fontsdir=/usr/share/fonts/opentype/inter" -c:a copy sortie.mp4
```

## Épisodes

| Jour | Titre | Fichiers |
|---|---|---|
| 1 | Les lutins farceurs débarquent au poulailler ! | [jour01.json](jours/jour01.json), [jour01.srt](jours/jour01.srt) |
