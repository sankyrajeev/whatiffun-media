# Blue whale shrunk to mouse size: the numbers behind the script
whale_t = 200 * 0.907            # WWF: up to 200 (US) tons -> tonnes
mouse_g = 20                     # MSD 20-40 g, WikiVet ~20 g
ratio = whale_t * 1e6 / mouse_g  # how many times lighter
L = ratio ** (1/3)               # length shrink factor; skin per gram rises by the same factor
k = ratio ** 0.25                # Kleiber: energy per kg ~ M^-0.25
krill_t = 8000 * 0.4536 / 1000   # WWF: ~8,000 lb krill a day
frac_whale = krill_t / whale_t
print(f"whale {whale_t:.0f} t, ratio {ratio:,.0f} ({ratio/1e6:.1f} million)")
print(f"length factor {L:.0f}; shrunk length from 30 m: {30/L*100:.1f} cm")
print(f"Kleiber factor {k:.0f}")
print(f"real whale eats {frac_whale*100:.1f}% of its weight/day; tiny whale by Kleiber: {frac_whale*k*100:.0f}%")
print(f"tiny whale food per day: {frac_whale*k*mouse_g:.0f} g of krill")
