"""Edit decision list for « Des œufs gratuits toute l'année ? » (9:16, 1080x1920, 30 fps).

All times in seconds. Source clips:
  A = lv_0_20261223214957.mp4 (voix off part 1 + rushs)
  B = lv_0_20261223215244.mp4 (voix off part 2 + rushs)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = {"A": os.path.join(ROOT, "src", "A.mp4"), "B": os.path.join(ROOT, "src", "B.mp4")}
FPS = 30
W, H = 1080, 1920

# ---- Voice edit: (source, in, out) or ("sil", duration). Pauses > 0.3 s are shortened to ~0.2 s.
PIECES = [
    ("A", 0.00, 7.49),
    ("A", 7.72, 11.47),
    ("A", 11.73, 18.54),
    ("A", 18.90, 22.70),
    ("A", 22.95, 25.37),
    ("B", 0.00, 4.26),
    ("sil", 2.20),          # silence comique (grillons) après « ...un seul œuf ! »
    ("B", 4.26, 12.67),
    ("B", 12.87, 17.45),
    ("sil", 2.00),          # fin : appel à l'abonnement
]


def _layout():
    out, t = [], 0.0
    for p in PIECES:
        if p[0] == "sil":
            out.append((p, t, t + p[1]))
            t += p[1]
        else:
            d = p[2] - p[1]
            out.append((p, t, t + d))
            t += d
    return out, t


LAYOUT, DURATION = _layout()


def M(src, t):
    """Map a time in a source voice track to the edited timeline."""
    best = None
    for p, o0, o1 in LAYOUT:
        if p[0] != src:
            continue
        if p[1] <= t <= p[2]:
            return o0 + (t - p[1])
        if t < p[1] and best is None:
            best = o0  # in a removed gap -> snap to next kept piece
    if best is not None:
        return best
    raise ValueError((src, t))


def SIL(i):
    """Start time of the i-th silence piece."""
    k = 0
    for p, o0, o1 in LAYOUT:
        if p[0] == "sil":
            if k == i:
                return o0, o1
            k += 1
    raise IndexError(i)


PAUSE1 = SIL(0)   # Nuggets pause
END_HOLD = SIL(1)

# ---- Subtitles: (src, start, end, text). *mot* = jaune. Spoken words (not the written script).
SUBS = [
    ("A", 0.00, 1.18, "Tu veux adopter des poules"),
    ("A", 1.18, 2.98, "pour avoir des œufs *gratuits* toute l'année ?"),
    ("A", 3.02, 4.22, "Alors il faut qu'on parle !"),
    ("A", 4.28, 5.44, "J'ai *trois poules* dans mon jardin"),
    ("A", 5.44, 7.45, "et je vais te montrer ce qu'il faut *réellement payer*."),
    ("A", 7.82, 9.40, "Déjà, il faut acheter des *graines*"),
    ("A", 9.40, 10.40, "*toute l'année*,"),
    ("A", 10.40, 11.45, "même quand les poules *ne pondent pas*."),
    ("A", 11.80, 13.55, "Ensuite, il faut un *poulailler* solide,"),
    ("A", 13.60, 14.86, "un *enclos* sécurisé"),
    ("A", 14.86, 15.62, "et une *mangeoire*,"),
    ("A", 15.70, 16.52, "un *abreuvoir*,"),
    ("A", 16.52, 17.30, "de la *litière*"),
    ("A", 17.30, 18.52, "et éventuellement des *soins*."),
    ("A", 18.92, 20.64, "Mais contrairement à ce que beaucoup pensent,"),
    ("A", 20.64, 22.68, "une poule ne pond *pas forcément tous les jours*."),
    ("A", 23.00, 23.86, "Regarde *Nuggets* !"),
    ("A", 23.86, 25.37, "Ça fait *plus d'un an* qu'elle est chez moi."),
    ("B", 0.05, 1.50, "Elle *mange*, elle *dort*,"),
    ("B", 1.50, 2.42, "elle se *promène*…"),
    ("B", 2.42, 4.26, "mais elle n'a *jamais* donné un seul œuf !"),
    ("B", 4.30, 5.14, "Alors, est-ce vraiment *rentable*"),
    ("B", 5.14, 5.95, "d'avoir des poules ?"),
    ("B", 6.22, 7.86, "Personnellement, je n'ai pas adopté mes poules"),
    ("B", 7.86, 9.14, "pour faire des *économies*,"),
    ("B", 9.14, 10.26, "mais pour le *plaisir*"),
    ("B", 10.26, 11.28, "de les avoir dans mon jardin"),
    ("B", 11.28, 12.66, "et de récolter *mes propres œufs*."),
    ("B", 12.95, 14.02, "Et toi, tu trouves"),
    ("B", 14.02, 15.22, "que c'est *rentable* d'avoir des poules ?"),
    ("B", 15.24, 16.14, "*Abonne-toi* pour découvrir"),
    ("B", 16.14, 17.45, "la vraie vie avec *mes poules* !"),
]

# ---- Shots: (out_start, source, src_in, options). Shot ends where the next one starts.
# options: z0,z1 zoom start/end ; c=(cx,cy) normalized crop centre (or list of keyframes) ;
#          speed ; freeze_after (source time where the frame freezes) ; hook ; shake ; vignette
SHOTS = [
    # 1. Accroche : œufs récoltés, zoom rapide
    (0.00, "A", 0.00, dict(hook=True, z0=1.0, z1=1.42, c=(0.47, 0.52))),
    (2.92, "A", 1.50, dict(z0=1.85, z1=1.95, c=(0.42, 0.55), shake=True)),             # VRAIMENT ?
    (M("A", 4.28), "A", 3.10, dict(z0=1.05, z1=1.12, c=(0.5, 0.5))),                  # trois poules
    (M("A", 5.50), "A", 17.45, dict(z0=1.05, z1=1.12, c=(0.5, 0.5))),                 # ... réellement payer
    # 2. Alimentation
    (M("A", 7.72), "A", 7.15, dict(z0=1.08, z1=1.16, c=(0.5, 0.5))),                  # graines versées
    (M("A", 9.40), "A", 4.40, dict(z0=1.05, z1=1.13, c=(0.5, 0.5))),                  # poules qui mangent
    # 3. Investissement de départ
    (M("A", 11.73), "B", 7.70, dict(z0=1.05, z1=1.12, c=(0.55, 0.4))),                # intérieur + porte auto
    (M("A", 12.70), "A", 19.70, dict(z0=1.05, z1=1.14, c=(0.5, 0.45))),               # POULAILLER (Eglu)
    (M("A", 13.82), "B", 14.40, dict(z0=1.05, z1=1.12, c=(0.5, 0.5))),                # ENCLOS
    (M("A", 15.04), "B", 16.40, dict(z0=1.08, z1=1.14, c=(0.45, 0.5))),               # ÉQUIPEMENTS
    # 4. Dépenses régulières
    (M("A", 15.88), "A", 14.50, dict(z0=1.05, z1=1.10, c=(0.5, 0.5))),                # abreuvoir
    (M("A", 16.74), "A", 22.00, dict(z0=1.05, z1=1.10, c=(0.5, 0.5))),                # litière
    (M("A", 17.60), "B", 3.00, dict(z0=1.05, z1=1.10, c=(0.5, 0.5))),                 # nettoyage
    # 5. Réalité de la ponte
    (M("A", 18.90), "B", 8.20, dict(z0=1.05, z1=1.15, c=(0.5, 0.5))),                 # pondoir vide
    (M("A", 20.72), "A", 0.50, dict(z0=1.12, z1=1.38, c=(0.45, 0.55))),               # œufs
    # 6. Nuggets
    (M("A", 22.95), "B", 17.88, dict(z0=1.0, z1=1.45,
                                       c=[(18.0, (0.50, 0.30)), (18.8, (0.46, 0.25)),
                                          (19.3, (0.52, 0.22)), (20.3, (0.45, 0.2))])),
    (M("B", 0.04), "A", 6.10, dict(z0=1.08, z1=1.15, c=(0.5, 0.5))),                  # elle mange
    (M("B", 0.98), "B", 6.05, dict(z0=1.05, z1=1.10, c=(0.5, 0.5))),                  # elle dort
    (M("B", 1.60), "B", 17.16, dict(z0=1.08, z1=1.14, c=(0.5, 0.55))),               # elle se promène
    (M("B", 2.44), "B", 19.25, dict(z0=1.3, z1=2.25, c=(0.51, 0.17), speed=0.4,
                                    freeze_after=20.0, vignette=True, ease=True)),     # zoom tête + freeze
    # 7. Conclusion
    (PAUSE1[1], "B", 25.00, dict(z0=1.0, z1=1.08, c=(0.5, 0.55), speed=0.75)),
    (M("B", 6.30), "B", 20.60, dict(z0=1.05, z1=1.10, c=(0.5, 0.5), speed=0.8)),
    (M("B", 7.86), "B", 21.85, dict(z0=1.12, z1=1.18, c=(0.5, 0.6), speed=0.8)),
    (M("B", 9.18), "B", 26.60, dict(z0=1.05, z1=1.12, c=(0.5, 0.6), speed=0.75)),
    (M("B", 11.40), "A", 0.20, dict(z0=1.1, z1=1.25, c=(0.45, 0.55))),                # mes propres œufs
    # 8. Incitation aux commentaires
    (M("B", 12.87), "B", 22.95, dict(z0=1.05, z1=1.12, c=(0.5, 0.5), speed=0.8)),
    (M("B", 15.24), "B", 28.27, dict(z0=1.08, z1=1.18, c=(0.5, 0.6), speed=0.4, freeze_after=29.93)),
]

# ---- Big titles (on-screen text). (start, end, key)
T = dict(
    hook=(0.04, 2.92),
    vraiment=(2.92, M("A", 4.28)),
    graines=(M("A", 7.82), M("A", 11.73)),
    poulailler=(M("A", 12.70), M("A", 15.88)),
    enclos=(M("A", 13.82), M("A", 15.88)),
    equip=(M("A", 15.04), M("A", 15.88)),
    pasfini=(M("A", 15.88), M("A", 18.90)),
    ponte=(M("A", 20.72), M("A", 22.95)),
    retraite=(M("B", 3.10), PAUSE1[1]),
    nuance=(PAUSE1[0] + 0.45, PAUSE1[1]),
    rentable=(M("B", 6.30), M("B", 12.87)),
    bonheur=(M("B", 9.18), M("B", 12.87)),
    toi=(M("B", 12.95), DURATION),
    abonne=(M("B", 15.24), DURATION),
)

# ---- Sound design cue times
CUES = dict(
    kaching_hook=0.06,
    pop_vraiment=2.92,
    whoosh_graines=T["graines"][0] - 0.12,
    kaching_graines=M("A", 9.04),
    pop1=T["poulailler"][0], pop2=T["enclos"][0], pop3=T["equip"][0],
    whoosh_pasfini=T["pasfini"][0] - 0.12,
    coins_pasfini=T["pasfini"][0] + 0.05,
    surprise=T["ponte"][0],
    music_cut=M("A", 22.95),
    crickets=(M("A", 22.95), PAUSE1[1] + 0.3),
    boing_retraite=T["retraite"][0],
    soft_music=PAUSE1[1] - 0.2,
    chime_bonheur=T["bonheur"][0],
    pop_toi=T["toi"][0],
    pop_abonne=T["abonne"][0],
)

if __name__ == "__main__":
    print("DURATION", round(DURATION, 2))
    for i, s in enumerate(SHOTS):
        end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DURATION
        print(f"{i+1:2d} {s[0]:6.2f}-{end:6.2f} ({end-s[0]:4.2f}s) {s[1]} {s[2]:.2f} {s[3].get('speed',1)}")
    for k, v in T.items():
        print(k, [round(x, 2) for x in v])
    for k, v in CUES.items():
        print(k, v if isinstance(v, tuple) else round(v, 2))
