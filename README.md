# Growtopia Music Suite v1.0

Play MIDI songs on the Growtopia keytar with one to four players on Windows.

**[Download for Windows (64-bit) · ZIP, 21 MB](https://github.com/SpacySven/growtopia-music-suite-new/raw/refs/heads/main/downloads/GrowtopiaMusicSuite-v1.0-Windows-x64.zip)**

Extract the ZIP and double-click `GrowtopiaMusicSuite.exe`. No Python setup needed.

<details>
<summary>Prefer Python? Download the script and setup files</summary>

1. [Download the Python version (ZIP, 73 KB)](https://github.com/SpacySven/growtopia-music-suite-new/raw/refs/heads/main/downloads/GrowtopiaMusicSuite-v1.0-Python.zip) and extract it.
2. Install [Python for Windows](https://www.python.org/downloads/windows/) and select **Add python.exe to PATH**.
3. Run `install.bat` once, then open `growtopia_music_suite.py`.

</details>

![Growtopia Music Suite showing the animated piano themes](https://github.com/user-attachments/assets/56b1d4b4-c458-4e70-97ec-e550a6be6004)

## Create a note map

Open Growtopia in windowed mode and equip your keytar. In **New map**, choose the grid method and click **Continue**. Drag the grid over the note tiles and adjust **Tile size** until each cell lines up.

Press **9** to test the scale and **0** to stop. Name your map and click **Save and use**.

<img width="628" height="504" alt="note-map" src="https://github.com/user-attachments/assets/172fdf50-3fa1-45c3-8fed-f8108acaaa3b" />

## Play a song

Choose **Import MIDI**, select the player count and style, then import the file. Double-click a song and load a note map for each player. Press **Start** or **9**.

<img width="780" height="488" alt="playback" src="https://github.com/user-attachments/assets/d303b03e-7db0-4373-bb18-d320b521b3a5" />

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
