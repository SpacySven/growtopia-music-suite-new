# Growtopia Music Suite

Plays songs in Growtopia by clicking the notes on your keytar for you. It can run one to four players at once, each in its own game window.

Windows only.

## Installation

1. Install Python from https://www.python.org/downloads/ and **tick "Add python.exe to PATH"** during install.
2. Download this project (green **Code** button, then **Download ZIP**) and extract it.
3. Double-click `install.bat`.

To start the program, double-click `growtopia_music_suite.py`.

<details>
<summary>Manual install</summary>

```
python -m pip install pyautogui pygetwindow keyboard pynput mido
python growtopia_music_suite.py
```

</details>

---

## First use

Open Growtopia in windowed mode, equip your keytar, and zoom out. In the Music Suite, choose **New map**. The grid starts at 32 px, runs down, and orders its lanes flat, natural, sharp. Use **Play test scale** to check it; press **9** to start or **0** to stop the calibration test. Save the map when it lines up.

[GIF: creating a note map]

Load a song from your library, or choose **Import MIDI**. MIDI imports support one to four players. Make sure each player has a note map, then press **Start**. Use **Arrange windows** to restore saved positions and sizes, or **Save positions** to remember the current layout. **Narrow instances** offers width-only presets that keep each window at its current height and shrink it symmetrically around its center.

[GIF: playing a song]

Songs and note maps can be marked as favorites from their right-click menu; a star marks favorite entries. Toggle **★** beside the song player filters to show only favorites in both lists.

## Multiple Growtopia windows

1. Download [Microsoft Sysinternals Handle](https://learn.microsoft.com/en-us/sysinternals/downloads/handle), extract `handle64.exe`, and put it beside the Music Suite and launcher files.
2. Click **Open instances** in the Music Suite, or double-click `Launch-Growtopia-Instances.bat`.
3. Choose **2**, **3**, or **4** and approve the administrator prompt.

The launcher needs administrator access to manage Growtopia's mutex handles. It starts the game windows with normal desktop access so the Music Suite can control them.

## Hotkeys

| Key | Action |
| --- | --- |
| `9` | Start or resume playback (or start the calibration test while map calibration is open) |
| `8` | Pause |
| `0` | Stop playback (or stop the calibration test while map calibration is open) |
| `-` / `=` | Change speed |
| `F10` | Emergency stop |

