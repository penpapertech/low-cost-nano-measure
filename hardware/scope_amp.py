"""Current adapter for an oscilloscope: 1 mV per nA, per uA or per mA. One CR2032, manual range switch, 2 layers, hand soldered.

How it works
  IN+ -> fuse -> range switch -> somewhere in a chain of three shunts in series: 10 k + 10 ohm + 10 mohm -> IN-
  The amplifier always reads the TOP of the chain. The part of the chain above the point where the current enters carries no current,
  so it only passes the voltage on. The switch contact is therefore never inside the measured voltage, with a single pole.
  Two stages of x10 make x100: 10 uV per unit across the shunt becomes 1 mV per unit at the output.
  COM is half the battery voltage, made by two resistors. Everything is measured against COM, so it need not be exact or stiff.

Sources: COSINE COS8552 Rev 2.3 (p.3 1.8 to 5.5 V, inputs 10 mA max; p.4 offset 50 uV max for grade B = COS8552SR, bias 500 pA max, 1.5 MHz,
55 uA per amplifier, swing 15 mV at 10 k; p.7 1 k in series with a capacitive load). SHOU HAN SS-13D07VG4 and SS-12D07VG4 (0.3 A, 30 / 50 mohm).
MYOUNG MY-CP-0325 (cell holder). KEFA KF301-5.0. Littelfuse 466 (1 A: 75 mohm). Milliohm HoLR1206. MDD M7.
"""
import pathlib
from dataclasses import replace

from pcbdesigner import Design, make_footprint, sim

W, H = 62, 29
d = Design("scope_amp", size=(W, H), corner_radius=2, title="Scope current adapter 1 mV = 1 nA / 1 uA / 1 mA", revision="D")
R = "Resistor_SMD:R_0603_1608Metric_Pad0.98x0.95mm_HandSolder"
C = "Capacitor_SMD:C_0603_1608Metric_Pad1.08x0.95mm_HandSolder"
C8, SMA = "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder", "Diode_SMD:D_SMA"

# ------------------------------------------------------------ footprints from the makers' drawings
pin = lambda n, x: {"number": n, "x": x, "y": 0, "w": 1.5, "h": 1.9, "shape": "oval", "drill": 0.8}          # noqa: E731
tab = lambda n, x: {"number": n, "x": x, "y": 0, "w": 1.5, "h": 2.3, "shape": "oval", "drill": (0.7, 1.5)}    # noqa: E731
# holes from the left 4 - 2 - 2 mm apart, the common one is second (KiCad's symbol calls the common pin 3); tabs 12.4 mm apart. It fits in one way only
SS13 = make_footprint("SS-13D07", [pin(1, -4), pin(3, 0), pin(2, 2), pin(4, 4), tab(5, -6.2), tab(5, 6.2)], body=(12.8, 4.4), height=8.7)
SS12 = make_footprint("SS-12D07", [pin(1, -2), pin(2, 0), pin(3, 2), tab(4, -4.15), tab(4, 4.15)], body=(8.7, 4.4), height=8.7)
# origin in the middle of the 24.5 x 22.1 mm outline, which is 1.2 mm beside the middle of the cell
HOLDER = make_footprint("BS-02-A1AJ010", [{"number": 1, "x": 10.9, "y": 0, "w": 2.4, "drill": 1.2}, {"number": 2, "x": -9.1, "y": 0, "w": 2.4, "drill": 1.2}],
                        body=(24.5, 22.1), height=8.6)
# 1206 with split pads, as KiCad's R_Shunt_Ohmite_LVK12: 1 and 4 carry the current, 2 and 3 measure. A four-terminal shunt (two contacts at each end)
# keeps its solder joints out of the measurement; an ordinary 1206 joins each pair with its solder, so no copper track is inside the measurement
SHUNT = make_footprint("R_1206_4pad", [{"number": n, "x": x, "y": y, "w": 1.75, "h": 1.1} for n, x, y in
                                       ((1, -1.375, -0.7), (2, -1.375, 0.7), (3, 1.375, 0.7), (4, 1.375, -0.7))], body=(3.2, 1.6), height=0.7, pin1=False)

