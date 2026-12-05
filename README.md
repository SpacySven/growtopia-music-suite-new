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

Load a song from your library, or choose **Import MIDI**. Choose which player count opens immediately. Under **Menu → MIDI import → Player versions to save**, select the versions you want. The selected **Open after import** count must be enabled too. For example, select only 3P and 4P in the menu, then choose 3P to open; the import saves only those two versions. The 1P–4P filters let you find versions later. Make sure each active player has a note map, then press **Start**. Use **Save positions** to remember the current game window layout, then use **Arrange windows** to restore those positions and sizes.

[GIF: playing a song]

The header keeps **Open instances**, **Arrange**, **Save positions**, and **Menu** beside each other at the same height. Menu options are grouped into **Playback**, **View**, **Game windows**, **Library**, **MIDI import**, **Files**, and **Appearance**. Hover an option to open a help box.

Use **Hide players** to remove the Player 1–4 details while keeping the song and map library visible; the piano takes up the freed space. Drag the divider between the piano and player boxes to adjust their sizes. The app remembers the view and divider positions. **Hide library** is also available when you need more room, and **Reset layout** restores the default panels and sizes.

Under **Menu → Appearance → Color themes**, choose Classic Purple, Ocean, Christmas, Midnight, Sunset, Halloween, Forest, Arctic, or animated Rainbow. These palettes change the app backgrounds, panels, borders, and accents. You can also pick a custom accent color. Menu help boxes stay on the monitor where you hover. The song list keeps Name and Length visible; hover a song to see its player count and style.

Songs and note maps can be marked as favorites from their right-click menu; a star marks favorite entries. Toggle **★** beside the song player filters to show only favorites in both lists.

Right-click a song to delete it after enabling **Allow deleting songs** in **Menu**. The setting is off by default. Player-count variants created by one MIDI import are deleted together. Drag the divider between the library and player controls to resize the library, or widen the window to make more room for long song names. Song entries with the same displayed name get a `(2)`, `(3)`, and so on. When importing MIDI, an identical generated player version replaces its existing file. **Replace same-name songs on MIDI import** in **Menu** also replaces an existing version when its contents differ; turn it off to keep different songs as numbered copies.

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

