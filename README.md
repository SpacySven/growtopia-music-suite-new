# Growtopia Music Suite

Plays songs in Growtopia by clicking the notes on your keytar for you. It can run one, two or three players at once, each in its own game window.

Windows only.

## Installation

1. Install Python from https://www.python.org/downloads/ and **tick "Add python.exe to PATH"** during install.
2. Download this project (green **Code** button, then **Download ZIP**) and extract it.
3. Double-click `install.bat`.

To start the program, double-click `run.bat`.

<details>
<summary>Manual install</summary>

```
python -m pip install pyautogui pygetwindow keyboard pynput mido
python growtopia_music_suite.py
```

</details>

---

## The window

- **Piano (top).** One piano for all players. White keys are the natural notes, black keys the sharps and flats, and every key has its name on it. Notes fall onto the key they are played on, in the colour of the player that plays them: **red** is Player 1, **blue** Player 2, **green** Player 3. The key lights up (with a few sparks) when the note is clicked. Notes are always full size and centred on their key; players only share a key when they hit the very same one at the very same moment. **Scroll the mouse wheel over the piano** (Shift = bigger steps), or drag it up and down, to look through the song. That works while the song is stopped or paused; while it plays, scrolling is ignored so it can't make the song jump.
- **Player boxes.** One box per player with its song, its note map and whether its game window was found.
- **Songs and note maps (left).** Double-click to load.
- **Start / Pause / Stop, the speed knob and the progress bar (bottom).** Start is green.
- **Header.** The **Hotkeys** on/off slider, the number of players, Arrange windows and the Menu.

The window starts small (about 940 x 545). You can drag it **taller and wider**: the extra room goes to the piano (bigger keys, longer fall) and the song list. It can't be made smaller than its contents, so nothing gets cut off.

## Making your note map

The program needs to know where the notes are on your screen. That's the note map. You make it once and it's remembered.

