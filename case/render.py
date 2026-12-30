# /// script
# requires-python = ">=3.10"
# dependencies = ["cadquery==2.8.0", "pillow"]
# ///
"""Pictures of the case with the board in it, ray-traced by KiCad in Docker: uv run case/render.py [case] [case_top] [case_back] [case_parts]  -> case/images/
Needs a Docker image with KiCad 10 (KICAD_IMAGE), the output of `pcbd 3d` and `pcbd kicad`, and hardware/models (get_models.sh)."""
import os, pathlib, re, subprocess, sys, tempfile
import cadquery as cq
from PIL import Image, ImageFilter
from case import BZ, PCB, TOP, base, cyl, lid

here = pathlib.Path(__file__).resolve().parent
hw = here.parent / "hardware"
CACHE = pathlib.Path(os.environ.get("XDG_CACHE_HOME", pathlib.Path.home() / ".cache")) / "pcbdesigner"
IMAGE = os.environ.get("KICAD_IMAGE", "pcb-designer-kicad-check")
DARK, LIGHT = (.13, .17, .24), (.90, .62, .12)


def wire(y, bend):
    path = cq.Workplane("XY").moveTo(2, -y).lineTo(-6, -y).spline([(-16, -y + bend * .3), (-30, -y + bend)], tangents=[(-1, 0), (-1, bend * .01)], includeCurrent=True)
    return cq.Workplane("YZ", origin=(2, -y, 0)).circle(1.0).sweep(path).translate((0, 0, TOP + 4))


cell = cyl(47.4, 14.5, 20, TOP + 3.6, TOP + 6.8).edges().fillet(.4)
wires = [("red", wire(8.2, 5), (.75, .05, .05)), ("black", wire(13.2, -5), (.04, .04, .04))]
inside = [("cell", cell, (.75, .75, .77)), *wires]
tipped = lid.translate((0, 0, -TOP - 9.3)).rotate((0, 0, 0), (1, 0, 0), -110).translate((0, 24, 20))       # leaning behind the case, inside visible
SCENES = {
    "case": ([("base", base, DARK), ("lid", lid, LIGHT), *inside], ["--rotate", "312,0,335", "--zoom", "0.62"]),
    "case_top": ([("base", base, DARK), ("lid", lid, LIGHT), *inside], ["--zoom", "0.62"]),
    "case_back": ([("base", base, DARK), ("lid", lid, LIGHT), *inside], ["--rotate", "312,0,205", "--zoom", "0.6"]),
    "case_parts": ([("base", base, DARK), ("lid", tipped, LIGHT), *inside], ["--rotate", "318,0,335", "--zoom", "0.45"]),
}


# the shapes KiCad's library does not have; x, y (down), z above the board, turn, as in scope_amp.py
OWN = {"SS13D07VG4": (16.4, 24.6, 0, 0), "SS12D07VG4": (30, 24.6, 4.5, 180), "BS-02-A1AJ010": (47.4, 14.5, 0, 0), "R1206_shunt": (10.2, 18.6, 0, 90)}


def model(path, x=0, y=0, z=-BZ - PCB, turn=0):
    return f'\n\t\t(model "{path}"\n\t\t\t(offset (xyz {x:g} {-y:g} {z:g}))\n\t\t\t(scale (xyz 1 1 1))\n\t\t\t(rotate (xyz 0 0 {turn:g}))\n\t\t)'


def picture(raw, target):           # KiCad renders without background: cut to size, light background, soft shadow
    im = Image.open(raw).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: min(255, max(0, (v - 215) * 7))))
    box = im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()
    if 0 in box[:2] or box[2] == im.width or box[3] == im.height:
        print(f"{target.name}: touches the edge, zoom out")
    im, m = im.crop(box), 90
    back = Image.new("RGBA", (im.width + 2 * m, im.height + 2 * m), (238, 240, 243, 255))
    shade = Image.new("L", back.size, 0)
    shade.paste(im.getchannel("A").point(lambda v: v * 2 // 5), (m, m + 22))
    back.paste((40, 45, 55, 255), (0, 0), shade.filter(ImageFilter.GaussianBlur(24)))
    back.alpha_composite(im, (m, m))
    back = back.convert("RGB")
    back.thumbnail((1400, 1400), Image.LANCZOS)
    back.save(target, optimize=True)
    print(target, back.size)


if __name__ == "__main__":
    text = (hw / "out/scope_amp/scope_amp.kicad_pcb").read_text()
    text = re.sub(r"\$\{KICAD\d+_3DMODEL_DIR\}", str(max(CACHE.glob("3d-*"))), text)
    going = {}
    with tempfile.TemporaryDirectory() as t:
        work = pathlib.Path(t).resolve()
        for name, (things, view) in SCENES.items():
            if sys.argv[1:] and name not in sys.argv[1:]:
                continue
            models = "".join(model(hw / f"models/{n}.step", *at) for n, at in OWN.items())
            for n, w, colour in things:
                f = work / f"{name}_{n}.step"
                a = cq.Assembly()
                a.add(w, color=cq.Color(*colour))
                a.export(str(f))
                models += model(f)
            k = text.rindex(")")     # one more "footprint" at the board's upper left corner carries the case
            (work / f"{name}.kicad_pcb").write_text(text[:k] + f'\n\t(footprint "case:case"\n\t\t(layer "F.Cu")\n\t\t(at 0 0 0){models}\n\t)\n' + text[k:])
            going[name] = subprocess.Popen(
                ["docker", "run", "--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp", "-v", f"{work}:{work}", "-v", f"{CACHE}:{CACHE}:ro",
                 "-v", f"{hw}:{hw}:ro", "-w", str(work), IMAGE, "kicad-cli", "pcb", "render", "--quality", "high", "--background", "transparent", "--perspective",
                 "--width", "2000", "--height", "1500", *view, "-o", f"{name}.png", f"{name}.kicad_pcb"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        (here / "images").mkdir(exist_ok=True)
        for n, p in going.items():
            said = p.communicate()[0]
            if p.returncode:
                sys.exit(f"{n}: {said}")
            picture(work / f"{n}.png", here / f"images/{n}.png")
