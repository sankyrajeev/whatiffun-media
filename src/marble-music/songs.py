"""Public-domain melodies for MARBLE MUSIC (composers died long ago; we synthesise our own performance).
Each song: list of sections; a section = (bpm, family, transpose, [(midi, eighths), ...]).
`eighths` = note length in eighth notes (a rest is midi None). Families: tube (brass tube chime), wood (walnut
block), glass (amber glass bar), saucer (copper dome). One family per section = a fresh 'version' every few seconds."""

# Grieg, In the Hall of the Mountain King (1875) — the famous 4-bar phrase, B minor.
B3, Cs4, D4, E4, F4, Fs4, A4, B4, C4 = 59, 61, 62, 64, 65, 66, 69, 71, 60
MOUNTAIN_PHRASE = [
    (B3, 1), (Cs4, 1), (D4, 1), (E4, 1), (Fs4, 1), (D4, 1), (Fs4, 2),
    (F4, 1), (Cs4, 1), (F4, 2), (E4, 1), (C4, 1), (E4, 2),
    (B3, 1), (Cs4, 1), (D4, 1), (E4, 1), (Fs4, 1), (D4, 1), (Fs4, 1), (B4, 1),
    (A4, 1), (Fs4, 1), (D4, 1), (Fs4, 1), (A4, 4),
]
SONGS = {
    "mountain-king": {
        "title": "In the Hall of the Mountain King",
        "composer": "Edvard Grieg (1875)",
        "sections": [
            (120, "wood", 0, MOUNTAIN_PHRASE),
            (148, "tube", 0, MOUNTAIN_PHRASE),
            (182, "glass", 12, MOUNTAIN_PHRASE),
            (224, "saucer", 12, MOUNTAIN_PHRASE[:-1] + [(A4, 2), (B4, 4)]),
        ],
        "final": (47, "tube"),          # a low B on a big tube to finish
    },
}

# ---- more public-domain melodies (all composers dead > 100 years; arrangements are our own) ----
ODE_A = [(66, 2), (66, 2), (67, 2), (69, 2), (69, 2), (67, 2), (66, 2), (64, 2), (62, 2), (62, 2), (64, 2), (66, 2), (66, 3), (64, 1), (64, 4)]
ODE_B = ODE_A[:-3] + [(64, 3), (62, 1), (62, 4)]
FUR_ELISE = [(76, 1), (75, 1), (76, 1), (75, 1), (76, 1), (71, 1), (74, 1), (72, 1), (69, 3), (60, 1), (64, 1), (69, 1),
             (71, 3), (64, 1), (68, 1), (71, 1), (72, 3), (64, 1), (76, 1), (75, 1), (76, 1), (75, 1), (76, 1), (71, 1),
             (74, 1), (72, 1), (69, 3), (60, 1), (64, 1), (69, 1), (71, 3), (64, 1), (72, 1), (71, 1), (69, 6)]
CANON_A = [(78, 2), (76, 2), (74, 2), (73, 2), (71, 2), (69, 2), (71, 2), (73, 2)]
CANON_B = [(74, 2), (73, 2), (71, 2), (69, 2), (67, 2), (66, 2), (67, 2), (64, 2)]
TURKISH = [(71, 1), (69, 1), (68, 1), (69, 1), (72, 4), (74, 1), (72, 1), (71, 1), (72, 1), (76, 4),
           (77, 1), (76, 1), (75, 1), (76, 1), (83, 1), (81, 1), (80, 1), (81, 1), (83, 1), (81, 1), (80, 1), (81, 1), (84, 8)]
JINGLE_A = [(71, 2), (71, 2), (71, 4), (71, 2), (71, 2), (71, 4), (71, 2), (74, 2), (67, 3), (69, 1), (71, 8),
            (72, 2), (72, 2), (72, 3), (72, 1), (72, 2), (71, 2), (71, 2), (71, 1), (71, 1)]
