# Car driving straight up at a steady 100 km/h (motorway speed; Hoyle's "an hour's drive").
v = 100.0                      # km/h
karman = 100.0                 # km, FAI edge of space (space.com, Scientific American)
moon = 384_400.0               # km average (RMG, Sky at Night, space.com/NASA)
au = 149_597_870.7             # km (NASA JPL SSD glossary; space.com)
ly = 9.4607e12                 # km per light-year
proxima = 4.24 * ly            # NASA: "about 4.24 light-years"
voy = 61_000.0                 # km/h, NASA Voyager 1 page "nearly 38,000 mph (61,000 kph)"
h_yr = 24 * 365.25
print("space   h", karman / v)
print("moon    h", moon / v, "days", moon / v / 24)
print("sun     yr", au / v / h_yr)
print("proxima km %.3e" % proxima, "car yr %.3e" % (proxima / v / h_yr))
print("voyager to proxima yr", proxima / voy / h_yr)
print("apollo11 75.8 h vs car moon x", (moon / v) / 75.8)
