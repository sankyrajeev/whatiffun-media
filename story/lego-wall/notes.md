# What if the Great Wall of China was made of LEGO?
Kind: famous things remade. Maths in maths.py. Quick search found no well-known video with this question.

## Inputs
- Ming wall 8,851.8 km; all sections 21,196 km — [TravelChinaGuide](https://www.travelchinaguide.com/china_great_wall/statistics-figures.htm), [ChinaHighlights](https://www.chinahighlights.com/greatwall/fact/), [ChinaDiscovery](https://chinadiscovery.com/great-wall/facts/how-big-is-the-great-wall-of-china.html)
- Average height 6–7 m (TravelChinaGuide), 5–8 m (ChinaHighlights), 7.8 m (ChinaDiscovery) → 6.5 m used
- Average width 4–5 m (TravelChinaGuide, ChinaDiscovery; base ~6.5 m) → 5 m used
- Brick grid 8 mm per stud, brick 9.6 mm tall — [Brickfact](https://brickfact.com/blog/guidebooks/lego-brick-dimensions) (2x2 = 15.8 mm), [Orion Robots](https://orionrobots.co.uk/pages/lego-specifications.html) → 2x2 occupies 16 × 16 × 9.6 mm
- 2x2 brick 1.152 g; held 4,240 N = 432 kg; 375,000 bricks = 3.5 km before the bottom brick breaks; Open University (Dr Ian Johnston) for BBC More or Less — [Boing Boing](https://boingboing.net/2012/12/04/tallest-possible-lego-tower-he.html), [Gizmodo](https://gizmodo.com/how-tall-can-a-lego-tower-be-before-it-crushes-itself-5965451), [Smithsonian](https://www.smithsonianmag.com/legacy_blog/how-much-abuse-can-a-single-lego-brick-take/), [KSL](https://www.ksl.com/article/23259909/how-tall-could-a-lego-tower-get-before-self-destructing), [Brothers Brick](https://www.brothers-brick.com/2012/12/05/how-many-lego-bricks-stacked-vertically-would-crush-the-bottom-brick)
- "Well over 400 billion" LEGO bricks made since 1958 — [Interesting Engineering](https://interestingengineering.com/master-builders-13-more-facts-that-you-always-wanted-to-know-about-lego) (citing lego.com), [Techjury](https://techjury.net/blog/lego-facts/); Gizmodo 2013 said 472 billion
- Great Pyramid ~6 million tonnes — [Wikiwand](https://www.wikiwand.com/en/articles/Great_Pyramid), [Scienceblog](https://scienceblog.com/great-pyramid-giza-weighs-roughly-eighteen-times-much/)

## Results (maths.py)
- volume 2.88e8 m³ → 1.17e14 bricks ("around a hundred and twenty trillion"; range 86–183 trillion over the height/width spread)
- ÷ 400 billion = 293× ("about three hundred times")
- 135 Mt = 22.5 Great Pyramids ("more than twenty")
- 6.5 m = 677 bricks tall ("under seven hundred"); limit 375,000 → 554× ("five hundred times taller"), 0.18% of the crush limit
## Left out
- Yearly LEGO production (sources disagree: 19–75 billion/yr), so no "years to build" beat.
- Bricks treated as packed solid on the 8 mm grid.
