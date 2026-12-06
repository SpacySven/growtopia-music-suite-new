# Growtopia Music Suite

A Windows music player for playing songs in Growtopia with a keytar. Supports one to four players.

<img width="1120" height="666" alt="download" src="https://github.com/user-attachments/assets/56b1d4b4-c458-4e70-97ec-e550a6be6004" />


## Install

1. Install Python from [python.org](https://www.python.org/downloads/) and enable **Add python.exe to PATH**.
2. Download and extract this repository.
3. Double-click `install.bat`.
4. Start `growtopia_music_suite.py`.

## Use

Open Growtopia in windowed mode and equip your keytar. Choose **New map**, follow the steps, and save when the notes line up. Press **9** to test and **0** to stop.

[GIF: creating a note map]

Choose **Import MIDI**, select the player count and style, then import. Load a note map for each player, then press **Start**.

[GIF: playing a song]

## Open multiple instances

The instance launcher needs `Growtopia-Multi.ps1` and Microsoft's `handle64.exe`.

1. Download the [Sysinternals Handle utility from Microsoft](https://learn.microsoft.com/sysinternals/downloads/handle).
2. Open the downloaded `Handle.zip` and extract its files.
3. Copy **`handle64.exe`** into the same folder as `growtopia_music_suite.py` and `Growtopia-Multi.ps1`. Keep the filename exactly as shown.
4. Start the Music Suite, click **Open instances**, and choose 2, 3, or 4.
5. Approve the Windows administrator prompt. The launcher needs elevated access to open multiple game instances.

If the button reports a missing file, check that `handle64.exe` and `Growtopia-Multi.ps1` are beside the Python script.

Songs and note maps can be marked as favorites from their right-click menus. Use the **★** filter to show favorites. To delete songs, enable **Allow song deletion** in the menu first.

## Hotkeys

| Key | Action |
| --- | --- |
| `9` | Start or resume |
| `8` | Pause or resume |
| `0` | Stop |
| `-` / `=` | Change speed |
| `F10` | Emergency stop |
