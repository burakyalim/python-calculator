<p align="center">
  <img width="68" src="./assets/luna.png" alt="">
</p>

<h1 align="center">Luna Calculator</h1>
<p align="center">v1.7.0 · Scientific calculator and electronics tools · 10 languages · Offline</p>

<p align="center">
  <a href="https://github.com/burakyalim/python-calculator/releases/latest/download/Luna.Calculator.exe"><img src="assets/download-windows.svg" width="300" height="52" alt="Download Luna Calculator for Windows x64 (.exe)"></a>
</p>
<p align="center">
  Open <code>Luna.Calculator.exe</code> to start. No installation or separate Python setup required.<br>
  <a href="https://github.com/burakyalim/python-calculator/releases/latest">Release notes and SHA-256</a> · <a href="README.tr.md">Türkçe</a>
</p>

## About Luna Calculator

Luna Calculator brings thirteen tools into one desktop window for students, engineers and anyone working with measurements. It runs offline, keeps your notes and calculations on your computer, and remembers your preferred language.

Use the scientific calculator to check a formula, convert a measurement or work through a circuit with a live diagram. Start the stopwatch and record a measurement in Notebook. When you return, the stopwatch is still running and your circuit values are still there.

![Scientific calculator with a live result and recent calculations](assets/calculator.png)

## New in v1.7.0 · Inductor color bands

Press `Ctrl+Shift+B` to open **Inductor bands**. In **Colors to value**, choose three or four visible bands and select each color from left to right. Click a band in the drawing to edit it. **Yellow → violet → black → silver** gives **47 µH ±10%**. The first two bands form 47, black multiplies by 1 and silver sets the tolerance. The range is **42.3–51.7 µH**.

![Four-band axial inductor with the 47 µH calculation and ±10% tolerance limits](assets/coil.png)

In [**Value to colors**](assets/coil-reverse.png), paste `4.7 µH` and select **±5%**. The result is **yellow → violet → gold → gold**. The first gold band multiplies by 0.1. The second gives the tolerance. Use **Copy colors** to copy the names in order, or switch back to edit the generated bands.

| Bands from left to right | Inductance | Tolerance |
| --- | --- | --- |
| Yellow · Violet · Gray · Red | 4.7 nH | ±2% |
| Yellow · Violet · Gold · Gold | 4.7 µH | ±5% |
| Yellow · Violet · Black · Silver | 47 µH | ±10% |
| Brown · Black · Red | 1 mH | ±20% |

