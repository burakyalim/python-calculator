<p align="center">
  <img width="68" src="./assets/luna.png" alt="">
</p>

<h1 align="center">Luna Calculator</h1>
<p align="center">Scientific calculator and desktop tools for electronics and everyday work</p>
<p align="center">Python 3.11 · PySide6 · 10 languages · Offline</p>

**English** · [Türkçe](README.tr.md)

Calculate the current in a circuit, convert units, time a measurement and record your results in one window. Switch tools without losing the expression you typed or stopping a timer.

![Scientific calculator with a live result and recent calculations](assets/calculator.png)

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

<p align="center">
  <img width="49%" src="assets/electronics.png" alt="Ohm’s law and power calculations">
  <img width="49%" src="assets/world.png" alt="Local times in four cities">
</p>

## Run on Windows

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
- In Electronics, select voltage and resistance. With 12 V across a 1 kΩ resistor, the current is 12 mA and the power is 144 mW. These calculations assume ideal components.
- In Notebook, use `Ctrl+N` for a new note, `Ctrl+F` to search and `Ctrl+S` to save.

**Keep the app open for alarms and timers.** You can minimize the window. The app cannot wake a sleeping computer. The speaker button controls alerts within the app, subject to your system sound settings.

## Local data

On Windows, the app stores notes in `%LOCALAPPDATA%\Luna Calculator\notes.json`. Language, history, memory, alarms and cities are stored in `preferences.json` in the same folder. Both files are plain text and stay on your computer.

Upgrading from Luma? Luna Calculator copies the previous app’s notes and preferences on first launch and leaves the originals in place.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --self-test
```

The test suite covers calculations, conversions, electronics, clocks, language changes and data migration. The self-test opens all eight pages in each language and checks a sample calculation in a temporary data folder. The executable accepts the same `--self-test` flag.
