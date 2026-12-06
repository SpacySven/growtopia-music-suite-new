# Growtopia Music Suite v1.0

Play MIDI songs on the Growtopia keytar with one to four players on Windows.

![Growtopia Music Suite showing the animated piano themes](https://github.com/user-attachments/assets/56b1d4b4-c458-4e70-97ec-e550a6be6004)

## Windows download

[Download Growtopia Music Suite v1.0 for Windows (64-bit)](https://github.com/SpacySven/growtopia-music-suite-new/raw/refs/heads/release/v1.0/downloads/GrowtopiaMusicSuite-v1.0-Windows-x64.zip)

Extract the ZIP and double-click `GrowtopiaMusicSuite.exe`. You don't need to install Python.

<details>
<summary>Run from Python source instead</summary>

1. Install [Python for Windows](https://www.python.org/downloads/windows/) and enable **Add python.exe to PATH**.
2. On GitHub, choose **Code → Download ZIP** and extract the folder.
3. Double-click `install.bat` to install the dependencies.
4. Open `growtopia_music_suite.py` to start the app.

</details>

## Create a note map

Open Growtopia in windowed mode and equip your keytar. In **New map**, choose the grid method and click **Continue**. Drag the grid over the note tiles and adjust **Tile size** until each cell lines up.

Press **9** to test the scale and **0** to stop. Name your map and click **Save and use**.

![Adjusting the grid to 32 pixels and naming a keytar map](docs/images/note-map.gif)

## Play a song

Choose **Import MIDI**, select the player count and style, then import the file. Double-click a song and load a note map for each player. Press **Start** or **9**.

![Two players sharing a song, with each part shown in a different color](docs/images/playback.gif)

Right-click a song or map to mark it as a favorite. Each **★** filters its own list. When the library is hidden, use **Choose song** or **Ctrl + F**.

## Open multiple instances

For two to four game windows, the launcher needs Microsoft's `handle64.exe`.

1. Download [Handle from Microsoft Sysinternals](https://learn.microsoft.com/sysinternals/downloads/handle) and extract `Handle.zip`.
2. Put `handle64.exe` next to `Growtopia-Multi.ps1` in the extracted app folder.
3. Click **Open instances**, choose **2**, **3** or **4**, and approve the Windows administrator prompt.

Use **Save positions** to remember the window layout and **Arrange** to restore it.

## Shortcuts

| Key | Action |
| --- | --- |
| `9` | Start or resume |
| `8` | Pause or resume |
| `0` | Stop |
| `-` / `=` | Slow down or speed up |
| `Ctrl` + scroll over the piano | Adjust note spacing |
| `F10` | Emergency stop, even with hotkeys off |
