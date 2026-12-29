"""Simulates scope_amp.py in every range: gain, limits, bandwidth, worn battery, overload, switch between two ranges.
Typical models, no layout effects. Run: ~/.local/share/uv/tools/pcbdesigner/bin/python simulate.py"""
import math, os, pathlib, runpy
from pcbdesigner import Design, sim
from pcbdesigner.sim import Simulation

os.chdir(pathlib.Path(__file__).parent)
d = next(v for v in runpy.run_path("scope_amp.py").values() if isinstance(v, Design))
# SPICE knows no 4-pad shunt, slide switch, fuse of 75 mohm or cell: give each a model. The contact is bad on purpose (50 mohm)
d.spice(d.parts["R1"], ".subckt SHUNT a b c e\nR1 a e 0.01\nRs a b 100u\nRt e c 100u\n.ends", [1, 2, 3, 4])
d.spice(d.parts["F1"], ".subckt FUSE a b\nR1 a b 0.075\n.ends", [1, 2])
d.spice(d.parts["SW2"], ".subckt PWR a b c\nR1 b c 0.05\nR2 a b 1e9\n.ends", [1, 2, 3])
# amplifier with a soft limit 5 mV from the rails; 1.5 MHz, 120 dB
AMP = (".subckt AMP p n vp vn out\nRi p n 1e9\nGm 0 x p n 1e-3\nR1 x 0 1e9\nC1 x 0 106.1p\n"
       "Bo o vn V=V(vp,vn)/2+(V(vp,vn)/2-0.005)*tanh(V(x)/(V(vp,vn)/2-0.005))\nRo o out 60\n.ends")
d.spice(d.parts["U1"], f".subckt AMP2 pa na oa pb nb ob vp vn\nX1 pa na vp vn oa AMP\nX2 pb nb vp vn ob AMP\n.ends\n{AMP}", [3, 2, 1, 5, 6, 7, "V+", "V-"])
# 1N4007 type: IS 7 nA, N 1.8, 15 pF at 0 V
for r in ("D1", "D2"):
    d.spice(d.parts[r], ".subckt M7 a k\nD1 a k DM\n.model DM D(IS=7e-9 N=1.8 RS=0.04 CJO=15p)\n.ends", ["A", "K"])
NETS = ["IN_P", "IN_N", "OUT", "COM", "VCC", "AMP_IN"]
RANGES = {"mA": (1, 1e-3), "uA": (2, 1e-6), "nA": (4, 1e-9), "between": (None, 1e-3)}


def job(rng, analysis, current, battery=3.0):
    closed = RANGES[rng][0]
    body = "\n".join(f"R{k} c t{k} {0.05 if k == closed else 5e9}" for k in (1, 2, 4))
    d.spice(d.parts["SW1"], f".subckt RSW t1 t2 c t4\n{body}\n.ends", [1, 2, 3, 4])
    s = Simulation("x", analysis, {"BAT_P": battery}, {}, NETS, {}, "BAT_N")
    text, node, _ = sim.netlist(d, s)
    lines = text.splitlines()
    end = max(k for k, l in enumerate(lines) if l.strip().lower() == ".end")
    lines.insert(end, f"Idut {node['IN_N']} {node['IN_P']} {current}\nRprobe {node['OUT']} {node['COM']} 1Meg\nCprobe {node['OUT']} {node['COM']} 200p")
    return {"text": "\n".join(lines) + "\n", "analysis": analysis, "nodes": [node[n] for n in NETS]}


def run(jobs):
    res = []
    for a in sim._engine(jobs, lambda *x: None):
        if a.get("error"):
            raise SystemExit(a["error"])
        res.append((a["scale"], {n: x for n, x in zip(NETS, a["values"])}))
    return res


rows = [(r, n, b) for b in (3.0, 2.4, 2.0) for r in ("mA", "uA", "nA") for n in (0, 1, 100, 300, 1000, -1000)]
print("range  battery  current   output      error   voltage lost in the meter")
for (r, n, b), (_, v) in zip(rows, run([job(r, "op", f"DC {n * RANGES[r][1]:g}", b) for r, n, b in rows])):
    g = lambda k: v[k][0][-1]                                                               # noqa: E731
    o = 1e3 * (g("OUT") - g("COM"))
    print(f"{r:5} {b:6.1f} V {n:6} {r}  {o:8.2f} mV  {'' if not n else f'{100 * (o / n - 1):6.2f} %':9} {1e3 * (g('IN_P') - g('IN_N')):9.3f} mV")

print("\nhighest reading, mA range")
for b in (3.0, 2.4, 2.0):
    v = run([job("mA", "op", "DC 2", b), job("mA", "op", "DC -2", b)])
    print(f"  battery {b} V: +{1e3 * (v[0][1]['OUT'][0][-1] - v[0][1]['COM'][0][-1]):.0f} / {1e3 * (v[1][1]['OUT'][0][-1] - v[1][1]['COM'][0][-1]):.0f}")

print("\nbandwidth, -3 dB")
for r, (_, unit) in list(RANGES.items())[:3]:
    f, v = run([job(r, "ac dec 60 10 10Meg", f"DC 0 AC {unit:g}")])[0]
    z = lambda n, k: complex(v[n][0][k], v[n][1][k])                                        # noqa: E731
    m = [abs(z("OUT", k) - z("COM", k)) for k in range(len(f))]
    print(f"  {r}: {next(x for x, y in zip(f, m) if y < m[0] / math.sqrt(2)) / 1e3:.0f} kHz, peak {20 * math.log10(max(m) / m[0]):.2f} dB, at 10 Hz {1e3 * m[0]:.4f} mV per unit")

print("\noverload: 1 A in the wrong range or with the switch between two ranges")
for r in ("uA", "nA", "between"):
    v = run([job(r, "op", "DC 1")])[0][1]; g = lambda k: v[k][0][-1]                        # noqa: E731
    print(f"  {r}: {g('IN_P') - g('IN_N'):.2f} V lost, amplifier input at {g('AMP_IN'):.2f} V of {g('VCC'):.2f} V")
# noise from data sheet numbers: amplifier 50 nV, both stages' resistors, 1 k; the 10 k shunt only where it is in the way (mA, uA: R3 always is)
k4t = 4 * 1.38e-23 * 298
dens = math.sqrt(50e-9 ** 2 + k4t * (10e3 + 1e3 + 1.8e3) + (50e-9 ** 2 + k4t * 18e3) / 100)
print(f"\nnoise, calculated: {dens * 1e9:.0f} nV/rtHz at the input, about {dens * 100 * math.sqrt(1.2 * 90e3) * 1e3:.1f} units rms at 90 kHz, {dens * 100 * math.sqrt(1.57 * 1e3) * 1e3:.2f} rms at 1 kHz")