JINGLE_1 = JINGLE_A + [(71, 2), (69, 2), (69, 2), (71, 2), (69, 4), (74, 4)]
JINGLE_2 = JINGLE_A + [(74, 2), (74, 2), (72, 2), (69, 2), (67, 8)]
JINGLE_1S = [(m, 4 if (m, n) == (71, 8) else n) for m, n in JINGLE_1]
JINGLE_2S = [(m, 4 if n == 8 else n) for m, n in JINGLE_2]
NACHTMUSIK = [(67, 2), (None, 1), (62, 1), (67, 2), (None, 1), (62, 1), (67, 1), (62, 1), (67, 1), (71, 1), (74, 4),
              (72, 2), (None, 1), (69, 1), (72, 2), (None, 1), (69, 1), (72, 1), (69, 1), (66, 1), (69, 1), (62, 4)]

SONGS.update({
    "ode-to-joy": {"title": "Ode to Joy", "composer": "Ludwig van Beethoven (1824)",
                   "sections": [(150, "wood", 0, ODE_A), (165, "glass", 0, ODE_B), (190, "tube", 12, ODE_A), (215, "saucer", 12, ODE_B)],
                   "final": (50, "tube")},
    "fur-elise": {"title": "Für Elise", "composer": "Ludwig van Beethoven (1810)",
                  "sections": [(150, "wood", 0, FUR_ELISE), (180, "tube", 0, FUR_ELISE), (195, "saucer", 0, FUR_ELISE)],
                  "final": (45, "tube")},
    "canon-in-d": {"title": "Canon in D", "composer": "Johann Pachelbel (c. 1680)",
                   "sections": [(110, "tube", 0, CANON_A + CANON_B), (140, "glass", 0, CANON_A + CANON_B),
                                (180, "wood", -12, CANON_A + CANON_B), (220, "saucer", 0, CANON_A + CANON_B)],
                   "final": (50, "tube")},
    "turkish-march": {"title": "Rondo alla Turca (Turkish March)", "composer": "Wolfgang Amadeus Mozart (1783)",
                      "sections": [(170, "glass", 0, TURKISH), (190, "wood", 0, TURKISH), (215, "saucer", 0, TURKISH),
                                   (220, "tube", 0, TURKISH)], "final": (57, "tube")},
    "jingle-bells": {"title": "Jingle Bells", "composer": "James Lord Pierpont (1857)",
                     # 2026-12-14: open straight on the chorus hook ("Jingle bells, jingle bells, jingle all the way"),
                     # then the full chorus twice, faster each time; ~24 s (was ~31 s).
                     # held "way"/"sleigh" shortened to a half note so the marble never falls alone for >1 s
                     "sections": [(175, "tube", 0, JINGLE_A[:10] + [(71, 4)]), (195, "wood", 0, JINGLE_1S),
                                  (220, "saucer", 0, JINGLE_2S)],
                     "final": (55, "tube")},
    "eine-kleine-nachtmusik": {"title": "Eine kleine Nachtmusik", "composer": "Wolfgang Amadeus Mozart (1787)",
                               "sections": [(130, "wood", 0, NACHTMUSIK), (150, "tube", 0, NACHTMUSIK), (175, "glass", 12, NACHTMUSIK),
                                            (205, "saucer", 12, NACHTMUSIK)], "final": (43, "tube")},
})

def notes(song):
    """-> list of (t, midi, family, section_index) for every struck note, and the end time."""
    out, t = [], 0.6                     # first hit 0.6 s in (the marble is already falling in frame 1)
    for si, (bpm, fam, tr, seq) in enumerate(song["sections"]):
        e = 30.0 / bpm
        for m, n in seq:
            if m is not None: out.append((round(t, 4), m + tr, fam, si))
            t += n * e
    if song.get("final"):
        m, fam = song["final"]; out.append((round(t, 4), m, fam, len(song["sections"])))
        t += 0.2
    return out, t

# Offenbach, Galop infernal ("Can-Can") from Orphée aux enfers (1858; Offenbach d. 1880). 2/4, C major, 16-bar theme;
# checked 2026-12-16 against a published letter-note tab (carvedculture.com "Offenbach Can Can kalimba tab").
C5, D5, E5, F5, G5, A5, B5, C6 = 72, 74, 76, 77, 79, 81, 83, 84
_DFED = [(D5, 1), (F5, 1), (E5, 1), (D5, 1)]
CANCAN_1 = [(C5, 4)] + _DFED + [(G5, 2), (G5, 2), (G5, 1), (A5, 1), (E5, 1), (F5, 1), (D5, 2), (D5, 2)] + _DFED + \
           [(C5, 1), (C6, 1), (B5, 1), (A5, 1), (G5, 1), (F5, 1), (E5, 1), (D5, 1)]
