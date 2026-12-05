# Growtopia Music Suite

A Windows music player that plays songs in Growtopia through your keytar. Supports one to four players.

## Install

1. Install Python from [python.org](https://www.python.org/downloads/) and enable **Add python.exe to PATH**.
2. Download and extract this repository.
3. Double-click `install.bat`.
4. Start the app by double-clicking `growtopia_music_suite.py`.

## Use

Open Growtopia in windowed mode and equip your keytar. In the app, choose **New map** and follow the steps to map the notes. Press **9** to test and **0** to stop. Save the map when it lines up.

[GIF: creating a note map]

Choose **Import MIDI**, select the player count and style, then import. The app creates the player versions selected in **Menu → MIDI import → Player versions to save**. Load a note map for each player, then press **Start**.

[GIF: playing a song]

Use **Open instances** to launch 2, 3, or 4 Growtopia windows. To use it, place `handle64.exe` beside the app and launcher files; Windows will ask for administrator access.

Songs and note maps can be marked as favorites from their right-click menus. Use the **★** filter to show favorites. To delete songs, enable **Allow song deletion** in the menu first. **Appearance** includes coordinated color palettes and piano key styles.

## Hotkeys

| Key | Action |
| --- | --- |
| `9` | Start or resume |
| `8` | Pause or resume |
| `0` | Stop |
| `-` / `=` | Change speed |
| `F10` | Emergency stop |
