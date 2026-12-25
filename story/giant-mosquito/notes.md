# What if a mosquito were the size of a horse?  (STORY B, 2026-12-25, kind: wrong size)

## Inputs (two sources each)
- Mosquito mass ~2.5 mg: AMCA https://www.mosquito.org/fun-facts/ ("weighs about 2.5 milligrams"); Indian River Mosquito Control https://irmosquitocontrol.specialdistrict.org/fun-facts (same); Calcasieu Parish gives ~2.0 mg https://calcasieu.gov/home/showpublisheddocument/961/636064246813170000
- Blood meal ~5 µL: AMCA (above); Calcasieu Parish (above); Harrington et al. 2001 weigh meals at ~2.5–3.9 mg https://www.reed.edu/biology/courses/BIO431S05_2016/student_selected_papers/ryan/harrington_2001.pdf ; AIP 2024 "several times their own body weight" https://www.aip.org/scilights/how-mosquitoes-hover-after-tripling-their-bodyweight-with-blood
- Horse ~500 kg: PetMD https://www.petmd.com/horse/how-much-does-a-horse-weigh ; Vety https://vety.com/articles/how-much-does-a-horse-weigh
- Human blood ~5 L: https://wikiwand.com/en/articles/Blood_volume ; BioNumbers 5.5 L https://bionumbers.hms.harvard.edu/bionumber.aspx?id=101707
- Size limits (weight grows with the cube, area with the square; insects breathe through tiny tubes, tracheae): Haldane 1926 https://www.cs.utexas.edu/~witchel/380L/papers/right-size.html ; Duke Libraries https://exhibits.library.duke.edu/exhibits/show/insects/size-o ; Science News 2006 https://www.sciencenews.org/article/airs-oxygen-content-constrains-insect-growth
- Biggest flying insects ~300 million years ago, wings ~70 cm (27 in): Discover 2026 https://www.discovermagazine.com/giant-dragonflies-with-2-foot-wingspans-ruled-the-skies-300-million-years-ago-but-oxygen-may-not-explain-why-48866 ; Duke (two-foot wingspan griffinfly)
- Caveat kept out of the script's claims: a 2025/26 Nature study says oxygen may not be what capped insect size; so the script only says the air tubes suit small bodies, and leans on the square-cube maths.

## Maths (maths.py)
- 500 kg / 2.5 mg = 200 million times heavier
- 5 µL ≈ 5.3 mg = ~2.1 × body weight
- giant meal = 5 µL × 200 M = 1,000 L = blood of 200 people
- length × 585 (cube root), wing area × 342,000, weight × 200 M → each cm² of wing carries ~585× more
