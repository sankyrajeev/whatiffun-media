# saved-blinks: what if you saved up every blink and did them all at once?
per_min = 15            # 15-20/min (Healthline, Smithsonian, Gizmodo); Cleveland Clinic 14-17 -> take the low end
awake_h = 16            # 8 h sleep assumed (Cleveland Clinic's daily figure uses the same)
closed_frac = 0.10      # eyes shut ~10% of waking time (Healthline, Smithsonian; Gizmodo: 400 ms lost/blink = 10% of viewing time)
years = 80
per_day = per_min*60*awake_h
print("blinks/day", per_day)                       # 14,400 (Healthline 14,400-19,200)
print("blinks/lifetime", per_day*365*years)        # ~420 million
dark_day_min = awake_h*60*closed_frac
print("dark min/day", dark_day_min)                # 96 min
dark_year_days = dark_day_min*365/60/24
print("dark days/year", round(dark_year_days,1))   # ~24.3 days
print("dark years/life", round(dark_year_days*years/365,2))  # ~5.3 years
# cross-check with per-blink duration: 14,400 x 0.4 s (Gizmodo) = 96 min; x 0.1 s (Healthline low) = 24 min
print("check 0.4s", per_day*0.4/60, "min; 0.1s", per_day*0.1/60, "min")
