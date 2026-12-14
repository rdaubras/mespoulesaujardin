---
titre: "Montage — Le coin que je garde au sec"
date: 2026-12-14
type: video-courte
format: 1080x1920 · 30 fps · 14 s
tags: [video, tiktok, reels, hiver, abri, bache]
---

# Le coin que je garde au sec 🐔

Montage dynamique vertical (TikTok / Reels / Shorts) à partir du rush `lv_0_20261214113247.mp4` (28 s, HEVC 1080x1920).

Fichier final : `coin-au-sec-poules.mp4`

## Découpage

| Montage | Plan (timecode dans le rush) | Traitement | Texte |
|---|---|---|---|
| 0–1 s | Sol nu dehors, hors enclos (20,0–21,0) | brut | « Le coin que je garde au sec 🐔 » |
| 1–2 s | Sol sous la bâche, dans l'enclos (10,6–11,6) | coupe franche, même cadrage plongée | (suite) |
| 2–7 s | Travelling bâche → Eglu + enclos (1,45–5,15) | **inversé** pour créer le recul, ralenti ×0,74 interpolé | « Sous la bâche, elles ont un endroit à l'abri. » |
| 7–9 s | Poule qui picore le cœur de graines sous la bâche (14,9–16,4) | ralenti ×0,75 | « Abonne-toi pour suivre leur hiver 🐔 » |
| 9–14 s | Les deux filles qui grattent devant l'abri (25,65–28,10) | ralenti ×0,49 interpolé, fondu au noir final | (suite) |

Les poules n'ont pas été attirées pour la caméra : plan final = elles fouillent le sol d'elles-mêmes devant l'abri.

## Habillage

- Cartons arrondis aux couleurs du site : Crème `#FAF6EF` + Vert Forêt `#2C5F4A`, CTA en Terracotta `#D4724A`.
- Police Nunito Black (police du site), emoji 🐔 Twemoji.
- Placés à ~27 % du haut : hors des zones couvertes par l'interface TikTok/Reels (bas et colonne droite).
- Apparition : fondu + léger glissement vers le haut.

## Son

Son d'ambiance d'origine (filtré passe-haut 90 Hz contre le vent, normalisé à −20 LUFS). Pas de musique intégrée : ajouter un son tendance directement dans TikTok/Instagram (meilleure portée), en baissant le son d'origine.

## Refaire le montage

```bash
python3 make_overlays.py <dossier_fonts> <dossier_cartons>
```

```bash
./montage.sh <rush.mp4> <dossier_cartons> coin-au-sec-poules.mp4
```

`<dossier_fonts>` doit contenir `Nunito.ttf` (google/fonts, `ofl/nunito/Nunito[wght].ttf`) et `chicken512.png` (Twemoji `1f414.svg` rendu en 512 px).
