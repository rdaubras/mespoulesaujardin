# Montage « Des œufs gratuits toute l'année ? »

Montage 9:16 (1080×1920, 30 i/s, 45,7 s) généré par script à partir des deux rushs CapCut
(`lv_0_20261223214957.mp4` = A, `lv_0_20261223215244.mp4` = B), qui contiennent la voix off.

- `build/timeline.py` : découpe de la voix (silences raccourcis), sous-titres, plans, textes, repères sonores
- `build/audio.py` : voix montée + musique et bruitages **synthétisés** (libres de droits) + ducking
- `build/video.py` : rendu des plans (zooms, ralentis, arrêt sur image), titres, sous-titres, pièces/€/cœurs

## Relancer
```bash
mkdir -p src out && cp <rush A> src/A.mp4 && cp <rush B> src/B.mp4
cd build && python audio.py
# normaliser à -14 LUFS (loudnorm 2 passes) -> out/mix_norm.wav, puis :
python video.py --audio mix_norm
```
Dépendances : ffmpeg, Python 3 + numpy + pillow, polices Inter et Noto Color Emoji.

Polices de `cover_hybrid.py` (Google Fonts, licence OFL) à placer dans `fonts/` : Alfa Slab One, Caveat.
