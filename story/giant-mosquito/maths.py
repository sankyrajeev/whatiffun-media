# Giant mosquito maths. Inputs and sources in notes.md.
mosq = 2.5e-6      # kg (AMCA, Indian River MCD)
meal = 5e-6        # litres per blood meal (AMCA, Calcasieu Parish)
horse = 500.0      # kg (PetMD, Vety)
person_blood = 5.0 # litres (Wikipedia Blood volume; BioNumbers 5.5 L)
k = horse / mosq
print("mass factor", k)

ratio = (meal*1000*1.06)/ (mosq*1000)   # g / g
print("meal/body", round(ratio,2))
big_meal = meal * k
print("giant meal litres", big_meal, "people drained", big_meal/person_blood)
L = k ** (1/3)
print("length factor", round(L,1), "area factor", round(L**2), "load per area factor", round(k/L**2,1))
print("giant length if mosquito 5 mm:", round(5e-3*L,2), "m")
