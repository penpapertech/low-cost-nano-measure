"""How far off can a reading be? 200 000 random boards with the tolerances of the data sheets. Run: python3 accuracy.py (needs numpy)

Resistors: inside +-1 %, spread evenly (cautious: real ones bunch nearer the middle). Not included: the scope itself (typically 1 to 3 %), noise,
solder joints of the 10 mohm shunt, layout. Room temperature, 15 to 35 C.
"""
import numpy as np

rng, N = np.random.default_rng(1), 200_000
u = lambda lim: rng.uniform(-lim, lim, N)                                                    # noqa: E731
dT = u(10)
res = lambda ppm: 1 + u(.01) + u(ppm * 1e-6) * dT                                           # noqa: E731
r1, r2, r3 = .01 * (1 + u(.01) + u(75e-6) * dT), 10 * res(100), 1e4 * res(100)
gain = (1 + 18e3 * res(100) / (2e3 * res(100))) * (1 + 180e3 * res(100) / (20e3 * res(100)))
# COS8552 grade B: offset 10 uV typical, 50 uV at most: taken as normal with sigma 15 uV, cut at 50. Bias: 100 pA typical, 500 at most
cut = lambda s, m: np.clip(rng.normal(0, s, N), -m, m)                                       # noqa: E731
g2 = gain / 10
bias = cut(150e-12, 500e-12)
zero = (cut(15e-6, 50e-6) + bias * 11e3) * gain * 1e3 + cut(15e-6, 50e-6) * g2 * 1e3           # mV = units
leak = 1e4 / (1.8 * .02569 / rng.uniform(2e-9, 25e-9, N) / 2)                                # two M7 diodes across the 10 k (guess of their spread)
chains = {"mA": (r1, 1e-3), "uA": (r1 + r2, 1e-6), "nA": ((r1 + r2 + r3) / (1 + leak), 1e-9)}
scope = 1 / (1 + 1e3 / 1e6)                                                                  # 1 k into 1 Mohm

print("gain error of a board        2 of 3 boards   95 of 100   worst case, everything at its limit")
for name, (r, unit) in chains.items():
    e = 100 * (r * gain * unit * 1e3 * scope - 1)
    worst = {"mA": 1, "uA": 1, "nA": 1}[name] + 4 * .9 + (.1 if name != "nA" else 1.1)
    print(f"  {name}   middle {e.mean():+5.2f} %      +-{np.percentile(abs(e - e.mean()), 68):.1f} %         +-{np.percentile(abs(e), 95):.1f} %      about +-{worst:.0f} %")
z = abs(zero)
print(f"zero: 2 of 3 boards within {np.percentile(z, 68):.1f} units, 95 of 100 within {np.percentile(z, 95):.1f}, limit {(50e-6 + 500e-12 * 11e3) * 1e5 + .5:.0f}")
print("\nerror of one reading in the uA range (nA and mA alike), 95 of 100 boards")
print("units      as built   zero subtracted   and scaled with one known current (reference 0.5 %)")
e = chains["uA"][0] * gain * 1e-3 * scope
drift = u(100e-6) * dT * 2 + rng.normal(0, .0025, N)
for n in (1, 10, 100, 1000):
    noise = rng.normal(0, .05, N)            # after averaging on the scope; plus reading the zero equally well
    p = lambda x: f"{np.percentile(abs(x), 95) / n * 100:6.1f} %"                            # noqa: E731
    print(f"{n:5}   {p(n * (e - 1) + zero + noise)}      {p(n * (e - 1) + noise * 1.4)}          {p(n * drift + noise * 1.4)}")

print("\nscale error with better resistors, 95 of 100 boards (R1 stays 1 %)")
print("                                  mA        uA        nA")
def scale(chain, amp):                                                                       # tolerance of R2 and R3, and of R5 to R8
    t = lambda tol: 1 + u(tol) + u((100 if tol > .005 else 50) * 1e-6) * dT                  # noqa: E731
    g = (1 + 18e3 * t(amp) / (2e3 * t(amp))) * (1 + 180e3 * t(amp) / (20e3 * t(amp)))
    a, b = 10 * t(chain), 1e4 * t(chain)
    return [np.percentile(abs(100 * (r * g * k * scope - 1)), 95) for r, k in ((r1, 1), (r1 + a, 1e-3), ((r1 + a + b) / (1 + leak), 1e-6))]
for text, tol in (("all 1 %", (.01, .01)), ("R5 to R8 0.1 %", (.01, .001)), ("R2, R3, R5 to R8 0.1 %", (.001, .001))):
    print(f"  {text:26}" + "".join(f"  +-{x:.1f} % " for x in scale(*tol)))
