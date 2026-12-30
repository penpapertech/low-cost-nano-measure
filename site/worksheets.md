# Worksheets
Nine short experiments, easiest first. Three things are the same in all of them:

- Use batteries only, and read the [safety notes](../README.md#safety-for-the-teacher) first.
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

Parallel empties the battery first. The [tutorial](tutorial.html) has the same circuits to compare with.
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
