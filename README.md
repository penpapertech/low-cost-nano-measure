# Low-Cost Nano Measure

**A current measurement kit for students.** About $1 of parts turns a classroom oscilloscope, or a plain multimeter, into a meter for currents
from a few nanoamps to hundreds of milliamps.

Put the board in series with a circuit, choose a range with the slide switch, and read a voltage: **1 mV means 1 nA, 1 uA or 1 mA.**

![The board, computer rendering](hardware/images/board.png)

> **State: revision D. Designed and simulated, not built yet.** All numbers here come from data sheets, calculation and simulation, none from a real
> board. Build and check one before ordering for a class.

**Website: [penpapertech.github.io/low-cost-nano-measure](https://penpapertech.github.io/low-cost-nano-measure/)**, with the [animated tutorial](https://penpapertech.github.io/low-cost-nano-measure/tutorial.html), the [worksheets](https://penpapertech.github.io/low-cost-nano-measure/worksheets.html)
and the [assembly](https://penpapertech.github.io/low-cost-nano-measure/assembly.html) and [checking](https://penpapertech.github.io/low-cost-nano-measure/checking.html) guides, ready to use in the browser.

## Why this exists
Being able to see small currents is very useful in everyday electronics projects, not only in class, but the ready-made tools for it are expensive.
This is an attempt to bring the price down to where a school can have one on every desk, and a hobbyist one in the drawer.

## Why it is useful in class
An ordinary multimeter does poorly at the currents modern electronics runs on: a sleeping microcontroller takes a few microamps, a light sensor a few nanoamps.
Many meters cannot show them, or take so much voltage for themselves that the circuit stops working. This board takes 10 mV at full reading in the two small ranges.

Its circuit is also small enough to understand in one lesson: Ohm's law, a chain of three resistors, and an amplifier.

## What it can do

| | |
|---|---|
| Ranges | mA, uA, nA, chosen by hand |
| Reading | up to about 1100 in each range, both directions, down to a 2.4 V cell |
| Highest current | 0.3 A lasting, short peaks to about 1 A; protected by a 1 A fuse |
| Voltage it takes from the circuit | nA and uA: 10 mV at 1000. mA: about 14 mV at 100 mA |
| Speed | about 70 kHz, fast enough to watch a microcontroller wake up |
| Noise on the scope | about 1.7 units rms at full speed, 0.2 with slow signals or averaging |
| Power | one CR2032 coin cell, about 5 weeks if left on |
| Size | 62 x 29 mm, 2 layers |
| Parts | about $1 per board at LCSC (December 2026), without circuit board, coin cell and shipping |

## How accurate is it?
Estimated from the parts' tolerances with 200 000 simulated boards ([accuracy.py](hardware/accuracy.py), [result](hardware/accuracy.txt)).
Without the error of the scope, often 1 to 3 % more, or of the multimeter.

There are two kinds of error:
- **Zero:** the output is not exactly 0 with nothing connected. Within 3 units on 95 of 100 boards, 6 at most. It hardly changes, so note it and subtract it.
- **Scale:** every reading is off by the same percentage. Within about 2.5 % on 95 of 100 boards; 5 to 6 % if every part is at its limit.

Error that 95 of 100 boards stay below, slow signal, averaged:

| Reading | Straight from the board | Zero subtracted | Also compared with a known current |
|---:|---:|---:|---:|
| 1 | useless | 14 % | 14 % |
| 10 | 30 % | 3 % | 1.5 % |
| 100 | 4 % | 2.5 % | 0.5 % |
| 1000 | 2.5 % | 2.5 % | 0.5 % |

So: **always subtract the zero, and pick the range that gives a reading above 10.** The last column needs a reference good to 0.5 %, and a comparison in
each range. A good exercise in itself: let the class measure the same current with ten boards and draw the spread.

## Using it
1. **Connect the output.** Scope: probe at 1x, tip on OUT, ground clip on COM, DC coupling, 1 Mohm input. Multimeter: DC millivolts between OUT and COM, for steady currents.
2. **Switch on** with nothing at the input and note the zero.
3. **Connect the circuit in series:** current goes into IN+ and out of IN-. Start in the mA range, then go down.
4. **Check the cell** with the probe tip on the round BAT pad: it shows half the cell, 1.5 V when new. Change the cell below 1.2 V.

## Safety, for the teacher
- **Never connect it to mains or to anything plugged into mains.** Use batteries.
- **A mains-powered scope joins IN- to earth.** A circuit that is earthed elsewhere, for example through a computer's USB port, can be shorted that way. Run the tested circuit from batteries.
- **Coin cells are dangerous if swallowed** and can cause severe burns within hours. The holder here is open and needs no tool. The [printed case](case/README.md) covers it with a screwed lid, but it is not a tested child-proof part. Count the cells, and do not use the board around small children.
- With too much current for the range, or the switch between two positions, the tested circuit loses up to about 1 V and may restart. The board is made to survive that.

## Experiments to start with

| Experiment | Range | What to expect |
|---|---|---|
| 1.5 V cell and 1.5 Mohm in series | nA | about 1000: Ohm's law with currents too small for most meters |
| The same with 1.5 kohm | uA, then mA | about 1000, then about 1: the same current in two ranges |
| A 10 uF capacitor charging from 3 V through 100 kohm | uA | jumps to 30, then falls to about a third every second |
| An LED as a light sensor, long leg to IN+, no battery | nA | current that follows the light; try different colours |
| A battery-powered microcontroller that sleeps and wakes | uA, mA | short pulses; from their area, work out how long a battery lasts |

More, step by step, in the [worksheets](#worksheets).

## Worksheets
Nine short experiments, easiest first, from LEDs in series to reading a remote control: [on the website](https://penpapertech.github.io/low-cost-nano-measure/worksheets.html), with a print version, or
[as plain text](site/worksheets.md).

## How it works

![Schematic](hardware/images/schematic.png)

1. **Three resistors in a chain**, 10 kohm + 10 ohm + 0.01 ohm. The switch chooses where the current enters, so how many of them it flows through. 1 nA through 10 kohm,
   1 uA through 10 ohm and 1 mA through 0.01 ohm all give the same 10 uV.
2. **The amplifier always looks at the top of the chain.** Above the point where the current enters nothing flows, so nothing is lost there. The imperfect contact of a cheap switch is never part of the measurement.
3. **Two stages of x10** make 10 uV into 1 mV. "Zero-drift" amplifiers keep correcting their own error; with an ordinary one it would be larger than the signal.
4. **Two equal resistors split the battery** into plus and minus around COM, so current can be shown in both directions.

## Building it
Everything is 0603 or larger and can be soldered with an iron, though 0603 parts (1.6 x 0.8 mm) are not for a first attempt. For beginners, solder the small parts beforehand
and leave the switches, terminal, header and battery holder to the students.

- **Board:** order [scope_amp-gerber.zip](hardware/out/scope_amp/scope_amp-gerber.zip), 2 layers, 1.6 mm
- **Parts:** [bom.csv](hardware/out/scope_amp/bom.csv), with LCSC order numbers; every part was in stock there in December 2026. C5 stays empty, [here is why](#why-is-c5-empty)
- **1 % or 0.1 % resistors:** your choice, see [below](#1--or-01--resistors)
- **Soldering and checking guides:** [assembly guide](https://penpapertech.github.io/low-cost-nano-measure/assembly.html), click a part to see where it goes, and [checking guide](https://penpapertech.github.io/low-cost-nano-measure/checking.html), what to measure on a finished board
- **R1:** the pads take an ordinary 1206 shunt or, better, one with four contacts (marked R010, two contacts at each end), which keeps the solder joints out of the measurement. With four contacts, no solder may join the two pads of one end
- **First:** print the board at 1:1 and lay the real switches, battery holder and terminal on it
- **Case, optional:** two 3D-printed parts and two screws, see the [case instructions](case/README.md). It covers the coin cell, so that opening it needs a screwdriver

### Why is C5 empty?
**C5 is an optional noise filter.** The board works fully without it. The empty pads cost nothing and let you add the filter later.

C5 sits across R7, which sets the x10 gain of the second amplifier. A capacitor lets fast signals through more easily than slow ones, so with C5 fast changes bypass R7
and are amplified less. Slow and steady currents still get the full x10. Calculated, not measured:

| | C5 empty | C5 = 100 pF |
|---|---|---|
| Fastest signal it follows | about 70 kHz | about 9 kHz |
| Noise on the scope | about 1.7 units rms | about a third of that |
| Steady readings | same | same |
| Good for | a microcontroller waking up, short pulses | small, slow currents: light sensors, sleep current |

It is empty because a scope can average noise away afterwards, but nothing brings back speed that the board has filtered out. A multimeter averages by itself and gains little from C5.

To try it, solder a 100 pF C0G capacitor, size 0603, onto the C5 pads: the same part as C4. Two boards side by side, one with C5 and one without, show a class the trade between speed and noise.

### 1 % or 0.1 % resistors?
**1 % is fine for class use**, and it is what the parts list contains: a scope is often 1 to 3 % off itself. **0.1 % is more accurate**, and worth it if you read
with a good multimeter or want several boards to agree with each other. Both fit the same pads.

Only six resistors set the scale: R2, R3 and R5 to R8. The others can stay 1 %. Estimated scale error that 95 of 100 boards stay below, without the scope's own error:

| Resistors | mA | uA | nA |
|---|---:|---:|---:|
| all 1 %, as in the parts list | 2.3 % | 2.3 % | 2.6 % |
| R5 to R8 in 0.1 % | 1.0 % | 1.0 % | 1.6 % |
| R2, R3 and R5 to R8 in 0.1 % | 1.0 % | 0.2 % | 1.1 % |

What remains in mA is the shunt R1, still a 1 % part here. In nA it is mostly the small leakage of the protection diodes. The zero error stays the same: subtract it as before.

| 0.1 %, 0603 | Value | LCSC |
|---|---|---|
| R2 | 10 ohm | C881894 |
| R3 | 10 kohm | C309083 |
| R5 | 18 kohm | C309650 |
| R6 | 2 kohm | C335077 |
| R7 | 180 kohm | C136958 |
| R8 | 20 kohm | C335084 |

Twenty of each cost about $3.30 together, enough for 20 boards (December 2026, without shipping). One hundred of each in 1 % cost about $1.

Before the cell goes in, measure the resistance between IN+ and IN-: below 0.5 ohm at mA, about 10 ohm at uA, about 10 kohm at nA.

Other amplifiers with the same pins: OPA2333 has a smaller zero error and about a fifth of the speed; GS8552 is similar to the one used. COS8552SRD is 17 cents cheaper, but its zero may be 20 units off.

## Changing the design
The board is a Python file, `hardware/scope_amp.py`, for `pcbd`, a circuit board tool that is not public yet. The KiCad files in `hardware/out/scope_amp/` can be opened and edited without it.

| File in `hardware/` | |
|---|---|
| `scope_amp.py` | the board |
| `simulate.py`, `simulation.txt` | every range, bandwidth, worn cell, overload |
| `accuracy.py`, `accuracy.txt` | the accuracy estimate |
| `get_models.sh`, `real_shapes.py` | 3D shapes of the switches, holder and shunt for the preview |

After each change look at the top copper: nothing may cut the wide path from J1 through F1 and SW1 to R1 and back. The board tool does not check that.

The idea goes back to Dave Jones' uCurrent.

The website is made from this README, `case/README.md` and `site/`: `uv run site/build.py` writes it to `docs/`. Run it after changing any of them.

## Licence
[MIT](LICENSE): use it, change it, build it and sell it, as long as the licence text stays with it. It comes without any warranty.