- Enter nH, µH, mH or H. You can also paste `uH`. Luna uses two significant digits and flags values that would require rounding.
- This tool follows [IEC 61605:2016, Table 1](https://cdn.standards.iteh.ai/samples/23059/cc6ac4c85f4a4981a4409dbc8529f3ed/IEC-61605-2016.pdf#page=8). The multiplier applies to µH. The fourth band is brown for ±1%, red for ±2%, gold for ±5% or silver for ±10%. For ±20%, the fourth band is absent. Check the datasheet for other marking systems, including five-band military parts.

## SMD inductor codes

Press `Ctrl+Shift+L` to open **SMD inductor**. In **Code to value**, enter `4R7M`. The R marks a decimal point in µH and M specifies ±20% tolerance. Luna displays **4.7 µH**, the range **3.76–5.64 µH** and the equivalent values in nH and mH.

![Luna Calculator decoding 4R7M on an SMD inductor, with a live tolerance range](assets/inductor.png)

In [**Value to code**](assets/inductor-reverse.png), paste `1 mH` or enter the number and select nH, µH, mH or H. With tolerance unset, **Auto** gives `102`. Select **Copy code** to use it elsewhere. You can also paste `4.7 uH`. A dash means that the selected format cannot express the exact value.

| Inductance | IEC 61605 | 3 digits · nH |
| --- | --- | --- |
| 4.7 nH | `4N7` | — |
| 470 nH | `R47` | `471` |
| 4.7 µH | `4R7` | `472` |
| 10 µH | `100` | `103` |
| 1 mH | `102` | `105` |

**Check the code unit for all-digit markings.** The default [µH convention used by TDK](https://product.tdk.com/en/contact/faq/inductors-0032.html) reads `101` as **100 µH**. If the datasheet uses nH, as in the [Coilcraft XEL5020 series](https://www.coilcraft.com/getmedia/5505eaf5-0c9e-4205-826a-cb85c1c811fe/xel5020.pdf#page=1), select **nH** under **Code unit**. The same digits then give **100 nH**.

The [IEC digit and letter convention](https://cdn.standards.iteh.ai/samples/18109/6b4ff1e3639e4337bc73910f4c378e6f/IEC-62674-1-2012.pdf#page=10) uses N for nH and R for µH. An optional fourth character specifies the percentage tolerance. Luna supports F, G, H, J, K, L, M and N. Without a suffix, the tolerance stays unspecified.

## SMD capacitor codes

Open **SMD capacitor** with `Ctrl+Shift+C`. In **Code to value**, enter `104K`. The code gives **100 nF** and the letter K specifies **±10%**, so the capacitance range is **90–110 nF**. Luna shows the same value in pF, nF and µF. **Copy result** copies the value and any stated tolerance and limits.

![SMD capacitor marked 104K with a 100 nF nominal value and a 90–110 nF range](assets/capacitor.png)

In [**Value to code**](assets/capacitor-reverse.png), paste `4.7 nF` or enter the number and select a unit. Luna shows `472` and the compact MLCC code `S3`. Select either marking to preview it, then choose **Copy code**. You can paste pF, nF, µF, uF, mF or F. Only exact matches are offered.

| Capacitance | Numeric or R code | KEMET MLCC |
| --- | --- | --- |
| 4.7 pF | `4R7` | `S0` |
| 4.7 nF | `472` | `S3` |
| 100 nF | `104` | `A5` |
| 2.2 µF | `225` | `J6` |

- **Numeric codes** use [the three-digit pF convention](https://product.tdk.com/system/files/dam/doc/product/capacitor/ceramic/mlcc/catalog/mlcc_automotive_serial_en.pdf#page=4). R marks a decimal point. Luna treats [final digits 8 and 9](https://www.jameco.com/Jameco/conversion-calculators/capacitance-conversion-calculator.html) as ×0.01 and ×0.1. Optional suffixes F, G, J, K and M specify ±1%, ±2%, ±5%, ±10% and ±20%.
- **Compact MLCC codes** follow [KEMET’s marking table](https://content.kemet.com/datasheets/KEM_C1095_MIL-PRF-32535.pdf#page=11). Case matters. `A5` and `KA5` give 100 nF, while `a5` gives 250 nF. Leave tolerance at **—** for this format. Luna never infers a missing tolerance or drops a selected one.
- Check the part’s datasheet for other marking systems. For an unmarked chip, use the board’s parts list or measure its capacitance. The illustration is a preview of the code.

## SMD resistor codes

Press `Ctrl+0` to open **SMD resistor**. In **Code to value**, enter the marking printed on the component. Try `103`. The first two digits give 10 and the last digit means multiply by 10³. The result is **10 kΩ**. Select an equivalent code to see how the same resistance is marked in another format.

![SMD resistor marked 103, showing 10 kΩ and equivalent codes 1002 and 01C](assets/smd.png)

In [**Value to code**](assets/smd-reverse.png), paste `47.5 kΩ` or enter the number and choose a unit. Select **EIA-96** to see `66C` on the resistor, then use **Copy code**. **Auto** tries three digits, four digits and EIA-96 in that order. A dash means the format cannot represent the exact value. Luna never rounds to a nearby resistance.

| Resistance | 3-digit | 4-digit | EIA-96 |
| --- | --- | --- | --- |
| 0 Ω | `000` | `0000` | — |
| 4.7 Ω | `4R7` | `4R70` | — |
| 10 kΩ | `103` | `1002` | `01C` |
| 47.5 kΩ | — | `4752` | `66C` |

Use a period or comma for decimals and omit thousands separators. In `4R7`, the `R` marks the decimal point. After two digits, Luna reads the suffixes `R`, `S` and `H` as ×0.01, ×0.1 and ×10 respectively. [Manufacturers can use different multipliers](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Application-Note/TN004-Methods-for-Marking-Values-on-Resistors.pdf#page=2), so Luna flags these codes. Check the part’s datasheet before relying on them.

## Resistor color bands

### Find the bands from a resistance value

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
| `Ctrl+0` | SMD resistor | Read a marking or find exact 3-digit, 4-digit and EIA-96 codes for a resistance |
| `Ctrl+Shift+C` | SMD capacitor | Convert capacitor codes and values in both directions, compare units and calculate tolerance limits |
| `Ctrl+Shift+L` | SMD inductor | Convert inductance and SMD codes in both directions, select the numeric code unit and check tolerance limits |
| `Ctrl+Shift+B` | Inductor bands | Read the inductance and tolerance from the bands or generate colors from a value and tolerance |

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

On Windows, the app stores notes in `%LOCALAPPDATA%\Luna Calculator\notes.json`. Language, history, memory, resistor and inductor bands, SMD settings, alarms and cities are stored in `preferences.json` in the same folder. Both files are plain text and stay on your computer.

Upgrading from Luma? Luna Calculator copies the previous app’s notes and preferences on first launch and leaves the originals in place.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --self-test
```

The test suite covers calculations, conversions, electronics, clocks, language changes and data migration. The self-test opens all thirteen pages in each language and checks both directions for SMD codes and for resistor and inductor color bands, plus a sample calculation in a temporary data folder. The executable accepts the same `--self-test` flag.
