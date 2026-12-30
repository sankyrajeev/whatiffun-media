# What if everyone on Earth popped champagne at once? (all inputs + sources in notes.md)
people = 8.2e9                 # Census / UN (as in earlier stories)
bottles_per_year = 266e6       # Comite Champagne 2025 shipments
print("years of champagne:", people / bottles_per_year)
cork_m = 0.048                 # 48 mm (Maisons de Champagne, GW Kent); Wikipedia 50 mm
moon_km = 384_400
for L in (0.048, 0.050):
    km = people * L / 1000; print(f"corks end to end ({L*1000:.0f} mm): {km:,.0f} km = {km/moon_km:.2f} x Moon distance")
for g in (7.5, 8.6, 9.2):      # 7.5 g (Compound Interest); 11.5 g/L x 0.75 L (Physics World); 5 L x 1.83 g/L at 20 C
    t = people * g / 1e6
    fossil_per_min = 38.1e9 / (365.25 * 24 * 60)   # Global Carbon Budget 2025 fossil CO2
    total_per_min = 42.2e9 / (365.25 * 24 * 60)
    print(f"CO2 {g} g/bottle: {t:,.0f} t = {t/fossil_per_min:.2f} min fossil, {t/total_per_min:.2f} min all human")
print("pressure: 5-6 atm vs car tyre ~2.2 atm ->", 5/2.2, 6/2.2)
print("bubbles per 100 mL flute: ~1 million (Liger-Belair); bottle = 7.5 glasses ->", 7.5e6, "per bottle")
