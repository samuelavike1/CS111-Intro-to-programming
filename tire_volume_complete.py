# Purpose: Read tire dimensions, compute volume in liters, display it,
# and append date + inputs + rounded volume to volumes.txt.
# Formula: v = (π * w^2 * a * (w*a + 2540*d)) / 10_000_000_000
# where w = width (mm), a = aspect ratio, d = wheel diameter (inches)

import math
from datetime import datetime

# Input
w = int(input("Enter the width of the tire in mm (ex 205): "))
a = int(input("Enter the aspect ratio of the tire (ex 60): "))
d = int(input("Enter the diameter of the wheel in inches (ex 15): "))

# Compute volume (liters)
v = (math.pi * (w ** 2) * a * (w * a + 2540 * d)) / 10_000_000_000

# Output (rounded to two decimals)
v_rounded = round(v, 2)
print(f"The approximate volume is {v_rounded} liters")

# Log to file: YYYY-MM-DD, w, a, d, v_rounded
today = f"{datetime.now():%Y-%m-%d}"
with open("volumes.txt", "at") as f:
    print(f"{today}, {w}, {a}, {d}, {v_rounded}", file=f)
