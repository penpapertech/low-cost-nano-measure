# Low-Cost Nano Measure

**A current measurement kit for students.** About $1 of parts turns a classroom oscilloscope, or a plain multimeter, into a meter for currents
from a few nanoamps to hundreds of milliamps.

Put the board in series with a circuit, choose a range with the slide switch, and read a voltage: **1 mV means 1 nA, 1 uA or 1 mA.**

![The board, computer rendering](hardware/images/board.png)

> **State: revision D. Designed and simulated, not built yet.** All numbers here come from data sheets, calculation and simulation, none from a real
> board. Build and check one before ordering for a class.

**New to this? Start with the animated tutorial:** download [docs/index.html](docs/index.html) and open it
in a browser. It shows step by step how a voltage can reveal a current, with sliders, a simulated scope,
an LED puzzle and a short quiz. It needs no internet.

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

More, step by step, in the worksheets below.

## Worksheets
Nine short experiments, easiest first. Three things are the same in all of them:

- Use batteries only, and read the [safety notes](#safety-for-the-teacher) first.
- Note the reading with nothing connected (the zero), and subtract it from every result.
- Guess before you measure, and write the guess down.

The expected values are calculated or typical. None has been measured with this board yet, so try each one before the lesson.

### 1. LEDs in series and in parallel
**You need:** 3 AA cells in a holder (4.5 V), 3 red LEDs, 1 blue LED, 3 resistors of 10 kohm, a breadboard. **Range:** uA. The LEDs glow only dimly; this is intended.

1. Build one LED with one resistor. Measure the current before the resistor, then behind the LED.
2. Add a second and a third LED in the same row, still with one resistor.
3. Now give each LED its own resistor and put the pairs side by side. Measure one branch, then the main wire.
4. Put a red and a blue LED side by side behind one shared resistor.

**Think:** which circuit empties the battery first? Why does the blue LED stay dark?

<details><summary>Expected results</summary>

| Circuit | Current |
|---|---|
| 1 LED | about 280 uA, the same before and behind it |
| 2 in series | about 120 uA |
| 3 in series | a few uA, nearly dark: the LEDs want more voltage than the battery has |
| 2 in parallel | about 280 uA in each branch, 560 uA in the main wire |
| 3 in parallel | about 280 uA in each branch, 840 uA in the main wire |
| Red and blue, one resistor | red lights, blue stays dark: red holds the voltage at about 1.7 V, blue needs about 2.7 V |

Parallel empties the battery first. The [tutorial](docs/index.html) has the same circuits to compare with.
</details>

### 2. Draw a resistor
**You need:** 2 AA cells (3 V), a soft pencil (4B or softer), paper, a 3.3 kohm resistor in series for protection. **Range:** uA.

1. Draw a thick, dark line 10 cm long and go over it several times.
2. Clip one wire to the end of the line. Touch the other wire to it at 10, 5 and 2.5 cm.
3. Work out the resistance each time: 3 V divided by the current, minus 3.3 kohm.

**Think:** what happens to the resistance with half the length? With a line twice as wide?

<details><summary>Expected results</summary>

Half the length gives about half the resistance, and so does twice the width. The values depend very much on pencil and paper. An uneven line is the usual reason for odd results.
</details>

### 3. The human circuit
**You need:** 2 AA cells (3 V), a 100 kohm resistor in series, two pieces of kitchen foil to hold. **Range:** uA, then nA. **Read it with a battery multimeter, not a scope,** so that nobody is wired to an instrument plugged into the wall.

1. Hold one piece of foil in each hand, first with dry, then with damp fingers.
2. Make a chain of two, three and more people holding hands.

Use unbroken skin only. Anyone with a pacemaker or another implanted device does not take part. Never use another power source.

**Think:** where is most of the resistance, in the skin or inside the body?

<details><summary>Expected results</summary>

From below 1 uA to about 20 uA, and clearly more with damp fingers. The resistor limits it to 30 uA. Most of the resistance is in the dry skin. Each extra person lowers the current.
</details>

### 4. How fast does light fade with distance?
**You need:** a clear red LED, a small lamp or torch, a ruler, a dark room. No battery. **Range:** nA.

1. Connect the LED alone, long leg to IN+. Cover it and note the dark reading.
2. Point it at the lamp from 10, 20 and 40 cm.
3. Subtract the dark reading and compare.

**Think:** twice as far away, how much light is left?

<details><summary>Expected results</summary>

About a quarter each time the distance doubles, if the lamp is small and the room dark. A torch with a reflector fades more slowly, because it sends out a beam.
</details>

### 5. Find the hidden flicker
**You need:** the LED from worksheet 4, a scope, different lamps in the room. **Range:** nA.

1. Point the LED at a lamp, without touching the lamp.
2. Set the scope to 5 ms per square and measure how often the light repeats.
3. Compare lamps, a phone screen and daylight.

**Think:** why does the light flicker twice as often as the mains?

<details><summary>Expected results</summary>

Many lamps flicker 100 times a second (50 Hz mains) or 120 times (60 Hz): the mains pushes the lamp twice in each cycle, once each way. Good LED lamps and daylight hardly flicker. Dimmed screens may flicker faster.
</details>

### 6. A fruit battery
**You need:** 2 lemons, 2 zinc-plated nails, 2 copper coins or pieces of copper wire, a 10 kohm resistor. **Range:** uA. Throw the lemons away afterwards; metal has dissolved in them.

1. Put a nail and a coin into one lemon, not touching each other. Connect it through the resistor; copper is plus.
2. Connect two lemons in series, then in parallel.

**Think:** which way helps more here, and why?

<details><summary>Expected results</summary>

One lemon gives about 0.9 V, so somewhat less than 90 uA. Two in series give nearly twice the current, because the voltage doubles. Two in parallel give only a little more: the 10 kohm resistor sets the limit, not the lemon.
</details>

### 7. Fill two capacitors
**You need:** 2 AA cells (3 V), a 100 kohm resistor, 2 capacitors of 10 uF. **Range:** uA. Mind plus and minus on the capacitors.

1. Short the capacitor for a moment to empty it, then charge it through the resistor and watch the current.
2. Measure how long the current takes to fall to about a third.
3. Repeat with two capacitors in parallel, then two in series.

**Think:** which arrangement stores more?

<details><summary>Expected results</summary>

It always starts near 30 uA. The time is about 1 s for one capacitor, 2 s for two in parallel and half a second for two in series. Parallel stores more, the opposite way round from resistors. Capacitors are often 20 % off their printed value.
</details>

### 8. What does a tick cost?
**You need:** a wall clock with one AA cell that ticks once a second, a scope, thin card with foil on both sides to put the board in series with the cell. **Range:** mA.

1. Slide the card between the cell and its contact. Connect one side of the foil to IN+ and the other to IN-.
2. Set the scope to 200 ms per square, then zoom in on one pulse. Note its height and length.
3. Average current = height x length x pulses per second. Work out how long a 2000 mAh cell lasts.

**Think:** is the direction of every pulse the same? Why does the cell last so long?

<details><summary>Expected results</summary>

Usually a pulse of a few mA for a few hundredths of a second. For example, 4 mA for 30 ms each second is 0.12 mA on average: about 700 days. The current from the cell always has the same direction, although the clock reverses it inside for the motor. If the trace is upside down, swap IN+ and IN-.
</details>

### 9. Read a remote control
**You need:** a TV remote, a scope, the foil card from worksheet 8. **Range:** mA.

1. Put the board in series with the remote's cells.
2. Hold a button and catch the burst on the scope (single shot, 10 ms per square).
3. Compare two buttons. Can you see which bits differ?

**Think:** why does the remote send short pulses, and not steady light?

<details><summary>Expected results</summary>

Keep the presses short: some remotes draw more than the 0.3 A the range switch is made for.

Groups of short and long gaps, a different pattern for each button. The height varies a lot between remotes, and capacitors inside can round the pulses. Short pulses can be bright without emptying the cells, and the television can tell them from room light.
</details>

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
- **Parts:** [bom.csv](hardware/out/scope_amp/bom.csv), with LCSC order numbers; every part was in stock there in December 2026. C5 stays empty
- **1 % or 0.1 % resistors:** your choice, see [below](#1--or-01--resistors)
- **Soldering and checking guides:** [assembly.html](hardware/out/scope_amp/assembly.html) and [checking.html](hardware/out/scope_amp/checking.html). Download them and open them in a browser
- **R1:** the pads take an ordinary 1206 shunt or, better, one with four contacts (marked R010, two contacts at each end), which keeps the solder joints out of the measurement. With four contacts, no solder may join the two pads of one end
- **First:** print the board at 1:1 and lay the real switches, battery holder and terminal on it

- **Case, optional:** two 3D-printed parts and two screws, see [case/](case/README.md). It covers the coin cell, so that opening it needs a screwdriver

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

## Licence
[MIT](LICENSE): use it, change it, build it and sell it, as long as the licence text stays with it. It comes without any warranty.