1. Open Growtopia in **windowed mode** and equip your keytar.
2. Stand on the middle note, then **zoom out all the way**.
3. Click **New map**, then **Continue**. (With more than one player it asks which player's game window the map is for.)
4. A see-through grid of 14 notes by 3 lanes (natural, sharp, flat) appears on your screen. **Drag it on top of the note tiles in the game.** Drag the small square outside its bottom-right corner (or use the slider, or the mouse wheel) until every cell sits on a tile.
5. Press **Play test scale**. It plays all 42 notes, so you can see and hear if one is off. The arrow buttons nudge the grid 1 pixel at a time.
6. Click **Save and use**.

If your notes are laid out differently from the grid, change it in the same window: **Notes run** switches between across and down, **Reverse** flips the note order, and **Lanes** changes the order of natural, sharp and flat. The program remembers your choice.

Prefer clicking? Choose **Click 6 notes in the game**. You click the lowest and highest natural, flat and sharp note, and the rest is worked out.

The map follows the game window, so the window **doesn't have to be in a corner**. It does need the same window size and zoom as when you made the map. If the size is different when you press Start, the program resizes the window back for you (you can switch that off in the Menu).

## Loading maps

Note maps are listed on the left under the songs.

- **Double-click a map** to use it for every player. Windows of the same size can share one map.
- **Right-click a map** to load it into Player 1, 2 or 3 only.

Maps made with older versions still load, but they use fixed screen positions, so the game window has to be in exactly the same spot as when you made them. Making a new one only takes a minute.

## Game windows

Click **Arrange windows** (or Menu) to put the Growtopia windows where they belong. The left-most window becomes Player 1, the next one Player 2, and so on.

- Each window goes to the spot (and size) its player's note map was made at.
- Want your own spots? Put the windows where you like, then Menu > **Remember where the game windows are**. Arrange windows will then always put them back there.
- Nothing remembered and no map yet: every window goes to the top-left corner of its own screen. With more windows than screens, they are tiled.

## Playing a song

Your songs are in the list on the left (by default in `Documents/GrowtopiaMusic`, change it in the Menu). Songs with more than one player are one entry. Filter the list with **1P / 2P / 3P** and by style (**Balanced / Stacked / One by one**), or search. The box next to the search sorts the list by **Name, Newest, Oldest, Longest or Shortest**. Rest the mouse on a song to see its full name and details.

1. **Double-click a song.** The number of players switches to match the song, and every part goes to its own player.
2. Make sure the players have a note map (double-click one in the map list).
3. Press **Start**.

Older songs have no style in their name. Right-click a song > **Mark as** to give it one, and the style filter will find it.

The program remembers your last songs, maps, speed and settings.

| Key | Action |
|-----|--------|
| `9` | Start |
| `8` | Pause / Resume |
| `0` | Stop |
| `-` | Slower |
| `=` | Faster |
| `F10` | Stop, **always on**, even when hotkeys are switched off |
| `Ctrl+F` | Search the song list (inside the program window) |

**Speed** is the knob. Drag it up (or right), or use the mouse wheel, the **-** and **+** buttons, or the `-` / `=` hotkeys. Every step is exactly 0.05x. Double-click the knob or press **1x** to go back to normal speed. You can change the speed while a song is playing.

You can also drag the progress bar to jump to another part, and tick **Loop** to repeat the song. Hotkeys can be turned off in the Menu (handy if you type `9` or `0` in chat). F10 keeps working so you can always stop a song without the mouse.

If the mouse starts doing something it shouldn't, move it into the top left corner of the screen to emergency stop.

### Hotkeys on/off slider

The **Hotkeys** slider in the header is a kill switch. Switch it **off** and `9`, `8`, `0`, `-` and `=` do nothing at all, just like when you are typing in chat, until you switch it on again. (`F10` still stops a song, so you can always stop one without the mouse.) The same switch is in the Menu, and the program remembers it.

### Theme color

Menu > **Theme color** changes the color of buttons, filters, the knob and the sliders: Purple, Blue, Cyan, Green, Orange, Red, Pink, Gold, or **Pick another color…** for any color you like (very dark or very bright colors are adjusted a little so everything stays readable). The window redraws itself and everything you loaded stays. Stop the song first. The menu shows which options are on with a filled green dot, and off with a hollow dot.

---

## Making a song

1. Find a song on https://onlinesequencer.net and download it as a **MIDI** file.
2. Click **Import MIDI** and pick the file (it opens in your Downloads folder). The small **Latest** button next to it skips the file picker and uses the newest MIDI file in your Downloads folder.
3. Choose how many **players** and a **style**, then **Import**. The song is saved in your library and loaded straight away.

The songs are moved up or down by octaves so they fit the keytar. Songs for 2 or 3 players are saved as `_player1`, `_player2` (and `_player3`) files, with the style in the name.

### The three styles

- **Balanced** (recommended). Chords stay together: all notes of a chord start at the same moment, each on its own player. A player can only click so fast, so fast runs are shared between the players, and whichever player is free takes the next note.
  - If a part is faster than your players can click (a very fast opening line, for example), the song **slows down for that part** and everything after it moves a little later, instead of losing notes. By default that can add up to 1.5 seconds in total.
  - Only when that is used up are the least important notes left out (inner chord notes first, never the top or bottom voice). The program tells you how many.
- **Stacked.** One voice per player: top, middle, bottom. Every note is kept, but notes that are too close together get pushed later, so dense songs can slow down.
- **One by one.** The notes of a chord are played one after another, passed between the players. Not as tightly in sync.

Under **More options** in the import window:

- **Smallest gap between one player's notes**: 0.09 seconds for two or three players, 0.12 for one. If this is too small, notes get skipped in game.
- **Allow a note to start late by up to**: 45 ms. Notes can wait this long for a free player.
- **Slow very fast parts down by up to**: 1.5 seconds. Set it to 0 to leave notes out instead of slowing down.
- **Import speed**: the speed the song starts at (you can still change it while playing).

If Balanced still leaves out notes, try one more player.

## Launching Growtopia instances

The launcher can open **2, 3, or 4** game windows while keeping the Music Suite able to control them.

1. Download [Microsoft Sysinternals Handle](https://learn.microsoft.com/en-us/sysinternals/downloads/handle), extract `handle64.exe`, and place it next to the launcher files.
2. Double-click `Launch-Growtopia-Instances.bat`.
3. Choose **2**, **3**, or **4** when prompted, then approve the administrator prompt.

The launcher uses elevated access to manage Growtopia's mutex handles, but starts the game windows with your normal desktop access. This lets the Music Suite send clicks and arrange the windows without running the Music Suite as administrator.

The Music Suite currently supports up to **3 players**. A fourth game window can be opened for other uses, but the Suite does not control a fourth player yet.

---

## Two or three players

You need a monitor for each game window (or windows small enough to sit side by side). How to open more than one instance: https://www.youtube.com/watch?v=BBbG8HEWICY

1. Choose **2** or **3** at the top (**Players**), or just double-click a multi-player song.
2. Import with 2 or 3 players. Each part is loaded into its own player.
3. Click **Arrange windows**, and make sure each player has a note map.
4. Press **Start**. All the players play off the same clock.

Right-click a song to load it into a specific player.

---

## File formats

Songs are plain JSON files:

```json
[
  {"time": 0.0, "note": "c"},
  {"time": 0.5, "note": "d"},
  {"time": 1.0, "note": "e#"}
]
```

- `time` = seconds from the start of the song
- `note` = one of: `c1 d1 e1 f1 g1 a b c d e f g a2 b2` (lowest to highest)
- Add `#` for sharp or `b` for flat, e.g. `f#`, `bb`

Note maps are made by the program, you don't need to edit them by hand.

---

MIT license. Made by SpacySven.
