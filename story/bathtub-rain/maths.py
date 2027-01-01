import math
V=0.160            # m^3, full bathtub ~150-200 L (Alliance for Water Efficiency); 160 L as in lifetime-spit
rho_w, rho_a, Cd, g = 1000, 1.2, 0.47, 9.81
r=(3*V/(4*math.pi))**(1/3); A=math.pi*r*r; m=V*rho_w
v=math.sqrt(2*m*g/(rho_a*Cd*A)); KE=0.5*m*v*v
car=1500; vcar=math.sqrt(2*KE/car)
d_real=5e-3; n_real=(2*r/d_real)**3
v_real=9
print(f"drop diameter {2*r*100:.0f} cm, mass {m:.0f} kg")
print(f"terminal speed {v:.0f} m/s = {v*3.6:.0f} km/h (real big drop {v_real} m/s = {v_real*3.6:.0f} km/h, x{v/v_real:.0f})")
print(f"energy {KE/1e6:.2f} MJ = a {car} kg car at {vcar*3.6:.0f} km/h")
print(f"one tub drop = {n_real/1e6:.1f} million normal 5 mm drops")
print(f"1 cm shower = 10 L/m2 -> one tub drop per {V*1000/10:.0f} m2 (a 4x4 m patch)")