CANCAN_2 = [(C5, 4)] + _DFED + [(G5, 2), (G5, 2), (G5, 1), (A5, 1), (E5, 1), (F5, 1), (D5, 2), (D5, 2)] + _DFED + \
           [(C5, 1), (G5, 1), (D5, 1), (E5, 1), (C5, 4)]
SONGS["can-can"] = {"title": "Can-Can (Galop infernal)", "composer": "Jacques Offenbach (1858)",
                    "sections": [(150, "wood", 0, CANCAN_1), (170, "tube", -12, CANCAN_2), (190, "glass", 0, CANCAN_1),
                                 (215, "saucer", 0, CANCAN_2)], "final": (48, "tube")}

# Joplin, The Entertainer (1902; Joplin d. 1917). The famous opening phrase (A strain), C major; checked 2026-12-17
# against an etf2ly LilyPond engraving of the score (pickup d'16 dis'16 | e'16 c''8 e'16 c''8 e'16 c''16~ ... then the
# top line c''' d''' dis''' e''' c''' d''' e'''~ c''' d'''8 c'''4). Units are 16ths; the two held Cs are shortened to
# 4 units so the marble never falls alone for > 1 s.
ENTERTAINER = [(62, 1), (63, 1), (64, 1), (72, 2), (64, 1), (72, 2), (64, 1), (72, 4),
               (84, 1), (86, 1), (87, 1), (88, 1), (84, 1), (86, 1), (88, 2), (84, 1), (86, 2), (84, 4)]
SONGS["entertainer"] = {"title": "The Entertainer", "composer": "Scott Joplin (1902)",
                        "sections": [(140, "wood", 0, ENTERTAINER), (160, "tube", -12, ENTERTAINER),
                                     (180, "glass", 0, ENTERTAINER), (200, "saucer", 0, ENTERTAINER),
                                     (220, "tube", -12, ENTERTAINER)], "final": (48, "tube")}

# Leontovych, Shchedryk / "Carol of the Bells" (1916; Leontovych d. January 1921). 3/4, G minor, melody only (our own
# arrangement, no lyrics); checked 2026-12-18 against two letter-note listings (noobnotes.net, synthesizernotes.com).
BELL_O = [(70, 2), (69, 1), (70, 1), (67, 2)]                       # the four-note bell figure
BELL_C = [(74, 2), (72, 1), (74, 1), (70, 2)]                       # the climb
BELL_G = [(79, 2), (79, 1), (79, 1), (77, 1), (75, 1), (74, 2), (74, 1), (74, 1), (72, 1), (70, 1),
          (72, 2), (72, 1), (72, 1), (74, 1), (72, 1), (67, 2), (67, 1), (67, 1), (67, 2)]
BELL_R = [(62, 1), (64, 1), (66, 1), (67, 1), (69, 1), (70, 1), (72, 2), (74, 2), (72, 1), (70, 1)]   # the rising run
SONGS["carol-of-the-bells"] = {"title": "Carol of the Bells (Shchedryk)", "composer": "Mykola Leontovych (1916)",
                               "sections": [(170, "tube", 12, BELL_O * 4), (185, "glass", 0, BELL_C * 4),
                                            (198, "saucer", 0, BELL_G + BELL_R * 2), (212, "wood", 0, BELL_O * 4),
                                            (222, "tube", 12, BELL_G + BELL_O * 2)],
                               "final": (43, "tube")}

# "Deck the Halls" (Nos Galan), traditional Welsh winter carol tune, first printed 1794 (Edward Jones); author unknown,
# melody only. 4/4, F major; one phrase = 32 eighths. Checked 2026-12-19 against a letter-note
# tab (pianoletternotes.blogspot.com, all four lines) and the hymnary.org tune incipit (54321 23123 42321).
DECK_A0 = [(72, 3), (70, 1), (69, 2), (67, 2), (65, 2), (67, 2), (69, 2), (65, 2)]
DECK_A = DECK_A0 + [(67, 1), (69, 1), (70, 1), (67, 1), (69, 3), (67, 1), (65, 2), (64, 2), (65, 4)]
DECK_B = [(67, 3), (69, 1), (70, 2), (67, 2), (69, 3), (70, 1), (72, 2), (67, 2),
          (69, 1), (71, 1), (72, 2), (74, 1), (76, 1), (77, 2), (76, 2), (74, 2), (72, 4)]