# ------------------------------------------------------------ helpers
LCSC = {"10k": "C25804", "10": "C2906983", "1k": "C21190", "18k": "C25810", "2k": "C22975", "180k": "C22827", "20k": "C4184", "100": "C22775",
        "100nF": "C14663", "100pF C0G": "C1635", "10uF 10V": "C17024"}


def two(kind, ref, value, a, b, at, rot=0, fp=None, **k):
    fp = fp or (R if kind == "R" else C)
    p = d.add("Device:" + kind, ref, value + (" 1%" if kind == "R" else ""), fp, at=at, rot=rot, **({"lcsc": LCSC[value]} if value in LCSC else {}), **k)
    d.connect(a, p[1]); d.connect(b, p[2])
    return p


com, vm, vp = d.net("COM", power=True), d.net("BAT_N", power=True), d.net("VCC", power=True)
inp, inn, fused = d.net("IN_P"), d.net("IN_N"), d.net("FUSED")
sh_ma, tap_ma, sh_ua, sh_na = d.net("SH_MA"), d.net("TAP_MA"), d.net("SH_UA"), d.net("SH_NA")

# ------------------------------------------------------------ current path
j1 = d.add("Connector_Generic:Conn_01x02", "J1", "INPUT", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-2-5.0-H_1x02_P5.00mm_Horizontal",
           at=(5.6, 8.0), rot=270, lcsc="C474881", mpn="KF301-5.0-2P")
d.connect(inp, j1[1]); d.connect(inn, j1[2])
f1 = d.add("Device:Fuse", "F1", "1A fast", "Fuse:Fuse_1206_3216Metric", at=(13.2, 5.0), lcsc="C151135", mpn="0466001.NRHF")
d.connect(inp, f1[1]); d.connect(fused, f1[2])
sw = d.add("Switch:SW_SP3T", "SW1", "RANGE", SS13, at=(16.4, 24.6), lcsc="C2681578", mpn="SS13D07VG4")
d.connect(sh_ma, sw[1]); d.connect(sh_ua, sw[2]); d.connect(fused, sw[3]); d.connect(sh_na, sw[4])
r1 = d.add("Device:R_Shunt", "R1", "0.01 1% 1W", SHUNT, at=(10.2, 18.6), rot=90, lcsc="C601097", mpn="HoLR1206-1W-10mR-1%-75ppm")
d.connect(sh_ma, r1[1]); d.connect(tap_ma, r1[2]); d.connect(com, r1[3]); d.connect(inn, r1[4])
two("R", "R2", "10", tap_ma, sh_ua, (20.6, 21.1))
two("R", "R3", "10k", sh_ua, sh_na, (20.6, 19.35), 180)
# back to back: they carry the current while the switch is between two ranges, or when it is too high for the range
d1 = d.add("Device:D", "D1", "M7", SMA, at=(14.6, 9.4), lcsc="C95872", mpn="M7")
d2 = d.add("Device:D", "D2", "M7", SMA, at=(14.6, 13.2), rot=180, lcsc="C95872", mpn="M7")
d.connect(inn, d1["K"], d2["A"]); d.connect(fused, d1["A"], d2["K"])

