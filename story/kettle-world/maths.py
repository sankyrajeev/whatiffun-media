# What if everyone on Earth boiled a kettle at the same time?  (all inputs + sources in notes.md)
people = 8.2e9            # world population (Census world clock, UN)
kettle_w = 2500           # UK kettle 2.5-3.0 kW (Wikipedia TV pickup); Drax 1 MW = 400 kettles; explainthatstuff 2,400 W
demand = people * kettle_w
print(f"kettles at once: {demand/1e12:.1f} TW")
world_twh = 30850         # 2024 world electricity: Ember '>30,000 TWh'; EI coal 10,613 TWh / Ember coal share 34.4%
print("EI-derived total TWh:", round(10613/0.344))
avg_w = world_twh*1e12/8760
print(f"world average power: {avg_w/1e12:.2f} TW -> kettles are {demand/avg_w:.1f}x")
# energy to boil 1 L from 10 C: 378 kJ (explainthatstuff; 4.2 kJ/kg/K x 90 K)
e = people * 378e3
day = world_twh*1e12*3600/365
print(f"boil energy {e/3.6e15:.2f} TWh = {100*e/day:.2f}% of one day's electricity")
print(f"water {people/1e3/2.5e3:.0f} Olympic pools (2.5 million L)")
print("1990 pickup 2800 MW =", 2800*400, "kettles (Drax 400/MW)")
