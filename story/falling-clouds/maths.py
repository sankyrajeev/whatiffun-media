# What if every cloud on Earth fell at once? All inputs sourced in notes.md
cloud_kg = 0.5 * 1e9 / 1000     # 0.5 g/m^3 x 1e9 m^3 (1 km^3 cumulus; USGS, LOC) = 500,000 kg
elephant_t = 5.0                # African elephant up to ~6 t (NatGeo, PBS)
atm_km3 = 12_900                # USGS; NOAA 3,100 mi^3
mi3 = 3_100 * 4.16818           # NOAA cross-check
superior_km3 = 12_100           # EPA
earth_km2 = 510.1e6             # NASA Earth fact sheet
ocean_km2 = 361e6               # NOAA
mass_t = atm_km3 * 1e9 * 1000 / 1000   # km3 -> m3 -> kg -> t  (1 m3 = 1 t)
print("cloud tonnes", cloud_kg/1000, "elephants", cloud_kg/1000/elephant_t)
print("NOAA mi3 -> km3", round(mi3))
print("atm water tonnes %.3e" % (atm_km3*1e9))
print("lake superiors", atm_km3/superior_km3)
print("depth over earth cm", atm_km3/earth_km2*1e5)
print("sea rise cm", atm_km3/ocean_km2*1e5)
print("1-km3 clouds worth (billion)", atm_km3*1e12/cloud_kg/1e9)