DECK_C = DECK_A0 + [(74, 1), (74, 1), (74, 1), (74, 1), (72, 3), (70, 1), (69, 2), (67, 2), (65, 4)]
SONGS["deck-the-halls"] = {"title": "Deck the Halls", "composer": "Traditional Welsh carol, Nos Galan (1794)",
                           "sections": [(165, "tube", 0, DECK_A), (185, "wood", 0, DECK_A), (202, "glass", 0, DECK_B),
                                        (214, "saucer", 0, DECK_C), (226, "tube", 12, DECK_C)],
                           "final": (41, "tube")}

# Mason, "Joy to the World" (tune ANTIOCH, 1839; Lowell Mason d. 1872), melody only, D major, 2/4; pitches checked
# 2026-12-20 against three letter-note listings (pianoletternotes, piano-keyboard-guide, carvedculture). Units are 16ths
# (bpm counts eighths). Long held notes are shortened so the marble never falls alone for > 1 s.
JOY_A = [(74, 4), (73, 3), (71, 1), (69, 5), (67, 2), (66, 4), (64, 4), (62, 5),
         (69, 2), (71, 5), (71, 2), (73, 5), (73, 2), (74, 5)]                                # Joy to the world ... her King
JOY_B = [(74, 2)] + [(74, 2), (73, 2), (71, 2), (69, 2), (69, 3), (67, 1), (66, 2), (74, 2)] + \
        [(74, 2), (73, 2), (71, 2), (69, 2), (69, 3), (67, 1), (66, 2)]                       # Let ev'ry heart ... room
JOY_C = [(66, 2), (66, 2), (66, 2), (66, 2), (66, 1), (67, 1), (69, 5), (67, 1), (66, 1),
         (64, 2), (64, 2), (64, 2), (64, 1), (66, 1), (67, 5), (66, 1), (64, 1)]              # And heav'n and nature sing (x2)
JOY_D = [(62, 2), (74, 4), (71, 2), (69, 3), (67, 1), (66, 2), (67, 2), (66, 4), (64, 4), (62, 4)]
SONGS["joy-to-the-world"] = {"title": "Joy to the World", "composer": "Lowell Mason (1839)",
                             "sections": [(185, "tube", 0, JOY_A), (203, "wood", 0, JOY_B), (216, "glass", 0, JOY_C),
                                          (222, "saucer", 0, JOY_D), (232, "tube", 12, JOY_A[:8])],
                             "final": (50, "tube")}

# Rossini, William Tell overture, finale galop (1829; Rossini d. 1868). E major, 2/4; units are 16ths (bpm counts 8ths,
# so bpm = 30 / unit-seconds). Two 4-bar phrases of exactly 32 units each; pitches and lengths checked 2026-12-21 against the
# column listing on pianoletternotes.blogspot.com ("William Tell Overture: Finale").
# loop=True (12-14 s format, 2026-12-21): no final note; the last bounce flies straight into the first one, one wall-length lower.
_GAL = [(71, 1), (71, 1), (71, 2)]
_CLIMB = [(71, 1), (71, 1), (76, 2), (78, 2), (80, 2)]
TELL_1 = _GAL * 2 + _CLIMB + _GAL + [(71, 1), (71, 1), (76, 2), (80, 1), (80, 1), (78, 2), (75, 2), (71, 2)]
TELL_2 = _GAL * 2 + _CLIMB + [(76, 1), (80, 1), (83, 5), (81, 1), (80, 1), (78, 1), (76, 2), (80, 2), (76, 2)]
assert sum(n for _, n in TELL_1) == sum(n for _, n in TELL_2) == 32
SONGS["william-tell"] = {"title": "William Tell Overture (Finale)", "composer": "Gioachino Rossini (1829)", "loop": True,
                         "sections": [(231, "tube", 0, TELL_1 + TELL_2), (252, "wood", 0, TELL_2)]}

