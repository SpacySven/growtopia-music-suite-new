# Growtopia Music Suite

Plays songs in Growtopia by clicking the notes on your keytar for you. It can run one, two or three players at once, each in its own game window.

Windows only.

## Installation

1. Install Python from https://www.python.org/downloads/ and **tick "Add python.exe to PATH"** during install.
2. Download this project (green **Code** button, then **Download ZIP**) and extract it.
3. Double-click `install.bat`.

To start the program, double-click `growtopia_music_suite.py`. `run.bat` is optional.

<details>
<summary>Manual install</summary>

```
python -m pip install pyautogui pygetwindow keyboard pynput mido
python growtopia_music_suite.py
```

</details>

---

## First use

Open Growtopia in windowed mode, equip your keytar, and zoom out. In the Music Suite, choose **New map**, place the grid over the notes, use **Play test scale** to check it, then save the map.

[GIF: creating a note map]

Load a song from your library, or choose **Import MIDI**. Make sure each player has a note map, then press **Start**. Use **Arrange windows** to position the game windows.

[GIF: playing a song]

## Multiple Growtopia windows

1. Download [Microsoft Sysinternals Handle](https://learn.microsoft.com/en-us/sysinternals/downloads/handle), extract `handle64.exe`, and put it beside the Music Suite and launcher files.
2. Click **Open instances** in the Music Suite, or double-click `Launch-Growtopia-Instances.bat`.
3. Choose **2**, **3**, or **4** and approve the administrator prompt.

The launcher needs administrator access to manage Growtopia's mutex handles. It starts the game windows with normal desktop access so the Music Suite can control them. The Music Suite currently supports up to **3 players**.

## Hotkeys

| Key | Action |
| --- | --- |
| `9` | Start or resume |
| `8` | Pause |
| `0` | Stop |
| `-` / `=` | Change speed |
| `F10` | Emergency stop |

