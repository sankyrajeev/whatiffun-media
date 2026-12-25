V=2.6e6          # m3, Wikiwand Great Pyramid / New World Encyclopedia
cube=0.016*0.016*0.011   # m3, Wikiwand Cube sugar (16x16x11 mm)
m_cube=4e-3      # kg, Tasting Table / Wikiwand (3-5 g)
n=V/cube; mass=n*m_cube
print("cubes %.3g"%n, "mass t %.3g"%(mass/1e3), "density",m_cube/cube)
world=189.3e6    # t/yr Statista 2025/26 (USDA)
print("weeks of world sugar", mass/1e3/(world/52))
kcal=mass*1e3*3.94; pop=8.2e9
print("days feeding everyone at 2000 kcal", kcal/(pop*2000), "years", kcal/(pop*2000)/365)
base=230.3**2; rain=0.0248   # Wikiwand Climate of Egypt 24.8 mm; weather-atlas ~25 mm
water_L=base*rain*1000; sol=2.115  # kg/L, 211.5 g/100 mL at 20C (chemeurope)
per_yr=water_L*sol
print("rain L/yr %.3g"%water_L, "max sugar dissolved t/yr %.0f"%(per_yr/1e3), "years", mass/per_yr)