# Vivaldi, "Spring" (La primavera), The Four Seasons, RV 269, 1st movement ritornello (pub. 1725; Vivaldi d. 1741). E major, 4/4;
# units are 16ths (bpm counts 8ths). Checked 2026-12-22 against the letter-note tab on pianoletternotes.blogspot.com ("Spring from the
# Four Seasons by Vivaldi", written there in D: d | F F F e d a~ a g | F F F e d a~ a g | F g a g F e~ ...), transposed back to E.
# Loop (12-14 s format): the phrase starts on the first G#; the E pick-up sits at the very end, so it leads straight back into frame 1.
_SPR_BAR = [(80, 2), (80, 2), (80, 2), (78, 1), (76, 1), (83, 6), (83, 1), (81, 1)]   # G# G# G# F#E B~ BA
_SPR_END = [(80, 2), (81, 1), (83, 1), (81, 2), (80, 2), (78, 6), (76, 2)]           # G# A B A G# F#~ (E pick-up)
SPRING = _SPR_BAR * 2 + _SPR_END
assert sum(n for _, n in SPRING) == 48
SONGS["spring"] = {"title": "Spring (The Four Seasons)", "composer": "Antonio Vivaldi (1725)", "loop": True,
                   "sections": [(231, "tube", 0, SPRING), (252, "glass", 0, SPRING)]}

# Tchaikovsky, "Dance of the Sugar Plum Fairy", The Nutcracker (1892; Tchaikovsky d. 1893). E minor (the original key), 2/4;
# units are 16ths (bpm counts 8ths). Checked 2026-12-23 against the letter-note tab on pianoletternotes.blogspot.com ("Dance of the
# Sugar Plum Fairy (The Nutcracker Theme)", written there a tone lower: f d f e C d c c c b b b A A A a, dashes f-d-f---e---C---d---
# c-c-c- | b-b-b---A-A-A---a---), transposed back up to E minor: G E G F# D# E D D D C# C# C# C C C B. Loop: the held B (dominant)
# leads straight back into the first G.
SUGAR = [(79, 2), (76, 2), (79, 4), (78, 4), (75, 4), (76, 4), (74, 2), (74, 2), (74, 4), (73, 2), (73, 2), (73, 4),
         (72, 2), (72, 2), (72, 4), (71, 4)]
assert sum(n for _, n in SUGAR) == 48
SONGS["sugar-plum-fairy"] = {"title": "Dance of the Sugar Plum Fairy", "composer": "Pyotr Ilyich Tchaikovsky (1892)", "loop": True,
                             "sections": [(231, "wood", 0, SUGAR), (252, "glass", 0, SUGAR)]}

# "We Wish You a Merry Christmas", traditional English West Country carol (18th–19th c., public domain). G major, 3/4;
# units are 16ths (bpm counts 8ths). Checked 2026-12-24 against the letter-note listing on synthesizernotes.com ("We Wish You A
# Merry Christmas – Piano Letter Notes", in C there: G | C (C D C B) A A | A D (D E D C) B G | G E (E F E D) C A | (G G) A D B C~),
# transposed to G: D | G GAGF# | E E E | A ABAG | F# D D | B BCBA | G E DD | E A F# | G~. Loop: the D pick-up sits at the end and
# leads straight back into the first G.
_WISH_1 = [(79, 4), (79, 2), (81, 2), (79, 2), (78, 2), (76, 4), (76, 4), (76, 4),
           (81, 4), (81, 2), (83, 2), (81, 2), (79, 2), (78, 4), (74, 4), (74, 4)]
_WISH_2 = [(83, 4), (83, 2), (84, 2), (83, 2), (81, 2), (79, 4), (76, 4), (74, 2), (74, 2),
           (76, 4), (81, 4), (78, 4), (79, 8), (74, 4)]
assert sum(n for _, n in _WISH_1) == sum(n for _, n in _WISH_2) == 48
SONGS["merry-christmas"] = {"title": "We Wish You a Merry Christmas", "composer": "Traditional English carol", "loop": True,
                            "sections": [(231, "tube", 0, _WISH_1), (252, "glass", 0, _WISH_2)]}
