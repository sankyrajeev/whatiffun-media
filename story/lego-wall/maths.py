# What if the Great Wall of China was made of LEGO? Inputs + sources in notes.md
L = 8851.8e3          # m, Ming wall (TravelChinaGuide, ChinaHighlights, ChinaDiscovery)
H = 6.5               # m, average height 6-7 m (TravelChinaGuide; ChinaHighlights 5-8 m)
W = 5.0               # m, average width 4-5 m (TravelChinaGuide, ChinaDiscovery; base ~6.5 m)
b = 0.016; bh = 0.0096   # 2x2 brick on the 8 mm grid (Brickfact 15.8 mm, Orion 8 mm pitch), 9.6 mm tall
m = 1.152e-3          # kg per 2x2 (Gizmodo, KSL, Boing Boing)
made = 400e9          # LEGO bricks ever made, "well over 400 billion" (Interesting Engineering via lego.com; Techjury)
pyr = 6e9             # kg Great Pyramid (Wikiwand, Scienceblog)
crush_stack = 375_000 # bricks before bottom 2x2 breaks (Open University for BBC More or Less)
vol = L*H*W; per = b*b*bh; n = vol/per
print(f"wall volume {vol:.3e} m3, bricks {n:.3e}")
print(f"x all LEGO ever made: {n/made:.0f}")
print(f"mass {n*m/1e9:.1f} Mt = {n*m/pyr:.1f} Great Pyramids")
rows = H/bh; print(f"rows tall {rows:.0f}; share of crush limit {rows/crush_stack*100:.2f}%; could be {crush_stack/rows:.0f}x taller; tower {crush_stack*bh/1000:.2f} km")
for h,w in [(6,4),(7,5),(7.8,6.5)]: print(h,w, f"{L*h*w/per:.2e}")
