# Case

For the board of revision D. About 78 x 34 x 18 mm with the screw ears. Two printed parts, two screws.

![Closed case, rendering](images/case.png)

> **Not printed yet.** Checked in the computer against the 3D model of the board and the makers' drawings. Print one and try it before printing a set.

- **The coin cell is behind a screwed lid.** This makes it harder to get at. It is not a tested child-proof battery compartment.
- **The scope pins stand in their own well,** open at the back, so a clip on OUT or COM cannot touch BAT or other parts.
- **BAT has its own slot** for the bare probe tip.
- **The switch levers sit in a hollow,** below the surface, so they are hard to move by accident.

![From above](images/case_top.png)
![Lid lifted, seen from inside](images/case_parts.png)

## Print
Files: [base.stl](out/base.stl) and [lid.stl](out/lid.stl), already turned the right way: the base stands on its floor, the lid lies on its labelled face.
PLA or PETG, 0.2 mm layers, 3 walls, no supports. The floor of the hollow is a bridge of 4 mm. About 15 cm3 of plastic if solid.

Wipe a contrasting paint or wax crayon over the lid to fill the letters.

## Put together
You need two M3 x 10 screws, self-tapping or ordinary, with heads of at most 6 mm.

1. Trim any pin that stands out more than 3 mm below the board. The switches must sit flat on the board: there is only 0.4 mm of air above them.
2. Solder the screw terminal with its wire openings towards the edge of the board.
3. Lay the board into the base and put the cell in, + up.
4. Put the lid on over the levers and fit the screws, only finger-tight. The lid's four corner posts hold the board down; no glue.

To change the cell, take out the two screws.

## Change it
`uv run case/case.py` rebuilds both files. Dimensions are at the top. If the board is loose or tight, change `GAP`.
The script also checks for collisions, but only if the board model is there; `pcbd 3d` makes it. `render.py` makes the pictures.
