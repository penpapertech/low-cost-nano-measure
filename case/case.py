# /// script
# requires-python = ">=3.10"
# dependencies = ["cadquery==2.8.0"]
# ///
"""Case for the scope current adapter, revision D: base and lid for a 3D printer. Units mm.
Run: uv run case/case.py            writes case/out/base.stl and lid.stl, and checks that nothing collides

x and y are those of the board drawing: x to the right, y DOWN, zero at the board's upper left corner. z is up, zero at the table.
The board has no screw holes: it lies on two rails and the lid's four corner posts hold it down. Two screws close the lid over the coin cell."""
import multiprocessing
import pathlib
import cadquery as cq

here = pathlib.Path(__file__).resolve().parent
out = here / "out"
out.mkdir(exist_ok=True)

W, H, PCB = 62, 29, 1.6
GAP, WALL, FLOOR, LID = 0.35, 2.0, 1.8, 1.8
BZ = FLOOR + 3.2                    # underside of the board; the longest pin, the holder's, may stand out 2.2 mm
TOP = BZ + PCB                      # upper side of the board: heights of parts count from here
RIM = TOP + 9.3                     # the cell holder is 8.6 high
END = RIM + LID
SCREWS = [(-3.6, 23.0), (W + 3.6, 6.0)]      # M3 x 10, self-tapping into 2.6 mm
TERMINAL = (5.0, 16.6, 10.1)        # y from, y to, x to
WELL = (21.6, 32.2, 7.0)            # round the scope pins: x from, x to, y to; open at the back
BAT = (33.2, 36.2, 2.2, 9.6)        # slot over the BAT pad
RANGE, POWER = (12.9, 19.9), (27.5, 32.5)    # slots for the two levers, x
LEVER = (23.1, 26.1)                # and y


def bx(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, -y1, z0))


def cyl(x, y, d, z0, z1):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, -y, z0))


def funnel(low, high, z0, z1):      # from one rectangle to another; each is x0, x1, y0, y1
    size = lambda r: (r[1] - r[0], r[3] - r[2])                                            # noqa: E731
    mid = lambda r: ((r[0] + r[1]) / 2, -(r[2] + r[3]) / 2)                                # noqa: E731
    return (cq.Workplane("XY", origin=(0, 0, z0)).center(*mid(low)).rect(*size(low)).workplane(offset=z1 - z0, origin=(0, 0, z0))
            .center(*mid(high)).rect(*size(high)).loft(combine=True))


def outline(z0, z1):
    s = bx(-GAP - WALL, W + GAP + WALL, -GAP - WALL, H + GAP + WALL, z0, z1).edges("|Z").fillet(2.5)
    for x, y in SCREWS:             # an ear at each end carries the screw
        s = s.union(cyl(x, y, 8.4, z0, z1)).union(bx(min(x, W / 2), max(x, W / 2), y - 4.2, y + 4.2, z0, z1))
    return s


# ------------------------------------------------------------ base
base = outline(0, RIM).faces("<Z").edges().chamfer(0.5)
base = base.cut(bx(-GAP, W + GAP, -GAP, H + GAP, FLOOR, RIM + 1))
base = base.union(bx(-GAP, W + GAP, -GAP, 1.2, FLOOR, BZ)).union(bx(-GAP, W + GAP, 27.8, H + GAP, FLOOR, BZ))       # rails
for x, y in SCREWS:
    base = base.cut(cyl(x, y, 2.6, RIM - 12, RIM + 1))
base = base.cut(bx(-GAP - WALL - 1, 0, TERMINAL[0], TERMINAL[1], TOP, RIM + 1))              # wires to the input
base = base.cut(bx(WELL[0], WELL[1], -GAP - WALL - 1, 0, TOP, RIM + 1))                      # clips on the scope pins

# ------------------------------------------------------------ lid; printed lying on its outer face, so everything below narrows or stays straight
lid = outline(RIM, END).faces(">Z").edges().chamfer(0.5)
for x0, x1 in ((0, 5), (W - 5, W)):                                                          # posts that hold the board down
    for y0, y1 in ((-0.1, 2.6), (H - 2.4, H + 0.1)):
        lid = lid.union(bx(x0, x1, y0, y1, TOP + 0.15, RIM))
# a hollow for the finger: the levers stand in its floor and stay below the lid's surface
FLOOR_Z, SKIN = TOP + 5.1, 1.2
low, high = (12.5, 33.0, 22.7, 26.6), (7.9, 34.6, 18.0, 28.0)
shell = funnel((low[0] - SKIN, low[1] + SKIN, low[2] - SKIN, low[3] + SKIN), (high[0] - SKIN, high[1] + SKIN, high[2] - SKIN, high[3] + SKIN), FLOOR_Z, END - 0.6)
lid = lid.union(shell).cut(funnel(low, high, FLOOR_Z + SKIN, END + 0.001))
for x0, x1 in (RANGE, POWER):
    lid = lid.cut(bx(x0, x1, *LEVER, 0, END + 1))
