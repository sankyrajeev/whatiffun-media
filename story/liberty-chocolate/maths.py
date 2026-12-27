# liberty-chocolate: the numbers said in the video
inch = 25.4
skin_mm = 3/32*inch                      # NPS statue statistics: 3/32 in, "two pennies placed together"
print("copper skin mm", round(skin_mm, 2))           # 2.38 -> "under two and a half millimetres"
print("statue base->torch m", 46.05)                 # NPS: 151 ft 1 in = 46.05 m -> "forty-six metres"
f2c = lambda f: (f-32)*5/9
print("chocolate melts C", round(f2c(86),1), "-", round(f2c(90),1))  # LoC 86-90 F -> 30-32 C
print("cocoa butter C", 34.1, "(Wikipedia), LoC 93 F =", round(f2c(93),1))
print("90 F in C", round(f2c(90),1), "; NYC averages 15 days/yr >= 90 F (NWS)")  # "past thirty-two on about fifteen days"
print("years to green", 1920-1886, "(history.com: half green 1910, fully green a decade later)")  # "about thirty years"
