<p align="center">
  <img width="68" src="./assets/luna.png" alt="">
</p>

<h1 align="center">Luna Calculator</h1>
<p align="center">v1.3.0 · Scientific calculator and electronics tools · 10 languages · Offline</p>

<p align="center">
  <a href="https://github.com/burakyalim/python-calculator/releases/latest/download/Luna.Calculator.exe"><img src="assets/download-windows.svg" width="300" height="52" alt="Download Luna Calculator for Windows x64 (.exe)"></a>
</p>
<p align="center">
  Open <code>Luna.Calculator.exe</code> to start. No installation or separate Python setup required.<br>
  <a href="https://github.com/burakyalim/python-calculator/releases/latest">Release notes and SHA-256</a> · <a href="README.tr.md">Türkçe</a>
</p>

## About Luna Calculator

Luna Calculator brings nine tools into one desktop window for students, engineers and anyone working with measurements. It runs offline, keeps your notes and calculations on your computer, and remembers your preferred language.

Use the scientific calculator to check a formula, convert a measurement or work through a circuit with a live diagram. Start the stopwatch and record a measurement in Notebook. When you return, the stopwatch is still running and your circuit values are still there.

![Scientific calculator with a live result and recent calculations](assets/calculator.png)

## New in v1.3.0 · Find the bands from a resistance value

Open **Resistor bands** with `Ctrl+9` and select **Value to colors**. Enter the resistance, choose the unit and tolerance, then read the numbered bands from left to right. You can also paste a value with its unit, such as `47.5 kΩ`.

![Luna Calculator showing the five color bands for 47.5 kΩ with a tolerance of ±1%](assets/reverse.png)

**Try 47.5 kΩ at ±1%.** Auto selects five bands. The colors are **yellow → violet → green → red → brown**. The first three digits give 475, red multiplies by 100 and brown sets the tolerance. The calculated range is **47.025–47.975 kΩ**.

- **Auto** uses the shortest exact code. If you select four bands for this example, Luna offers to switch to five. It never rounds your input to a different resistance.
- Choose 3, 4, 5 or 6 bands to match a physical component. Three bands fix the tolerance at ±20%. For six bands, select the temperature coefficient as well.
- **Copy colors** copies the names in band order. Select **Colors to value** to edit the generated bands, or click a band in the drawing.

### Read an existing resistor

Select **Colors to value**, choose the band count and enter the colors from left to right. Click a band in the drawing to open its color menu. The resistor, formula and results update together.

![Four-band resistor with yellow, violet, red and gold bands and a live tolerance range](assets/resistor.png)

**Try the four-band example.** Yellow and violet give the digits 4 and 7. Red multiplies 47 by 100. Gold gives a tolerance of ±5%. The result is **4.7 kΩ ±5%**, with a range of **4.465 to 4.935 kΩ**.

- Three bands use the default ±20% tolerance. Five and six bands use three significant digits. The sixth band gives the temperature coefficient in ppm/K.
- Use **Copy result** to paste the value, tolerance and range into your notes. Each band count remembers its own colors. The reset arrow restores the example for that count.
- Color assignments follow [IEC 60062:2016, Table 1](https://cdn.standards.iteh.ai/samples/20940/b5fb592a1a1749c79f33e4d987f7fefb/IEC-60062-2016.pdf#page=11). Check the component datasheet for nonstandard markings.

## Languages

Luna Calculator opens in **English** on first launch. Choose a language from the globe menu in the top bar. The change takes effect immediately and the app remembers your choice.

English · [Türkçe](assets/turkish.png) · [العربية](assets/arabic.png) · 简体中文 · 日本語 · हिन्दी · Español · Français · Português · Русский

Mandarin Chinese uses simplified characters. Portuguese uses Brazilian conventions. In Arabic, navigation moves to the right while expressions and the keypad keep their usual left-to-right order.

## Tools

| Shortcut | Tool | Features |
| --- | --- | --- |
| `Ctrl+1` | Scientific calculator | Degrees and radians, trigonometry, logs, powers, roots, factorials, percentages, memory and 100 recent calculations |
| `Ctrl+2` | Unit converter | 247 units in 31 categories, editable results and simultaneous conversions |
| `Ctrl+3` | Electronics | Diagrams and calculations for Ohm’s law, power, series and parallel resistors, voltage dividers and RC filters |
| `Ctrl+4` | Timer | Presets, custom durations, an extra-minute button and a reminder message |
| `Ctrl+5` | Stopwatch | Hundredths of a second, lap splits and a copyable lap table |
| `Ctrl+6` | Alarms | One-time alarms, weekly schedules and five-minute snooze |
| `Ctrl+7` | World clock | 72 cities, analog and digital clocks, local time differences and daylight saving time |
| `Ctrl+8` | Notebook | Multiple notes, autosave, search and plain text import and export |
| `Ctrl+9` | Resistor bands | Convert values to colors and colors to values, with a live diagram, tolerance limits and temperature coefficient |

<p align="center">
  <img width="49%" src="assets/electronics.png" alt="Ohm’s law and power calculations">
  <img width="49%" src="assets/world.png" alt="Local times in four cities">
</p>

## Run from source on Windows

Open PowerShell in the project folder with Python 3.11 installed.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### Build a standalone executable

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe build.py
```

Open `dist\Luna Calculator.exe` to run the packaged app. It includes the Python runtime.

## Try it

- Type a calculation and press `Enter` to save it. Press `Esc` to clear the input. Click a history entry to edit it again.
- In `DEG` mode, try `sin(30) + cos(60)`. In `RAD` mode, try `sin(pi/2)`. Both return 1. Select `2nd` to access inverse functions.
- `200 + 10%` gives 220 and `200 × 10%` gives 20. Use `Ans` for the last result and `M` for the memory value.
- In Electronics, results update as you edit a value or change its unit. The calculations assume ideal components.
- In Notebook, use `Ctrl+N` for a new note, `Ctrl+F` to search and `Ctrl+S` to save.

**Keep the app open for alarms and timers.** You can minimize the window. The app cannot wake a sleeping computer. The speaker button controls alerts within the app, subject to your system sound settings.

## Local data

On Windows, the app stores notes in `%LOCALAPPDATA%\Luna Calculator\notes.json`. Language, history, memory, resistor colors and values, alarms and cities are stored in `preferences.json` in the same folder. Both files are plain text and stay on your computer.

Upgrading from Luma? Luna Calculator copies the previous app’s notes and preferences on first launch and leaves the originals in place.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --self-test
```

The test suite covers calculations, conversions, electronics, clocks, language changes and data migration. The self-test opens all nine pages in each language and checks both resistor conversion directions and a sample calculation in a temporary data folder. The executable accepts the same `--self-test` flag.