# the well round the scope pins: a clip in it cannot touch other parts or the BAT pad
x0, x1, y1 = WELL
lid = lid.union(bx(x0 - 0.8, x1 + 0.8, 0.1, y1 + 0.8, TOP + 1.6, RIM)).cut(bx(x0, x1, -9, y1, 0, END + 1))
lid = lid.cut(bx(*BAT, 0, END + 1))
lid = lid.cut(bx(-9, TERMINAL[2], TERMINAL[0], TERMINAL[1], 0, END + 1))
for x, y in SCREWS:
    lid = lid.cut(cyl(x, y, 3.4, 0, END + 1)).cut(cyl(x, y, 6.2, END - 0.6, END + 1))


def label(text, x, y, size):
    global lid
    lid = lid.cut(cq.Workplane("XY").text(text, size, 0.6, kind="bold").translate((x, -y, END - 0.5)))


label("IN+", 5.2, 2.0, 3.0); label("IN−", 3.6, 19.0, 3.0)
label("OUT", 23.7, 9.8, 2.4); label("COM", 29.7, 9.8, 2.4); label("BAT", 35.0, 11.4, 2.2)
for t, x, to in (("mA", 12.9, 14.4), ("uA", 17.3, 16.4), ("nA", 21.5, 18.4), ("OFF", 27.2, 29.0), ("ON", 32.8, 31.0)):
    label(t, x, 14.4, 2.4)
    foot = x + (to - x) * 0.2
    lid = lid.cut(cq.Workplane("XY", origin=(0, 0, END - 0.5)).polyline([(foot - .3, -15.9), (foot + .3, -15.9), (to + .3, -18.2), (to - .3, -18.2)]).close().extrude(1))
label("1 mV =", 50, 6.5, 4.0); label("1 nA, uA or mA", 50.4, 11.6, 2.8)
label("max 0.3 A", 50, 18.0, 3.0); label("NO MAINS", 50, 22.4, 3.0)

parts = {"base": base, "lid": lid}


def air(job):                       # smallest distance between a part of the case and one part on the board
    return parts[job[0]].val().distance(small[job[1]])


if __name__ == "__main__":
    things = dict(parts)
    step = here.parent / "hardware/out/scope_amp/3d/scope_amp.step"
    if step.is_file():
        things["board"] = cq.importers.importStep(str(step)).translate((0, 0, BZ))
        for name, c, half, y in (("range lever, all positions", 16.4, 3.0, 24.6), ("power lever, all positions", 30.0, 2.0, 24.6)):
            things[name] = bx(c - half, c + half, y - 1, y + 1, TOP + 4.8, TOP + 8.7)
    else:
        print("no board model (pcbd 3d makes it): collisions NOT checked")
    solids = {n: w.solids().vals() for n, w in things.items()}
    names, bad = list(things), 0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a == "board":        # the levers are part of it
                continue
            v = 0.0
            for s in solids[a]:
                p = s.BoundingBox()
                for t in solids[b]:
                    q = t.BoundingBox()
                    if all(getattr(p, k + "min") < getattr(q, k + "max") and getattr(q, k + "min") < getattr(p, k + "max") for k in "xyz"):
                        v += s.intersect(t).Volume()
            if v > 0.01:
                bad += 1
                print(f"COLLISION {a} / {b}: {v:.2f} mm3")
    for n, w in parts.items():
        b = w.val().BoundingBox()
        k = len(w.solids().vals())
        print(f"{n}: {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm, {w.val().Volume() / 1000:.1f} cm3, {k} solid, valid {w.val().isValid()}")
        bad += k != 1 or not w.val().isValid()
        flat = w.rotate((0, 0, 0), (1, 0, 0), 180) if n == "lid" else w
        flat = flat.translate((0, 0, -flat.val().BoundingBox().zmin))
        cq.exporters.export(flat, str(out / f"{n}.stl"), tolerance=0.02, angularTolerance=0.2)
    if "board" in things:
        # air between the case and the parts on the board; the board itself, the largest solid, lies on the rails
        small = [s for s in solids["board"] if s.BoundingBox().xlen < 60]
        jobs = [(n, k) for n in parts for k in range(len(small))]
        with multiprocessing.get_context("fork").Pool(min(8, multiprocessing.cpu_count())) as pool:
            gaps = pool.map(air, jobs, chunksize=1)
        for n in parts:
            print(f"{n}: nearest part on the board {min(g for g, j in zip(gaps, jobs) if j[0] == n):.2f} mm")
    print("no collisions" if not bad else f"{bad} problems")
    raise SystemExit(bool(bad))
