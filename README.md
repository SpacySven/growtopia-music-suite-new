# Growtopia Music Suite

A Windows music player for playing songs in Growtopia with a keytar. Supports one to four players.

## Install

1. Install Python from [python.org](https://www.python.org/downloads/) and enable **Add python.exe to PATH**.
2. Download and extract this repository.
3. Double-click `install.bat`.
4. Start `growtopia_music_suite.py`.

## Use

Open Growtopia in windowed mode and equip your keytar. Choose **New map**, follow the steps, and save when the notes line up. Press **9** to test and **0** to stop.

[GIF: creating a note map]

Choose **Import MIDI**, select the player count and style, then import. Generated player versions follow **Menu → MIDI import → Player versions to save**. Load a note map for each player, then press **Start**.

[GIF: playing a song]

Right-click a song to add it to the queue or choose **Play next**. The next queued song starts when the current one finishes. Use **Queue** by the playback controls to reorder, remove, or start a queued song.

Use **Open instances** to launch 2, 3, or 4 Growtopia windows. Place `handle64.exe` and the PowerShell launcher beside the app; Windows will ask for administrator access.

Right-click songs and maps to mark favorites. Use the **★** filter to show favorites. To delete songs, enable **Allow song deletion** in the menu first. **Appearance** has app themes, piano-key styles, and falling-note color sets.

## Hotkeys

| Key | Action |
| --- | --- |
| `9` | Start or resume |
| `8` | Pause or resume |
| `0` | Stop |
| `-` / `=` | Change speed |
| `F10` | Emergency stop |