# ------------------------------------------------------------ amplifier, 10 x 10
u1 = d.add("Amplifier_Operational:OPA2333xxD", "U1", "COS8552SR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", at=(26.6, 13.6), lcsc="C2685362", mpn="COS8552SR")
d.connect(vp, u1["V+"]); d.connect(vm, u1["V-"])
a_in, a_fb, a_out, b_fb, b_out = d.net("AMP_IN", u1[3]), d.net("FB1", u1[2]), d.net("X10", u1[1], u1[5]), d.net("FB2", u1[6]), d.net("X100", u1[7])
two("R", "R4", "1k", sh_na, a_in, (20.8, 17.6)); two("C", "C4", "100pF C0G", a_in, com, (20.8, 15.9))
two("R", "R5", "18k", a_out, a_fb, (20.8, 11.4)); two("R", "R6", "2k", a_fb, com, (20.8, 13.1))
two("R", "R7", "180k", b_out, b_fb, (32.2, 11.6), 180); two("R", "R8", "20k", b_fb, com, (32.2, 13.4))
two("C", "C5", "optional", b_out, b_fb, (32.2, 9.9), 180, dnp=True)
two("C", "C3", "100nF", vp, vm, (26.6, 9.4), 180)
j2 = d.add("Connector_Generic:Conn_01x02", "J2", "SCOPE", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", at=(26.4, 3.2), rot=90, lcsc="C492401", mpn="PZ254V-11-02P")
# the cell check is a flat pad away from the header, so that a probe clip on COM cannot touch it
tp = d.add("Connector:TestPoint", "TP1", "BAT", "TestPoint:TestPoint_Pad_D2.0mm", at=(34.4, 5.6))
out = d.net("OUT", j2[1]); d.connect(com, j2[2]); d.connect(vp, tp[1])
two("R", "R9", "1k", b_out, out, (22.0, 6.0), 180)

# ------------------------------------------------------------ battery; R10 also limits the current of a cell put in the wrong way round
bt = d.add("Device:Battery_Cell", "BT1", "CR2032", HOLDER, at=(48.6, 14.5), lcsc="C5239862", mpn="BS-02-A1AJ010")
sp = d.add("Switch:SW_SPDT", "SW2", "POWER", SS12, at=(30.0, 24.6), lcsc="C2939726", mpn="SS12D07VG4")
bat = d.net("BAT_P", bt["+"], sp[3], power=True); d.connect(vm, bt["-"])
two("R", "R10", "100", d.net("SW_ON", sp[2]), vp, (28.4, 20.6), 180)
d.nc(sp[1])
d.connect(com, sw[5], sp[4])
two("R", "R11", "10k", vp, com, (32.4, 16.8)); two("R", "R12", "10k", com, vm, (32.4, 18.5))
two("C", "C1", "10uF 10V", vp, vm, (24.3, 19.5), fp=C8); two("C", "C2", "10uF 10V", com, vm, (32.4, 20.6), fp=C8)

# ------------------------------------------------------------ 3D shapes from LCSC / EasyEDA, for these part numbers: file, shift in mm (y up), turn
for part, name, shift, turn in ((sw, "SS13D07VG4", (0, 0, 0), 0), (sp, "SS12D07VG4", (0, 0, 4.5), 180), (bt, "BS-02-A1AJ010", (-1.2, 0, 0), 0), (r1, "R1206_shunt", (0, 0, 0), 0)):
    if pathlib.Path(f"models/{name}.step").exists():        # get_models.sh fetches them; without them the parts are drawn as boxes
        part.footprint = replace(part.footprint, model=f"models/{name}.step", model_at=(shift, (1, 1, 1), (0, 0, turn)))

# ------------------------------------------------------------ facts for the review and the simulation
d.voltage("BAT_P", 2.0, 3.3, source=True); d.voltage("VCC", 1.95, 3.3); d.voltage("COM", 0.95, 1.65); d.load("VCC", 0.0003)
for n in ("IN_P", "IN_N", "FUSED", "SH_MA"):
    d.current(n, 1.0)
d.spice(u1, sim.opamp2(gain_bandwidth=1.5e6, gain=1e7, swing=(0.015, 0.00025)), [3, 2, 1, 5, 6, 7, "V+", "V-"])

d.accept("decoupling", "C3 sits between the two supply pins; there is no ground net, COM is the middle of the battery")

# ------------------------------------------------------------ copper
d.netclass("signal", ["AMP_IN", "FB1", "FB2", "X10", "X100", "OUT", "SH_NA", "SH_UA", "TAP_MA"], track=0.25)
d.netclass("supply", ["BAT_P", "BAT_N", "VCC", "SW_ON"], track=0.4)
d.pour("COM", ["F.Cu", "B.Cu"])
d.keepout([(36.9, 3.0), (60.9, 3.0), (60.9, 26.0), (36.9, 26.0)], ["F.Cu"])          # nothing but the two pins below the cell
d.pour("IN_P", ["F.Cu"], [(4.0, 3.6), (12.5, 3.6), (12.5, 6.4), (8.0, 6.8), (8.0, 9.6), (4.0, 9.6)], priority=3, thermal=False)
d.pour("IN_N", ["F.Cu"], [(4.0, 10.7), (8.4, 10.7), (11.2, 8.0), (13.9, 8.0), (13.9, 14.6), (12.2, 14.6), (12.2, 17.9), (8.3, 17.9), (8.3, 14.9), (4.0, 14.9)], priority=3, thermal=False)
d.pour("FUSED", ["F.Cu"], [(13.9, 3.6), (18.1, 3.6), (18.1, 22.6), (17.3, 23.4), (17.3, 25.9), (15.0, 25.9), (15.0, 7.0), (13.9, 7.0)], priority=2, thermal=False)
d.pour("SH_MA", ["F.Cu"], [(8.3, 19.2), (10.6, 19.2), (10.6, 21.6), (13.6, 23.2), (13.6, 26.0), (11.2, 26.0), (8.3, 22.0)], priority=3, thermal=False)

# the tap of the 10 mohm shunt passes below the current path, so that no track cuts the wide copper of FUSED
d.track("TAP_MA", [(10.83, 20.1), (13.6, 20.1), (14.0, 20.5)], "F.Cu", 0.25); d.via("TAP_MA", (14.0, 20.5))
d.track("TAP_MA", [(14.0, 20.5), (18.6, 20.5), (18.8, 20.7)], "B.Cu", 0.25); d.via("TAP_MA", (18.8, 20.7))
d.track("TAP_MA", [(18.8, 20.7), (19.7, 21.1)], "F.Cu", 0.25)
for q in r1.footprint.pads:
    if q.number == "3":          # the one place where COM meets the current path
        q.solid = True

# ------------------------------------------------------------ print
for t, at, s in (("IN+", (5.6, 4.0), 1.0), ("IN-", (5.6, 17.0), 1.0), ("mA", (13.4, 27.9), 0.9), ("uA", (16.4, 27.9), 0.9), ("nA", (19.4, 27.9), 0.9),
                 ("OFF", (28.0, 27.9), 0.9), ("ON", (32.0, 27.9), 0.9), ("OUT", (25.6, 0.75), 0.8), ("COM", (28.9, 0.75), 0.8), ("BAT", (34.4, 3.6), 0.8), ("CR2032, + SIDE UP", (48.6, 27.4), 1.0)):
    d.text(t, at, s)
d.text("1 mV = 1 nA / 1 uA / 1 mA", (31, 10.0), 1.4, 0, "bottom"); d.text("max 0.3 A, peaks to 1 A. NO MAINS", (31, 12.2), 1.0, 0, "bottom")
d.text("SCOPE GROUND = IN-", (31, 19.5), 1.0, 0, "bottom"); d.text("SCOPE AMP D", (31, 22.0), 1.0, 0, "bottom")

# ------------------------------------------------------------ for the bench. Black probe on the cell's minus (BT1 pin 2) for these
on = "cell in, switch ON, nothing at the input"
d.expect("VCC", "the cell less some 30 mV", volts=(2.0, 3.3), when=on)
d.expect("COM", "half of VCC", volts=(1.0, 1.65), when=on, driver=d.parts["R11"][2])
for n, who in (("AMP_IN", d.parts["R4"][2]), ("FB1", d.parts["R5"][2]), ("FB2", d.parts["R7"][2]), ("X10", u1[1]), ("X100", u1[7]), ("OUT", d.parts["R9"][2]),
               ("SH_NA", d.parts["R3"][2]), ("SH_UA", d.parts["R2"][2]), ("TAP_MA", r1[2]), ("IN_N", r1[4])):
    d.expect(n, "same as COM within 5 mV" if n in ("X100", "OUT") else "same as COM within 1 mV", volts=(1.0, 1.65), when=on, driver=who)
d.expect("BAT_N", "the cell's minus, reference of these measurements", volts=(0, 0), when=on)
d.assembly_note("two or four contacts, both fit, either way round. With four contacts no solder may join the two pads of one end", r1)
d.assembly_note("clip the scope's ground to COM", j2)
d.assembly_note("only a pad, nothing to solder: touch it with the probe tip to check the cell", tp)
d.assembly_note("leave empty; 100 pF C0G here lowers the bandwidth to about 9 kHz and the noise to a third", d.parts["C5"])
