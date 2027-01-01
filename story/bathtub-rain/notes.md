# What if every raindrop was the size of a bathtub?

Kind: Earth and space (weird what-if). Maths in `maths.py`.

## Inputs (≥ 2 sources each)
- **Full bathtub ≈ 160 L.** Alliance for Water Efficiency: typical tub 100–170 L, full to overflow 150–200 L (https://allianceforwaterefficiency.org/node/1472); Royal Bathrooms / EngineerFix ~150–200 L (https://royalbathrooms.co.uk/blog/how-much-water-does-a-bathtub-hold, https://engineerfix.com/how-much-water-does-a-bathtub-hold/).
- **Real raindrops top out around 4–6 mm wide, then break up.** USGS: larger than ~4–4.5 mm radius they distort into a "parachute" and break up (https://www.usgs.gov/water-science-school/science/are-raindrops-shaped-teardrops); NASA GPM: "pulls apart when it grows to around 4 millimeters or more", top half of a hamburger bun (https://gpm.nasa.gov/resources/students-and-educators/the-shape-of-a-raindrop); UW-Madison Weather Guys: never bigger than ~1/4 inch (6.4 mm), hamburger-bun shape (https://wxguys.ssec.wisc.edu/2026/04/13/raindrop-shapes/); Hypertextbook: 0.1–5 mm, rarely 8 mm (https://hypertextbook.com/facts/2001/IgorVolynets.shtml). Script says "about five millimetres".
- **Big raindrops fall at ~9–10 m/s (~32–36 km/h).** Hypertextbook/Kaplan: 9 m/s for 5 mm, 10 m/s for 6 mm (https://hypertextbook.com/facts/2007/EvanKaplan.shtml); Weather Guys: ~10 m/s, ~20 mph. Script: "about thirty kilometres an hour".
- **Car ≈ 1,500 kg.** CBS: new cars built 2024 average 1,554 kg (https://www.cbs.nl/en-gb/news/2025/18/passenger-cars-keep-getting-longer-wider-and-heavier); CarsGuide: small SUV ~1,380 kg, medium ~1,630 kg (https://www.carsguide.com.au/car-advice/whats-the-average-weight-of-a-car-89728).
- **1 mm of rain = 1 L per m².** Bureau of Meteorology FAQ (https://www.bom.gov.au/climate/cdo/about/faq-data.shtml); MeteoSwiss (https://www.meteoswiss.admin.ch/weather/weather-and-climate-from-a-to-z/precipitation.html).

## Maths (maths.py)
- 160 L sphere → 67 cm wide, 160 kg (≈ two 80 kg adults).
- Terminal speed, sphere Cd 0.47, air 1.2 kg/m³: v = √(2mg/ρCdA) = 125 m/s ≈ 450 km/h (14× a real big drop).
- Energy ½mv² = 1.25 MJ = a 1,500 kg car at 147 km/h ("a hundred and fifty").
- A 1 cm rainy day = 10 L/m² → one 160 L drop per 16 m² (a 4 × 4 m, small-bedroom-sized patch).
- One tub drop = 2.4 million 5 mm drops ("millions of normal drops").
- Twist: surface tension can't hold drops past ~5 mm; air flattens them (bun → parachute) and rips them apart, so the tub would break into ordinary rain long before reaching the ground. (Simplification: the real break-up of such a huge blob would be violent spray; the spoken claim stays at "millions of normal drops".)
