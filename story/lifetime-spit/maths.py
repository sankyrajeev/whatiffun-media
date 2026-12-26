# Lifetime spit maths. Inputs and sources in notes.md.
per_day = 1.0          # L/day, middle of 0.5-1.5 (Cleveland Clinic), 1-2 (Live Science), ~0.72 (Science Focus 30 mL/h)
years = 80
year_l = per_day * 365
life_l = year_l * years
tub = 160              # L, full tub 150-200 to overflow, 100-170 typical (Alliance for Water Efficiency)
pool = 2_500_000       # L, 50 x 25 x 2 m (Wikiwand Olympic-size pool; xkcd What If uses 50 x 25 m)
print("one year:", year_l, "L =", round(year_l/tub, 1), "bathtubs")
print("lifetime:", life_l, "L =", round(life_l/tub), "bathtubs; large tanker 21,000-44,000 L (Wikipedia Tank truck)")
print("share of one pool:", round(100*life_l/pool, 2), "%")
print("lifetimes per pool:", round(pool/life_l, 1))
print("needed per day for two pools:", round(2*pool/(years*365)), "L/day =", round(2*pool/(years*365)/tub, 2), "bathtubs/day")
print("vs wine bottle 0.75 L:", per_day/0.75)
