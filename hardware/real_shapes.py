"""Puts the shapes from models/ into the browser preview, which by itself only takes KiCad's own. Run in this folder after every build:
pcbd build scope_amp.py && pcbd 3d scope_amp.py && ~/.local/share/uv/tools/pcbdesigner/bin/python real_shapes.py"""
import base64, hashlib, json, pathlib, runpy, tempfile, zlib
from array import array
from dataclasses import replace
from pcbdesigner import Design, preview

out = pathlib.Path("out/scope_amp")
glb, html = out / "3d/scope_amp.glb", out / "preview.html"
d = next(v for v in runpy.run_path("scope_amp.py").values() if isinstance(v, Design))
own = [r for r, p in d.parts.items() if p.footprint and p.footprint.model.startswith("models/")]
s = preview.read(html)
b64 = lambda b: base64.b64encode(b).decode()                                                # noqa: E731
with tempfile.TemporaryDirectory() as tmp:
    preview._place_of = lambda fp: pathlib.Path(tmp) / (hashlib.sha256(fp.model.encode()).hexdigest() + ".json")
    for r in own:       # the tool reads shapes of "${...}" models out of the exported GLB
        d.parts[r].footprint = replace(d.parts[r].footprint, model="${OWN}/" + d.parts[r].footprint.model)
    preview.keep_shapes(d, glb, [r for r in d.parts if r not in own])
    for r in own:
        k = next(i for i, p in enumerate(s["parts"]) if p["ref"] == r)
        at = next(o["at"] for o in s["objects"] if o["part"] == k)
        shape = json.loads(zlib.decompress(preview._place_of(d.parts[r].footprint).read_bytes()))
        s["objects"] = [o for o in s["objects"] if o["part"] != k]
        (dx, dy, dz), _, (_, _, turn) = d.parts[r].footprint.model_at       # the mesh comes without the model's own shift and turn
        assert turn in (0, 180)
        k1 = -1 if turn else 1
        for colour, pos, idx in shape:
            v = array("h", base64.b64decode(pos))
            for q in range(0, len(v), 3):
                v[q], v[q + 1], v[q + 2] = k1 * v[q] + round(100 * dx), k1 * v[q + 1] + round(100 * dy), v[q + 2] + round(100 * dz)
            pos = b64(v.tobytes())
            key = hashlib.sha256((pos + idx).encode()).hexdigest()[:12]
            s["meshes"][key] = [pos, idx]
            s["objects"].append({"colour": colour, "texture": 0, "at": at, "part": k, "mesh": key})
used = {o.get("mesh") for o in s["objects"]}
s["meshes"] = {k: v for k, v in s["meshes"].items() if k in used}
s["simple"] = [r for r in s["simple"] if r not in own]
html.write_text(preview.page(s))
(out / "board-3d.png").write_bytes(preview.picture(s))
pathlib.Path("images/board.png").write_bytes(preview.picture(s))
print("real shapes:", ", ".join(own), "| still simple:", ", ".join(s["simple"]) or "none")
