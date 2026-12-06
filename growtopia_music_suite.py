# -----------------------------------------------------------------------------
# =============================================================================
#   GROWTOPIA MUSIC SUITE
# =============================================================================
#
#   AUTHOR: SpacySven
#   VERSION: 1.0
#
#   - One to four players. One piano shows every player in its own colour
#   - Song list with player-count and style filters; maps load by right-click
#   - MIDI import with three styles. "Balanced" keeps chords together, shares
#     fast runs between players and slows a part down rather than losing notes
#   - Arrange the game windows automatically; speed knob in exact 0.05x steps
#
# =============================================================================
# -----------------------------------------------------------------------------

# ---------------------------
# 1. IMPORTS & SETUP
# ---------------------------

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
import bisect
import ctypes
import json
import math
import os
import platform
import queue
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

IS_WINDOWS = platform.system() == "Windows"

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.005
except Exception:
    pyautogui = None

try:
    import pygetwindow as gw
except Exception:          # not installed, or not supported on this OS
    gw = None

try:
    import keyboard
except Exception:
    keyboard = None

try:
    from pynput import mouse as pynput_mouse
except Exception:
    pynput_mouse = None

try:
    import mido
except Exception:
    mido = None

APP_NAME = "Growtopia Music Suite"
APP_VERSION = "1.0"
APP_DIR = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent

# ---------------------------
# 2. VISUAL THEME
# ---------------------------

THEME = {
    "BG": "#07060a",
    "CARD": "#0f0d13",
    "PANEL": "#15121a",
    "PANEL_DARK": "#0b0a0f",
    "BORDER": "#2a2433",
    "ACCENT": "#9b30ff",
    "ACCENT_SOFT": "#7a1ad1",
    "TEXT": "#f3eaff",
    "MUTED": "#9c90a8",
    "ERROR": "#ff6b6b",
    "SUCCESS": "#39d98a",
    "WARNING": "#ffc107",
    "VIS_BG": "#000000",
    "VIS_GRID": "#1a1a1a",
    "VIS_NATURAL": "#00e5ff",
    "VIS_SHARP": "#ff4081",
    "VIS_FLAT": "#7c4dff",
    "VIS_RECEPTOR": "#ffffff",
    "VIS_GLOW": "#ffcc00",
}
DARK_BASE_THEME = {
    "PLAY": "#39d98a", "PAUSE": "#ffc107", "PLAY_HOVER": "#2fb872", "PAUSE_HOVER": "#e0a800",
    "BG": "#07060a", "CARD": "#0f0d13", "PANEL": "#15121a",
    "PANEL_DARK": "#0b0a0f", "BORDER": "#2a2433",
    "TEXT": "#f3eaff", "MUTED": "#9c90a8",
    "VIS_BG": "#000000", "VIS_GRID": "#1a1a1a",
}
PLAYER_COLOR_PALETTES = {
    "Classic": ("#ff4d5e", "#4d8dff", "#3ddc84", "#ffd43b"),
    "Ocean": ("#ff7b72", "#4da3ff", "#43d9c5", "#f4d35e"),
    "Sunset": ("#ff5c70", "#ff9f43", "#8d6bff", "#ffe066"),
    "Forest": ("#ff7961", "#57a5ff", "#62d68a", "#e7c96b"),
    "Rainbow": ("#fa5478", "#ffba49", "#44c980", "#49a7ff"),
    "Candy": ("#ff63ac", "#52d6df", "#af77ff", "#ffd55c"),
    "High contrast": ("#ff365f", "#3188ff", "#35d17b", "#ffd62e"),
    "Monochrome": ("#f2f2f2", "#bdbdbd", "#858585", "#4a4a4a"),
}
THEME_PLAYER_COLORS = {
    "Classic Purple": PLAYER_COLOR_PALETTES["Classic"],
    "Red": ("#ff6b78", "#ffb05e", "#d487ff", "#fff079"),
    "Orange": ("#ff715f", "#ffd05a", "#70d9a0", "#64bcff"),
    "Yellow": ("#ff7373", "#5a9cff", "#55c989", "#fff176"),
    "Green": ("#ff7961", "#65a8ff", "#70d98f", "#f5d365"),
    "Blue": ("#ff7184", "#70aaff", "#65d6bf", "#ffcf62"),
    "Black & White": ("#ffffff", "#cfcfcf", "#929292", "#5a5a5a"),
    "Ocean": PLAYER_COLOR_PALETTES["Ocean"],
    "Christmas": ("#ff6470", "#58c983", "#fff0a6", "#73baff"),
    "Midnight": ("#ff7192", "#7aa9ff", "#7ad8d0", "#d3b3ff"),
    "Sunset": PLAYER_COLOR_PALETTES["Sunset"],
    "Halloween": ("#ff8b3d", "#b58cff", "#70d09a", "#f3d16b"),
    "Forest": PLAYER_COLOR_PALETTES["Forest"],
    "Arctic": ("#ff7a86", "#65b9ff", "#68ded1", "#d4c5ff"),
    "Rainbow": PLAYER_COLOR_PALETTES["Rainbow"],
    "Rose": ("#ff73b9", "#8ba6ff", "#72d6bd", "#ffd176"),
    "Aurora": ("#ff7ca3", "#63bfff", "#60df9a", "#c79cff"),
    "Ember": ("#ff684f", "#ffb347", "#e77bb2", "#f7dc72"),
    "Storm": ("#ff7a83", "#70b4e8", "#9aa7cf", "#e4d18c"),
    "Neon": PLAYER_COLOR_PALETTES["Candy"],
    "Galaxy": ("#fa75c9", "#a68cff", "#56c8f2", "#f6ca75"),
}
PLAYER_COLORS = PLAYER_COLOR_PALETTES["Classic"]  # player 4 yellow

# Coordinated palettes for the app surfaces and controls.
THEME_PRESETS = (
    ("Classic Purple", {"BG": "#07060a", "CARD": "#0f0d13", "PANEL": "#15121a", "PANEL_DARK": "#0b0a0f",
                        "BORDER": "#2a2433", "ACCENT": "#9b30ff", "ACCENT_SOFT": "#7a1ad1",
                        "TEXT": "#f3eaff", "MUTED": "#9c90a8"}),
    ("White", {"BG": "#07060a", "CARD": "#0f0d13", "PANEL": "#15121a", "PANEL_DARK": "#0b0a0f",
               "BORDER": "#2a2433", "ACCENT": "#ffffff", "ACCENT_SOFT": "#bdbdbd",
               "TEXT": "#ffffff", "MUTED": "#c2c2c2"}),
    ("Red", {"BG": "#180b10", "CARD": "#241117", "PANEL": "#351923", "PANEL_DARK": "#10070a",
             "BORDER": "#552832", "ACCENT": "#ff6575", "ACCENT_SOFT": "#c43a55",
             "TEXT": "#fff2f3", "MUTED": "#d2aab0"}),
    ("Orange", {"BG": "#1a100b", "CARD": "#28180f", "PANEL": "#392315", "PANEL_DARK": "#110a06",
                "BORDER": "#5b3821", "ACCENT": "#ff9b50", "ACCENT_SOFT": "#c5622f",
                "TEXT": "#fff5ea", "MUTED": "#d1b49c"}),
    ("Yellow", {"BG": "#17150b", "CARD": "#24210f", "PANEL": "#353016", "PANEL_DARK": "#100e06",
                "BORDER": "#514922", "ACCENT": "#e9cc55", "ACCENT_SOFT": "#b08e2c",
                "TEXT": "#fffbea", "MUTED": "#c9c19a"}),
    ("Green", {"BG": "#0d1710", "CARD": "#142319", "PANEL": "#1d3324", "PANEL_DARK": "#080f0a",
               "BORDER": "#31523a", "ACCENT": "#59ce83", "ACCENT_SOFT": "#2c8e56",
               "TEXT": "#f0fff4", "MUTED": "#abcab3"}),
    ("Blue", {"BG": "#0b1320", "CARD": "#111e31", "PANEL": "#192d48", "PANEL_DARK": "#070d16",
              "BORDER": "#2c4566", "ACCENT": "#65a9ff", "ACCENT_SOFT": "#3e71c0",
              "TEXT": "#eff6ff", "MUTED": "#a9bad4"}),
    ("Black & White", {"BG": "#080808", "CARD": "#121212", "PANEL": "#202020", "PANEL_DARK": "#030303",
                       "BORDER": "#454545", "ACCENT": "#e6e6e6", "ACCENT_SOFT": "#888888",
                       "TEXT": "#ffffff", "MUTED": "#b5b5b5"}),
    ("Ocean", {"BG": "#07151d", "CARD": "#0c202a", "PANEL": "#12313d", "PANEL_DARK": "#061018",
               "BORDER": "#245160", "ACCENT": "#32c6d5", "ACCENT_SOFT": "#167f91",
               "TEXT": "#e9fbff", "MUTED": "#a2c6ce"}),
    ("Christmas", {"BG": "#101713", "CARD": "#17241d", "PANEL": "#20352a", "PANEL_DARK": "#0b110d",
                   "BORDER": "#355442", "ACCENT": "#e05b68", "ACCENT_SOFT": "#a93649",
                   "TEXT": "#f5fff7", "MUTED": "#b7c9ba"}),
    ("Midnight", {"BG": "#0a1020", "CARD": "#111b31", "PANEL": "#1a2945", "PANEL_DARK": "#070c17",
                  "BORDER": "#2d4166", "ACCENT": "#6da9ff", "ACCENT_SOFT": "#386bc0",
                  "TEXT": "#f0f5ff", "MUTED": "#a7b5d0"}),
    ("Sunset", {"BG": "#1b1017", "CARD": "#29151d", "PANEL": "#3a1c25", "PANEL_DARK": "#120a10",
                "BORDER": "#56303a", "ACCENT": "#ff8b67", "ACCENT_SOFT": "#c54f55",
                "TEXT": "#fff4ed", "MUTED": "#d2aaa0"}),
    ("Halloween", {"BG": "#15101a", "CARD": "#201725", "PANEL": "#2d2035", "PANEL_DARK": "#0e0a12",
                   "BORDER": "#493452", "ACCENT": "#ff9b45", "ACCENT_SOFT": "#bd5d2f",
                   "TEXT": "#fff5e8", "MUTED": "#c7b1c8"}),
    ("Forest", {"BG": "#0c1713", "CARD": "#12231a", "PANEL": "#1c3225", "PANEL_DARK": "#08100c",
                "BORDER": "#31513b", "ACCENT": "#58cb88", "ACCENT_SOFT": "#278451",
                "TEXT": "#effff3", "MUTED": "#aac5b2"}),
    ("Arctic", {"BG": "#0d1720", "CARD": "#14232e", "PANEL": "#1d3442", "PANEL_DARK": "#09121a",
                "BORDER": "#355363", "ACCENT": "#8bd5ef", "ACCENT_SOFT": "#438eae",
                "TEXT": "#f1fbff", "MUTED": "#b3c9d2"}),
    ("Rainbow", {"BG": "#10101b", "CARD": "#191929", "PANEL": "#24243a", "PANEL_DARK": "#0a0a13",
                 "BORDER": "#3c3a55", "ACCENT": "#ff628d", "ACCENT_SOFT": "#bd3e75",
                 "TEXT": "#fff5fb", "MUTED": "#c1b4c7"}),
    ("Rose", {"BG": "#190e17", "CARD": "#261522", "PANEL": "#382033", "PANEL_DARK": "#100811",
              "BORDER": "#593449", "ACCENT": "#f282bd", "ACCENT_SOFT": "#b84d8b",
              "TEXT": "#fff3fa", "MUTED": "#d0afc2"}),
    ("Aurora", {"BG": "#0a121b", "CARD": "#101e27", "PANEL": "#19303a", "PANEL_DARK": "#060c12",
                "BORDER": "#2d4d55", "ACCENT": "#57d69a", "ACCENT_SOFT": "#2c987e",
                "TEXT": "#edfff9", "MUTED": "#a9c8c0"}),
    ("Ember", {"BG": "#190e0c", "CARD": "#271613", "PANEL": "#3b2119", "PANEL_DARK": "#100807",
               "BORDER": "#5a3325", "ACCENT": "#ff8750", "ACCENT_SOFT": "#cc4d37",
               "TEXT": "#fff4ec", "MUTED": "#d1b09e"}),
    ("Storm", {"BG": "#10141a", "CARD": "#181f28", "PANEL": "#252f3c", "PANEL_DARK": "#090c11",
               "BORDER": "#3a4958", "ACCENT": "#8bb8d7", "ACCENT_SOFT": "#527c9e",
               "TEXT": "#f1f7fc", "MUTED": "#afbdc9"}),
    ("Neon", {"BG": "#100a17", "CARD": "#1b1027", "PANEL": "#291638", "PANEL_DARK": "#09050d",
              "BORDER": "#43285a", "ACCENT": "#f45cff", "ACCENT_SOFT": "#a82ebd",
              "TEXT": "#fff2ff", "MUTED": "#c2a8cc"}),
    ("Galaxy", {"BG": "#100d20", "CARD": "#19152f", "PANEL": "#252047", "PANEL_DARK": "#090714",
                "BORDER": "#40376c", "ACCENT": "#a889ff", "ACCENT_SOFT": "#6954bd",
                "TEXT": "#f6f2ff", "MUTED": "#bbb1d5"}),
)
ANIMATED_THEMES = {
    "Rainbow": ("#ff5b83", "#ff9c4a", "#f4d34e", "#54d68b", "#35c9cf", "#598cff", "#a46cff", "#ec62c6"),
    "Aurora": ("#55d88f", "#37d2c8", "#66b9ff", "#a279f2", "#55d88f"),
    "Ember": ("#ffd166", "#ff994d", "#ff674d", "#db3e53", "#ff994d"),
    "Storm": ("#91b6d2", "#d4e4ee", "#8298c2", "#597fa5", "#91b6d2"),
    "Neon": ("#f45cff", "#42f5e9", "#c5ff4a", "#ff4f91", "#a65cff", "#f45cff"),
    "Galaxy": ("#f480cf", "#aa84ff", "#637fff", "#50c8ed", "#b58cff", "#f480cf"),
}
# Each scene has a small pixel-art emblem for the title, menu and seek handle.
# The four inks are the main color, shadow, highlight and contrasting detail.
SCENES = {
    "Rainbow": (("#ff638c", "#ffc558", "#6ce9b9", "#9175ff"), (
        ".............", "....aaaaa....", "...abbbbba...", "..abcccccba..",
        ".abcdddddcba.", ".abcd...dcba.", "abcd.....dcba",
        "abcd.....dcba", "abcd.....dcba", "abcd.....dcba", ".............",
        ".............", ".............")),
    "Aurora": (("#4afccd", "#5682e6", "#d1fffa", "#a078fa"), (
        "...........c.", ".......d.....", ".c....bd..aa.", "....dbda.aaa.",
        "...dbbaaacaa.", "..dbbaacaaab.", ".bbaacaa..bb.", ".aacaa...b...",
        ".aaa..c...c..", ".a...ccc.ccc.", "....cbbbcbbbc", "..bbbbbbbbbbb", ".............")),
    "Ember": (("#ff7938", "#cb3044", "#fff498", "#ffbe32"), (
        "......a......", ".....aaa.....", ".....baa.....", "..a..baaa....",
        "..aa.bbaaa.a.", ".aaabadbaa.a.", ".baaadadaaab.", ".baaddddaaab.",
        ".bbaddcddaab.", "..badcccdaa..", "...adcccda...", "....bdddb....", ".....bbb.....")),
    "Storm": (("#88c8ff", "#5775aa", "#fff3ab", "#dae9ff"), (
        "....aaaa.....", "...adddaaa...", "..addddddaa..", ".aaadddddaaa.",
        "baaaaddaaaabb", "bbbbaaaabbbbb", ".....ccc.....", "....ccc...a..",
        "..a.cccccc...", ".......cc....", "....a.cc..a..", ".....cc......", ".....c.......")),
    "Neon": (("#ff5cdb", "#883bdb", "#67fff1", "#ff9c6b"), (
        ".....ddd.....", "...ddddddd...", "..aaaaaaaaa..", "..aaaaaaaaa..",
        ".............", "..bbbbbbbbb..", ".............", "ccccccccccccc",
        "....c...c....", "...c.....c...", "..ccccccccc..", ".c.........c.", "c...........c")),
    "Galaxy": (("#cd83ff", "#7056c4", "#ffd89b", "#fe86bc"), (
        "...c.........", ".......c.....", ".....aaaa....", "...aaaaadd..c",
        "...adddddb.cc", "..dddddbbcc..", "..dbbbbccbb..", "..bbbccbbbb..",
        "..bccccbbb...", ".cccbbbbb....", "cc...........", ".........c...", ".............")),
    "Halloween": (("#ff882f", "#bf421b", "#ffdb68", "#76c773"), (
        ".......dd....", "......dd.....", "......d......", "..aaaabaaaa..",
        ".acaaabaaaba.", "acaaabaaaaabb", "aaaaaabaaaaab", "a..aaaba..aab",
        "a...aab...aab", "aabaaabaaabab", ".aa..a.a..ab.", ".baaaabaaabb.", "...bbbbbbb...")),
    "Christmas": (("#44bf86", "#147653", "#ffdf75", "#ff5563"), (
        "......c......", ".....ccc.....", "......a......", ".....aaa.....",
        "....acaab....", "...aaaadbb...", ".....aaa.....", "....adaac....",
        "...caaaabb...", "..aaaacaaab..", ".aacaaaadabb.", "....bbbbb....", ".....ccc.....")),
    "Ocean": (("#32cad9", "#247ac1", "#d6ffff", "#77eede"), (
        ".............", "......cccc...", "....ccaaacc..", "...cdaaaa.ac.",
        "..cdaabb.....", "..cdaab......", ".cdaabb....c.", ".caaabb...ca.",
        "cdaaabbbccaa.", "aaabbbbbaaaa.", ".bbbaaaaabb..", "...bbbbbb....", ".............")),
    "Midnight": (("#91b8ff", "#5062bb", "#ffe9a5", "#ffffff"), (
        "......aa.....", "....aaa...d..", "...aca...ddd.", "..acaa....d..",
        ".acaaa.......", ".acaaa.......", ".aaaaab......", ".aaaaaab....a",
        "..aaaaaabbaa.", "..baaaaaaab..", "...bbaaaab...", ".....bbb.....", ".............")),
    "Sunset": (("#ff9763", "#f45b65", "#ffe69a", "#bf578d"), (
        "......c......", "..c.......c..", ".....ccc.....", "...ccaaacc...",
        "..caaaaaaac..", "..aaaaaaaaa..", ".aaaaaaaaaaa.", ".............",
        "bbbbbbbbbbbbb", ".............", "..ddddddddd..", ".............", "....ddddd....")),
    "Forest": (("#5bcb70", "#208269", "#dcf589", "#abcd54"), (
        "..........aa.", ".......aaaab.", ".....aaadaab.", "...aaaaacaab.",
        "..aaaaacaabb.", ".aaaaacaabb..", ".aaaacaaabb..", ".aaacaaabb...",
        ".aacaaabb....", "..caabb......", ".dcbbb.......", ".d...........", "d............")),
    "Arctic": (("#9cdcf8", "#59aee8", "#ffffff", "#b0fff3"), (
        "......c......", "....a.c.a....", ".a...aca...a.", "..a...c...a..",
        ".aaa..c..aaa.", "....acdca....", "ccccccdcccccc", "....acdca....",
        ".aaa..c..aaa.", "..a...c...a..", ".a...aca...a.", "....a.c.a....", "......c......")),
    "Rose": (("#f06fa4", "#ab356e", "#ffc1d4", "#5aba87"), (
        "....aaaa.....", "..aacccaba...", ".acaaabacaa..", ".acaabbabaa..",
        ".aaaaccabaa..", "..baaaaabb...", "...bbabb.....", ".....dd......",
        "..ddd.d.dddd.", "...dddd.ddd..", ".....ddd.....", "......d......", "......d......")),
}


def scene_icon(root, name):
    colors, rows = SCENES[name]
    image = tk.PhotoImage(master=root, width=13, height=13)
    inks = dict(zip("abcd", colors))
    for y, row in enumerate(rows):
        for x, ink in enumerate(row):
            if ink in inks:
                image.put(inks[ink], to=(x, y))
    return image.zoom(2)


def scene_track(root, name, hovered=False):
    """A repeating strip behind the seek handle, with an easy-to-grab hit area."""
    main, shadow, light, _ = SCENES[name][0]
    strip = tk.PhotoImage(master=root, width=16, height=26)
    strip.put(THEME["CARD"], to=(0, 0, 16, 26))
    for y in range(10, 16):
        for x in range(16):
            if name == "Christmas":
                color = "#e85664" if (x + y) % 16 < 8 else "#ffeedb"
            elif name in ANIMATED_THEMES:
                colors = ANIMATED_THEMES[name]
                color = colors[(x + y) % 16 * len(colors) // 16]
                if y in (10, 15):
                    color = _shade(color, 0.65)
            else:
                color = blend(shadow, main, 0.45 if y < 13 else 0.12)
                if x == 0 and y in (12, 13):
                    color = light
            strip.put(_shade(color, 0.72) if hovered else color, to=(x, y))
    return strip


PIANO_SKINS = {
    "Classic": {"white": "#e4deee", "shade": "#c3b9d2", "black": "#16131c",
                "lanes": ("#0b0910", "#0f0c15")},
    "Ocean": {"white": "#d9f4f4", "shade": "#a8d5dc", "black": "#11252f",
              "lanes": ("#071219", "#0c1b24")},
    "Sunset": {"white": "#fff0df", "shade": "#ebc7aa", "black": "#351b23",
               "lanes": ("#170d13", "#211018")},
    "Monochrome": {"white": "#eeeeee", "shade": "#bdbdbd", "black": "#202020",
                   "lanes": ("#090909", "#151515")},
    "Concert": {"white": "#f8eed9", "shade": "#c4ab85", "black": "#221e1a",
                "lanes": ("#100e10", "#161318")},
    "Afterglow": {"white": "#e6e0ff", "shade": "#9b97d1", "black": "#211a41",
                  "lanes": ("#0d0b1c", "#141127")},
}


FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_LARGE = ("Segoe UI", 15, "bold")
FONT_SMALL = ("Segoe UI", 9)

# ---------------------------
# 3. MUSIC CONSTANTS
# ---------------------------

# The 14 natural notes, lowest -> highest. Flats get a trailing "b", sharps a "#".
NATURALS = ["c1", "d1", "e1", "f1", "g1", "a", "b", "c", "d", "e", "f", "g", "a2", "b2"]
NATURAL_COLUMN = {n: i for i, n in enumerate(NATURALS)}
ALL_NOTES = NATURALS + [n + "b" for n in NATURALS] + [n + "#" for n in NATURALS]

DEFAULT_TEMPO, MIN_TEMPO, MAX_TEMPO, TEMPO_STEP = 1.0, 0.1, 2.5, 0.05
NOTES_LIST_STEP = 0.15       # seconds between notes in a plain ["c","d",...] song

# MIDI note number -> Growtopia note (the keytar covers MIDI 48..71)
GT_NOTES = {
    48: "c1",  49: "c1#", 50: "d1",  51: "d1#", 52: "e1",  53: "f1",
    54: "f1#", 55: "g1",  56: "g1#", 57: "a",   58: "a#",  59: "b",
    60: "c",   61: "c#",  62: "d",   63: "d#",  64: "e",   65: "f",
    66: "f#",  67: "g",   68: "g#",  69: "a2",  70: "a2#", 71: "b2",
}
MIDI_LOW, MIDI_HIGH = 48, 71


def parse_note(name):
    """'c1#' -> ('c1', 'sharp'), 'bb' -> ('b', 'flat'), 'b' -> ('b', 'natural').
    Returns (None, None) for anything that is not a note name."""
    n = str(name).strip().lower()
    if n in NATURAL_COLUMN:
        return n, "natural"
    if n.endswith("#") and n[:-1] in NATURAL_COLUMN:
        return n[:-1], "sharp"
    if n.endswith("b") and n[:-1] in NATURAL_COLUMN:
        return n[:-1], "flat"
    return None, None


def piano_slot(note):
    """Where a note sits on a piano: ('white', key) or ('black', position between two white keys).
    White keys are the 14 naturals. Sharps/flats are black keys; the few that real pianos lack
    (e#, b#, cb, fb) land on the white key they sound like."""
    base, acc = parse_note(note)
    if base is None:
        return None
    i, last = NATURAL_COLUMN[base], len(NATURALS) - 1
    letter = base[0]
    if acc == "natural":
        return ("white", i)
    if acc == "sharp":
        if letter in "cdfga":
            return ("black", i + 0.5)
        return ("white", min(i + 1, last))
    if letter in "degab":                       # d, e, g, a, b flats are the black keys
        return ("black", i - 0.5) if i > 0 else ("white", 0)
    return ("white", max(i - 1, 0))             # cb and fb sound like b and e


BLACK_KEYS = [j + 0.5 for j, n in enumerate(NATURALS[:-1]) if n[0] in "cdfga"]
PIANO_PITCHES = {piano_slot(name): pitch for pitch, name in GT_NOTES.items()}


# ---------------------------
# 4. SMALL UTILITIES
# ---------------------------

def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def fmt_time(seconds):
    m, s = divmod(int(max(0, seconds)), 60)
    return f"{m:02d}:{s:02d}"


def snap_tempo(v):
    return clamp(round(v / TEMPO_STEP) * TEMPO_STEP, MIN_TEMPO, MAX_TEMPO)


def unique_path(folder, stem, suffix=".json"):
    folder = Path(folder)
    p = folder / f"{stem}{suffix}"
    n = 2
    while p.exists():
        p = folder / f"{stem} ({n}){suffix}"
        n += 1
    return p


def unique_group(folder, stem, n):
    """n free file names: <stem>_player1.json ... <stem>_playerN.json (adds (2), (3) if taken)."""
    folder = Path(folder)
    k, name = 1, stem
    while any((folder / f"{name}_player{i}.json").exists() for i in range(1, n + 1)):
        k += 1
        name = f"{stem} ({k})"
    return [folder / f"{name}_player{i}.json" for i in range(1, n + 1)]


def variant_paths(folder, stem, parts, replace_same_name=False):
    """Use the same name when every generated part is identical; otherwise add (2), (3), etc."""
    folder = Path(folder)
    count = len(parts)
    suffix = ".json" if count == 1 else None
    variant = 1
    while True:
        if variant == 1:
            name = stem
        else:
            head, marker, tail = stem.rpartition(" [")
            name = f"{head} ({variant}) [{tail}" if marker else f"{stem} ({variant})"
        paths = ([folder / f"{name}.json"] if suffix else
                 [folder / f"{name}_player{i}.json" for i in range(1, count + 1)])
        exists = [path.is_file() for path in paths]
        if not any(exists):
            return paths
        if all(exists):
            try:
                if all(json.loads(path.read_text(encoding="utf-8")) == part
                       for path, part in zip(paths, parts)):
                    return paths
            except (OSError, ValueError, json.JSONDecodeError):
                pass
        if replace_same_name and any(exists):
            return paths
        variant += 1


def safe_filename(name, fallback="untitled"):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(name)).strip(" .")
    return name or fallback


def open_in_explorer(path):
    path = Path(path)
    try:
        if IS_WINDOWS:
            if path.is_file():
                subprocess.Popen(["explorer", "/select,", str(path)])
            else:
                os.startfile(str(path))            # noqa
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path if path.is_dir() else path.parent)])
        else:
            subprocess.Popen(["xdg-open", str(path if path.is_dir() else path.parent)])
    except Exception:
        pass


def set_dark_titlebar(win):
    """Dark native title bar on Windows 10/11 (harmless elsewhere)."""
    if not IS_WINDOWS:
        return
    try:
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
        for attr in (20, 19):
            val = ctypes.c_int(1)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val), ctypes.sizeof(val)) == 0:
                break
    except Exception:
        pass


def begin_high_res_timer():
    if IS_WINDOWS:
        try:
            ctypes.windll.winmm.timeBeginPeriod(1)
        except Exception:
            pass


def end_high_res_timer():
    if IS_WINDOWS:
        try:
            ctypes.windll.winmm.timeEndPeriod(1)
        except Exception:
            pass


def settings_dir():
    base = os.environ.get("APPDATA") or str(Path.home() / ".config")
    return Path(base) / "GrowtopiaMusicSuite"


def default_library_dir():
    docs = Path.home() / "Documents"
    legacy = docs / "ETC"                       # folder older versions used
    return legacy if legacy.is_dir() else docs / "GrowtopiaMusic"


# ---------------------------
# 5. SETTINGS (remembered between runs, stored outside the project folder)
# ---------------------------

class Settings:
    DEFAULTS = {
        "library_dir": "",
        "tempo": DEFAULT_TEMPO,
        "loop": False,
        "topmost": False,
        "players": 1,
        "hotkeys": True,
        "last_song": ["", "", "", ""],
        "last_map": ["", "", "", ""],
        "geometry": "",
        "filter": 0,                       # song list: 0 = all, 1-4 = that many players
        "grid_tile": 32.0,
        "grid_vertical": True,
        "grid_reverse": False,
        "grid_lanes": "flat,natural,sharp",
        "midi_players": 1,
        "midi_style": "balanced",
        "midi_gap_single": 0.12,
        "midi_gap_multi": 0.09,
        "midi_speed": 1.0,
        "midi_shift_ms": 45,
        "midi_stretch": 1.5,
        "midi_drums": True,
        "style_filter": "",                # song list: "", "balanced", "stacked" or "sequential"
        "sort": "name",                    # song list order: name, newest, oldest, longest, shortest
        "accent": "#9b30ff",               # theme colour
        "theme_preset": "Classic Purple",
        "custom_palette": {},
        "piano_skin": "Classic",
        "piano_zoom": 100,
        "player_palette": "Classic",
        "fix_size": True,                  # resize a game window to its map's size when starting
        "slots": [],                       # remembered window positions, one [x, y, w, h] per player
        "favorites": [],                  # favorite song/map paths
        "favorites_only": False,           # show only starred songs
        "map_favorites_only": False,       # show only starred note maps
        "allow_song_delete": False,         # expose permanent song deletion in the library menu
        "replace_same_name": False,          # replace different MIDI data at an existing generated name
        "midi_generate_players": [1, 2, 3, 4], # player counts to generate when importing MIDI
        "show_library": True,
        "show_player_boxes": True,
    }

    def __init__(self, path=None):
        self.path = Path(path) if path else settings_dir() / "settings.json"
        self.data = json.loads(json.dumps(self.DEFAULTS))
        self.load()

    def load(self):
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            return
        if not isinstance(raw, dict):
            return
        # settings from older versions: "players" was a word, or only a dual on/off flag
        words = {"single": 1, "dual": 2, "trio": 3, "quad": 4}
        if isinstance(raw.get("players"), str):
            raw["players"] = words.get(raw["players"], 1)
        elif "players" not in raw and raw.get("dual") is True:
            raw["players"] = 2
        for k, default in self.DEFAULTS.items():
            if k in raw and type(raw[k]) is type(default):
                self.data[k] = raw[k]
        if "map_favorites_only" not in raw:
            # Earlier releases shared a single filter between both lists.
            self.data["map_favorites_only"] = self.data["favorites_only"]
        generated = raw.get("midi_generate_players")
        if not isinstance(generated, list):
            if raw.get("generate_all_player_versions") is False:
                previous_count = raw.get("midi_players", 1)
                generated = [previous_count] if type(previous_count) is int and previous_count in (1, 2, 3, 4) else [1]
            else:
                generated = [1, 2, 3, 4]
        self.data["midi_generate_players"] = sorted(
            {n for n in generated if type(n) is int and n in (1, 2, 3, 4)}
        )
        if not self.data["midi_generate_players"]:
            self.data["midi_generate_players"] = [1]

        for key in ("last_song", "last_map"):
            vals = [v if isinstance(v, str) else "" for v in list(self.data.get(key, []))[:4]]
            self.data[key] = vals + [""] * (4 - len(vals))
        if self.data["players"] not in (1, 2, 3, 4):
            self.data["players"] = 1
        clean = []
        for r in self.data.get("slots", [])[:4]:
            try:
                clean.append([int(v) for v in r][:4] if len(r) >= 4 else [])
            except (TypeError, ValueError):
                clean.append([])
        self.data["slots"] = clean

    def save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
            os.replace(tmp, self.path)
        except Exception:
            pass

    def __getitem__(self, k):
        return self.data[k]

    def __setitem__(self, k, v):
        self.data[k] = v


# ---------------------------
# 6. SONGS, NOTE MAPS, LIBRARY
# ---------------------------

class SongData:
    """A parsed song: a time-sorted list of (time, kind, value) events.
    kind is 'note' (value = note name) or 'pos' (value = (x, y) screen click)."""

    def __init__(self, kind, events, skipped=0):
        self.kind = kind                      # "notes" | "timed-notes" | "recorded"
        self.events = sorted(events, key=lambda e: e[0])
        self.times = [e[0] for e in self.events]
        self.skipped = skipped
        self.duration = self.times[-1] if self.times else 0.0

    @property
    def needs_map(self):
        return self.kind in ("notes", "timed-notes")

    def note_names(self):
        return {v for _, k, v in self.events if k == "note"}


def parse_song(data):
    """Turn loaded JSON into a SongData, or raise ValueError with a plain message."""
    if not isinstance(data, list) or not data:
        raise ValueError("A song file must be a non-empty list of notes.")
    first = data[0]
    events, skipped = [], 0
    if isinstance(first, str):
        kind = "notes"
        for i, item in enumerate(data):
            name = item.strip().lower() if isinstance(item, str) else ""
            if name:
                events.append((i * NOTES_LIST_STEP, "note", name))
            else:
                skipped += 1
    elif isinstance(first, dict) and "position" in first:
        kind = "recorded"
        for ev in data:
            try:
                x, y = ev["position"][0], ev["position"][1]
                events.append((float(ev.get("time", 0)), "pos", (int(x), int(y))))
            except Exception:
                skipped += 1
    elif isinstance(first, dict) and "note" in first:
        kind = "timed-notes"
        for ev in data:
            try:
                name = str(ev["note"]).strip().lower()
                t = float(ev.get("time", 0))
                if name and t >= 0 and math.isfinite(t):
                    events.append((t, "note", name))
                else:
                    skipped += 1
            except Exception:
                skipped += 1
    else:
        raise ValueError("Unknown song format.")
    if not events:
        raise ValueError("No playable notes were found in this song.")
    return SongData(kind, events, skipped)


def _clean_points(d):
    out = {}
    for k, v in d.items():
        try:
            if isinstance(v, (list, tuple)) and len(v) >= 2:
                x, y = float(v[0]), float(v[1])
                if math.isfinite(x) and math.isfinite(y):
                    out[str(k).strip().lower()] = (int(round(x)), int(round(y)))
        except Exception:
            continue
    return out


class NoteMap:
    """Where every note lives on screen.
    relative=True  -> positions are measured from the game window's top-left corner,
                      so the window can be anywhere (but must keep the same size).
    relative=False -> old-style absolute screen positions."""

    def __init__(self, notes, relative=False, window=None):
        self.notes = dict(notes)
        self.relative = bool(relative)
        self.window = window if isinstance(window, dict) else None   # left/top/width/height at calibration

    @classmethod
    def from_json(cls, data):
        if not isinstance(data, dict):
            raise ValueError("A note map must be a JSON object.")
        if isinstance(data.get("notes"), dict):
            notes = _clean_points(data["notes"])
            relative = bool(data.get("relative", False))
            window = data.get("window")
        else:                                               # old flat format
            notes, relative, window = _clean_points(data), False, None
        if not notes:
            raise ValueError("This note map has no usable positions.")
        ok_window = isinstance(window, dict) and all(
            isinstance(window.get(k), (int, float)) for k in ("left", "top", "width", "height"))
        if not ok_window:
            window = None
        return cls(notes, relative, window)

    def to_json(self):
        out = {"format": "growtopia-notemap", "version": 2, "relative": self.relative}
        if self.window:
            out["window"] = self.window
        out["notes"] = {k: [int(v[0]), int(v[1])] for k, v in self.notes.items()}
        return out

    def points_center(self):
        if not self.notes:
            return None
        xs = [p[0] for p in self.notes.values()]
        ys = [p[1] for p in self.notes.values()]
        return (sum(xs) / len(xs), sum(ys) / len(ys))


def read_json(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def read_any(path, *, allow_silent_part=False):
    """Load a .json file and work out whether it is a song or a note map.
    Returns ("song", SongData) or ("map", NoteMap); raises ValueError if neither."""
    try:
        data = read_json(path)
    except Exception as e:
        raise ValueError(f"Could not read {Path(path).name}: {e}")
    if isinstance(data, list):
        if allow_silent_part and not data and PLAYER_SUFFIX.fullmatch(Path(path).stem):
            return "song", SongData("timed-notes", [])
        return "song", parse_song(data)
    if isinstance(data, dict):
        return "map", NoteMap.from_json(data)
    raise ValueError(f"{Path(path).name} is not a song or a note map.")


class LibraryEntry:
    def __init__(self, path, kind, info):
        self.path = Path(path)
        self.name = self.path.stem
        self.kind = kind          # "song" | "map"
        self.info = info          # song: (notes, seconds)  map: relative(bool)
        self.mtime = 0.0          # when the file was last changed (used to sort by newest / oldest)


def scan_library(roots, max_files=1500, max_bytes=3_000_000, max_depth=3):
    """Find songs and note maps in the given folders (recursively, a few levels deep)."""
    songs, maps, seen, count = [], [], set(), 0
    for root in roots:
        root = Path(root)
        if not root.is_dir():
            continue
        base_depth = len(root.parts)
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if not d.startswith((".", "__"))]
            if len(Path(dirpath).parts) - base_depth >= max_depth:
                dirnames[:] = []
            for fn in sorted(filenames):
                if not fn.lower().endswith(".json"):
                    continue
                p = Path(dirpath) / fn
                try:
                    key = str(p.resolve()).lower()
                    st = p.stat()
                    if key in seen or st.st_size > max_bytes:
                        continue
                    seen.add(key)
                    count += 1
                    if count > max_files:
                        return songs, maps
                    kind, obj = read_any(p, allow_silent_part=True)
                except Exception:
                    continue
                if kind == "song":
                    entry = LibraryEntry(p, "song", (len(obj.events), obj.duration))
                    songs.append(entry)
                else:
                    entry = LibraryEntry(p, "map", obj.relative)
                    maps.append(entry)
                entry.mtime = st.st_mtime
    songs.sort(key=lambda e: e.name.lower())
    maps.sort(key=lambda e: e.name.lower())
    return songs, maps


PLAYER_SUFFIX = re.compile(r"^(?P<base>.+)_player(?P<n>[1234])$", re.IGNORECASE)
PLAYER_VARIANT_SUFFIX = re.compile(r"\s+\[([1-4])P\]$", re.IGNORECASE)


# ---------------------------
# 7. GAME WINDOW HELPERS
# ---------------------------

def _win_id(w):
    return getattr(w, "_hWnd", id(w))


def win_rect(w):
    # PyGetWindow's box reads the entire rectangle in one OS call.
    return tuple(map(int, w.box))


def list_game_windows():
    """All Growtopia windows, sorted left-to-right. Your own file explorer / browser
    windows that merely contain the word 'growtopia' are ignored."""
    if gw is None:
        return []
    try:
        wins = list(gw.getAllWindows())
    except Exception:
        return []
    exact = [w for w in wins if getattr(w, "title", "") == "Growtopia"]
    if exact:
        found = exact
    else:
        found = []
        for w in wins:
            t = getattr(w, "title", "") or ""
            low = t.lower()
            if low.startswith("growtopia") and "suite" not in low and "music" not in low:
                found.append(w)
    out = []
    for w in found:
        try:
            if w.isMinimized or (w.width > 100 and w.height > 100):
                out.append(w)
        except Exception:
            continue
    try:
        out.sort(key=lambda w: (w.left, w.top))
    except Exception:
        pass
    return out


def window_at(x, y):
    for w in list_game_windows():
        try:
            l, t, ww, hh = win_rect(w)
            if l <= x < l + ww and t <= y < t + hh:
                return w
        except Exception:
            continue
    return None


def pick_window(candidates, saved=None, point=None):
    """Choose the right game window when more than one is open (dual mode)."""
    if not candidates:
        return None
    if saved:
        sx, sy = saved["left"], saved["top"]
        return min(candidates, key=lambda w: abs(w.left - sx) + abs(w.top - sy))
    if point:
        for w in candidates:
            l, t, ww, hh = win_rect(w)
            if l <= point[0] < l + ww and t <= point[1] < t + hh:
                return w
        return min(candidates, key=lambda w: abs(w.left + w.width / 2 - point[0]) + abs(w.top + w.height / 2 - point[1]))
    return candidates[0]


def focus_window(w):
    """Bring a window to the front. pygetwindow sometimes raises even when it worked,
    so errors are ignored and a second method is tried."""
    try:
        if w.isMinimized:
            w.restore()
            time.sleep(0.25)
    except Exception:
        pass
    try:
        w.activate()
    except Exception:
        if IS_WINDOWS:
            try:
                ctypes.windll.user32.SetForegroundWindow(_win_id(w))
            except Exception:
                pass


def do_click(x, y):
    if pyautogui is None:
        raise RuntimeError("pyautogui is not installed (run install.bat)")
    pyautogui.click(int(x), int(y))


def is_failsafe(exc):
    return pyautogui is not None and isinstance(exc, getattr(pyautogui, "FailSafeException", ()))


DEFAULT_WINDOW = (1280, 720)


def monitor_rects(root=None):
    """Every screen as (left, top, width, height), the primary one first, in physical pixels."""
    rects = []
    if IS_WINDOWS:
        try:
            class RECT(ctypes.Structure):
                _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]
            proc = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(RECT), ctypes.c_void_p)

            def cb(_h, _dc, rc, _d):
                r = rc.contents
                rects.append((r.left, r.top, r.right - r.left, r.bottom - r.top))
                return 1
            ctypes.windll.user32.EnumDisplayMonitors(0, 0, proc(cb), 0)
        except Exception:
            rects = []
    if not rects and root is not None:
        rects = [(0, 0, root.winfo_screenwidth(), root.winfo_screenheight())]
    rects.sort(key=lambda r: (r[0] != 0 or r[1] != 0, r[0], r[1]))        # primary (0, 0) first
    return rects or [(0, 0, 1920, 1080)]


def plan_layout(wanted, monitors):
    """Where each player's game window should go.
    wanted[i] is the (left, top, width, height) remembered for that player, or None.
    Remembered spots that are different from each other are kept. Everyone else gets the top-left
    corner of a screen of their own, and when there are more windows than screens they are tiled."""
    n = len(wanted)
    mons = monitors or [(0, 0, 1920, 1080)]
    rects = [None] * n
    seen = []
    for i, r in enumerate(wanted):
        if r and all(abs(r[0] - s[0]) > 20 or abs(r[1] - s[1]) > 20 for s in seen):
            rects[i] = tuple(int(v) for v in r)
            seen.append(rects[i])
    default = next((tuple(r[2:4]) for r in wanted if r), DEFAULT_WINDOW)

    def on_screen(m, r):
        ml, mt, mw, mh = mons[m]
        return ml <= r[0] < ml + mw and mt <= r[1] < mt + mh
    for i in range(n):
        if rects[i] is not None:
            continue
        w, h = (wanted[i][2], wanted[i][3]) if wanted[i] else default
        empty = [m for m in range(len(mons)) if not any(r and on_screen(m, r) for r in rects)]
        m = empty[0] if empty else i % len(mons)
        ml, mt, mw, mh = mons[m]
        already = sum(1 for r in rects if r and on_screen(m, r))
        per_row, per_col = max(1, mw // w), max(1, mh // h)
        if already < per_row * per_col:                                   # still room: tile it
            rects[i] = (ml + (already % per_row) * w, mt + (already // per_row) * h, w, h)
        else:                                                             # screen is full: cascade, never off-screen
            k = already - per_row * per_col + 1
            rects[i] = (ml + min(48 * k, max(0, mw - w)), mt + min(48 * k, max(0, mh - h)), w, h)
    return rects


def move_window(w, rect):
    """Restore maximized/minimized game windows before applying a normal size and position."""
    l, t, ww, hh = rect
    try:
        if getattr(w, "isMinimized", False) or getattr(w, "isMaximized", False):
            w.restore()
            time.sleep(0.35)
        w.resizeTo(int(ww), int(hh))
        w.moveTo(int(l), int(t))
        time.sleep(0.2)
        cl, ct, cw, ch = win_rect(w)
        return abs(cl - l) <= 12 and abs(ct - t) <= 12 and abs(cw - ww) <= 4 and abs(ch - hh) <= 4
    except Exception:
        return False


# ---------------------------
# 8. MIDI IMPORT
# ---------------------------

MIDI_STYLES = ("balanced", "stacked", "sequential")
STYLE_LABELS = {"balanced": "balanced", "stacked": "stacked", "sequential": "one by one"}
CHORD_WINDOW = 0.015            # notes this close together count as one chord (seconds)


class MidiResult:
    """What an import produced: one note list per player, plus numbers to show the user."""

    def __init__(self, parts, shift, stats, style, players):
        self.parts, self.shift, self.stats = parts, shift, stats
        self.style, self.players = style, players

    def summary(self):
        s = self.stats
        who = "1 player" if self.players == 1 else f"{self.players} players"
        text = f"{STYLE_LABELS[self.style].capitalize()}, {who}: {s['kept']} of {s['notes']} notes"
        if s["dropped"]:
            text += f" ({s['dropped']} left out)"
        if s.get("stretched", 0) >= 0.05:
            text += f". Very fast parts slowed down by {s['stretched']:.1f} s in total"
        elif s["max_shift"] >= 0.005:
            text += f". Biggest timing shift {int(round(s['max_shift'] * 1000))} ms"
        return text + "."


def _midi_notes(path, ignore_drums=True, time_scale=1.0):
    """[(time, pitch, velocity)] of every note-on in the file."""
    if mido is None:
        raise RuntimeError("The 'mido' package is missing. Run install.bat again (or: python -m pip install mido).")
    mid = mido.MidiFile(path)
    t, out = 0.0, []
    for msg in mid:
        t += msg.time * time_scale
        if msg.type == "note_on" and msg.velocity > 0:
            if ignore_drums and getattr(msg, "channel", 0) == 9:
                continue
            out.append((t, msg.note, msg.velocity))
    if not out:
        raise ValueError("No notes found in this MIDI file" + (" (drum tracks are ignored)." if ignore_drums else "."))
    return out


def _best_octave_shift(pitches):
    """Octave shift that fits the most notes in the keytar range (ties -> closest to the middle)."""
    center = (MIDI_LOW + MIDI_HIGH) / 2
    best, best_score = 0, None
    for shift in range(-48, 49, 12):
        shifted = [p + shift for p in pitches]
        in_range = sum(1 for n in shifted if MIDI_LOW <= n <= MIDI_HIGH)
        score = (in_range, -abs(sum(shifted) / len(shifted) - center))
        if best_score is None or score > best_score:
            best, best_score = shift, score
    return best


def _fold(note):
    while note < MIDI_LOW:
        note += 12
    while note > MIDI_HIGH:
        note -= 12
    return note


def _onsets(notes, window=CHORD_WINDOW):
    """Group notes that start together: [(time, [(pitch, velocity), ...])], unique pitches per group."""
    groups = []
    for t, pitch, vel in sorted(notes, key=lambda n: n[0]):
        if groups and t - groups[-1][0] <= window:
            members = groups[-1][1]
            for i, (p, v) in enumerate(members):
                if p == pitch:
                    members[i] = (p, max(v, vel))
                    break
            else:
                members.append((pitch, vel))
        else:
            groups.append((t, [(pitch, vel)]))
    return groups


def _ceil_ms(t):
    return math.ceil(t * 1000 - 1e-6) / 1000.0


def _as_events(part):
    return [{"time": round(t, 3), "note": GT_NOTES[p] if isinstance(p, int) else p} for t, p in part]


def _push_apart(events, min_gap):
    """Classic fix: no two notes of one player closer than min_gap (notes slide later).
    Returns (events, biggest slide)."""
    out, last, worst = [], -1e9, 0.0
    for t, note in sorted(events, key=lambda e: e[0]):
        t2 = max(t, last + min_gap)
        worst = max(worst, t2 - t)
        out.append((t2, note))
        last = t2
    return out, worst


def _rank_voices(notes):
    """Most important first: top voice, bottom voice, then louder inner notes."""
    ordered = sorted(notes, key=lambda n: n[0])
    if len(ordered) <= 2:
        return sorted(ordered, key=lambda n: -n[0])
    top, bottom, inner = ordered[-1], ordered[0], ordered[1:-1]
    inner.sort(key=lambda n: (-n[1], -n[0]))
    return [top, bottom] + inner


def schedule_balanced(groups, players, min_gap, max_delay, stretch=0.0):
    """Spread notes over the players so that
       - chord notes start at the same moment, each on its own player
       - a player never clicks twice within min_gap, so fast runs are shared between players
       - nothing starts later than max_delay after it should
       - when it is simply too fast for the players, the music slows down for that part and
         everything after it moves later (up to `stretch` seconds in total) instead of losing notes.
         Only when that is used up are the least important voices left out."""
    free = [-1e9] * players                    # when each player can click again
    parts = [[] for _ in range(players)]
    st = {"notes": 0, "kept": 0, "dropped": 0, "delayed": 0, "max_shift": 0.0, "stretched": 0.0}
    eps = 1e-6
    shift = 0.0                                # time added so far by slowing down
    for t, notes in groups:
        ranked = _rank_voices(notes)
        st["notes"] += len(ranked)
        order = sorted(range(players), key=lambda p: (free[p], p))
        k = min(len(ranked), players)
        t0 = _ceil_ms(t + shift)               # the note's own moment on the 1 ms grid
        keep, T = 0, t0
        for kk in range(k, 0, -1):
            cand = _ceil_ms(max(t0, free[order[kk - 1]]))
            if cand - t0 <= max_delay + eps:
                keep, T = kk, cand
                break
        if keep == 0 and stretch > 0:          # every player is busy: slow down instead of dropping
            cand = _ceil_ms(max(t0, free[order[k - 1]]))
            if shift + (cand - t0) <= stretch + eps:
                shift += cand - t0
                keep, T = k, cand
        st["dropped"] += len(ranked) - keep
        if keep == 0:
            continue
        voices = sorted(ranked[:keep], key=lambda n: -n[0])              # top voice first
        avail = [p for p in range(players) if free[p] <= T + eps]
        if keep == 1:
            chosen = [avail[0]]
        elif keep == len(avail):
            chosen = avail
        else:                                                           # spread: top low index, bottom high index
            chosen = sorted({avail[round(j * (len(avail) - 1) / (keep - 1))] for j in range(keep)})
            if len(chosen) < keep:
                chosen = avail[:keep]
        for (pitch, _vel), p in zip(voices, chosen):
            parts[p].append((T, pitch))
            free[p] = T + min_gap
        st["kept"] += keep
        base = _ceil_ms(t + shift)
        if T - base > eps:
            st["delayed"] += 1
            st["max_shift"] = max(st["max_shift"], T - base)
    st["stretched"] = shift
    return parts, st


def _arrange_stacked(groups, players, min_gap):
    """Spread each chord across the available player tracks, from high voice to low."""
    parts = [[] for _ in range(players)]
    dropped = 0
    for t, notes in groups:
        pitches = sorted(p for p, _ in notes)
        if not pitches:
            continue
        voices = min(len(pitches), players)
        if len(pitches) > voices:
            dropped += len(pitches) - voices
        if voices == 1:
            parts[0].append((t, pitches[-1]))
            continue
        selected = [pitches[round(j * (len(pitches) - 1) / (voices - 1))] for j in range(voices)]
        player_slots = sorted({round(j * (players - 1) / (voices - 1)) for j in range(voices)})
        for pitch, player in zip(reversed(selected), player_slots):
            parts[player].append((t, pitch))
    return parts, dropped


def _arrange_sequential(groups, players, stagger=0.035):
    parts = [[] for _ in range(players)]
    rotation = 0
    for t, notes in groups:
        chord = sorted((p for p, _ in notes), reverse=True)
        for j, pitch in enumerate(chord):
            parts[(rotation + j) % players].append((t + j * stagger, pitch))
        rotation = (rotation + max(1, len(chord))) % players
    return parts


def convert_midi(path, players=1, style="balanced", min_gap=None, ignore_drums=True, time_scale=1.0, max_delay=0.045,
                 stretch=1.5):
    """Turn a MIDI file into one note list per player (JSON-ready dicts)."""
    if players not in (1, 2, 3, 4):
        raise ValueError("Players must be 1, 2, 3 or 4.")
    if style not in MIDI_STYLES:
        raise ValueError("Unknown style.")
    if min_gap is None:
        min_gap = 0.12 if players == 1 else 0.09
    raw = _midi_notes(path, ignore_drums, time_scale)
    shift = _best_octave_shift([p for _, p, _ in raw])
    notes = [(t, _fold(p + shift), v) for t, p, v in raw]
    total = len(notes)
    stats = {"notes": total, "kept": 0, "dropped": 0, "delayed": 0, "max_shift": 0.0, "stretched": 0.0}
    groups = _onsets(notes)
    stats["notes"] = sum(len(n) for _, n in groups)               # same pitch twice at once counts once

    if style == "balanced":
        parts, st = schedule_balanced(groups, players, min_gap, max_delay, stretch)
        stats.update(st)
        out = [_as_events(p) for p in parts]
    else:
        if style == "stacked" and players == 1:
            parts, _ = [[(t, p) for t, ns in groups for p, _ in ns]], 0
        elif style == "stacked":
            parts, _ = _arrange_stacked(groups, players, min_gap)
        else:
            parts = _arrange_sequential(groups, players)
        pushed, worst = [], 0.0
        for part in parts:
            fixed, w = _push_apart([(t, GT_NOTES[p]) for t, p in part], min_gap)
            pushed.append(fixed)
            worst = max(worst, w)
        out = [_as_events(p) for p in pushed]
        stats["kept"] = sum(len(p) for p in out)
        stats["dropped"] = max(0, stats["notes"] - stats["kept"])
        stats["max_shift"] = worst
    if not any(out):
        raise ValueError("Nothing playable came out of this file.")
    return MidiResult(out, shift, stats, style, players)


# ---------------------------
# 9. TRACKS + PLAYBACK ENGINE
# ---------------------------

class Track:
    """One player (one Growtopia window): its song, its note map, its progress."""

    def __init__(self, index):
        self.index = index
        self.song = None
        self.song_path = None
        self.song_name = ""
        self.notemap = None
        self.map_path = None
        self.map_name = ""
        self.played = 0
        self.origin = (0, 0)          # where the game window's top-left is right now
        self.window_info = None

    @property
    def label(self):
        return f"Player {self.index + 1}"

    def xy(self, note):
        """Absolute screen position of a note, or None if the map doesn't have it."""
        if not self.notemap:
            return None
        p = self.notemap.notes.get(note)
        if p is None:
            return None
        if self.notemap.relative:
            return (p[0] + self.origin[0], p[1] + self.origin[1])
        return (p[0], p[1])

    def missing_notes(self):
        if not (self.song and self.notemap):
            return []
        return sorted(n for n in self.song.note_names() if n not in self.notemap.notes)


def locate_window(track, used, restore=False, fix_size=False):
    """Find this player's game window and work out where its notes are on screen.
    restore=True is only used when playback starts (it un-minimizes the window).
    Returns {"window", "origin", "level" ('ok'|'warn'), "text"}."""
    nm = track.notemap
    wins = [w for w in list_game_windows() if _win_id(w) not in used]
    saved = nm.window if nm else None
    saved_origin = (saved["left"], saved["top"]) if saved else (0, 0)

    if nm is not None and nm.relative:
        w = pick_window(wins, saved=saved) if wins else None
        if w is None:
            why = "Window detection is unavailable" if gw is None else "Game window not found"
            return {"window": None, "origin": saved_origin, "level": "warn",
                    "text": f"{why}. Open a Growtopia window before playing."}
        try:
            if w.isMinimized:
                if restore:
                    focus_window(w)
                    time.sleep(0.3)
                    if w.isMinimized:
                        return {"window": None, "origin": saved_origin, "level": "warn",
                                "text": "Could not restore the minimized game window."}
                else:
                    return {"window": w, "origin": saved_origin, "level": "warn",
                            "text": "Game window is minimized."}
            l, t, ww, hh = win_rect(w)
        except Exception:
            return {"window": None, "origin": saved_origin, "level": "warn",
                    "text": "Could not read the game window position."}
        resized = False
        if saved and restore and fix_size and (abs(ww - saved["width"]) > 2 or abs(hh - saved["height"]) > 2):
            try:                                              # put the window back to the size the map was made at
                w.resizeTo(int(saved["width"]), int(saved["height"]))
                time.sleep(0.2)
                l, t, ww, hh = win_rect(w)
                resized = abs(ww - saved["width"]) <= 2 and abs(hh - saved["height"]) <= 2
            except Exception:
                pass
        if saved and (abs(ww - saved["width"]) > 2 or abs(hh - saved["height"]) > 2):
            return {"window": w, "origin": (l, t), "rect": (l, t, ww, hh), "level": "warn",
                    "text": f"Game window is {ww}x{hh} but the map was made at "
                            f"{int(saved['width'])}x{int(saved['height'])}. Notes may be off."}
        return {"window": w, "origin": (l, t), "rect": (l, t, ww, hh), "level": "ok", "resized": resized,
                "text": f"Game window found ({ww}x{hh}) at {l}, {t}."}

    # absolute map (old style) or recorded clicks: positions are fixed on screen
    point = nm.points_center() if nm else None
    w = pick_window(wins, point=point) if wins else None
    if w is None:
        return {"window": None, "origin": (0, 0), "level": "warn",
                "text": "Game window not found. Clicking at the saved screen positions."}
    return {"window": w, "origin": (0, 0), "level": "ok", "text": "Game window found."}


class Engine:
    """Runs the songs. One background thread, one clock, any number of tracks.
    The UI never gets touched from that thread: it just reads .state/.pos/.played
    and the .messages queue from the Tk thread."""

    IDLE, PLAYING, PAUSED = "idle", "playing", "paused"

    def __init__(self):
        self.tracks = []
        self.tempo = DEFAULT_TEMPO
        self.loop = False
        self.state = self.IDLE
        self.pos = 0.0                  # song position in seconds (where Start will begin when idle)
        self.end_reason = ""            # "finished" | "stopped" | "failsafe" | "error: ..."
        self.fix_size = True            # resize a window to its map's size when starting
        self.messages = queue.Queue()   # (level, text) from the worker thread
        self.completions = queue.Queue()  # (generation, end reason), delivered even between UI frames
        self._targets = {}                # Track -> (original window object, accepted rectangle)
        self.pause_reason = ""
        self._gen = 0
        self._seek_req = None
        self._lock = threading.Lock()

    # ---- information ----
    @property
    def active(self):
        return [t for t in self.tracks if t.song]

    @property
    def duration(self):
        return max((t.song.duration for t in self.active), default=0.0)

    def preflight(self):
        """(error_text or None, [warning_text, ...]) - checked before Start."""
        active = self.active
        if not active:
            return "Load a song first.", []
        warns = []
        for t in active:
            if t.song.needs_map:
                if not t.notemap:
                    return f"{t.label} needs a note map. Load one or press Calibrate.", []
                miss = t.missing_notes()
                if miss:
                    shown = ", ".join(miss[:6]) + ("..." if len(miss) > 6 else "")
                    warns.append(f"{t.label}: {len(miss)} note(s) are not in the map and will be skipped ({shown}).")
        used = set()
        for t in active:
            info = locate_window(t, used)
            window = info["window"]
            if window is not None:
                used.add(_win_id(window))
            elif t.song.needs_map and t.notemap.relative:
                return f"{t.label}: {info['text']}", []
        return None, warns

    @property
    def generation(self):
        return self._gen

    # ---- controls (call from the UI thread) ----
    def start(self):
        with self._lock:
            if self.state == self.PAUSED:
                return self._resume_locked()
            if self.state != self.IDLE:
                return False
            if self.pos >= self.duration:
                self.pos = 0.0
            self._gen += 1
            gen = self._gen
            self._seek_req = None
            self.end_reason = ""
            self.pause_reason = ""
            self._targets = {}
            self.state = self.PLAYING
            threading.Thread(target=self._run, args=(gen,), daemon=True).start()
            return True

    def toggle_pause(self):
        with self._lock:
            if self.state == self.PLAYING:
                self.pause_reason = ""
                self.state = self.PAUSED
            elif self.state == self.PAUSED:
                return self._resume_locked()

    def _resume_locked(self):
        if not self._check_targets(self._targets, resume=True):
            return False
        self.pause_reason = ""
        self.state = self.PLAYING
        return True

    def _check_targets(self, tracks, resume=False):
        """Check the originally bound handles. Called under the playback lock."""
        updates = {}
        for track in tracks:
            target = self._targets.get(track)
            if target is None:  # Legacy screen recordings may start without a bound window.
                continue
            window, expected = target
            try:
                rect = win_rect(window) if window.visible and not window.isMinimized else None
            except Exception:
                rect = None
            if rect == expected:
                continue
            relative = track.song.needs_map and track.notemap and track.notemap.relative
            if rect and resume and relative and rect[2:] == expected[2:]:
                updates[track] = (window, rect)
                continue
            if rect is None:
                why = "window unavailable. Restore it and resume, or stop to select a new window."
            elif rect[2:] != expected[2:]:
                why = f"window resized. Restore {expected[2]}×{expected[3]} and resume."
            elif relative:
                why = "window moved. Resume to use its new position."
            else:
                why = "window moved. Return it to its original position and resume."
            self.pause_reason = f"Paused — {track.label}: {why}"
            self.state = self.PAUSED
            return False
        for track, (window, rect) in updates.items():
            self._targets[track] = (window, rect)
            track.origin = rect[:2]
        return True

    def stop(self, reason="stopped"):
        with self._lock:
            self._gen += 1                 # tells any running worker to quit
            self.end_reason = reason
            self.state = self.IDLE
            self.pos = 0.0
            self._seek_req = None
            for t in self.tracks:
                t.played = 0

    def seek(self, t):
        t = clamp(float(t), 0.0, self.duration)
        with self._lock:
            self.pos = t
            if self.state == self.IDLE:
                for tr in self.tracks:
                    tr.played = bisect.bisect_left(tr.song.times, t - 1e-9) if tr.song else 0
            else:
                self._seek_req = t

    # ---- worker thread ----
    def _post(self, level, text):
        self.messages.put((level, text))

    def _prepare(self, active, gen):
        used, to_focus, targets = set(), [], {}
        for tr in active:
            if gen != self._gen:
                return
            info = locate_window(tr, used, restore=True, fix_size=self.fix_size)
            if info["window"] is None and tr.song.needs_map and tr.notemap and tr.notemap.relative:
                raise RuntimeError(f"{tr.label}: {info['text']}")
            with self._lock:
                if gen != self._gen:
                    return
                tr.origin, tr.window_info = info["origin"], info
            if info.get("resized"):
                self._post("info", f"{tr.label}: window resized to match its note map.")
            if info["window"] is not None:
                window = info["window"]
                targets[tr] = (window, info.get("rect") or win_rect(window))
                used.add(_win_id(info["window"]))
                to_focus.append(info["window"])
            if info["level"] != "ok":
                self._post("warn", f"{tr.label}: {info['text']}")
        with self._lock:
            if gen != self._gen:
                return
            self._targets = targets
        for w in to_focus:
            if gen != self._gen:
                return
            focus_window(w)
        if to_focus:
            time.sleep(0.35)

    def _recount(self, active, pos):
        for tr in active:
            tr.played = bisect.bisect_left(tr.song.times, pos - 1e-9)

    def _wait(self, seconds, gen):
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            if gen != self._gen:
                return False
            time.sleep(0.02)
        return gen == self._gen

    def _run(self, gen):
        reason, errors = "finished", 0
        try:
            active = self.active
            self._prepare(active, gen)
            if gen != self._gen:
                return
            events = []
            for order, tr in enumerate(active):
                for t, kind, val in tr.song.events:
                    events.append((t, order, tr, kind, val))
            events.sort(key=lambda e: (e[0], e[1]))
            times = [e[0] for e in events]
            n = len(events)
            pos = self.pos
            i = bisect.bisect_left(times, pos - 1e-9)
            self._recount(active, pos)
            last = time.perf_counter()
            next_window_check = last
            halted = False
            while gen == self._gen and not halted:
                req = self._seek_req
                if req is not None:
                    self._seek_req = None
                    pos = req
                    i = bisect.bisect_left(times, pos - 1e-9)
                    self._recount(active, pos)
                    self.pos = pos
                    last = time.perf_counter()
                if self.state == self.PAUSED:
                    time.sleep(0.02)
                    last = time.perf_counter()
                    continue
                now = time.perf_counter()
                if now >= next_window_check:
                    next_window_check = now + 0.05
                    with self._lock:
                        if gen != self._gen:
                            return
                        if not self._check_targets(active):
                            continue
                pos += (now - last) * self.tempo        # tempo changes apply smoothly
                last = now
                self.pos = pos
                while (i < n and times[i] <= pos and gen == self._gen
                       and self._seek_req is None and self.state == self.PLAYING):
                    _, _, tr, kind, val = events[i]
                    try:
                        with self._lock:
                            if gen != self._gen or self.state != self.PLAYING or self._seek_req is not None:
                                break
                            if not self._check_targets((tr,)):
                                break  # Leave i at this note until the user resumes.
                            xy = val if kind == "pos" else tr.xy(val)
                            if xy is not None:
                                do_click(xy[0], xy[1])
                            tr.played += 1
                        errors = 0
                    except Exception as e:
                        if is_failsafe(e):
                            reason, halted = "failsafe", True
                            break
                        errors += 1
                        if errors >= 5:
                            reason, halted = f"error: {e}", True
                            break
                    i += 1
                if halted or gen != self._gen:
                    break
                if i >= n:
                    if self.loop:
                        if not self._wait(0.6, gen):
                            break
                        pos, i = 0.0, 0
                        self._recount(active, 0.0)
                        self.pos = 0.0
                        last = time.perf_counter()
                        continue
                    break
                wait = (times[i] - pos) / max(self.tempo, 0.05)
                time.sleep(0.001 if wait < 0.02 else 0.01)
        except Exception as e:
            reason = f"error: {e}"
        finally:
            with self._lock:
                if gen == self._gen:               # not already stopped/restarted by the UI
                    self.state = self.IDLE
                    self.pos = 0.0
                    self.end_reason = reason
                    self.completions.put((gen, reason))


# ---------------------------
# 10. UI BUILDING BLOCKS
# ---------------------------

def _shade(hex_color, factor):
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    return "#{:02x}{:02x}{:02x}".format(*(int(clamp(c * factor, 0, 255)) for c in (r, g, b)))


def make_button(parent, text, command, kind="secondary", accent=None, width=None, font=FONT_BOLD, padx=12):
    """Flat button with hover. kind: primary | secondary | warn | ghost | success."""
    rainbow_accent = accent is None
    accent = accent or THEME["ACCENT"]
    current_kind = kind
    pointer_inside = False

    def look(k):
        return {
            "primary": (accent, contrast_text(accent), _shade(accent, 0.82)),
            "secondary": (THEME["PANEL"], accent, THEME["BORDER"]),
            "warn": (THEME.get("PAUSE", THEME["WARNING"]), "#000000", THEME.get("PAUSE_HOVER", "#e0a800")),
            "success": (THEME.get("PLAY", THEME["SUCCESS"]), "#000000", THEME.get("PLAY_HOVER", "#2fb872")),
            "ghost": (parent.cget("bg"), THEME["MUTED"], THEME["PANEL"]),
            "disabled": (THEME["PANEL"], "#4d4559", THEME["PANEL"]),
        }[k]

    bg, fg, hover = look(kind)
    b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg, activebackground=hover,
                  activeforeground=fg, disabledforeground="#4d4559", relief="flat", bd=0,
                  padx=padx, pady=5, cursor="hand2", font=font, highlightthickness=1,
                  highlightbackground=parent.cget("bg"), highlightcolor=THEME["TEXT"], width=width or 0)
    b._look = (bg, hover)

    def restyle(new_kind):
        nonlocal current_kind
        current_kind = new_kind
        nbg, nfg, nhover = look(new_kind)
        b._look = (nbg, nhover)
        b.config(bg=nhover if pointer_inside and new_kind != "disabled" else nbg,
                 fg=nfg, activebackground=nhover, activeforeground=nfg)

    def restyle_accent(new_accent):
        nonlocal accent
        if rainbow_accent:
            accent = new_accent
            restyle(current_kind)

    b.restyle = restyle
    b.restyle_accent = restyle_accent

    def set_enabled(enabled, kind_when_enabled):
        b.config(state="normal" if enabled else "disabled", cursor="hand2" if enabled else "arrow")
        restyle(kind_when_enabled if enabled else "disabled")
    b.set_enabled = set_enabled
    def hover(inside):
        nonlocal pointer_inside
        pointer_inside = inside
        b.config(bg=b._look[1] if inside and current_kind != "disabled" else b._look[0])

    b.bind("<Enter>", lambda _e: hover(True))
    b.bind("<Leave>", lambda _e: hover(False))
    b.bind("<Unmap>", lambda _e: hover(False))
    return b


def make_entry(parent, textvariable=None, width=20):
    return tk.Entry(parent, textvariable=textvariable, width=width, bg=THEME["PANEL"], fg=THEME["TEXT"],
                    insertbackground=THEME["TEXT"], relief="flat", font=FONT, highlightthickness=1,
                    highlightbackground=THEME["BORDER"], highlightcolor=THEME["ACCENT"])


def blend(c1, c2, f):
    """Mix two #rrggbb colours. f=0 -> c1, f=1 -> c2."""
    a, b = c1.lstrip("#"), c2.lstrip("#")
    out = []
    for i in (0, 2, 4):
        x, y = int(a[i:i + 2], 16), int(b[i:i + 2], 16)
        out.append(int(round(x + (y - x) * clamp(f, 0.0, 1.0))))
    return "#{:02x}{:02x}{:02x}".format(*out)


def luminance(color):
    """How bright a #rrggbb colour looks, 0 (black) to 1 (white)."""
    c = color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        v = int(c[i:i + 2], 16) / 255.0
        out.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def fit_accent(color):
    """Nudge any colour into the range that reads well both as a button and as text on the dark background."""
    for _ in range(14):
        lum = luminance(color)
        if lum < 0.12:
            color = blend(color, "#ffffff", 0.12)
        elif lum > 0.40:
            color = blend(color, "#000000", 0.12)
        else:
            break
    return color


def contrast_text(color):
    """Black or white text, whichever is easier to read on `color`."""
    return "#0b0a0f" if luminance(color) > 0.27 else "#ffffff"


def apply_accent(color):
    """Change the accent only, leaving normal text and app surfaces untouched."""
    c = fit_accent(color)
    THEME["ACCENT"] = c
    THEME["ACCENT_SOFT"] = _shade(c, 0.78)
    return c


def apply_theme_preset(name):
    """Classic colors are accents. Scenes and animated themes own their full surface palette."""
    palette = next((colors for title, colors in THEME_PRESETS if title == name), None)
    if palette is None:
        return False
    THEME.update(DARK_BASE_THEME)
    if name in ANIMATED_THEMES or name in SCENES:
        THEME.update(palette)
        if name in SCENES:
            main, _, light, _ = SCENES[name][0]
            THEME.update(PLAY=main, PAUSE=light, PLAY_HOVER=_shade(main, 0.83), PAUSE_HOVER=_shade(light, 0.83))
    else:
        THEME["ACCENT"] = palette["ACCENT"]
        THEME["ACCENT_SOFT"] = palette["ACCENT_SOFT"]
    return True


def apply_custom_palette(palette):
    """Restore saved surface colors for the custom accent selection."""
    THEME.update(DARK_BASE_THEME)
    if not isinstance(palette, dict):
        return
    for key in ("BG", "CARD", "PANEL", "PANEL_DARK", "BORDER"):
        color = palette.get(key)
        if isinstance(color, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            THEME[key] = color


def _tip_window(owner, content, x, y):
    """Place help inside its own window, including on monitors left of the primary screen."""
    title, detail = content if isinstance(content, tuple) else (content, "")
    if not title or not owner.winfo_ismapped():
        return None
    host = owner.winfo_toplevel()
    width, height = host.winfo_width(), host.winfo_height()
    x, y = x - host.winfo_rootx(), y - host.winfo_rooty()
    tip = tk.Frame(host, bg=THEME["PANEL"], highlightthickness=1,
                   highlightbackground=THEME["BORDER"], padx=10, pady=6)
    wrap = max(60, min(360, width - 40))
    for value, font, color in ((title, FONT_BOLD, THEME["TEXT"]), (detail, FONT_SMALL, THEME["MUTED"])):
        if value:
            tk.Label(tip, text=value, bg=THEME["PANEL"], fg=color, font=font,
                     wraplength=wrap, justify="left").pack(anchor="w")
    tip.update_idletasks()
    w, h = tip.winfo_reqwidth(), tip.winfo_reqheight()
    top = y + 18 if y + 18 + h <= height - 4 else y - 10 - h
    if top < 4 or w > width - 8:
        tip.destroy()
        return None
    tip.place(x=clamp(x + 12, 4, width - w - 4), y=top)
    tip.lift()
    return tip


class Tooltip:
    """Shows text when the mouse rests on a widget. `text` is a string, or a function that returns one
    (or a ('title', 'details') pair), so it is always up to date."""

    def __init__(self, widget, text, delay=400):
        self.widget, self.text, self.delay = widget, text, delay
        self.tip, self._job = None, None
        widget.bind("<Enter>", self._arm, add="+")
        widget.bind("<Leave>", self._leave, add="+")
        widget.bind("<ButtonPress>", self._leave, add="+")
        widget.bind("<Unmap>", self._leave, add="+")
        widget.bind("<Destroy>", self._leave, add="+")

    def _arm(self, _e=None):
        self._leave()
        self._job = self.widget.after(self.delay, self.show)

    def show(self):
        self._job = None
        content = self.text() if callable(self.text) else self.text
        x, y = self.widget.winfo_pointerxy()
        self.close()
        self.tip = _tip_window(self.widget, content, x, y)

    def close(self):
        if self.tip is not None:
            try:
                self.tip.destroy()
            except tk.TclError:
                pass
            self.tip = None

    def _leave(self, _e=None):
        if self._job is not None:
            try:
                self.widget.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None
        self.close()


class TreeTooltip:
    """Hover text for the rows of a list. lookup(row id) gives the text for that row."""

    def __init__(self, tree, lookup, delay=400):
        self.tree, self.lookup, self.delay = tree, lookup, delay
        self.tip, self._job, self._row = None, None, ""
        tree.bind("<Motion>", self._motion, add="+")
        tree.bind("<Leave>", lambda e: self._clear(), add="+")
        tree.bind("<ButtonPress>", lambda e: self._clear(), add="+")
        tree.bind("<MouseWheel>", lambda e: self._clear(), add="+")
        tree.bind("<Unmap>", lambda e: self._clear(), add="+")
        tree.bind("<Destroy>", lambda e: self._clear(), add="+")

    def _motion(self, e):
        row = self.tree.identify_row(e.y)
        if row == self._row:
            return
        self._clear()
        self._row = row
        if row:
            self._job = self.tree.after(self.delay, lambda: self.show(row))

    def show(self, row):
        self._job = None
        self.close()
        x, y = self.tree.winfo_pointerxy()
        if self.tree.identify_row(y - self.tree.winfo_rooty()) == row:
            self.tip = _tip_window(self.tree, self.lookup(row), x, y)

    def close(self):
        if self.tip is not None:
            try:
                self.tip.destroy()
            except tk.TclError:
                pass
            self.tip = None

    def _clear(self):
        if self._job is not None:
            try:
                self.tree.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None
        self._row = ""
        self.close()


NOTE_COLORS = {"natural": THEME["VIS_NATURAL"], "sharp": THEME["VIS_SHARP"], "flat": "#a98bff"}


class Segmented(tk.Frame):
    """A row of toggle buttons where one is selected (used for player count and filters)."""

    def __init__(self, parent, options, variable, command=None, accent=None, font=FONT_SMALL, padx=10,
                 emphasize_selection=False):
        super().__init__(parent, bg=parent.cget("bg"))
        self.buttons, self.variable = {}, variable
        self.accent = accent or THEME["ACCENT"]
        self.emphasize_selection = emphasize_selection
        self.font = font
        for label, value in options:
            b = tk.Radiobutton(self, text=label, value=value, variable=variable, indicatoron=False, command=command,
                               bg=THEME["PANEL"], fg=THEME["TEXT"], selectcolor=self.accent,
                               activebackground=THEME["BORDER"], activeforeground=THEME["TEXT"],
                               disabledforeground="#4d4559", relief="flat", bd=0, padx=padx, pady=3, font=font,
                               cursor="hand2", highlightthickness=0)
            b.pack(side="left", padx=(0, 1))
            self.buttons[value] = b
        self._selection_trace = variable.trace_add("write", lambda *_: self._refresh())
        self.bind("<Destroy>", self._remove_trace, add="+")
        self._refresh()

    def _remove_trace(self, event):
        if event.widget is self:
            self.variable.trace_remove("write", self._selection_trace)

    def _refresh(self):
        try:
            now = self.variable.get()
            for value, b in self.buttons.items():
                if self.emphasize_selection:
                    b.config(font=(self.font[0], self.font[1] + 1, "bold") if value == now else self.font)
                b.config(fg=contrast_text(self.accent) if value == now else THEME["TEXT"],
                         activebackground=self.accent if value == now else THEME["BORDER"],
                         activeforeground=contrast_text(self.accent) if value == now else THEME["TEXT"])
        except tk.TclError:
            pass

    def set_accent(self, accent):
        self.accent = accent
        for button in self.buttons.values():
            button.config(selectcolor=accent)
        self._refresh()

    def set_enabled(self, value, enabled):
        self.buttons[value].config(state="normal" if enabled else "disabled")


class ToggleSwitch(tk.Frame):
    """An on/off slider. Click it to flip it. It follows its BooleanVar, so other controls can flip it too."""
    W, H = 44, 22

    def __init__(self, parent, variable, command=None, label=None):
        super().__init__(parent, bg=parent.cget("bg"))
        self.var, self.command = variable, command
        if label:
            tk.Label(self, text=label, bg=parent.cget("bg"), fg=THEME["MUTED"], font=FONT_SMALL).pack(side="left", padx=(0, 6))
        self.canvas = tk.Canvas(self, width=self.W, height=self.H, bg=parent.cget("bg"), highlightthickness=0, cursor="hand2")
        self.canvas.pack(side="left")
        self.state_label = tk.Label(self, text="", bg=parent.cget("bg"), font=("Segoe UI", 9, "bold"), width=3, anchor="w")
        self.state_label.pack(side="left", padx=(6, 0))
        for w in (self.canvas, self.state_label):
            w.bind("<Button-1>", self._click)
        self._selection_trace = variable.trace_add("write", lambda *_: self._draw())
        self.bind("<Destroy>", self._remove_trace, add="+")
        self._draw()

    def _remove_trace(self, event):
        if event.widget is self:
            self.var.trace_remove("write", self._selection_trace)

    def _draw(self):
        try:
            on = bool(self.var.get())
            c, w, h = self.canvas, self.W, self.H
            c.delete("all")
            color = THEME["SUCCESS"] if on else THEME["BORDER"]
            c.create_oval(1, 1, h - 1, h - 1, fill=color, outline=color)
            c.create_oval(w - h + 1, 1, w - 1, h - 1, fill=color, outline=color)
            c.create_rectangle(h / 2, 1, w - h / 2, h - 1, fill=color, outline=color)
            x = w - h + 3 if on else 3
            c.create_oval(x, 3, x + h - 6, h - 3, fill="#ffffff" if on else THEME["MUTED"], outline="")
            self.state_label.config(text="On" if on else "Off", fg=THEME["SUCCESS"] if on else THEME["MUTED"])
        except tk.TclError:
            pass

    def _click(self, _e=None):
        self.var.set(not self.var.get())
        if self.command:
            self.command()


class PianoPreview:
    """Play short, overlapping piano notes through the Windows MIDI synthesizer."""
    VELOCITY = 42

    def __init__(self, widget):
        self.widget = widget
        self.device = ctypes.c_void_p()
        self.pending = {}
        widget.bind("<Destroy>", self.close, add="+")

    def play(self, pitch):
        if not IS_WINDOWS:
            return False
        midi = ctypes.windll.winmm
        if not self.device.value:
            # MIDI_MAPPER chooses the default output. Program 0 is acoustic grand piano.
            if midi.midiOutOpen(ctypes.byref(self.device), -1, 0, 0, 0):
                return False
            if midi.midiOutShortMsg(self.device, 0xC0):
                self.close()
                return False
        if pitch in self.pending:
            self.widget.after_cancel(self.pending[pitch])
            self._release(pitch)
        if midi.midiOutShortMsg(self.device, 0x90 | (pitch << 8) | (self.VELOCITY << 16)):
            self.close()
            return False
        self.pending[pitch] = self.widget.after(480, lambda: self._release(pitch))
        return True

    def _release(self, pitch):
        self.pending.pop(pitch, None)
        if self.device.value:
            ctypes.windll.winmm.midiOutShortMsg(self.device, 0x80 | (pitch << 8))

    def close(self, _event=None):
        for job in self.pending.values():
            self.widget.after_cancel(job)
        self.pending.clear()
        if self.device.value:
            ctypes.windll.winmm.midiOutReset(self.device)
            ctypes.windll.winmm.midiOutClose(self.device)
            self.device = ctypes.c_void_p()


class PianoView(tk.Canvas):
    """One piano for every player. White keys are the 14 natural notes, black keys the sharps and flats
    (every key has its name on it). Notes fall onto the key they are played on, in the colour of the player
    that plays them (red, blue, green), and the key lights up in that colour at the moment of the click.
    It grows with the window. Scroll (or drag) over it to look through the song."""
    COLS = len(NATURALS)
    PIXELS_PER_SECOND = 82.0      # Taller views reveal more music at the same scale.
    WHITE, WHITE_SHADE, BLACK = "#e4deee", "#c3b9d2", "#16131c"
    LANES = ("#0b0910", "#0f0c15")

    def __init__(self, parent, height=150, scene=None):
        super().__init__(parent, width=420, height=height, bg=THEME["VIS_BG"], highlightthickness=1,
                         highlightbackground=THEME["BORDER"], cursor="arrow")
        self.scene = scene
        self.particles = []
        self._scene_frame = None
        self.zoom = 100
        self.on_zoom = None
        self.players = 1
        self.data = [([], []) for _ in range(4)]          # per player: sorted times, key slots
        self.colw, self.fall_h, self.key_h, self.black_h, self.note_h = 30.0, 80, 46, 28, 11
        self._size, self._pos = (0, 0), 0.0
        self.white_ids, self.white_shade, self.black_ids = [], [], {}
        self.on_scrub = None                              # function(seconds): move through the song
        self._drag_y = None
        self._pressed_slot = None
        self._preview_slot = None
        self._preview_job = None
        self.preview = PianoPreview(self)
        self.on_audio_error = None
        self.bind("<Configure>", self._on_configure)
        self.bind("<MouseWheel>", self._wheel)
        self.bind("<Button-4>", self._wheel)
        self.bind("<Button-5>", self._wheel)
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release_key)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<Destroy>", self._cancel_preview, add="+")

    # ---- scrolling through the song ----
    @property
    def pixels_per_second(self):
        return self.PIXELS_PER_SECOND * self.zoom / 100

    def _wheel(self, e):
        up = getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0
        if e.state & 0x4:  # Ctrl changes the view, even during playback.
            self.zoom = clamp(self.zoom + (25 if up else -25), 50, 300)
            self.render(self._pos)
            if self.on_zoom:
                self.on_zoom(self.zoom)
            return "break"
        if self.on_scrub:
            big = bool(getattr(e, "state", 0) & 0x1)                  # Shift = bigger steps
            self.on_scrub((1.0 if big else 0.25) * (1 if up else -1))

    def _press(self, e):
        self._drag_y = e.y
        self._pressed_slot = self._key_at(e.x, e.y)

    def _key_at(self, x, y):
        top = self.fall_h + 3
        if not (0 <= x < self._size[0] and top - 2 <= y < self._size[1]):
            return None
        if y <= top + self.black_h:
            for pos in BLACK_KEYS:
                left, right = self._lane(("black", pos))
                if left <= x <= right:
                    return ("black", pos)
        if y >= top:
            return ("white", min(self.COLS - 1, int(x / self.colw)))
        return None

    def _release_key(self, e):
        slot = self._pressed_slot
        self._pressed_slot = self._drag_y = None
        if slot is None or slot != self._key_at(e.x, e.y):
            return
        if not self.preview.play(PIANO_PITCHES[slot]) and self.on_audio_error:
            self.on_audio_error()
        self._cancel_preview()
        self._preview_slot = slot
        self.render(self._pos)
        self._preview_job = self.after(180, self._clear_preview)

    def _cancel_preview(self, _event=None):
        if self._preview_job is not None:
            self.after_cancel(self._preview_job)
            self._preview_job = None

    def _clear_preview(self):
        self._preview_slot = self._preview_job = None
        self.render(self._pos)

    def _drag(self, e):
        if self._pressed_slot is not None:
            if abs(e.y - self._drag_y) < 4:
                return
            self._pressed_slot = None
        if self.on_scrub and self._drag_y is not None:
            self.on_scrub((e.y - self._drag_y) / self.pixels_per_second)
            self._drag_y = e.y

    # ---- data ----
    def set_players(self, n):
        self.players = max(1, min(4, n))
        self._build()

    def set_tracks(self, tracks):
        self.data = []
        for p in range(4):
            times, slots = [], []
            tr = tracks[p] if p < len(tracks) else None
            if tr is not None and tr.song:
                for t, kind, val in tr.song.events:
                    slot = piano_slot(val) if kind == "note" else None
                    if slot is not None:
                        times.append(t)
                        slots.append(slot)
            self.data.append((times, slots))
        self.render(self._pos)

    # ---- drawing ----
    def _on_configure(self, e):
        if (e.width, e.height) != self._size:
            self._build()

    def _round(self, x1, y1, x2, y2, r, **kw):
        r = max(0.5, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r,
               x1, y1 + r, x1, y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _light_ribbons(self, w, h):
        aurora = self.scene == "Aurora"
        colors = ANIMATED_THEMES[self.scene]
        bands = []
        if aurora:
            for color in ("#7354eb", "#1bcdde", "#60ffb1"):
                bands.append([self.create_polygon(0, 0, 0, 0, 0, 0, outline="",
                              fill=blend("#071428", color, opacity)) for opacity in (0.12, 0.24, 0.43, 0.67)])
            for layer in range(2):
                points = [(0, h)]
                for i in range(25):
                    y = h * (0.80 + layer * 0.09 - 0.12 * abs(math.sin(i * 1.79 + layer)))
                    points.append((w * i / 24, y))
                self.create_polygon(*points, (w, h), fill=("#10283c", "#081a2b")[layer])
        else:
            for color in colors:
                bands.append(self.create_line(0, 0, 1, 1, smooth=True, width=max(2, h * 0.021),
                                               fill=blend("#110d26", color, 0.59)))

        def frame(t):
            for i, band in enumerate(bands):
                if aurora:
                    edge = []
                    for j in range(33):
                        phase = j * 0.24 + t * 0.47 + i * 1.25
                        y = 0.39 + 0.07 * i + 0.105 * math.sin(phase) + 0.036 * math.sin(phase * 2.7 - t)
                        edge.append((w * j / 32, h * y))
                    for strip, depth in zip(band, (0.20, 0.105, 0.05, 0.014)):
                        upper = [(x, y - h * depth) for x, y in reversed(edge)]
                        self.coords(strip, *[v for point in edge + upper for v in point])
                else:
                    points = []
                    for j in range(25):
                        phase = j * 0.28 + t * 0.65 + i * 0.08
                        y = 0.45 + 0.024 * i + 0.16 * math.sin(phase) + 0.046 * math.sin(phase * 2 - t)
                        points.extend((w * j / 24, h * y))
                    self.coords(band, *points)
        return frame

    def _neon_grid(self, w, h):
        horizon = h * 0.65
        r = min(h * 0.29, w * 0.20)
        cx, cy = w / 2, horizon - r * 0.67
        for i in range(24):
            y = i / 12 - 1
            span = r * math.sqrt(1 - y * y)
            self.create_rectangle(cx - span, cy + r * y, cx + span, cy + r * (y + 0.082),
                                  fill=blend("#ff9968", "#ab177d", i / 24), outline="")
        for i in range(5):
            self.create_line(cx - r, cy + i * r * 0.14, cx + r, cy + i * r * 0.14,
                             fill="#241032", width=1 + i)
        self.create_rectangle(0, horizon, w, h, fill="#130f2d", outline="")
        for i in range(-12, 13):
            self.create_line(cx + i * w / 40, horizon, cx + i * w / 10, h, fill="#5c2786")
        self.create_line(0, horizon, w, horizon, fill="#ea65d7", width=2)
        lines = [self.create_line(0, 0, w, 0, fill="#314783") for _ in range(10)]

        def frame(t):
            for i, line in enumerate(lines):
                depth = ((t * 0.26 + i / len(lines)) % 1) ** 2
                y = horizon + depth * (h - horizon)
                self.coords(line, 0, y, w, y)
        return frame

    def _orbit(self, w, h):
        x, y = w * 0.71, h * 0.43
        r = min(h * 0.18, w * 0.12)
        for scale, tint in ((1.35, "#29194c"), (1.18, "#402259"), (1.04, "#693c86")):
            self.create_oval(x - r * scale, y - r * scale, x + r * scale, y + r * scale,
                             fill=tint, outline="")

        def orbit(angle, scale):
            dx = r * scale * math.cos(angle)
            return x + dx, y - dx * 0.29 + r * scale * 0.21 * math.sin(angle)

        def ring(start):
            for scale, color in ((1.65, "#8361c6"), (1.8, "#df84ce"), (1.92, "#6b5dba")):
                points = [orbit(start + math.pi * j / 36, scale) for j in range(37)]
                self.create_line(*points, width=max(1, r * 0.045), fill=color)

        ring(math.pi)
        self.create_oval(x - r, y - r, x + r, y + r, fill="#7048a4", outline="#cc76c3")
        self.create_oval(x - r * 0.72, y - r * 0.77, x + r, y + r, fill="#392565", outline="")
        ring(0)
        moons = [self.create_oval(0, 0, 0, 0, fill=color, outline="") for color in ("#ffd8b8", "#7ecfff")]

        def frame(t):
            for i, moon in enumerate(moons):
                angle = t * (0.75 - i * 0.28) + i * math.pi
                mx, my = orbit(angle, 2.1 + i * 0.5)
                size = max(2, r * 0.08) if math.sin(angle) > 0 or abs(mx - x) > r else 0
                self.coords(moon, mx - size, my - size, mx + size, my + size)
        return frame

    def _fire(self, w, h):
        flames = [self.create_polygon(0, 0, 1, 1, 0, 1, fill=color, smooth=True)
                  for color in ("#612035", "#a12f30", "#de5625", "#ffa33c")]

        def frame(t):
            for i, flame in enumerate(flames):
                points = [-10, h + 12]
                for j in range(49):
                    flicker = 0.52 + 0.27 * math.sin(j * 2.55 + t * 3 + i) + 0.21 * math.sin(j * 1.76 - t * 4)
                    height = (0.38 - i * 0.105) * h * flicker
                    points.extend((w * j / 48 + 5 * math.sin(t * 2 + j), h - height))
                self.coords(flame, *points, w + 10, h + 12)
        return frame

    def _storm(self, w, h):
        bolts = []
        for i in range(3):
            x = w * (0.2 + i * 0.29)
            shape = [(0, 0), (4, 16), (-3, 27), (2, 26), (-6, 42), (1, 39), (-8, 58), (-5, 57), (-14, 79)]
            scale = min(w * 0.006, h * 0.01)
            direction = 1 if i != 1 else -1
            points = [(x + dx * scale * direction, h * dy / 100) for dx, dy in shape]
            branch = [points[4], (x - 12 * scale * direction, h * 0.47),
                      (x - 11 * scale * direction, h * 0.52), (x - 18 * scale * direction, h * 0.60)]
            bolts.append((self.create_line(*points, width=5, fill="#26344a"),
                          self.create_line(*points, width=2, fill="#6388a4"),
                          self.create_line(*branch, fill="#6388a4")))
        for i in range(28):
            x = i * w / 28
            roof = h * (0.94 - 0.11 * abs(math.sin(3.59 * i)))
            self.create_rectangle(x, roof, x + w / 28 + 1, h, fill="#101927", outline="")
            for j in range(i % 4):
                if roof + j * 5 + 5 < h:
                    self.create_line(x + 3, roof + 4 + j * 5, x + 6, roof + 4 + j * 5, fill="#547997")
        for i in range(12):
            x = w * i / 11
            radius = h * (0.12 + 0.06 * abs(math.sin(i * 5)))
            self.create_oval(x - w / 9, -radius, x + w / 9, radius, outline="", fill="#202c43")

        def frame(t):
            for i, (halo, bolt, branch) in enumerate(bolts):
                age = (t - i * 3) % 9
                glow = max(0, 1 - abs(age - 0.48) / 0.48)
                self.itemconfig(halo, fill=blend("#1c2939", "#6484ad", glow))
                self.itemconfig(bolt, fill=blend("#3b526c", "#d0f1ff", glow))
                self.itemconfig(branch, fill=blend("#364a62", "#9ad3f5", glow))
        return frame

    def _draw_scene(self, w, h):
        """Build the scenery once per resize. Only the small foreground details move."""
        scene = self.scene
        (main, shadow, light, detail), _ = SCENES[scene]
        sky = THEME["PANEL_DARK"]
        horizon = blend(THEME["CARD"], main, 0.26)
        ground = blend(sky, shadow, 0.10)
        for i in range(32):
            self.create_rectangle(0, h * i / 32, w, h * (i + 1) / 32 + 1,
                                  fill=blend(sky, horizon, (i / 31) ** 1.6), outline="")
        unit = min(h, w * 0.60)

        def disc(x, y, radius, color):
            self.create_oval(x - radius, y - radius, x + radius, y + radius, fill=color, outline="")

        def ridge(level, amplitude, color, phase):
            points = [(0, h)]
            for i in range(49):
                wave = math.sin(i * 0.22 + phase) + 0.35 * math.cos(i * 0.47)
                points.append((w * i / 48, h * level + unit * amplitude * wave))
            self.create_polygon(*points, (w, h), fill=color, outline="")

        if scene in ("Halloween", "Midnight", "Sunset", "Rose"):
            x, y = 0.79 * w, h * (0.68 if scene == "Sunset" else 0.28)
            radius = unit * (0.19 if scene == "Sunset" else 0.105)
            for scale, strength in ((1.36, 0.08), (1.16, 0.13), (1, 0.43)):
                disc(x, y, radius * scale, blend(sky, light, strength))
            if scene == "Midnight":
                disc(x + radius * 0.4, y - radius * 0.28, radius * 0.96, sky)
            if scene == "Sunset":
                for i in range(5):
                    edge = radius * math.sqrt(1 - (i / 5) ** 2)
                    self.create_line(x - edge, y + i * radius / 5, x + edge, y + i * radius / 5,
                                     fill=horizon, width=1 + i)
        if scene == "Arctic":
            for i in range(7):
                x = w * i / 6
                y = h - unit * (0.27 + 0.18 * abs(math.cos(i * 2)))
                r = w * 0.19
                self.create_polygon(x - r, h, x, y, x + r, h, fill=blend(sky, main, 0.25))
                self.create_polygon(x, y, x + r * 0.28, h, x + r, h, fill=blend(sky, main, 0.12))
                self.create_polygon(x - r * 0.22, y + (h - y) * 0.22, x, y,
                                    x + r * 0.22, y + (h - y) * 0.22, x, y + (h - y) * 0.14,
                                    fill=blend(sky, light, 0.48))
        if scene == "Ocean":
            for i in range(6):
                x = i * w / 5
                self.create_polygon(x, 0, x + w * 0.06, 0, x - w * 0.14, h * 0.76,
                                    fill=blend(sky, main, 0.09))
            for i in range(7):
                x, y = w * (0.18 + i * 0.047), h * (0.52 + math.sin(i * 4) * 0.08)
                self.create_oval(x - 7, y - 3, x + 7, y + 3, fill=sky, outline="")
                self.create_polygon(x - 5, y, x - 11, y - 4, x - 11, y + 4, fill=sky)
        if scene == "Rose":
            for i in range(3):
                end_x, end_y = unit * (0.63 - 0.17 * i), unit * (0.12 + 0.16 * i)
                self.create_line(0, 0, end_x * 0.43, end_y * 0.77, end_x, end_y,
                                 smooth=True, width=3, fill=blend(sky, shadow, 0.38))
                for j in range(1, 6):
                    x, y = j * end_x / 5, end_y * (j / 5) ** 0.72
                    radius = min(unit * 0.018, 6)
                    for k in range(5):
                        angle = k * math.tau / 5
                        disc(x + radius * math.cos(angle), y + radius * math.sin(angle),
                             radius * 0.76, blend(sky, main, 0.32 + j * 0.05))
                    disc(x, y, radius * 0.5, light)
        if scene in ANIMATED_THEMES:
            build = {"Rainbow": self._light_ribbons, "Aurora": self._light_ribbons,
                     "Galaxy": self._orbit, "Neon": self._neon_grid,
                     "Ember": self._fire, "Storm": self._storm}
            self._scene_frame = build[scene](w, h)
        else:
            ridge(0.86, 0.07, blend(ground, main, 0.12), 0)
        if scene in ("Forest", "Christmas"):
            for i in range(20):
                x, base = w * i / 19, h * 0.98
                height = unit * (0.16 + 0.23 * (0.5 + 0.5 * math.sin(i * 8)))
                for level in range(3):
                    y = base - height + level * height * 0.23
                    r = height * (0.18 + 0.055 * level)
                    self.create_polygon(x, y, x - r, y + height * 0.48, x + r, y + height * 0.48,
                                        fill=blend(ground, shadow, 0.27 if i % 2 else 0.14))
                    if scene == "Christmas" and i % 4 == 1:
                        disc(x + (-1) ** level * r * 0.45, y + height * 0.33, 1.6, (light, detail, main)[level])
                if scene == "Christmas" and i % 4 == 1:
                    disc(x, base - height, 2, light)
        elif scene == "Halloween":
            # Crooked roofs, a small lit attic and a pair of bats against the moon.
            for x, size in ((w * 0.13, unit * 0.31), (w * 0.21, unit * 0.21)):
                y = h - size
                self.create_rectangle(x - size * 0.22, y, x + size * 0.22, h, fill=sky, outline="")
                self.create_polygon(x - size * 0.30, y, x + size * 0.08, y - size * 0.44,
                                    x + size * 0.30, y, fill=sky)
                for side in (-1, 1):
                    cx = x + size * 0.10 * side
                    self.create_rectangle(cx - 2, y + 5, cx + 2, y + size * 0.18,
                                          fill=blend(main, sky, 0.26), outline="")
            for x, y in ((0.74 * w, h * 0.27), (0.84 * w, h * 0.38)):
                self.create_polygon(x - 12, y - 4, x - 5, y - 3, x, y, x + 5, y - 3, x + 12, y - 4,
                                    x + 7, y + 2, x + 4, y + 1, x, y + 5, x - 4, y + 1, x - 7, y + 2, fill=sky)
        elif scene == "Midnight":
            for i in range(25):
                x, y = i * w / 25, h - unit * (0.13 + 0.14 * (i * 7 % 13) / 12)
                self.create_rectangle(x, y, x + w / 26, h, fill=ground, outline="")
                for j in range(2 + i % 3):
                    if y + j * 7 + 6 < h:
                        self.create_rectangle(x + 4, y + j * 7 + 4, x + 7, y + j * 7 + 6,
                                              fill=blend(sky, light, 0.42), outline="")
        if scene not in ANIMATED_THEMES:
            ridge(0.96, 0.035, ground, 3)
        for i in range(1, self.COLS):
            x = i * self.colw
            self.create_line(x, 0, x, h, fill=THEME["BORDER"], stipple="gray25")
        for i in range(min(32, max(8, w // 32))):
            r = 1 + i % 3
            tint = blend(sky, light if i % 3 else main, 0.30 + 0.1 * (i % 4))
            if scene == "Christmas":
                tint = blend(sky, "#e1fbff", 0.42 + 0.12 * (i % 4))
            if scene == "Storm":
                item = self.create_line(0, 0, -4, 10 + 3 * r, fill=blend(sky, main, 0.35))
            elif scene == "Ocean":
                item = self.create_oval(0, 0, 2 * r, 2 * r, outline=tint)
            elif scene == "Rose":
                item = self.create_polygon(0, 0, r * 2, -r, r, r, -r, r, fill=tint)
            else:
                item = self.create_oval(0, 0, r, r, outline="", fill=tint)
            self.particles.append(item)
        self.animate_scene(time.monotonic())

    def animate_scene(self, now):
        w, h = self._size[0], self.fall_h
        if self._scene_frame:
            self._scene_frame(now)
        rising = self.scene in ("Halloween", "Ocean", "Forest", "Ember")
        for i, item in enumerate(self.particles):
            x = (i * 137 + 10 * math.sin(now * 0.75 + i)) % w
            y = (i * 79 + now * (8 + i % 9) * (-1 if rising else 1)) % max(1, h - 8)
            if self.scene == "Storm":
                y = (i * 59 + now * (130 + i * 3)) % (h + 22) - 22
                x = (i * 127 - y * 0.24) % w
            elif self.scene in ("Midnight", "Sunset", "Galaxy", "Aurora", "Neon"):
                y = (i * 79) % max(1, h * 0.6)
                x = (i * 137 + now * 2) % w
            self.moveto(item, x, y)

    def _build(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 60 or h < 60:
            return
        self._size = (w, h)
        self.key_h = int(clamp(h * 0.32, 44, 90))
        self.black_h = int(self.key_h * 0.62)
        self.fall_h = h - self.key_h
        self.colw = cw = w / self.COLS
        self.delete("all")
        self.particles.clear()
        if self.scene:
            self._draw_scene(w, self.fall_h)
        self.white_ids, self.white_shade, self.black_ids = [], [], {}
        label_font = ("Segoe UI", 8 if self.key_h >= 60 else 7, "bold")
        top = self.fall_h + 3
        for i in range(self.COLS):
            x1, x2 = i * cw, (i + 1) * cw
            if not self.scene:
                self.create_rectangle(x1, 0, x2, self.fall_h, fill=self.LANES[i % 2], outline="")
            lip = max(3, self.key_h * 0.075)
            self.white_shade.append(self._round(x1 + 0.6, top, x2 - 0.6, h - 2, 3,
                                                fill=self.WHITE_SHADE, outline=""))
            self.white_ids.append(self._round(x1 + 0.6, top, x2 - 0.6, h - 2 - lip, 3,
                                              fill=self.WHITE, outline=""))
            for offset, strength in ((0, 0.65), (2, 0.36), (4, 0.16)):
                self.create_line(x1 + 1, top + offset, x2 - 1, top + offset,
                                 width=2, fill=blend(self.WHITE, self.WHITE_SHADE, strength))
            if cw >= 18:
                self.create_text((x1 + x2) / 2, h - lip - 12, text=NATURALS[i].upper(),
                                 fill=blend(self.BLACK, self.WHITE, 0.27), font=label_font)
        self.black_face = blend(self.BLACK, self.WHITE, 0.09)
        for pos in BLACK_KEYS:
            cx, bw = (pos + 0.5) * cw, cw * 0.62
            left, right, bottom = cx - bw / 2, cx + bw / 2, top + self.black_h
            bevel = min(3, bw * 0.14)
            self._round(left + 1, top, right + 1, bottom + 2, 3, fill=self.WHITE_SHADE, outline="")
            self._round(left, top - 2, right, bottom, 3, fill=blend(self.BLACK, "#000000", 0.6), outline="")
            self.black_ids[pos] = self._round(left + bevel, top - 2, right - bevel, bottom - 5, 2,
                                              fill=self.black_face, outline="")
            self.create_line(left + bevel, top, left + bevel, bottom - 8,
                             fill=blend(self.BLACK, self.WHITE, 0.22))
            if cw >= 32:
                name = NATURALS[int(pos - 0.5)]
                self.create_text(cx, bottom - 11, text=f"{name[0].upper()}#{name[1:]}",
                                 fill=blend(self.BLACK, self.WHITE, 0.86), font=("Segoe UI", 7, "bold"))
        self.create_line(0, self.fall_h + 1, w, self.fall_h + 1, fill=THEME["ACCENT"], width=2,
                         tags="theme-accent-line")
        if self.players > 1:                                           # which colour is which player
            x = w - 8
            for p in range(self.players - 1, -1, -1):
                self.create_text(x, 9, text=f"P{p + 1}", fill=PLAYER_COLORS[p], anchor="e", font=("Segoe UI", 8, "bold"))
                x -= 20
        self.render(self._pos)

    def _lane(self, slot):
        kind, at = slot
        cw = self.colw
        if kind == "white":
            return at * cw + 0.5, (at + 1) * cw - 0.5
        c, bw = (at + 0.5) * cw, cw * 0.62
        return c - bw / 2, c + bw / 2

    def _note(self, x1, x2, y, color, dt, lane_bg):
        """A two-tone falling note whose rounded nose reaches the key on the beat."""
        mid = (x1 + x2) / 2
        width = max(1.0, x2 - x1)
        x1, x2 = mid - width / 2, mid + width / 2
        top = y - self.note_h * 1.8
        fade = clamp(y / 20, 0.35, 1)
        body = blend(lane_bg, color, fade)
        edge = blend(body, "#ffffff", 0.32 + 0.3 * clamp(1 - dt / 0.18, 0, 1))
        if width < 3:
            self.create_line(mid, top, mid, y, fill=body, width=1, tags="n")
            return
        radius = min(width * 0.45, self.note_h * 0.58)
        outline = "#100d1c" if self.scene in ANIMATED_THEMES else ""
        self._round(x1, top, x2, y, radius, fill=blend(lane_bg, body, 0.44), outline=outline, tags="n")
        self._round(x1, top + self.note_h * 0.38, x2, y, radius, fill=body, outline="", tags="n")
        if width >= 10:
            shine = x1 + width * 0.22
            self.create_line(shine, top + self.note_h * 0.75, shine, y - self.note_h * 0.45,
                             fill=edge, width=2, capstyle="round", tags="n")

    def render(self, pos):
        self._pos = pos
        if self._size[0] < 60:
            return
        fh = self.fall_h
        self.delete("n")
        lit, naturals, accidentals = {}, {}, {}
        for p in range(self.players):
            times, slots = self.data[p] if p < len(self.data) else ([], [])
            color = PLAYER_COLORS[p]
            lo = bisect.bisect_left(times, pos - 0.22)
            hi = bisect.bisect_right(times, pos + fh / self.pixels_per_second)
            for i in range(lo, hi):
                dt = times[i] - pos
                if dt <= 0:                                   # just played: light the key
                    f = 1.0 + dt / 0.22
                    if f > 0:
                        previous = lit.get(slots[i])
                        if previous is None or f > previous[0]:
                            lit[slots[i]] = (f, [color])
                        elif f == previous[0] and color not in previous[1]:
                            previous[1].append(color)
                else:
                    slot = slots[i]
                    group = naturals if slot[0] == "white" else accidentals
                    group.setdefault((slot, round(dt, 2)), []).append((dt, color))
        if self._preview_slot is not None:
            lit[self._preview_slot] = (1.0, [THEME["ACCENT"]])
        for (kind, at), (f, colors) in lit.items():
            x1, x2 = self._lane((kind, at))
            bg = self.LANES[int(at) % 2]
            span = (x2 - x1) / len(colors)
            for index, color in enumerate(colors):
                left = x1 + index * span
                self.create_oval(left, fh - 9 * f, left + span, fh,
                                 fill=blend(bg, color, 0.48 * f), outline="", tags="n")
                self.create_line(left, fh, left + span, fh, width=2,
                                 fill=blend(bg, color, f), tags="n")
        # every note is full size and centred on its key. Only when two players hit the very same key at
        # the very same moment do they share it (side by side), so both colours can still be seen.
        # Draw narrow accidentals in front, just as on the keyboard.
        for (slot, _), members in (naturals | accidentals).items():
            x1, x2 = self._lane(slot)
            sub = (x2 - x1) / len(members)
            for k, (dt, color) in enumerate(members):
                y = fh - dt * self.pixels_per_second
                self._note(x1 + k * sub + 0.5, x1 + (k + 1) * sub - 0.5,
                           y, color, dt, self.LANES[int(slot[1]) % 2])
        for i, rid in enumerate(self.white_ids):
            hit = lit.get(("white", i))
            self.itemconfig(rid, fill=blend(self.WHITE, hit[1][0], hit[0]) if hit else self.WHITE)
            self.itemconfig(self.white_shade[i], fill=blend(self.WHITE_SHADE, hit[1][0], hit[0]) if hit else self.WHITE_SHADE)
        for pos_, rid in self.black_ids.items():
            hit = lit.get(("black", pos_))
            self.itemconfig(rid, fill=blend(self.black_face, hit[1][0], hit[0]) if hit else self.black_face)


def apply_piano_skin(name):
    skin = PIANO_SKINS.get(name, PIANO_SKINS["Classic"])
    PianoView.WHITE = skin["white"]
    PianoView.WHITE_SHADE = skin["shade"]
    PianoView.BLACK = skin["black"]
    PianoView.LANES = skin["lanes"]
    return name if name in PIANO_SKINS else "Classic"


def apply_player_palette(name, theme_name="Classic Purple"):
    global PLAYER_COLORS
    if name == "Match app theme":
        PLAYER_COLORS = THEME_PLAYER_COLORS.get(theme_name, THEME_PLAYER_COLORS["Classic Purple"])
        return name
    name = name if name in PLAYER_COLOR_PALETTES else "Classic"
    PLAYER_COLORS = PLAYER_COLOR_PALETTES[name]
    return name


class Knob(tk.Canvas):
    """Speed knob. Drag it up or to the right (or use the mouse wheel) to turn it up. Every click of the
    knob is exactly one step of 0.05x. Double-click puts it back to 1.00x."""
    SIZE = 74

    def __init__(self, parent, command=None, accent=None):
        super().__init__(parent, width=self.SIZE, height=self.SIZE, bg=parent.cget("bg"), highlightthickness=0,
                         cursor="hand2")
        self.command, self.accent = command, accent or THEME["ACCENT"]
        self.value = DEFAULT_TEMPO
        self._drag = None
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._motion)
        self.bind("<MouseWheel>", self._wheel)
        self.bind("<Button-4>", self._wheel)
        self.bind("<Button-5>", self._wheel)
        self.bind("<Double-Button-1>", lambda e: self.turn_to(1.0))
        self._draw()

    def set(self, value):
        self.value = snap_tempo(value)
        self._draw()

    def turn_to(self, value):
        old = self.value
        self.set(value)
        if self.command and self.value != old:
            self.command(self.value)

    def step(self, n):
        self.turn_to(self.value + n * TEMPO_STEP)

    def _draw(self):
        c, S, pad = self, self.SIZE, 7
        c.delete("all")
        frac = (self.value - MIN_TEMPO) / (MAX_TEMPO - MIN_TEMPO)
        c.create_arc(pad, pad, S - pad, S - pad, start=-45, extent=270, style="arc", outline=THEME["BORDER"], width=5)
        if frac > 0.002:
            c.create_arc(pad, pad, S - pad, S - pad, start=225, extent=-270 * frac, style="arc", outline=self.accent, width=5)
        c.create_oval(pad + 9, pad + 9, S - pad - 9, S - pad - 9, fill=THEME["PANEL"], outline=THEME["BORDER"])
        ang = math.radians(225 - 270 * frac)
        r = (S - 2 * pad) / 2
        dx, dy = S / 2 + r * math.cos(ang), S / 2 - r * math.sin(ang)
        c.create_oval(dx - 4, dy - 4, dx + 4, dy + 4, fill="#ffffff", outline=self.accent)
        c.create_text(S / 2, S / 2 - 3, text=f"{self.value:.2f}", fill=THEME["TEXT"], font=("Consolas", 10, "bold"))
        c.create_text(S / 2, S / 2 + 10, text="speed", fill=THEME["MUTED"], font=("Segoe UI", 7))

    def _press(self, e):
        self._drag = (e.x, e.y, self.value)

    def _motion(self, e):
        if not self._drag:
            return
        x0, y0, v0 = self._drag
        steps = round(((y0 - e.y) + (e.x - x0)) / 5.0)            # 5 pixels per 0.05x
        self.turn_to(v0 + steps * TEMPO_STEP)

    def _wheel(self, e):
        up = getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0
        self.step(1 if up else -1)


LANE_NAMES = {"natural": "Natural", "sharp": "Sharp", "flat": "Flat"}


class GridOverlay:
    """A see-through 3 x 14 grid you drag over the note tiles in the game.
    The 14 notes run across (default) or down; the three lanes are natural / sharp / flat in any order.
    Drag to move. Drag the square outside the bottom-right corner, or use the mouse wheel, to resize."""
    NOTES, LANES, HANDLE = len(NATURALS), 3, 18

    def __init__(self, root, x, y, tile, vertical=False, reverse=False, lanes=("natural", "sharp", "flat"),
                 on_change=None):
        self.x, self.y, self.tile = int(x), int(y), float(tile)
        self.vertical, self.reverse, self.lanes, self.on_change = vertical, reverse, tuple(lanes), on_change
        self._press = None
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        try:
            self.win.attributes("-alpha", 0.62)
        except tk.TclError:
            pass
        self.canvas = tk.Canvas(self.win, bg="#12061f", highlightthickness=0, cursor="fleur")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_motion)
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.canvas.bind("<Button-4>", self._on_wheel)
        self.canvas.bind("<Button-5>", self._on_wheel)
        self.apply(notify=False)

    # ---- geometry ----
    def dims(self):
        """(columns, rows) of the grid."""
        return (self.LANES, self.NOTES) if self.vertical else (self.NOTES, self.LANES)

    def size(self):
        cols, rows = self.dims()
        return max(30, int(round(cols * self.tile))), max(30, int(round(rows * self.tile)))

    def center(self):
        w, h = self.size()
        return self.x + w / 2, self.y + h / 2

    def layout(self):
        """[(note, kind, col, row)], row 0 at the top. Lowest note: left (across) or bottom (down)."""
        out, last = [], self.NOTES - 1
        mark = {"flat": "b", "natural": "", "sharp": "#"}
        for i, base in enumerate(NATURALS):
            if self.vertical:
                a = i if self.reverse else last - i
            else:
                a = last - i if self.reverse else i
            for lane, kind in enumerate(self.lanes):
                col, row = (lane, a) if self.vertical else (a, lane)
                out.append((base + mark[kind], kind, col, row))
        return out

    def positions(self):
        """{note: (x, y)} - the centre of every tile on screen."""
        return {n: (int(round(self.x + (c + 0.5) * self.tile)), int(round(self.y + (r + 0.5) * self.tile)))
                for n, _, c, r in self.layout()}

    # ---- drawing ----
    def apply(self, notify=True):
        w, h = self.size()
        self.win.geometry(f"{w + self.HANDLE}x{h + self.HANDLE}+{self.x}+{self.y}")
        self.redraw()
        if notify and self.on_change:
            self.on_change()

    def redraw(self):
        c, t = self.canvas, self.tile
        c.delete("all")
        size = max(6, int(t * 0.30))
        for note, kind, col, row in self.layout():
            color = NOTE_COLORS[kind]
            x1, y1 = col * t, row * t
            c.create_rectangle(x1, y1, x1 + t, y1 + t, outline=color, width=1)
            c.create_text(x1 + t / 2, y1 + t / 2, text=note, fill=color, font=("Segoe UI", size, "bold"))
        w, h = self.size()
        c.create_rectangle(1, 1, w - 1, h - 1, outline=THEME["ACCENT"], width=2)
        c.create_rectangle(w + 2, h + 2, w + self.HANDLE, h + self.HANDLE, fill=THEME["ACCENT"], outline="")
        c.create_text(w + 2 + (self.HANDLE - 2) / 2, h + 2 + (self.HANDLE - 2) / 2, text="↘", fill="#000000",
                      font=("Segoe UI", 8, "bold"))

    # ---- mouse ----
    def _on_press(self, e):
        w, h = self.size()
        self._press = ("resize" if (e.x >= w and e.y >= h) else "move", e.x_root, e.y_root, self.x, self.y)

    def _on_motion(self, e):
        if not self._press:
            return
        mode, px, py, ox, oy = self._press
        if mode == "move":
            self.x, self.y = ox + (e.x_root - px), oy + (e.y_root - py)
        else:
            cols, rows = self.dims()
            half = self.HANDLE / 2
            self.tile = clamp(((e.x_root - self.x - half) / cols + (e.y_root - self.y - half) / rows) / 2, 6, 120)
        self.apply()

    def _on_wheel(self, e):
        up = getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0
        self.tile = clamp(self.tile + (1 if up else -1), 6, 120)
        self.apply()

    # ---- control from the dialog ----
    def set_tile(self, value):
        self.tile = clamp(float(value), 6, 120)
        self.apply()

    def nudge(self, dx, dy):
        self.x += dx
        self.y += dy
        self.apply()

    def hide(self):
        self.win.withdraw()

    def show(self):
        self.win.deiconify()
        self.win.attributes("-topmost", True)
        self.win.lift()

    def destroy(self):
        try:
            self.win.destroy()
        except tk.TclError:
            pass


# ---------------------------
# 11. NOTE MAP MAKER
# ---------------------------

CLICK_STEPS = [
    ("c1",  "Lowest natural note"),
    ("b2",  "Highest natural note"),
    ("c1b", "Lowest flat note"),
    ("b2b", "Highest flat note"),
    ("c1#", "Lowest sharp note"),
    ("b2#", "Highest sharp note"),
]


def interpolate_notes(points):
    """From the first and last note of each column, work out all 42 positions
    (the 14 notes in a column are evenly spaced)."""
    notes = {}
    last = len(NATURALS) - 1
    for suffix, lo_key, hi_key in (("", "c1", "b2"), ("b", "c1b", "b2b"), ("#", "c1#", "b2#")):
        (x0, y0), (x1, y1) = points[lo_key], points[hi_key]
        for i, base in enumerate(NATURALS):
            f = i / last
            notes[base + suffix] = (int(round(x0 + (x1 - x0) * f)), int(round(y0 + (y1 - y0) * f)))
    return notes


def window_meta(w):
    l, t, ww, hh = win_rect(w)
    return {"title": getattr(w, "title", "Growtopia"), "left": l, "top": t, "width": ww, "height": hh}


class Calibrator(tk.Toplevel):
    """Makes a note map. Two ways:
       - Grid: drag a 3 x 14 grid over the note tiles (recommended)
       - Click: click 6 notes and the rest is worked out"""

    def __init__(self, app, track_index, on_done):
        super().__init__(app.root)
        self.app, self.on_done, self.track_index = app, on_done, track_index
        self.title("New note map")
        self.configure(bg=THEME["CARD"])
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.transient(app.root)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())

        self.accent = THEME["ACCENT"]
        self.method = tk.StringVar(value="grid")
        self.page = "intro"
        self.overlay = None
        self.notes, self.win_meta, self.win_obj = {}, None, None
        self.steps, self.step, self.points = [], 0, {}
        self.q = queue.Queue()
        self._listener = None
        self._test_cancel = None
        self._label_job = None

        tk.Label(self, text="New note map", bg=THEME["CARD"], fg=THEME["TEXT"],
                 font=FONT_LARGE).pack(anchor="w", padx=16, pady=(14, 4))
        self.body = tk.Frame(self, bg=THEME["CARD"]); self.body.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        self._build_intro()
        self._build_grid()
        self._build_click()
        self._build_finish()
        self._show("intro")

        self.update_idletasks()
        rx, ry = app.root.winfo_rootx(), app.root.winfo_rooty()
        x = rx + app.root.winfo_width() + 8
        if x + 440 > self.winfo_screenwidth():
            x = max(0, rx - 448)
        self.geometry(f"+{x}+{max(0, ry)}")
        set_dark_titlebar(self)
        self.after(30, self._poll)

    # ---------- small helpers ----------
    def _label(self, parent, text="", fg=None, font=FONT, **kw):
        return tk.Label(parent, text=text, bg=THEME["CARD"], fg=fg or THEME["TEXT"], font=font,
                        justify="left", anchor="w", wraplength=400, **kw)

    def _row(self, parent, pady=(8, 0)):
        r = tk.Frame(parent, bg=THEME["CARD"]); r.pack(fill="x", pady=pady)
        return r

    def _check(self, parent, text, var, cmd):
        return tk.Checkbutton(parent, text=text, variable=var, command=cmd, bg=THEME["CARD"], fg=THEME["TEXT"],
                              selectcolor=THEME["PANEL"], activebackground=THEME["CARD"], activeforeground=THEME["TEXT"],
                              font=FONT, highlightthickness=0, cursor="hand2")

    # ---------- pages ----------
    def _build_intro(self):
        f = self.f_intro = tk.Frame(self.body, bg=THEME["CARD"])
        self._label(f, "Before you start", font=FONT_BOLD).pack(fill="x")
        self._label(f, "Open Growtopia in windowed mode, equip your keytar, zoom out all the way and stand "
                       "where you can see every note. The game window can be anywhere, but keep the same "
                       "window size and zoom from now on.", fg=THEME["MUTED"]).pack(fill="x", pady=(2, 10))
        n = self.app.n_tracks()
        self.player_var = tk.IntVar(value=self.track_index + 1)
        if n > 1:                                            # which game window the map is made on
            r = self._row(f, (0, 8))
            tk.Label(r, text="Game window of", bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT).pack(side="left")
            Segmented(r, tuple((f"Player {i + 1}", i + 1) for i in range(n)), self.player_var,
                      lambda: setattr(self, "track_index", self.player_var.get() - 1), PLAYER_COLORS[self.track_index],
                      padx=10).pack(side="left", padx=10)
        for text, val in (("Place a grid over the notes (recommended)", "grid"),
                          ("Click 6 notes in the game", "click")):
            tk.Radiobutton(f, text=text, value=val, variable=self.method, bg=THEME["CARD"], fg=THEME["TEXT"],
                           selectcolor=THEME["PANEL"], activebackground=THEME["CARD"], activeforeground=THEME["TEXT"],
                           font=FONT, anchor="w", highlightthickness=0).pack(fill="x")
        r = self._row(f, (14, 0))
        make_button(r, "Continue", self._start, "primary", self.accent).pack(side="left")
        make_button(r, "Cancel", self.close, "ghost").pack(side="left", padx=8)

    LANE_ORDERS = [("natural", "sharp", "flat"), ("natural", "flat", "sharp"), ("flat", "natural", "sharp"),
                   ("sharp", "natural", "flat"), ("flat", "sharp", "natural"), ("sharp", "flat", "natural")]

    @staticmethod
    def _lane_label(order):
        return ", ".join(LANE_NAMES[k] for k in order)

    def _build_grid(self):
        f = self.f_grid = tk.Frame(self.body, bg=THEME["CARD"])
        s = self.app.settings
        self._label(f, "Drag the grid onto the note tiles in the game. Drag the square at its bottom-right corner "
                       "(or use the slider or mouse wheel) until every cell sits on a tile, then play the test scale.",
                    fg=THEME["MUTED"]).pack(fill="x")
        r = self._row(f)
        tk.Label(r, text="Tile size", bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT, width=9, anchor="w").pack(side="left")
        self.tile_var = tk.DoubleVar(value=32)
        ttk.Scale(r, from_=8, to=90, orient="horizontal", variable=self.tile_var,
                  command=self._on_tile_scale).pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.lbl_tile = tk.Label(r, text=f"{int(self.tile_var.get())} px", bg=THEME["CARD"], fg=self.accent, font=FONT_BOLD, width=6)
        self.lbl_tile.pack(side="left")
        r = self._row(f, (6, 0))
        tk.Label(r, text="Notes run", bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT, width=9, anchor="w").pack(side="left")
        self.dir_var = tk.StringVar(value="down")
        Segmented(r, (("Across", "across"), ("Down", "down")), self.dir_var, self._on_flags, self.accent).pack(side="left")
        self.rev_var = tk.BooleanVar(value=False)
        self._check(r, "Reverse", self.rev_var, self._on_flags).pack(side="left", padx=14)
        r = self._row(f, (6, 0))
        tk.Label(r, text="Lanes", bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT, width=9, anchor="w").pack(side="left")
        saved = ("flat", "natural", "sharp")
        order = saved if sorted(saved) == sorted(LANE_NAMES) else ("flat", "natural", "sharp")
        self.lane_var = tk.StringVar(value=self._lane_label(order))
        box = ttk.Combobox(r, textvariable=self.lane_var, state="readonly", width=24,
                           values=[self._lane_label(o) for o in self.LANE_ORDERS])
        box.pack(side="left")
        box.bind("<<ComboboxSelected>>", lambda e: self._on_flags())
        r = self._row(f, (6, 0))
        tk.Label(r, text="Nudge 1 px", bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT, width=9, anchor="w").pack(side="left")
        for txt, dx, dy in (("←", -1, 0), ("↑", 0, -1), ("↓", 0, 1), ("→", 1, 0)):
            make_button(r, txt, lambda a=dx, b=dy: self._nudge(a, b), "secondary", self.accent, font=FONT).pack(side="left", padx=(0, 3))
        self.lbl_gridwin = self._label(f, "", fg=THEME["MUTED"], font=FONT_SMALL)
        self.lbl_gridwin.pack(fill="x", pady=(6, 0))
        self.bind("<Left>", lambda e: self._nudge(-1, 0))
        self.bind("<Right>", lambda e: self._nudge(1, 0))
        self.bind("<Up>", lambda e: self._nudge(0, -1))
        self.bind("<Down>", lambda e: self._nudge(0, 1))

    def _lanes(self):
        for o in self.LANE_ORDERS:
            if self._lane_label(o) == self.lane_var.get():
                return o
        return self.LANE_ORDERS[0]

    def _build_click(self):
        f = self.f_click = tk.Frame(self.body, bg=THEME["CARD"])
        self.lbl_step = self._label(f, "", fg=THEME["MUTED"], font=FONT_SMALL)
        self.lbl_step.pack(fill="x")
        self.lbl_prompt = self._label(f, "", font=("Segoe UI", 15, "bold"), fg=self.accent)
        self.lbl_prompt.pack(fill="x", pady=(2, 0))
        self._label(f, "Click it in the game.", fg=THEME["MUTED"]).pack(fill="x", pady=(0, 8))
        self.bar = ttk.Progressbar(f, style="Neon.Horizontal.TProgressbar", mode="determinate")
        self.bar.pack(fill="x", pady=(0, 8))
        self.lbl_window = self._label(f, "", fg=THEME["MUTED"], font=FONT_SMALL); self.lbl_window.pack(fill="x")
        self.lbl_warn = self._label(f, "", fg=THEME["WARNING"], font=FONT_SMALL); self.lbl_warn.pack(fill="x")
        r = self._row(f, (10, 0))
        make_button(r, "Undo last click", self._undo, "secondary", self.accent).pack(side="left")
        make_button(r, "Cancel", self.close, "ghost").pack(side="left", padx=8)
        if pynput_mouse is None:
            make_button(f, "Record cursor position (in 3 seconds)", self._countdown, "secondary", self.accent).pack(fill="x", pady=(10, 0))
            self.btn_cursor = True
            self._label(f, "Mouse capture is not installed, so hover over the note and wait.",
                        fg=THEME["WARNING"], font=FONT_SMALL).pack(fill="x")

    def _build_finish(self):
        f = self.f_finish = tk.Frame(self.body, bg=THEME["CARD"])
        self.lbl_finish = self._label(f, "", fg=THEME["SUCCESS"])
        r = self._row(f, (0, 0))
        make_button(r, "Play test scale", self._test_play, "secondary", self.accent).pack(side="left")
        make_button(r, "Stop test", self._stop_test, "ghost").pack(side="left", padx=8)
        r = self._row(f, (10, 0))
        tk.Label(r, text="Save as", bg=THEME["CARD"], fg=THEME["MUTED"], font=FONT).pack(side="left")
        self.name_var = tk.StringVar(value="notemap")
        make_entry(r, self.name_var, 24).pack(side="left", padx=8)
        r = self._row(f, (10, 0))
        make_button(r, "Save and use", self._save, "success").pack(side="left")
        make_button(r, "Back", lambda: self._show("intro"), "secondary", self.accent).pack(side="left", padx=8)
        make_button(r, "Cancel", self.close, "ghost").pack(side="left")

    def _show(self, page):
        self.page = page
        for fr in (self.f_intro, self.f_grid, self.f_click, self.f_finish):
            fr.pack_forget()
        if page == "intro":
            self._reset_work()
            self.f_intro.pack(fill="x")
        elif page == "grid":
            self.f_grid.pack(fill="x")
            self.lbl_finish.config(text="")
            self.lbl_finish.pack_forget()
            self.f_finish.pack(fill="x", pady=(12, 0))
        elif page == "click":
            self.f_click.pack(fill="x")
        elif page == "review":
            self.lbl_finish.pack(fill="x", pady=(0, 8), before=self.f_finish.winfo_children()[1])
            self.f_finish.pack(fill="x")
        self.update_idletasks()
        self.geometry(f"440x{self.winfo_reqheight()}")

    def _reset_work(self):
        self._stop_test()
        if self.overlay is not None:
            self.overlay.destroy()
            self.overlay = None
        self.points, self.notes, self.step = {}, {}, 0
        self.win_obj = self.win_meta = None

    def _start(self):
        self._start_grid() if self.method.get() == "grid" else self._start_click()

    # ---------- grid method ----------
    def _start_grid(self):
        wins = [w for w in list_game_windows() if not getattr(w, "isMinimized", False)]
        w = wins[min(self.track_index, len(wins) - 1)] if wins else None
        s = self.app.settings
        vertical = self.dir_var.get() == "down"
        if s["grid_tile"]:
            tile = s["grid_tile"]
        elif w is not None:
            tile = clamp(w.height / 32 if vertical else w.width / 50, 12, 40)
        else:
            tile = 24
        if w is not None:
            l, t, ww, hh = win_rect(w)
            cx, cy = l + ww / 2, t + hh / 2
        else:
            cx, cy = self.winfo_screenwidth() / 2, self.winfo_screenheight() / 2
        self.tile_var.set(tile)
        self.lbl_tile.config(text=f"{int(round(tile))} px")
        cols, rows = (3, 14) if vertical else (14, 3)
        self.overlay = GridOverlay(self.app.root, cx - cols * tile / 2, cy - rows * tile / 2, tile, vertical,
                                   self.rev_var.get(), self._lanes(), on_change=self._grid_changed)
        self.attributes("-topmost", True)
        self.lift()
        self._show("grid")
        self._update_gridwin()

    def _grid_changed(self):
        if self.overlay is None:
            return
        self.tile_var.set(self.overlay.tile)
        self.lbl_tile.config(text=f"{int(round(self.overlay.tile))} px")
        if self._label_job is not None:
            self.after_cancel(self._label_job)
        self._label_job = self.after(300, self._update_gridwin)

    def _update_gridwin(self):
        self._label_job = None
        if self.overlay is None:
            return
        w = window_at(*self.overlay.center())
        if w is not None:
            m = window_meta(w)
            self.lbl_gridwin.config(text=f"Game window under the grid: {m['width']}x{m['height']}", fg=THEME["SUCCESS"])
        else:
            self.lbl_gridwin.config(text="No Growtopia window under the grid. The map will use fixed screen positions.",
                                    fg=THEME["WARNING"])

    def _on_tile_scale(self, value):
        if self.overlay is not None and abs(float(value) - self.overlay.tile) > 0.01:
            self.overlay.set_tile(value)

    def _nudge(self, dx, dy):
        if self.page == "grid" and self.overlay is not None:
            self.overlay.nudge(dx, dy)

    def _on_flags(self):
        ov = self.overlay
        if ov is None:
            return
        cx, cy = ov.center()                                   # keep the grid where it is while it turns
        ov.vertical, ov.reverse, ov.lanes = self.dir_var.get() == "down", self.rev_var.get(), self._lanes()
        w, h = ov.size()
        ov.x, ov.y = int(cx - w / 2), int(cy - h / 2)
        ov.apply()

    # ---------- click method ----------
    def _start_click(self):
        self.steps = list(CLICK_STEPS)
        self.step, self.points, self.win_obj, self.win_meta = 0, {}, None, None
        self._start_listener()
        self._show("click")
        self._show_step()

    def _show_step(self):
        key, title = self.steps[self.step]
        self.lbl_step.config(text=f"Step {self.step + 1} of {len(self.steps)}")
        self.lbl_prompt.config(text=f"{title}  ({key})")
        self.bar.config(maximum=len(self.steps), value=self.step)
        self.lbl_warn.config(text="")
        if self.win_meta:
            m = self.win_meta
            self.lbl_window.config(text=f"Game window detected: {m['width']}x{m['height']} at {m['left']}, {m['top']}",
                                   fg=THEME["SUCCESS"])
        elif self.step == 0:
            self.lbl_window.config(text="The game window is detected from your first click.", fg=THEME["MUTED"])

    def _start_listener(self):
        if pynput_mouse is None or self._listener is not None:
            return

        def on_click(x, y, button, pressed):
            if pressed and button == pynput_mouse.Button.left:
                self.q.put(("click", int(x), int(y)))
        try:
            self._listener = pynput_mouse.Listener(on_click=on_click)
            self._listener.daemon = True
            self._listener.start()
        except Exception:
            self._listener = None

    def _countdown(self, n=3):
        if self.page != "click" and n == 3:
            return
        if n > 0:
            self.lbl_warn.config(text=f"Recording in {n}...  keep the cursor on the note.")
            self.after(1000, lambda: self._countdown(n - 1))
        else:
            self.lbl_warn.config(text="")
            x, y = self.winfo_pointerxy()
            self.q.put(("click", int(x), int(y)))

    def _inside_self(self, x, y):
        x0, y0 = self.winfo_rootx(), self.winfo_rooty() - 40
        return x0 <= x < x0 + self.winfo_width() and y0 <= y < y0 + self.winfo_height() + 40

    def _in_window(self, x, y):
        m = self.win_meta
        return m["left"] <= x < m["left"] + m["width"] and m["top"] <= y < m["top"] + m["height"]

    def _on_click(self, x, y):
        if self.page != "click" or self._inside_self(x, y):
            return
        self.points[self.steps[self.step][0]] = (x, y)
        outside = False
        if self.step == 0:
            w = window_at(x, y)
            self.win_obj = w
            self.win_meta = window_meta(w) if w is not None else None
            if w is None:
                self.lbl_window.config(text="No Growtopia window found under that click. The map will use fixed "
                                            "screen positions (keep the window where it is).", fg=THEME["WARNING"])
        elif self.win_meta and not self._in_window(x, y):
            outside = True
        self.step += 1
        if self.step >= len(self.steps):
            self.notes = interpolate_notes(self.points)
            self.lbl_finish.config(text="Done. Press Play test scale to hear and see every note, then save.",
                                   fg=THEME["SUCCESS"])
            self._show("review")
        else:
            self._show_step()
            if outside:
                self.lbl_warn.config(text="The last click was outside the game window. Press Undo if that was a mistake.")

    def _undo(self):
        if self.page != "click" or self.step == 0:
            return
        self.step -= 1
        self.points.pop(self.steps[self.step][0], None)
        if self.step == 0:
            self.win_obj = self.win_meta = None
        self._show_step()

    # ---------- shared ----------
    def _poll(self):
        try:
            while True:
                item = self.q.get_nowait()
                if item[0] == "click":
                    self._on_click(item[1], item[2])
                elif item[0] == "msg":
                    self.lbl_finish.config(text=item[1], fg=THEME["WARNING"])
                    if not self.lbl_finish.winfo_ismapped():
                        self.lbl_finish.pack(fill="x", pady=(0, 8), before=self.f_finish.winfo_children()[1])
                elif item[0] == "test_done" and item[1] is self._test_cancel:
                    self._test_cancel = None
                    if self.overlay is not None and self.page == "grid":
                        self.overlay.show()
        except queue.Empty:
            pass
        except tk.TclError:
            return
        try:
            self.after(30, self._poll)
        except tk.TclError:
            pass

    def _current(self):
        """(notes {name: (x, y)} in screen coordinates, game window object or None)"""
        if self.page == "grid" and self.overlay is not None:
            return self.overlay.positions(), window_at(*self.overlay.center())
        return dict(self.notes), self.win_obj

    def _test_play(self):
        if self._test_cancel is not None:
            return
        notes, win = self._current()
        if not notes:
            return
        cancel = self._test_cancel = threading.Event()
        if self.overlay is not None and self.page == "grid":
            self.overlay.hide()                       # so the clicks reach the game

        def run():
            try:
                if win is not None:
                    focus_window(win)
                    cancel.wait(0.4)
                for name in ALL_NOTES:
                    if cancel.is_set():
                        break
                    if name in notes:
                        do_click(*notes[name])
                        cancel.wait(0.30)
            except Exception as e:
                self.q.put(("msg", "Emergency stop." if is_failsafe(e) else f"Test failed: {e}"))
            finally:
                self.q.put(("test_done", cancel))
        threading.Thread(target=run, daemon=True).start()

    def _stop_test(self):
        cancel = self._test_cancel
        if cancel is not None:
            cancel.set()

    def _save(self):
        notes, win = self._current()
        if len(notes) < len(ALL_NOTES):
            messagebox.showwarning("Not finished", "Some notes are missing. Start over and try again.", parent=self)
            return
        meta = window_meta(win) if win is not None else None
        if self.page == "grid" and meta is None and gw is not None and list_game_windows():
            if not messagebox.askyesno("Grid is not over the game",
                                       "The grid isn't on top of a Growtopia window, so this map would use fixed "
                                       "screen positions. Save it anyway?", parent=self):
                return
        path = self.app.maps_dir() / f"{safe_filename(self.name_var.get(), 'notemap')}.json"
        if path.exists() and not messagebox.askyesno("Replace?", f"{path.name} already exists. Replace it?", parent=self):
            return
        if meta:
            nm = NoteMap({k: (x - meta["left"], y - meta["top"]) for k, (x, y) in notes.items()}, True, meta)
        else:
            nm = NoteMap(notes, False, None)
        try:
            path.write_text(json.dumps(nm.to_json(), indent=2), encoding="utf-8")
        except Exception as e:
            messagebox.showerror("Could not save", str(e), parent=self)
            return
        if self.page == "grid" and self.overlay is not None:
            s = self.app.settings
            s["grid_tile"], s["grid_vertical"] = float(self.overlay.tile), self.overlay.vertical
            s["grid_reverse"], s["grid_lanes"] = self.overlay.reverse, ",".join(self.overlay.lanes)
            s.save()
        self.on_done(self.track_index, nm, path)
        self.close()

    def close(self):
        self._stop_test()
        if self.app.calibrator is self:
            self.app.calibrator = None
        if self.overlay is not None:
            self.overlay.destroy()
            self.overlay = None
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None
        try:
            self.destroy()
        except tk.TclError:
            pass


# ---------------------------
# 12. SONG LIST, MAP LIST AND PLAYER BOXES
# ---------------------------

def shorten(text, n=40):
    text = str(text)
    return text if len(text) <= n else text[: n - 1] + "…"


SORTS = (("Name", "name"), ("Newest", "newest"), ("Oldest", "oldest"), ("Longest", "longest"), ("Shortest", "shortest"))
SORT_KEYS = {
    "name": lambda s: (s.name.lower(), s.count, s.style),
    "newest": lambda s: (-s.mtime, s.name.lower()),
    "oldest": lambda s: (s.mtime, s.name.lower()),
    "longest": lambda s: (-s.duration, s.name.lower()),
    "shortest": lambda s: (s.duration, s.name.lower()),
}

STYLE_TAG = re.compile(r"\s*-\s*(balanced|stacked|one by one)\b", re.IGNORECASE)
STYLE_KEYS = {"balanced": "balanced", "stacked": "stacked", "one by one": "sequential"}
STYLE_NAMES = {"balanced": "Balanced", "stacked": "Stacked", "sequential": "One by one", "": ""}


def style_of(base):
    """The style written in a song's file name ('Name - balanced'), or '' for older songs."""
    m = STYLE_TAG.search(base)
    return STYLE_KEYS[m.group(1).lower()] if m else ""


class SongEntry:
    """One line in the song list: a single song or grouped multi-player parts."""
    kind = "song"

    def __init__(self, base, parts):
        self.base = base                                # file name without _playerN
        display_base = STYLE_TAG.sub("", base).strip()
        self.name = PLAYER_VARIANT_SUFFIX.sub("", display_base).strip() or display_base or base
        self.style = style_of(base)
        self.parts = dict(parts)                        # Includes silent slots for file management.
        variant = PLAYER_VARIANT_SUFFIX.search(display_base)
        self.count = max(max(parts), int(variant[1]) if variant else 1)
        self.path = next(e.path for _, e in sorted(parts.items()) if e.info[0])
        self.duration = max(e.info[1] for e in self.parts.values())
        self.notes = sum(e.info[0] for e in self.parts.values())
        self.mtime = max(e.mtime for e in self.parts.values())

    def details(self):
        who = "1 player" if self.count == 1 else f"{self.count} players"
        bits = [who, STYLE_NAMES[self.style] or "no style", fmt_time(self.duration), f"{self.notes} notes"]
        return ", ".join(bits)

    def files(self, *, include_silent=False):
        return {n: e.path for n, e in self.parts.items() if include_silent or e.info[0]}


def group_songs(entries):
    """Group numbered player files from the same directory into one library entry."""
    groups, singles = {}, []
    for e in entries:
        m = PLAYER_SUFFIX.match(e.path.stem)
        if m:
            key = (str(e.path.parent).lower(), m.group("base").lower())
            g = groups.setdefault(key, {"base": m.group("base"), "parts": {}})
            g["parts"][int(m.group("n"))] = e
        else:
            singles.append(SongEntry(e.path.stem, {1: e}))
    out = singles + [SongEntry(g["base"], g["parts"]) for g in groups.values()
                     if any(e.info[0] for e in g["parts"].values())]
    out.sort(key=lambda s: (s.name.lower(), s.count, s.style))
    return out


def retag_song(entry, style):
    """Rename a song's files so their name carries `style` ('' removes it). Returns the new paths,
    or raises FileExistsError / OSError."""
    base = STYLE_TAG.sub("", entry.base).strip()
    new_base = base + (f" - {STYLE_LABELS[style]}" if style else "")
    moves = []
    for n, path in sorted(entry.files(include_silent=True).items()):
        multi = PLAYER_SUFFIX.match(path.stem) is not None
        target = path.with_name(f"{new_base}_player{n}.json" if multi else f"{new_base}.json")
        if target != path and target.exists():
            raise FileExistsError(target.name)
        moves.append((path, target))
    for src, dst in moves:
        if src != dst:
            src.rename(dst)
    return [dst for _, dst in moves]


class LibraryPanel(tk.Frame):
    """Songs (filter by players and style) and note maps. Double-click loads, right-click chooses the player."""
    PLACEHOLDER = "Search songs"

    def __init__(self, parent, app):
        super().__init__(parent, bg=THEME["CARD"], highlightthickness=1, highlightbackground=THEME["BORDER"])
        self.app = app
        self.songs, self.maps = [], []
        self.items, self.map_items = {}, {}
        self._sig, self._placeholder = None, True
        self.search = tk.StringVar()
        self.filter_var = tk.IntVar(value=int(app.settings["filter"]))
        self.style_var = tk.StringVar(value=app.settings["style_filter"])
        self.favorites_only = tk.BooleanVar(value=bool(app.settings["favorites_only"]))
        self.map_favorites_only = tk.BooleanVar(value=app.settings["map_favorites_only"])

        self.columnconfigure(0, weight=1)
        for list_row in (3, 6):
            self.rowconfigure(list_row, weight=1, uniform="library_lists")
        head = self._heading(0, "Songs")
        self.favorite_filter = self._favorite_filter(head, "songs", self.favorites_only, "favorites_only", self._fill)
        player_filter = Segmented(head, (("All", 0), ("1P", 1), ("2P", 2), ("3P", 3), ("4P", 4)),
                                  self.filter_var, self._on_filter, padx=8)
        player_filter.pack(side="right")
        Tooltip(player_filter, ("Player count", "Show all songs or only songs for the selected number of players."))
        row = tk.Frame(self, bg=THEME["CARD"])
        row.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 6))
        self.style_filter = Segmented(row, (("Any style", ""), ("Balanced", "balanced"), ("Stacked", "stacked"), ("One by one", "sequential")),
                                      self.style_var, self._on_filter, padx=6)
        self.style_filter.pack(side="left")
        Tooltip(self.style_filter, ("Song style", "Filter songs by how their notes are split across players."))
        srow = tk.Frame(self, bg=THEME["CARD"])
        srow.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))
        self.sort_var = tk.StringVar(value=app.settings["sort"] if app.settings["sort"] in SORT_KEYS else "name")
        self.sort_label = tk.StringVar(value=next(l for l, k in SORTS if k == self.sort_var.get()))
        box = ttk.Combobox(srow, textvariable=self.sort_label, state="readonly", width=8, values=[l for l, _ in SORTS], font=FONT)
        box.pack(side="right", padx=(6, 0))
        box.bind("<<ComboboxSelected>>", self._on_sort)
        Tooltip(box, ("Sort songs", "Choose whether to sort the list by name, date, or duration."))
        self.entry = make_entry(srow, self.search, 10)
        Tooltip(self.entry, ("Search songs", "Type part of a song name to filter the list."))
        self.entry.pack(side="left", fill="x", expand=True, ipady=3)
        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)
        self.entry.bind("<Down>", lambda e: self._focus_list())
        self.entry.bind("<Escape>", lambda e: (self.search.set("") if not self._placeholder else None, self._focus_list()))
        self._focus_out(None)

        self.tree = self._tree(3, "len", "Length")
        self.search.trace_add("write", lambda *a: self._fill())
        self.tree.bind("<Double-1>", lambda e: self._on_double(self.tree, e, self.items, self.app.open_entry))
        self.tree.bind("<Return>", lambda e: self._activate(self.tree, None, self.items, self.app.open_entry))
        self.tree.bind("<Button-3>", self._popup_song)
        self.song_tip = TreeTooltip(self.tree, lambda iid: (self.items[iid].name, self.items[iid].details()) if iid in self.items else "")
        self.lbl_empty = tk.Label(self, text="", bg=THEME["CARD"], fg=THEME["MUTED"], font=FONT_SMALL, anchor="w",
                                  justify="left", wraplength=270)
        self.lbl_empty.grid(row=4, column=0, sticky="ew", padx=12, pady=(4, 0))
        self.lbl_empty.grid_remove()

        head = self._heading(5, "Note maps")
        self.map_favorite_filter = self._favorite_filter(
            head, "note maps", self.map_favorites_only, "map_favorites_only", self._fill_maps)
        new_map_btn = make_button(head, "New map", app.open_calibrator, "secondary", font=FONT_SMALL)
        new_map_btn.pack(side="right")
        Tooltip(new_map_btn, ("New map", "Create and save a note map for the Growtopia window."))
        self.map_tree = self._tree(6, "type", "Coordinates")
        self.map_tree.bind("<Double-1>", lambda e: self._on_double(self.map_tree, e, self.map_items, self.app.load_map_entry))
        self.map_tree.bind("<Return>", lambda e: self._activate(self.map_tree, None, self.map_items, self.app.load_map_entry))
        self.map_tree.bind("<Button-3>", self._popup_map)
        self.map_tip = TreeTooltip(self.map_tree, lambda iid: (self.map_items[iid].name, "Follows the game window" if self.map_items[iid].info
                                                               else "Fixed screen position (old style)") if iid in self.map_items else "")

        row = tk.Frame(self, bg=THEME["CARD"])
        row.grid(row=7, column=0, sticky="ew", padx=12, pady=(10, 12))
        import_btn = make_button(row, "Import MIDI", app.import_midi, "primary")
        import_btn.pack(side="left", fill="x", expand=True)
        Tooltip(import_btn, ("Import MIDI", "Choose a MIDI file, select a player count and style, then create the selected versions."))
        latest = make_button(row, "Latest", app.import_latest_midi, "secondary", font=FONT_SMALL, padx=10)
        latest.pack(side="left", padx=(6, 0), fill="y")
        Tooltip(latest, ("Latest download", "Import the newest MIDI file in your Downloads folder."))
        self.menu = tk.Menu(self, tearoff=0, bg=THEME["PANEL"], fg=THEME["TEXT"], activebackground=THEME["ACCENT"],
                            activeforeground="#ffffff", font=FONT, bd=0)

    def _heading(self, row, title):
        head = tk.Frame(self, bg=THEME["CARD"])
        head.grid(row=row, column=0, sticky="nsew", padx=12, pady=(10, 6))
        self.rowconfigure(row, uniform="library_headers")
        tk.Label(head, text=title, bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT_BOLD).pack(side="left")
        return head

    def _tree(self, row, detail_column, detail_title):
        wrap = tk.Frame(self, bg=THEME["CARD"], highlightthickness=1,
                        highlightbackground=THEME["BORDER"])
        wrap.grid(row=row, column=0, sticky="nsew", padx=12)
        wrap.columnconfigure(0, weight=1)
        wrap.rowconfigure(0, weight=1)
        tree = ttk.Treeview(wrap, columns=("name", detail_column), show="headings",
                            selectmode="browse", height=4, style="Lib.Treeview")
        tree.heading("name", text="Name", anchor="w")
        tree.column("name", width=150, minwidth=40, anchor="w")
        tree.heading(detail_column, text=detail_title, anchor="w")
        tree.column(detail_column, width=92, minwidth=40, anchor="w", stretch=False)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns", padx=(4, 2), pady=2)
        return tree

    # ---- search box ----
    def _focus_in(self, _e):
        if self._placeholder:
            self._placeholder = False
            self.entry.delete(0, "end")
            self.entry.config(fg=THEME["TEXT"])

    def _focus_out(self, _e):
        if not self.entry.get():
            self._placeholder = True
            self.entry.insert(0, self.PLACEHOLDER)
            self.entry.config(fg=THEME["MUTED"])

    def focus_search(self):
        self.entry.focus_set()
        self.entry.select_range(0, "end")

    def _focus_list(self):
        kids = self.tree.get_children()
        if kids:
            if not self.tree.selection():
                self.tree.selection_set(kids[0])
            self.tree.focus(self.tree.selection()[0])
        self.tree.focus_set()
        return "break"

    # ---- data ----
    def _on_sort(self, _e=None):
        self.sort_var.set(dict(SORTS)[self.sort_label.get()])
        self.app.settings["sort"] = self.sort_var.get()
        self.app.settings.save()
        self.tree.focus_set()
        self._fill()

    def _favorite_filter(self, head, label, variable, setting, refresh):
        def toggle():
            self.app.settings[setting] = variable.get()
            self.app.settings.save()
            refresh()

        button = tk.Checkbutton(head, text="★", variable=variable, command=toggle,
                                bg=THEME["CARD"], fg=THEME["TEXT"], selectcolor=THEME["PANEL"],
                                activebackground=THEME["CARD"], activeforeground=THEME["TEXT"],
                                font=FONT_BOLD, highlightthickness=0, cursor="hand2")
        button.pack(side="right", padx=(6, 0))
        Tooltip(button, ("Favorites only", f"Show only favorite {label}. Right-click an item to mark it as a favorite."))
        return button

    def _on_filter(self):
        self.app.settings["filter"] = int(self.filter_var.get())
        self.app.settings["style_filter"] = self.style_var.get()
        self.app.settings.save()
        self._fill()

    def refresh(self):
        roots = [self.app.library_dir]
        examples = APP_DIR / "examples"
        if examples.is_dir() and examples.resolve() != Path(self.app.library_dir).resolve():
            roots.append(examples)
        songs, self.maps = scan_library(roots)
        self.songs = group_songs(songs)
        self._fill(force=True)
        self._fill_maps()
        self.app.on_library_scanned(self.maps)

    def _fill(self, force=False):
        q = "" if self._placeholder else self.search.get().strip().lower()
        want, style, order = int(self.filter_var.get()), self.style_var.get(), self.sort_var.get()
        fav_only = self.favorites_only.get()
        sig = (q, want, style, order, fav_only, id(self.songs))
        if sig == self._sig and not force:                 # nothing changed: keep rows and selection as they are
            return
        self._sig = sig
        sel = self.tree.selection()
        keep = self.items.get(sel[0]) if sel else None
        self.items = {}
        self.tree.delete(*self.tree.get_children())
        shown = [(n, s) for n, s in enumerate(self.songs)
                 if not ((q and q not in s.name.lower()) or (want and s.count != want) or (style and s.style != style) or (fav_only and not self._is_favorite(s)))]
        shown.sort(key=lambda ns: SORT_KEYS[order](ns[1]))
        duplicate_index = {}
        for n, s in shown:
            key = (s.name.casefold(), s.count, s.style)
            duplicate_index[key] = duplicate_index.get(key, 0) + 1
            occurrence = duplicate_index[key]
            display_name = s.name if occurrence == 1 else f"{s.name} ({occurrence})"
            iid = f"s{n}"
            self.items[iid] = s
            self.tree.insert("", "end", iid=iid, values=(("★ " if self._is_favorite(s) else "") + display_name, fmt_time(s.duration)))
            if s is keep:
                self.tree.selection_set(iid)
        if self.items:
            self.lbl_empty.grid_remove()
        else:
            message = "Nothing matches." if self.songs else "No songs yet. Import a MIDI file to get started."
            self.lbl_empty.config(text=message)
            self.lbl_empty.grid()

    def _fill_maps(self):
        selection = self.map_tree.selection()
        selected = self.map_items.get(selection[0]) if selection else None
        self.map_items = {}
        self.map_tree.delete(*self.map_tree.get_children())
        for n, e in enumerate(self.maps):
            if self.map_favorites_only.get() and not self._is_favorite(e):
                continue
            iid = f"m{n}"
            self.map_items[iid] = e
            self.map_tree.insert("", "end", iid=iid, values=(("★ " if self._is_favorite(e) else "") + e.name, "Window" if e.info else "Screen"))
            if selected and selected.path == e.path:
                self.map_tree.selection_set(iid)
                self.map_tree.see(iid)

    # ---- mouse and keys ----
    def _entry_at(self, tree, items, event=None):
        iid = tree.identify_row(event.y) if event is not None else ""
        if iid:
            tree.selection_set(iid)
        else:
            sel = tree.selection()
            iid = sel[0] if sel else ""
        return items.get(iid)

    def _on_double(self, tree, event, items, action):
        if tree.identify_region(event.x, event.y) == "cell":
            self._activate(tree, event, items, action)

    def _activate(self, tree, event, items, action):
        entry = self._entry_at(tree, items, event)
        if entry:
            action(entry)

    def _favorite_key(self, entry):
        return str(entry.path.resolve()).casefold()

    def _is_favorite(self, entry):
        return self._favorite_key(entry) in {str(p).casefold() for p in self.app.settings["favorites"]}

    def _toggle_favorite(self, entry):
        key = self._favorite_key(entry)
        favorites = {str(p).casefold(): str(p) for p in self.app.settings["favorites"]}
        if key in favorites:
            del favorites[key]
        else:
            favorites[key] = str(entry.path.resolve())
        self.app.settings["favorites"] = sorted(favorites.values(), key=str.casefold)
        self.app.settings.save()
        if entry.kind == "map":
            self._fill_maps()
        else:
            self._fill(force=True)

    def _popup_song(self, event):
        entry = self._entry_at(self.tree, self.items, event)
        if not entry:
            return
        m = self.menu
        m.delete(0, "end")
        m.add_command(label="Play next", command=lambda: self.app.queue_song(entry, next_up=True))
        m.add_command(label="Add to queue", command=lambda: self.app.queue_song(entry))
        m.add_separator()
        for i in range(4):
            m.add_command(label=f"Load into Player {i + 1}", command=lambda i=i: self.app.open_entry(entry, i))
        m.add_command(label=("★ Remove favorite" if self._is_favorite(entry) else "☆ Add to favorites"), command=lambda: self._toggle_favorite(entry))
        m.add_separator()
        sub = tk.Menu(m, tearoff=0, bg=THEME["PANEL"], fg=THEME["TEXT"], activebackground=THEME["ACCENT"],
                      activeforeground="#ffffff", font=FONT, bd=0)
        for key in ("balanced", "stacked", "sequential"):
            sub.add_command(label=STYLE_NAMES[key], command=lambda k=key: self.app.mark_song_style(entry, k))
        sub.add_command(label="No style", command=lambda: self.app.mark_song_style(entry, ""))
        m.add_cascade(label="Mark as", menu=sub)
        m.add_command(label="Show in folder", command=lambda: open_in_explorer(entry.path))
        if self.app.allow_song_delete_var.get():
            m.add_separator()
            m.add_command(label="Delete song…", command=lambda: self.app.delete_song(entry))
        m.tk_popup(event.x_root, event.y_root)

    def _popup_map(self, event):
        entry = self._entry_at(self.map_tree, self.map_items, event)
        if not entry:
            return
        m = self.menu
        m.delete(0, "end")
        m.add_command(label=("★ Remove favorite" if self._is_favorite(entry) else "☆ Add to favorites"), command=lambda: self._toggle_favorite(entry))
        m.add_separator()
        m.add_command(label="Use for all players", command=lambda: self.app.load_map_entry(entry))
        for i in range(4):
            m.add_command(label=f"Load into Player {i + 1}", command=lambda i=i: self.app.load_map_entry(entry, i))
        m.add_separator()
        m.add_command(label="Show in folder", command=lambda: open_in_explorer(entry.path))
        m.tk_popup(event.x_root, event.y_root)


def short_window_text(info):
    """Short text for a player box ('Window found', ...). The long version is shown when playing starts."""
    text = info.get("text", "")
    if not text:
        return ""
    if info.get("level") == "ok":
        return "Window found"
    low = text.lower()
    if "not found" in low or "unavailable" in low:
        return "Window not found"
    if "minimized" in low:
        return "Window minimized"
    if "map was made at" in low:
        return "Window size differs"
    return "Check the window"


class PlayerBox(tk.Frame):
    """A tall box for one player: song, map, window and progress."""

    def __init__(self, parent, app, track):
        super().__init__(parent, bg=THEME["CARD"], highlightthickness=1, highlightbackground=THEME["BORDER"])
        self.app, self.track = app, track
        self.color = PLAYER_COLORS[track.index]
        self._last = None
        tk.Frame(self, bg=self.color, height=4).pack(fill="x")
        body = tk.Frame(self, bg=THEME["CARD"]); body.pack(fill="both", expand=True, padx=12, pady=(6, 8))
        r = tk.Frame(body, bg=THEME["CARD"]); r.pack(fill="x")
        tk.Label(r, text=track.label, bg=THEME["CARD"], fg=self.color, font=FONT_BOLD).pack(side="left")
        self.lbl_count = tk.Label(r, text="", bg=THEME["CARD"], fg=THEME["MUTED"], font=("Consolas", 9))
        self.lbl_count.pack(side="right")
        self.lbl_song = tk.Label(body, text="", anchor="nw", justify="left", wraplength=150, height=2, bg=THEME["CARD"],
                                 fg=THEME["TEXT"], font=("Segoe UI", 10, "bold"))
        self.lbl_song.pack(fill="x", pady=(2, 0))
        self.lbl_meta = tk.Label(body, text="", anchor="w", bg=THEME["CARD"], fg=THEME["MUTED"], font=FONT_SMALL)
        self.lbl_meta.pack(fill="x")
        self.lbl_map = tk.Label(body, text="", anchor="w", wraplength=150,
                                bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT)
        self.lbl_map.pack(fill="x", pady=(4, 0))
        self.lbl_window = tk.Label(body, text="", anchor="w", wraplength=150,
                                   bg=THEME["CARD"], fg=THEME["MUTED"], font=FONT_SMALL)
        self.lbl_window.pack(fill="x", pady=(2, 0))
        self._window_text = ""
        Tooltip(self.lbl_song, lambda: (self.track.song_name, f"{len(self.track.song.events)} notes, {fmt_time(self.track.song.duration)}")
                if self.track.song else "")
        Tooltip(self.lbl_map, lambda: (self.track.map_name, str(self.track.map_path or "")) if self.track.notemap else "")
        Tooltip(self.lbl_window, lambda: self._window_text)
        self.refresh()

    def refresh(self):
        tr = self.track
        if tr.song:
            self.lbl_song.config(text=shorten(tr.song_name, 34), fg=THEME["TEXT"])
            self.lbl_meta.config(text=f"{len(tr.song.events)} notes, {fmt_time(tr.song.duration)}")
        else:
            self.lbl_song.config(text="No song", fg=THEME["MUTED"])
            self.lbl_meta.config(text="")
        if tr.notemap:
            self.lbl_map.config(text="Map: " + shorten(tr.map_name, 20), fg=THEME["TEXT"])
        else:
            self.lbl_map.config(text="Map: none", fg=THEME["MUTED"])
        self._last = None
        self.tick(self.app.engine.pos, force=True)

    def set_window_status(self, info):
        level = info.get("level", "info") if info else "info"
        color = {"ok": THEME["SUCCESS"], "warn": THEME["WARNING"]}.get(level, THEME["MUTED"])
        self.lbl_window.config(text=short_window_text(info or {}), fg=color)
        self._window_text = (info or {}).get("text", "")

    def tick(self, pos, force=False):
        tr = self.track
        key = (tr.played, id(tr.song))
        if key == self._last and not force:
            return
        self._last = key
        total = len(tr.song.events) if tr.song else 0
        self.lbl_count.config(text=f"{tr.played}/{total}" if total else "")
class MidiImportDialog(tk.Toplevel):
    """Choose a player count to open; Menu controls which player counts are generated."""
    DESC = {
        "balanced": ("Chords stay together and fast runs are shared between players.",
                     "Keeps the timing. Notes that cannot be clicked in time are left out."),
        "stacked": ("One voice per player: top, middle, bottom.",
                    "Every note, pushed apart so none is skipped. Dense songs can slow down."),
        "sequential": ("Chord notes are played one after another, passed between players.", ""),
    }

    def __init__(self, app, path):
        super().__init__(app.root)
        self.app, self.path = app, Path(path)
        s = app.settings
        self.title("Import MIDI")
        self.configure(bg=THEME["CARD"])
        self.resizable(False, False)
        self.transient(app.root)
        self.grab_set()
        saved_counts = s["midi_generate_players"]
        saved_open_count = int(s["midi_players"])
        self.players = tk.IntVar(value=saved_open_count if saved_open_count in saved_counts else saved_counts[0])
        self.style = tk.StringVar(value=s["midi_style"] if s["midi_style"] in MIDI_STYLES else "balanced")
        self.gap_single, self.gap_multi = f"{s['midi_gap_single']:.2f}", f"{s['midi_gap_multi']:.2f}"
        self.gap = tk.StringVar()
        self.shift = tk.StringVar(value=str(int(s["midi_shift_ms"])))
        self.stretch = tk.StringVar(value=f"{s['midi_stretch']:.1f}")
        self.speed = tk.StringVar(value=f"{s['midi_speed']:.2f}")
        self.drums = tk.BooleanVar(value=bool(s["midi_drums"]))
        self._shown_players = None

        tk.Label(self, text=self.path.name, bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT_LARGE,
                 wraplength=400, justify="left").pack(anchor="w", padx=18, pady=(16, 2))
        tk.Label(self, text="Notes are moved up or down by octaves to fit the keytar.", bg=THEME["CARD"],
                 fg=THEME["MUTED"], font=FONT_SMALL).pack(anchor="w", padx=18)

        row = tk.Frame(self, bg=THEME["CARD"]); row.pack(fill="x", padx=18, pady=(14, 0))
        tk.Label(row, text="Open after import", bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT_BOLD, width=16, anchor="w").pack(side="left")
        Tooltip(row, ("Menu > MIDI import > Player versions to save",
                       "Select which versions to create. The Open after import count must also be selected."))
        Segmented(row, (("1", 1), ("2", 2), ("3", 3), ("4", 4)), self.players, self._players_changed, padx=14,
                  font=FONT).pack(side="left")

        tk.Label(self, text="Style", bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT_BOLD).pack(anchor="w", padx=18, pady=(14, 2))
        self.style_rows = {}
        for key, title in (("balanced", "Balanced"), ("stacked", "Stacked"), ("sequential", "One by one")):
            box = tk.Frame(self, bg=THEME["CARD"]); box.pack(fill="x", padx=18, pady=1)
            rb = tk.Radiobutton(box, text=title, value=key, variable=self.style, bg=THEME["CARD"], fg=THEME["TEXT"],
                                selectcolor=THEME["PANEL"], activebackground=THEME["CARD"], activeforeground=THEME["TEXT"],
                                disabledforeground="#4d4559", font=FONT_BOLD, anchor="w", highlightthickness=0)
            rb.pack(anchor="w")
            lbl = tk.Label(box, text="", bg=THEME["CARD"], fg=THEME["MUTED"], font=FONT_SMALL, justify="left",
                           wraplength=390, anchor="w")
            lbl.pack(anchor="w", padx=(22, 0))
            detail = " ".join(part for part in self.DESC[key] if part)
            Tooltip(rb, (title, detail))
            Tooltip(lbl, (title, detail))
            self.style_rows[key] = (rb, lbl)

        self.more_open = False
        self.btn_more = make_button(self, "More options  ▾", self._toggle_more, "ghost", font=FONT_SMALL)
        self.btn_more.pack(anchor="w", padx=14, pady=(10, 0))
        Tooltip(self.btn_more, ("More options", "Change note spacing, timing tolerance, import speed, and drum-track handling. Leave these at their defaults unless the MIDI needs adjustment."))
        self.more = tk.Frame(self, bg=THEME["CARD"])
        more_fields = (
            ("Smallest gap between one player's notes (seconds)", self.gap,
             "Minimum delay between notes assigned to one player; a larger gap reduces missed clicks."),
            ("Allow a note to start late by up to (ms), Balanced only", self.shift,
             "Lets the Balanced style move a note slightly later to keep dense chords playable."),
            ("Slow very fast parts down by up to (seconds), 0 = leave notes out", self.stretch,
             "Adds time to extremely fast passages instead of dropping notes."),
            ("Import speed (1.00 = original)", self.speed,
             "Scales all imported note timings; 1.00 keeps the MIDI's original tempo."),
        )
        for r_, (label, var, detail) in enumerate(more_fields):
            label_widget = tk.Label(self.more, text=label, bg=THEME["CARD"], fg=THEME["TEXT"], font=FONT_SMALL,
                                    anchor="w")
            label_widget.grid(row=r_, column=0, sticky="w", pady=3)
            Tooltip(label_widget, (label, detail))
            entry = make_entry(self.more, var, 7)
            entry.grid(row=r_, column=1, padx=(10, 0), pady=3)
            Tooltip(entry, (label, detail))
        self.ignore_drums = tk.Checkbutton(
            self.more, text="Ignore drum tracks", variable=self.drums, bg=THEME["CARD"], fg=THEME["TEXT"],
            selectcolor=THEME["PANEL"], activebackground=THEME["CARD"], activeforeground=THEME["TEXT"],
            font=FONT_SMALL, highlightthickness=0
        )
        self.ignore_drums.grid(row=4, column=0, sticky="w", pady=3)
        Tooltip(self.ignore_drums, ("Ignore drum tracks", "Skip MIDI percussion tracks during conversion."))

        row = tk.Frame(self, bg=THEME["CARD"]); row.pack(fill="x", padx=18, pady=(12, 16), side="bottom")
        make_button(row, "Import", self._go, "primary").pack(side="left")
        make_button(row, "Cancel", self.destroy, "ghost").pack(side="left", padx=8)
        self.bind("<Return>", lambda e: self._go())
        self.bind("<Escape>", lambda e: self.destroy())
        self._players_changed()
        self.update_idletasks()
        r = app.root
        self.geometry(f"+{r.winfo_rootx() + 90}+{r.winfo_rooty() + 70}")
        set_dark_titlebar(self)

    def _toggle_more(self):
        self.more_open = not self.more_open
        if self.more_open:
            self.more.pack(anchor="w", padx=18, before=self.btn_more.master.winfo_children()[-1])
            self.btn_more.config(text="More options  ▴")
        else:
            self.more.pack_forget()
            self.btn_more.config(text="More options  ▾")
        self.update_idletasks()

    def _players_changed(self):
        n = int(self.players.get())
        if self._shown_players is not None:                      # remember the gap typed for the previous count
            if self._shown_players == 1:
                self.gap_single = self.gap.get()
            else:
                self.gap_multi = self.gap.get()
        self._shown_players = n
        self.gap.set(self.gap_single if n == 1 else self.gap_multi)
        for key, (rb, lbl) in self.style_rows.items():
            first, single = self.DESC[key]
            lbl.config(text=single if (n == 1 and single) else first)
            rb.config(state="normal")

    def _go(self):
        s, n = self.app.settings, int(self.players.get())
        try:
            self._players_changed()                              # store the gap currently shown
            gap_single = clamp(float(self.gap_single.replace(",", ".")), 0.02, 2.0)
            gap_multi = clamp(float(self.gap_multi.replace(",", ".")), 0.02, 2.0)
            shift = int(clamp(float(self.shift.get().replace(",", ".")), 0, 200))
            stretch = clamp(float(self.stretch.get().replace(",", ".")), 0.0, 5.0)
            speed = clamp(float(self.speed.get().replace(",", ".")), 0.25, 4.0)
        except ValueError:
            messagebox.showwarning("Check the numbers", "Enter numbers such as 0.10, 45, 1.5 or 1.25 under More options.", parent=self)
            return
        style = self.style.get()
        s["midi_players"], s["midi_style"] = n, style
        s["midi_gap_single"], s["midi_gap_multi"] = float(gap_single), float(gap_multi)
        s["midi_shift_ms"], s["midi_speed"], s["midi_drums"] = shift, float(speed), bool(self.drums.get())
        s["midi_stretch"] = float(stretch)
        s.save()
        try:
            songs, stem = self.app.songs_dir(), safe_filename(self.path.stem, "song")
            variants = {}
            backups = {}
            counts_to_generate = tuple(self.app.settings["midi_generate_players"])
            if n not in counts_to_generate:
                messagebox.showwarning(
                    "Choose a version to open",
                    f"{n}P is not selected under Menu > MIDI import > Versions to save. "
                    "Choose a selected count under Open after import, or enable that version in the Menu.",
                    parent=self,
                )
                return
            try:
                for count in counts_to_generate:
                    res = convert_midi(self.path, count, style, gap_single if count == 1 else gap_multi,
                                       self.drums.get(), 1.0 / speed, shift / 1000.0, stretch)
                    base = f"{stem} [{count}P] - {STYLE_LABELS[style]}"
                    files = variant_paths(
                        songs, base, res.parts, replace_same_name=self.app.replace_same_name_var.get()
                    )
                    variants[count] = (files, res)
                # Preserve prior files until every generated file has been written.
                for files, res in variants.values():
                    for f, part in zip(files, res.parts):
                        backups[f] = f.read_bytes() if f.exists() else None
                        f.write_text(json.dumps(part, indent=2), encoding="utf-8")
            except Exception:
                for f, old_data in backups.items():
                    try:
                        if old_data is None:
                            f.unlink(missing_ok=True)
                        else:
                            f.write_bytes(old_data)
                    except OSError:
                        pass
                raise
            files, res = variants[n]
        except Exception as e:
            messagebox.showerror("Could not import", str(e), parent=self)
            return
        self.destroy()
        self.app.finish_import(files, res, generated_counts=counts_to_generate)


class App:
    def __init__(self, root, settings=None):
        self.root = root
        root.title(APP_NAME)
        self.settings = settings or Settings()
        if not apply_theme_preset(self.settings["theme_preset"]):
            apply_custom_palette(self.settings["custom_palette"])
            apply_accent(self.settings["accent"])
        self.settings["piano_skin"] = apply_piano_skin(self.settings["piano_skin"])
        self.settings["player_palette"] = apply_player_palette(
            self.settings["player_palette"], self.settings["theme_preset"])
        root.configure(bg=THEME["BG"])
        root.minsize(520, 400)
        root.resizable(True, True)

        self.library_dir = Path(self.settings["library_dir"] or default_library_dir())
        try:
            self.library_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

        self.engine = Engine()
        self.tracks = [Track(i) for i in range(4)]
        self.song_queue = []
        self._queue_window = None
        self._queue_listbox = None
        self._queue_after = None
        self._closing = False
        self.cmd_q = queue.Queue()
        self.players = tk.IntVar(value=int(self.settings["players"]))
        self.loop_var = tk.BooleanVar(value=bool(self.settings["loop"]))
        self.topmost_var = tk.BooleanVar(value=bool(self.settings["topmost"]))
        self.hotkeys_var = tk.BooleanVar(value=bool(self.settings["hotkeys"]))
        self.fixsize_var = tk.BooleanVar(value=bool(self.settings["fix_size"]))
        self.show_library_var = tk.BooleanVar(value=bool(self.settings["show_library"]))
        self.show_player_boxes_var = tk.BooleanVar(value=bool(self.settings["show_player_boxes"]))
        self.allow_song_delete_var = tk.BooleanVar(value=bool(self.settings["allow_song_delete"]))
        self.replace_same_name_var = tk.BooleanVar(value=bool(self.settings["replace_same_name"]))
        self.midi_generate_vars = {
            count: tk.BooleanVar(value=count in self.settings["midi_generate_players"])
            for count in (1, 2, 3, 4)
        }
        self.hotkeys_on = self.hotkeys_var.get()
        self.calibrator = None
        self.maps = []
        self._width, self._height, self._pos = 1100, 0, ""
        self._seeking = False
        self._last_state = Engine.IDLE
        self._last_window_check = 0.0
        self._next_layout_check = 0.0
        self._last_piano = None
        self.tempo = snap_tempo(float(self.settings["tempo"]))
        self.engine.tempo = self.tempo
        self.engine.loop = self.loop_var.get()
        self.engine.fix_size = self.fixsize_var.get()

        self._rebuilding = False
        self._toggles = []
        self._last_status = ("", "info")
        self._rainbow_next = 0.0
        self._scene_next = 0.0
        self.scene_icons = {name: scene_icon(root, name) for name in SCENES}
        self.scene_tracks = {}
        self.piano_skin_var = tk.StringVar(value=self.settings["piano_skin"])
        self.player_palette_var = tk.StringVar(value=self.settings["player_palette"])
        self.hotkeys_var.trace_add("write", lambda *a: self._refresh_toggles())
        self._setup_style()
        self._build_ui()
        self.set_players(self.players.get(), save=False)
        self._apply_geometry()
        self.fit_height(initial=True)
        root.bind("<Configure>", self._on_root_configure)
        self.set_tempo(self.tempo)
        self.root.attributes("-topmost", self.topmost_var.get())
        self.refresh_library()
        self.restore_session()
        self.setup_hotkeys()
        self._bind_keys()
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        root.after(80, lambda: set_dark_titlebar(root))
        self._tick_id = root.after(33, self._tick)

    # ---------- paths ----------
    def maps_dir(self):
        d = self.library_dir / "maps"
        d.mkdir(parents=True, exist_ok=True)
        return d

    def songs_dir(self):
        d = self.library_dir / "songs"
        d.mkdir(parents=True, exist_ok=True)
        return d

    # ---------- style ----------
    def _setup_style(self):
        st = ttk.Style(self.root)
        preset = self.settings["theme_preset"]
        self.scene = preset if preset in SCENES else None
        try:
            st.theme_use("clam")
        except Exception:
            pass
        T = THEME
        st.configure("Lib.Treeview", background=T["PANEL"], fieldbackground=T["PANEL"], foreground=T["TEXT"],
                     borderwidth=0, rowheight=24, font=FONT)
        st.layout("Lib.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        st.configure("Lib.Treeview.Heading", background=T["PANEL_DARK"], foreground=T["MUTED"], relief="flat",
                     font=FONT_SMALL, borderwidth=0)
        st.map("Lib.Treeview", background=[("selected", T["ACCENT_SOFT"])],
               foreground=[("selected", contrast_text(T["ACCENT_SOFT"]))])
        st.map("Lib.Treeview.Heading", background=[("active", T["PANEL_DARK"])])
        st.configure("Vertical.TScrollbar", background=T["BORDER"], troughcolor=T["PANEL_DARK"], bordercolor=T["PANEL_DARK"],
                     arrowcolor=T["MUTED"], lightcolor=T["BORDER"], darkcolor=T["BORDER"], gripcount=0, arrowsize=12)
        st.map("Vertical.TScrollbar", background=[("active", T["ACCENT_SOFT"]), ("disabled", T["PANEL_DARK"])],
               lightcolor=[("active", T["ACCENT_SOFT"])], darkcolor=[("active", T["ACCENT_SOFT"])])
        self._style_seek_slider(st)
        self.seek_style = "Horizontal.TScale"
        if self.scene:
            self.seek_style = f"{self.scene}.Horizontal.TScale"
            handle = f"{self.scene}.Horizontal.Scale.slider"
            trough = f"{self.scene}.Horizontal.Scale.trough"
            if handle not in st.element_names():
                normal = scene_track(self.root, self.scene)
                hover = scene_track(self.root, self.scene, hovered=True)
                self.scene_tracks[self.scene] = (normal, hover)
                st.element_create(trough, "image", normal, ("pressed", hover), ("user1", hover), sticky="ew")
                st.element_create(handle, "image", self.scene_icons[self.scene])
            st.layout(self.seek_style, [
                (trough, {"sticky": "nswe", "children": [
                    (handle, {"side": "left", "sticky": ""})
                ]})
            ])
        st.configure("Neon.Horizontal.TProgressbar", troughcolor=T["PANEL_DARK"], background=T["ACCENT"],
                     bordercolor=T["PANEL_DARK"], lightcolor=T["ACCENT"], darkcolor=T["ACCENT"])
        st.configure("TCombobox", fieldbackground=T["PANEL"], background=T["PANEL"], foreground=T["TEXT"],
                     arrowcolor=T["TEXT"], bordercolor=T["BORDER"], lightcolor=T["BORDER"], darkcolor=T["BORDER"],
                     selectbackground=T["PANEL"], selectforeground=T["TEXT"])
        st.map("TCombobox", fieldbackground=[("readonly", T["PANEL"])], foreground=[("readonly", T["TEXT"])],
               bordercolor=[("focus", T["ACCENT"])], lightcolor=[("focus", T["ACCENT"])], darkcolor=[("focus", T["ACCENT"])])
        self.root.option_add("*TCombobox*Listbox.background", T["PANEL"])
        self.root.option_add("*TCombobox*Listbox.foreground", T["TEXT"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", T["ACCENT"])

    @staticmethod
    def _style_seek_slider(style):
        accent = THEME["ACCENT"]
        style.configure("Horizontal.TScale", troughcolor=THEME["PANEL_DARK"], background=accent,
                        bordercolor=THEME["BORDER"], lightcolor=accent, darkcolor=THEME["ACCENT_SOFT"], gripcount=0)
        states = [("disabled", THEME["BORDER"]), ("pressed", _shade(accent, 0.62)),
                  ("user1", _shade(accent, 0.78))]
        style.map("Horizontal.TScale", background=states, lightcolor=states, darkcolor=states)

    def _apply_geometry(self):
        m = re.fullmatch(r"(\d+)x(\d+)((?:\+-?\d+|-\d+){2})?", self.settings["geometry"] or "")
        if m and int(m.group(1)) >= 520:
            width, height = int(m.group(1)), int(m.group(2))
            if width < self.root.winfo_screenwidth() - 8 or height < self.root.winfo_screenheight() - 60:
                self._width, self._height, self._pos = width, height, m.group(3) or ""
            else:
                self._width, self._height, self._pos = 1100, 0, ""

    def _on_root_configure(self, e):
        if e.widget is not self.root or e.width <= 300 or e.height <= 200:
            return
        try:
            if self.root.state() != "normal":
                return
            screen_w, screen_h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            if e.width >= screen_w - 8 and e.height >= screen_h - 60:
                return
        except tk.TclError:
            return
        self._width, self._height = e.width, e.height

    def fit_height(self, initial=False):
        """Ensure content fits without resetting a user's current window size."""
        try:
            self.root.update_idletasks()
            rh = self.root.winfo_reqheight()
            if initial:
                self._width = min(self._width, max(520, self.root.winfo_screenwidth() - 32))
                target_h = max(self._height, rh)
                self.root.minsize(520, rh)
                self.root.geometry(f"{max(520, self._width)}x{target_h}{self._pos}")
                return

            if self.root.state() != "normal":
                return
            current_h = self.root.winfo_height()
            if rh > current_h + 2:
                self.root.minsize(520, rh)
                self.root.geometry(f"{max(520, self.root.winfo_width())}x{rh}")
        except tk.TclError:
            pass

    # ---------- layout ----------
    def _build_ui(self):
        T, root = THEME, self.root
        header = tk.Frame(root, bg=T["BG"]); header.pack(fill="x", padx=14, pady=(10, 8))
        title = tk.Button(header, text=APP_NAME, command=self.show_about, bg=T["BG"], fg=T["TEXT"],
                          activebackground=T["PANEL"], activeforeground=T["TEXT"], font=FONT_LARGE,
                          relief="flat", overrelief="flat", bd=0, padx=2, pady=0, cursor="hand2",
                          highlightthickness=1, highlightbackground=T["BG"], highlightcolor=T["ACCENT"])
        header.columnconfigure(0, weight=1)
        title.grid(row=0, column=0, sticky="w", padx=(0, 10))
        if self.scene:
            title.config(image=self.scene_icons[self.scene], compound="left", padx=6)
        self.title_button = title
        self.about_panel = None
        Tooltip(title, ("About Growtopia Music Suite", "Click for an overview and playback shortcuts."))

        self.menu_btn = make_button(header, "Menu", self._show_main_menu, "secondary", font=FONT_SMALL, padx=10)
        self.menu = self._build_menu(self.menu_btn)
        self.menu_btn.grid(row=0, column=3, padx=(6, 0))
        self.view_btn = make_button(header, "View ▾", self._show_view_menu, "secondary", font=FONT_SMALL, padx=10)
        self.view_btn.grid(row=0, column=2, padx=(6, 0))

        controls = tk.Frame(header, bg=T["BG"])
        controls.grid(row=0, column=1)
        self.remember_btn = make_button(controls, "Save positions", self.remember_positions,
                                        "secondary", font=FONT_SMALL, padx=9)
        Tooltip(self.remember_btn, ("Save positions", "Remembers where each Growtopia window is now."))
        self.remember_btn.pack(side="right", padx=(6, 0))

        self.arrange_btn = make_button(controls, "Arrange", self.arrange_windows,
                                       "secondary", font=FONT_SMALL, padx=9)
        Tooltip(self.arrange_btn, ("Arrange windows", "Moves Growtopia windows back to their saved positions."))
        self.arrange_btn.pack(side="right", padx=(6, 0))

        self.open_instances_btn = make_button(controls, "Open instances", self.open_instances_menu,
                                              "secondary", font=FONT_SMALL, padx=9)
        Tooltip(self.open_instances_btn, ("Open instances", "Choose to open 2, 3, or 4 Growtopia windows."))
        self.open_instances_btn.pack(side="right", padx=(6, 0))

        self.player_selector = Segmented(
            controls, (("1", 1), ("2", 2), ("3", 3), ("4", 4)), self.players,
            lambda: self.set_players(self.players.get()), padx=10, font=FONT_SMALL, emphasize_selection=True
        )
        self.player_selector.pack(side="right", padx=(6, 0))
        Tooltip(self.player_selector, ("Players", "Choose how many players the suite will play and arrange windows for."))

        self.hotkey_switch = ToggleSwitch(controls, self.hotkeys_var, self._on_hotkeys_toggle, label="Hotkeys")
        self.hotkey_switch.pack(side="right", padx=(6, 0))
        Tooltip(self.hotkey_switch, ("Hotkeys", "Enable or disable global playback hotkeys."))

        def fit_toolbar(event):
            compact = event.width < 600
            for button in (self.open_instances_btn, self.arrange_btn, self.remember_btn):
                button.config(padx=4 if compact else 9)
            for button in self.player_selector.buttons.values():
                button.config(padx=5 if compact else 10)
            required = sum(widget.winfo_reqwidth() for widget in (title, controls, self.view_btn, self.menu_btn)) + 22
            if event.width < required:
                controls.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(6, 0))
            else:
                controls.grid(row=0, column=1, columnspan=1, sticky="", pady=0)

        header.bind("<Configure>", fit_toolbar)

        body = tk.Frame(root, bg=T["BG"]); body.pack(fill="both", expand=True, padx=18, pady=(0, 12))
        left = tk.Frame(body, bg=T["BG"], width=300)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)
        self.library = LibraryPanel(left, self)
        self.library.pack(fill="both", expand=True)
        right = tk.Frame(body, bg=T["BG"])
        right.pack(side="left", fill="both", expand=True)
        self.library_pane, self.right_pane = left, right
        if not self.show_library_var.get():
            left.pack_forget()

        self.content_frame = tk.Frame(right, bg=T["BG"])
        self.content_frame.pack(fill="both", expand=True, pady=(0, 8))
        self.piano = PianoView(self.content_frame, height=180, scene=self.scene)
        self.piano.zoom = clamp(self.settings["piano_zoom"], 50, 300)
        self.piano.on_zoom = self._on_piano_zoom
        self.piano.pack(fill="both", expand=True)
        self.piano.on_scrub = self.scrub
        self.piano.on_audio_error = lambda: self.status("Piano preview needs a Windows MIDI output.", "warn")
        self.piano_tip = Tooltip(self.piano, ("Piano display", "Ctrl + scroll to change note spacing. Scroll or drag to seek. Click a key to hear it."),
                                 delay=700)
        self.boxes_frame = tk.Frame(self.content_frame, bg=T["BG"], height=135)
        if self.show_player_boxes_var.get():
            self.boxes_frame.pack(side="bottom", fill="x", pady=(10, 0))
        self.boxes = [PlayerBox(self.boxes_frame, self, tr) for tr in self.tracks]

        panel = tk.Frame(right, bg=T["CARD"], highlightthickness=1, highlightbackground=T["BORDER"])
        self.playback_panel = panel
        panel.pack(fill="x")
        inner = tk.Frame(panel, bg=T["CARD"]); inner.pack(fill="x", padx=14, pady=(10, 2))
        inner.columnconfigure(0, weight=1)
        left_t = tk.Frame(inner, bg=T["CARD"]); left_t.grid(row=0, column=0, sticky="nsew")
        r = tk.Frame(left_t, bg=T["CARD"]); r.pack(anchor="w", pady=(0, 4))
        self.btn_start = make_button(r, "Start", self.cmd_start, "success", width=6)
        self.btn_start.pack(side="left")
        Tooltip(self.btn_start, ("Start", "Starts or resumes playback."))
        self.btn_pause = make_button(r, "Pause", self.cmd_pause, "warn", width=6)
        self.btn_pause.pack(side="left", padx=6)
        Tooltip(self.btn_pause, ("Pause", "Pauses playback; press again to resume."))
        self.btn_stop = make_button(r, "Stop", self.cmd_stop, "secondary", width=6)
        self.btn_stop.pack(side="left")
        Tooltip(self.btn_stop, ("Stop", "Stops playback and resets the song position."))
        loop = tk.Checkbutton(r, text="Loop", variable=self.loop_var, command=self._on_loop, bg=T["CARD"], fg=T["TEXT"],
                              selectcolor=T["PANEL"], activebackground=T["CARD"], activeforeground=T["TEXT"], font=FONT,
                              highlightthickness=0, cursor="hand2")
        loop.pack(side="left", padx=12)
        self.queue_btn = make_button(r, self._queue_button_text(), self.show_queue, "secondary",
                                     font=FONT_SMALL, padx=8)
        self.queue_btn.pack(side="left", padx=(4, 0))
        Tooltip(self.queue_btn, ("Playlist queue", "Right-click a song to add it. The next queued song plays after the current song finishes."))

        def fit_transport(event):
            tight = event.width < 400
            for button in (self.btn_start, self.btn_pause, self.btn_stop):
                button.config(width=0 if tight else 6, padx=3 if tight else 12)
            self.btn_pause.pack_configure(padx=2 if tight else 6)
            loop.pack_configure(padx=2 if tight else 12)
            self.queue_btn.config(padx=3 if tight else 8)

        left_t.bind("<Configure>", fit_transport)
        r = tk.Frame(left_t, bg=T["CARD"]); r.pack(fill="x", pady=(14, 0))
        self.lbl_time = tk.Label(r, text="00:00", bg=T["CARD"], fg=T["MUTED"], font=("Consolas", 10), width=6)
        self.lbl_time.pack(side="left")
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_scale = ttk.Scale(r, from_=0, to=1, orient="horizontal", variable=self.progress_var,
                                        style=self.seek_style, state="disabled")
        self.progress_scale.pack(side="left", fill="x", expand=True, padx=8)
        self.progress_scale.bind("<Enter>", lambda e: e.widget.state(["user1"]), add="+")
        self.progress_scale.bind("<Leave>", lambda e: e.widget.state(["!user1"]), add="+")
        self.progress_scale.bind("<Unmap>", lambda e: e.widget.state(["!user1"]), add="+")
        Tooltip(self.progress_scale, ("Song position", "Drag the slider to seek, or use the piano to scroll through the song."))
        self.progress_scale.bind("<ButtonPress-1>", lambda e: setattr(self, "_seeking", True))
        self.progress_scale.bind("<ButtonRelease-1>", self._on_seek_release)
        self.lbl_total = tk.Label(r, text="00:00", bg=T["CARD"], fg=T["MUTED"], font=("Consolas", 10), width=6)
        self.lbl_total.pack(side="left")

        knob_box = tk.Frame(inner, bg=T["CARD"]); knob_box.grid(row=0, column=1, padx=(14, 0))
        make_button(knob_box, "−", lambda: self.cmd_speed(-1), "secondary", font=FONT_BOLD, width=1, padx=7).pack(side="left")
        self.knob = Knob(knob_box, command=self._on_knob)
        self.knob.pack(side="left", padx=4)
        Tooltip(self.knob, ("Playback speed", "Drag or scroll to change the tempo. Double-click to return to 1.00x."))
        make_button(knob_box, "+", lambda: self.cmd_speed(1), "secondary", font=FONT_BOLD, width=1, padx=7).pack(side="left")
        make_button(knob_box, "1x", lambda: self.set_tempo(1.0), "ghost", font=FONT_SMALL, padx=8).pack(side="left", padx=(4, 0))

        self.status_var = tk.StringVar(value="Double-click a song, then a note map.")
        status_row = tk.Frame(panel, bg=T["CARD"])
        status_row.pack(fill="x", padx=14, pady=(0, 6))
        self._song_picker = None
        self.song_picker_btn = make_button(status_row, "Choose song ▴", self._toggle_song_picker,
                                           "secondary", font=FONT_SMALL, width=16)
        self.lbl_status = tk.Label(status_row, textvariable=self.status_var, bg=T["CARD"], fg=T["MUTED"], font=FONT,
                                   anchor="nw", justify="left", wraplength=520, height=2)
        self.lbl_status.pack(side="left", fill="x", expand=True)
        self.lbl_status.bind("<Configure>", lambda e: e.widget.config(wraplength=max(1, e.width - 4)))
        self._sync_song_picker()
        tk.Label(right, text="9 start   8 pause   0 stop   - slower   = faster   F10 stops even with hotkeys off",
                 bg=T["BG"], fg=T["MUTED"], font=FONT_SMALL, anchor="w").pack(fill="x", pady=(6, 0))
        self._update_controls(Engine.IDLE)
        self._cache_accent_widgets()

    def _on_piano_zoom(self, percent):
        self.settings["piano_zoom"] = percent
        self.status(f"Note spacing  {percent}%   ·   Ctrl + scroll to adjust", "info")

    def _sync_song_picker(self):
        if self.show_library_var.get():
            self._close_song_picker()
            self.song_picker_btn.pack_forget()
        elif not self.song_picker_btn.winfo_manager():
            self.song_picker_btn.pack(side="right", before=self.lbl_status, padx=(8, 0))

    def _focus_song_search(self, _event=None):
        if self.show_library_var.get():
            self.library.focus_search()
        elif self._song_picker is None:
            self._toggle_song_picker()
        else:
            self._picker_search.focus_set()
            self._picker_search.select_range(0, "end")
        return "break"

    def _close_song_picker(self):
        if self._song_picker is not None:
            self._song_picker.destroy()
            self._song_picker = None
            self._picker_search = None
            self.song_picker_btn.config(text="Choose song ▴")

    def _toggle_song_picker(self):
        if self._song_picker is not None:
            self._close_song_picker()
            return
        if not self.library.songs:
            self.status("No songs yet. Show the library in View to import a MIDI file.", "info")
            return
        panel = tk.Frame(self.root, bg=THEME["CARD"], padx=8, pady=8,
                         highlightthickness=1, highlightbackground=THEME["BORDER"])
        self._song_picker = panel
        self.song_picker_btn.config(text="Close ▾")
        query = tk.StringVar(master=panel)
        search = make_entry(panel, query)
        self._picker_search = search
        tk.Label(panel, text="Search songs", bg=THEME["CARD"], fg=THEME["MUTED"],
                 font=FONT_SMALL).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=(0, 6))
        search.grid(row=0, column=1, columnspan=2, sticky="ew", ipady=3, pady=(0, 6))
        panel.columnconfigure(1, weight=1)
        rows_visible = 6 if self.piano.winfo_height() >= 230 else 4
        tree = ttk.Treeview(panel, columns=("name", "players", "style", "length"), height=rows_visible,
                            show="headings", selectmode="browse", style="Lib.Treeview")
        for key, title, width in (("name", "Song", 190), ("players", "Players", 56),
                                  ("style", "Style", 90), ("length", "Length", 58)):
            tree.heading(key, text=title, anchor="w")
            tree.column(key, width=width, stretch=key == "name", anchor="w")
        scroll = ttk.Scrollbar(panel, command=tree.yview)
        tree.config(yscrollcommand=scroll.set)
        tree.grid(row=1, column=0, columnspan=2, sticky="ew")
        scroll.grid(row=1, column=2, sticky="ns")
        empty = tk.Label(tree, text="No matching songs", bg=THEME["PANEL"], fg=THEME["MUTED"], font=FONT)

        # Keep every arrangement accessible even when the hidden library has active filters.
        songs = sorted(self.library.songs, key=SORT_KEYS[self.library.sort_var.get()])
        count = self.n_tracks()
        songs.sort(key=lambda song: song.count != count)
        favorites = {str(path).casefold() for path in self.settings["favorites"]}
        rows = []
        for song in songs:
            star = "★ " if self.library._favorite_key(song) in favorites else ""
            rows.append((star + song.name, f"{song.count}P", STYLE_NAMES[song.style], fmt_time(song.duration)))

        def fill(*_):
            text = query.get().strip().casefold()
            tree.delete(*tree.get_children())
            for i, row in enumerate(rows):
                if text in " ".join(row).casefold():
                    tree.insert("", "end", iid=str(i), values=row)
            children = tree.get_children()
            if children:
                empty.place_forget()
                tree.selection_set(children[0])
                tree.focus(children[0])
            else:
                empty.place(relx=0.5, rely=0.55, anchor="center")

        def choose(event):
            if event.type == tk.EventType.ButtonRelease:
                if tree.identify_region(event.x, event.y) != "cell":
                    return
                iid = tree.identify_row(event.y)
            else:
                iid = tree.focus()
            if iid:
                self._close_song_picker()
                self.open_entry(songs[int(iid)])
            return "break"

        search.bind("<Down>", lambda _e: tree.focus_set())
        search.bind("<Return>", choose)
        tree.bind("<Return>", choose)
        tree.bind("<ButtonRelease-1>", choose)
        trace = query.trace_add("write", fill)
        panel.bind("<Destroy>", lambda _e: query.trace_remove("write", trace))
        fill()
        panel.place(in_=self.playback_panel, relx=1, x=-14, y=-6, anchor="se", width=440)
        panel.lift()
        search.focus_set()

    def _apply_view_visibility(self):
        if self.show_library_var.get():
            if not self.library_pane.winfo_manager():
                self.library_pane.pack(side="left", fill="y", before=self.right_pane, padx=(0, 10))
        elif self.library_pane.winfo_manager():
            self.library_pane.pack_forget()

        if self.show_player_boxes_var.get():
            if not self.boxes_frame.winfo_manager():
                self.boxes_frame.pack(side="bottom", fill="x", pady=(10, 0))
        elif self.boxes_frame.winfo_manager():
            self.boxes_frame.pack_forget()

        self.settings["show_library"] = bool(self.show_library_var.get())
        self.settings["show_player_boxes"] = bool(self.show_player_boxes_var.get())
        self._sync_song_picker()
        self.settings.save()
        self.fit_height()
        self._refresh_toggles()

    def reset_view_layout(self):
        self.piano.zoom = self.settings["piano_zoom"] = 100
        self._last_piano = None
        self.show_library_var.set(True)
        self.show_player_boxes_var.set(True)
        self._apply_view_visibility()
        self._width = max(1100, self.root.winfo_reqwidth())
        self.fit_height()
        self.status("Layout reset to the default view.", "info")

    def _build_menu(self, parent):
        T = THEME
        self._settings_menus = []

        def make_menu(owner):
            result = tk.Menu(owner, tearoff=0, bg=T["PANEL"], fg="#ffffff",
                             activebackground=T["ACCENT"], activeforeground=contrast_text(T["ACCENT"]),
                             font=FONT, bd=0, selectcolor=T["SUCCESS"])
            self._settings_menus.append(result)
            return result

        menu = make_menu(parent)
        self._toggles = []

        def section(title):
            child = make_menu(menu)
            menu.add_cascade(label=title, menu=child, foreground="#ffffff", activeforeground=contrast_text(T["ACCENT"]))
            return child

        def action(target, label, command):
            target.add_command(label=label, command=command)

        def toggle(target, label, var, command):
            """Keep the toggle indicator in sync with its setting."""
            last = target.index("end")
            idx = 0 if last is None else last + 1

            def flip():
                var.set(not var.get())
                command()
                self._refresh_toggles()

            target.add_command(label=label, command=flip)
            self._toggles.append((target, idx, label, var))

        playback = section("Playback")
        toggle(playback, "Keep Music Suite on top", self.topmost_var, self._on_topmost)
        toggle(playback, "Enable global hotkeys (9, 8, 0, - and =)", self.hotkeys_var, self._on_hotkeys_toggle)

        view = section("View")
        self.view_menu = view
        toggle(view, "Show library panel", self.show_library_var, self._apply_view_visibility)
        toggle(view, "Show player boxes", self.show_player_boxes_var, self._apply_view_visibility)
        action(view, "Reset layout", self.reset_view_layout)

        windows = section("Game windows")
        toggle(windows, "Resize to note-map size when starting", self.fixsize_var, self._on_fixsize)
        action(windows, "Open Growtopia instances…", self.open_instances_menu)
        action(windows, "Arrange windows", self.arrange_windows)
        action(windows, "Remember current positions", self.remember_positions)

        library = section("Library")
        action(library, "Open playlist queue", self.show_queue)
        toggle(library, "Allow song deletion", self.allow_song_delete_var, self._on_song_delete_toggle)
        action(library, "Open library folder", self.open_library_folder)
        action(library, "Change library folder…", self.choose_library)
        action(library, "Refresh library", self.refresh_library)

        midi = section("MIDI import")
        toggle(midi, "If a song name matches, replace it", self.replace_same_name_var,
               self._on_midi_import_options)
        versions = make_menu(midi)
        midi.add_cascade(label="Player versions to save…", menu=versions, foreground="#ffffff", activeforeground=contrast_text(T["ACCENT"]))
        versions.add_command(label="Open-after-import count must be selected", state="disabled")
        versions.add_separator()
        for count in (1, 2, 3, 4):
            label = f"{count} player{'s' if count != 1 else ''} ({count}P)"
            toggle(versions, label, self.midi_generate_vars[count],
                   lambda count=count: self._on_generated_player_toggle(count))

        files = section("Files")
        action(files, "Open a song or note map…", lambda: self.open_files_dialog(None))

        appearance = section("Appearance")
        solid_themes = make_menu(appearance)
        appearance.add_cascade(label="Classic colors", menu=solid_themes,
                               foreground="#ffffff", activeforeground=contrast_text(T["ACCENT"]))
        scenes = make_menu(appearance)
        appearance.add_cascade(label="Color scenes", menu=scenes, foreground=T["TEXT"])
        animated_themes = make_menu(appearance)
        appearance.add_cascade(label="Animated themes", menu=animated_themes,
                               foreground="#ffffff", activeforeground=contrast_text(T["ACCENT"]))
        for name, palette in THEME_PRESETS:
            label = f"●   {name}"
            if name in SCENES:
                target = animated_themes if name in ANIMATED_THEMES else scenes
                target.add_command(label=f"  {name}", image=self.scene_icons.get(name), compound="left",
                                   foreground=T["TEXT"], command=lambda n=name: self.apply_theme(preset=n))
            else:
                solid_themes.add_command(label=label, foreground=palette["ACCENT"],
                                         command=lambda n=name: self.apply_theme(preset=n))
        action(appearance, "Custom accent…", self.choose_custom_theme)
        appearance.add_separator()
        piano_menu = make_menu(appearance)
        appearance.add_cascade(label="Keyboard finish", menu=piano_menu,
                               foreground="#ffffff", activeforeground=contrast_text(T["ACCENT"]))
        for skin_name in PIANO_SKINS:
            label = f"{skin_name} keys"
            piano_menu.add_radiobutton(label=label, value=skin_name, variable=self.piano_skin_var,
                                       command=lambda n=skin_name: self.set_piano_skin(n))
        note_menu = make_menu(appearance)
        appearance.add_cascade(label="Falling-note palette", menu=note_menu,
                               foreground="#ffffff", activeforeground=contrast_text(T["ACCENT"]))
        note_menu.add_radiobutton(
            label="Match app theme", value="Match app theme", variable=self.player_palette_var,
            command=lambda: self.set_player_palette("Match app theme")
        )
        note_menu.add_separator()
        for palette_name in PLAYER_COLOR_PALETTES:
            note_menu.add_radiobutton(
                label=f"{palette_name} (static)", value=palette_name, variable=self.player_palette_var,
                command=lambda n=palette_name: self.set_player_palette(n)
            )

        self._refresh_toggles()
        return menu

    def show_about(self):
        if self.about_panel is not None:
            self.about_panel.destroy()
            self.about_panel = None
            return
        panel = tk.Frame(self.root, bg=THEME["CARD"], highlightthickness=1,
                         highlightbackground=THEME["BORDER"], padx=16, pady=12)
        self.about_panel = panel
        head = tk.Frame(panel, bg=THEME["CARD"])
        head.pack(fill="x")
        tk.Label(head, text=APP_NAME, font=FONT_BOLD, bg=THEME["CARD"], fg=THEME["TEXT"]).pack(side="left")
        close = make_button(head, "Close", self.show_about, "secondary", font=FONT_SMALL, padx=8)
        close.pack(side="right")
        for text, font, color in (
            (f"Version {APP_VERSION}  ·  SpacySven", FONT_SMALL, "MUTED"),
            ("Import a MIDI file, choose one to four players and load a note map for each game window. "
             "Click a piano key to hear its pitch.", FONT, "TEXT"),
            ("9  Start     8  Pause or resume     0  Stop\n− / =  Tempo     F10  Emergency stop", FONT_SMALL, "MUTED"),
        ):
            tk.Label(panel, text=text, bg=THEME["CARD"], fg=THEME[color], font=font,
                     wraplength=340, justify="left").pack(anchor="w", pady=(6, 0))
        panel.place(in_=self.title_button, rely=1, y=8)
        panel.lift()
        close.focus_set()

    def _show_main_menu(self):
        self.menu.tk_popup(self.menu_btn.winfo_rootx(),
                           self.menu_btn.winfo_rooty() + self.menu_btn.winfo_height())

    def _show_view_menu(self):
        self.view_menu.tk_popup(self.view_btn.winfo_rootx(),
                                self.view_btn.winfo_rooty() + self.view_btn.winfo_height())

    def _refresh_toggles(self):
        for target, idx, text, var in self._toggles:
            on = bool(var.get())
            try:
                target.entryconfigure(idx, label=f"{'●' if on else '○'}   {text}",
                                      foreground=THEME["SUCCESS"] if on else THEME["TEXT"])
            except tk.TclError:
                pass

    # ---------- theme color ----------
    def _cache_accent_widgets(self):
        """Cache accent-aware widgets so animated themes avoid rescanning the UI each update."""
        self._accent_widgets = []

        def collect(parent):
            for widget in parent.winfo_children():
                if isinstance(widget, tk.Menu):
                    continue
                if (callable(getattr(widget, "restyle_accent", None))
                        or isinstance(widget, (Segmented, Knob, PianoView))):
                    self._accent_widgets.append(widget)
                collect(widget)

        try:
            collect(self.root)
        except tk.TclError:
            self._accent_widgets = []

    def _animate_theme_colors(self):
        """Update control accents independently from the piano's animation frames."""
        colors = ANIMATED_THEMES.get(self.settings["theme_preset"])
        if not colors:
            return
        phase = time.monotonic() / 1.5
        index = int(phase) % len(colors)
        fraction = phase - int(phase)
        color = blend(colors[index], colors[(index + 1) % len(colors)], fraction)
        apply_accent(color)
        try:
            style = ttk.Style(self.root)
            style.map("Lib.Treeview", background=[("selected", THEME["ACCENT_SOFT"])],
                      foreground=[("selected", contrast_text(THEME["ACCENT_SOFT"]))])
            for widget in self._accent_widgets:
                try:
                    if not widget.winfo_exists():
                        continue
                    method = getattr(widget, "restyle_accent", None)
                    if method is not None:
                        method(THEME["ACCENT"])
                    if isinstance(widget, Segmented):
                        widget.set_accent(THEME["ACCENT"])
                    elif isinstance(widget, Knob):
                        widget.accent = THEME["ACCENT"]
                        widget._draw()
                    elif isinstance(widget, PianoView):
                        widget.itemconfig("theme-accent-line", fill=THEME["ACCENT"])
                except tk.TclError:
                    continue
        except tk.TclError:
            pass

    def set_piano_skin(self, name):
        if name not in PIANO_SKINS:
            return
        if self.engine.state != Engine.IDLE:
            self.piano_skin_var.set(self.settings["piano_skin"])
            self.status("Stop playback before changing the piano style.", "warn")
            return
        apply_piano_skin(name)
        self.piano_skin_var.set(name)
        self.settings["piano_skin"] = name
        self.settings.save()
        self._rebuilding = True
        self.root.after(30, lambda: self.rebuild_ui("Piano style changed."))

    def set_player_palette(self, name):
        if name not in PLAYER_COLOR_PALETTES and name != "Match app theme":
            return
        if self.engine.state != Engine.IDLE:
            self.player_palette_var.set(self.settings["player_palette"])
            self.status("Stop playback before changing falling-note colors.", "warn")
            return
        apply_player_palette(name, self.settings["theme_preset"])
        self.player_palette_var.set(name)
        self.settings["player_palette"] = name
        self.settings.save()
        self._rebuilding = True
        self.root.after(30, lambda: self.rebuild_ui("Falling-note colors changed."))

    def apply_theme(self, color=None, preset=None):
        """Apply a complete named palette or a custom accent, then rebuild the window."""
        if self.engine.state != Engine.IDLE:
            self.status("Stop playback to change the theme color.", "warn")
            return
        if preset:
            apply_theme_preset(preset)
            c = THEME["ACCENT"]
            self.settings["custom_palette"] = {}
        else:
            c = apply_accent(color or THEME["ACCENT"])
            self.settings["custom_palette"] = {
                key: THEME[key] for key in ("BG", "CARD", "PANEL", "PANEL_DARK", "BORDER", "TEXT", "MUTED")
            }
            apply_custom_palette(self.settings["custom_palette"])
        self.settings["accent"] = c
        self.settings["theme_preset"] = preset or "Custom"
        apply_player_palette(self.settings["player_palette"], self.settings["theme_preset"])
        self.settings.save()
        self._rebuilding = True
        self.root.after(30, lambda: self.rebuild_ui("Theme changed."))

    def choose_custom_theme(self):
        res = colorchooser.askcolor(color=THEME["ACCENT"], parent=self.root, title="Theme color")
        if res and res[1]:
            self.apply_theme(res[1])

    def rebuild_ui(self, message=None):
        """Draw the whole window again with the current theme colour, keeping everything loaded."""
        text, level = self._last_status
        self._rebuilding = True
        try:
            for w in list(self.root.winfo_children()):
                if not isinstance(w, tk.Toplevel):
                    w.destroy()
            self.root.configure(bg=THEME["BG"])
            self._setup_style()
            self._build_ui()
            self.set_players(self.players.get(), save=False)
            self.set_tempo(self.tempo)
            self._update_controls(self.engine.state)
            self.refresh_library()
            self._last_piano = None
            self.fit_height()
            if message:
                self.status(message, "ok")
            else:
                self.status(text, level)
        finally:
            self._rebuilding = False

    # ---------- looking through the song ----------
    def scrub(self, delta):
        """Scroll / drag over the piano: move through the song. Ignored while it plays, so a stray scroll
        can never make a song jump."""
        eng = self.engine
        if eng.state == Engine.PLAYING:
            self.status("Pause the song to scroll through it.", "info")
            return
        d = eng.duration
        if d > 0:
            eng.seek(clamp(eng.pos + delta, 0.0, d))

    # ---------- status ----------
    def status(self, text, level="info"):
        color = {"info": THEME["MUTED"], "ok": THEME["SUCCESS"], "warn": THEME["WARNING"], "error": THEME["ERROR"]}[level]
        self.status_var.set(text)
        self.lbl_status.config(fg=color)
        self._last_status = (text, level)

    # ---------- number of players ----------
    def n_tracks(self):
        return int(self.players.get())

    def set_players(self, n, save=True, refresh=True):
        n = n if n in (1, 2, 3, 4) else 1
        self.engine.stop()
        self.players.set(n)
        self.engine.tracks = self.tracks[:n]
        for box in self.boxes:
            box.grid_forget()
        for i in range(4):
            self.boxes_frame.columnconfigure(i, weight=1 if i < n else 0, uniform="pb" if i < n else "")
        for i, box in enumerate(self.boxes[:n]):
            box.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
        self.piano.set_players(n)
        if save:
            self.settings["players"] = n
            self.settings.save()
        self._share_maps()
        if refresh:
            self.after_tracks_changed()
            self.fit_height()

    def after_tracks_changed(self):
        n = self.n_tracks()
        d = self.engine.duration
        self._update_controls(self.engine.state)
        self.progress_scale.config(to=max(d, 1.0), state="normal" if d > 0 else "disabled")
        self.progress_var.set(0)
        self.lbl_total.config(text=fmt_time(d))
        self.lbl_time.config(text="00:00")
        self.piano.set_tracks(self.tracks[:n])
        self._last_piano = None
        for box in self.boxes:
            box.refresh()
        self.refresh_window_status()

    # ---------- loading ----------
    def _remember(self, key, idx, path):
        lst = list(self.settings[key])
        lst[idx] = str(path) if path else ""
        self.settings[key] = lst
        self.settings.save()

    def _missing_text(self, tr):
        miss = tr.missing_notes()
        if not miss:
            return ""
        shown = ", ".join(miss[:5]) + ("..." if len(miss) > 5 else "")
        return f" {len(miss)} note(s) are not in the map and will be skipped ({shown})."

    def _share_maps(self):
        """Players without a map reuse the first window-relative map (same window size and zoom).
        Returns the labels of the players that got one."""
        n = self.n_tracks()
        src = next((t for t in self.tracks[:n] if t.notemap is not None and t.notemap.relative), None)
        filled = []
        if src is None:
            return filled
        for t in self.tracks[:n]:
            if t.notemap is None:
                t.notemap, t.map_path, t.map_name = src.notemap, src.map_path, src.map_name
                if t.map_path:
                    self._remember("last_map", t.index, t.map_path)
                filled.append(t.label)
        return filled

    def apply_song(self, idx, path, song, name=None, quiet=False):
        self.engine.stop()
        tr = self.tracks[idx]
        self._assign_song(tr, path, song, name)
        if path:
            self._remember("last_song", idx, path)
        self.after_tracks_changed()
        if quiet:
            return
        text = f"Loaded {tr.song_name} into {tr.label}."
        if song.skipped:
            text += f" {song.skipped} unreadable entries were skipped."
        miss = self._missing_text(tr)
        self.status(text + miss, "warn" if (miss or song.skipped) else "ok")

    def apply_map(self, idx, path, nm):
        self.engine.stop()
        tr = self.tracks[idx]
        tr.notemap, tr.map_path, tr.map_name = nm, (Path(path) if path else None), (Path(path).stem if path else "Note map")
        if path:
            self._remember("last_map", idx, path)
        shared = self._share_maps()
        self.after_tracks_changed()
        miss = self._missing_text(tr)
        text = f"Loaded map {tr.map_name} into {tr.label}."
        if shared:
            text += f" Also used for {' and '.join(shared)} (same window size)."
        if not nm.relative:
            text += " Old-style map: keep the game window where it was when you made it, or make a new one."
        self.status(text + miss, "warn" if (miss or not nm.relative) else "ok")

    def load_song_file(self, path, idx, quiet=False):
        try:
            kind, obj = read_any(path)
            if kind != "song":
                raise ValueError(f"{Path(path).name} is a note map, not a song.")
        except ValueError as e:
            if not quiet:
                messagebox.showerror("Can't open song", str(e), parent=self.root)
            return False
        self.apply_song(idx, path, obj)
        return True

    def load_map_file(self, path, idx, quiet=False):
        try:
            kind, obj = read_any(path)
            if kind != "map":
                raise ValueError(f"{Path(path).name} is a song, not a note map.")
        except ValueError as e:
            if not quiet:
                messagebox.showerror("Can't open note map", str(e), parent=self.root)
            return False
        self.apply_map(idx, path, obj)
        return True

    def smart_load(self, paths, target=None):
        """Load songs and note maps, keeping numbered parts in their matching slots."""
        songs, maps, errors = [], [], []
        for p in paths:
            try:
                kind, obj = read_any(p, allow_silent_part=target is None)
            except ValueError as e:
                errors.append(str(e))
                continue
            (songs if kind == "song" else maps).append((Path(p), obj))
        if songs and target is None and all(PLAYER_SUFFIX.fullmatch(path.stem) for path, _ in songs):
            parts = [LibraryEntry(path, "song", (len(song.events), song.duration)) for path, song in songs]
            grouped = group_songs(parts)
            if len(grouped) == 1 and len(grouped[0].parts) == len(songs):
                entry = grouped[0]
                by_path = dict(songs)
                loaded = {n - 1: (path, by_path[path]) for n, path in entry.files().items()}
                self._load_parts(entry.count, loaded)
                songs = []
        # Empty slots only have meaning when opening one arrangement.
        errors.extend(f"{path.name} has no notes." for path, song in songs if not song.events)
        songs = [(path, song) for path, song in songs if song.events]
        if songs:
            if target is not None:
                plan = [(target, songs[0])]
            else:
                by_n = {}
                for item in songs:
                    m = PLAYER_SUFFIX.match(item[0].stem)
                    if m:
                        by_n[int(m.group("n")) - 1] = item
                plan = list(by_n.items()) if by_n else list(enumerate(songs[:4]))
            need = max(i for i, _ in plan) + 1
            if need > self.n_tracks() or (target is None and need < self.n_tracks()):
                self.set_players(max(need, 1))
            for idx, (p, obj) in plan:
                self.apply_song(idx, p, obj)
        if maps:
            plan = [(target, maps[0])] if target is not None else list(enumerate(maps[:4]))
            need = max(i for i, _ in plan) + 1
            if need > self.n_tracks():
                self.set_players(need)
            for idx, (p, obj) in plan:
                self.apply_map(idx, p, obj)
        if errors:
            messagebox.showerror("Some files could not be opened", "\n".join(errors[:6]), parent=self.root)

    @staticmethod
    def _assign_song(track, path, song, name=None):
        track.song, track.song_path = song, Path(path) if path else None
        track.song_name = name or (track.song_path.stem if track.song_path else "")
        if song and not track.song_name:
            track.song_name = "Song"
        track.played = 0

    def _load_parts(self, count, loaded):
        """Install the entire player arrangement before refreshing the piano and window status."""
        if count != self.n_tracks():
            self.set_players(count, save=False, refresh=False)
        else:
            self.engine.stop()
        last = list(self.settings["last_song"])
        for idx in range(count):
            path, song = loaded.get(idx, (None, None))
            self._assign_song(self.tracks[idx], path, song)
            last[idx] = str(path) if path else ""
        self.settings["players"] = count
        self.settings["last_song"] = last
        self.settings.save()
        self.after_tracks_changed()
        self.fit_height()

    def open_entry(self, entry, target=None):
        """Read every requested part before changing which song is loaded."""
        files = entry.files()
        if target is not None:
            files = {target + 1: files[min(files)]}
        loaded = {}
        try:
            for player, path in files.items():
                kind, song = read_any(path)
                if kind != "song":
                    raise ValueError(f"{Path(path).name} is a note map, not a song.")
                loaded[player - 1] = (path, song)
        except ValueError as e:
            messagebox.showerror("Can't open song", str(e), parent=self.root)
            self.status("Song not loaded. Check that its library files still exist.", "error")
            return False
        if target is not None:
            if target >= self.n_tracks():
                self.set_players(target + 1)
            self.apply_song(target, *loaded[target])
            return True
        n = entry.count
        self._load_parts(n, loaded)
        self.status(f"Loaded {entry.name}" + (f" for {n} players." if n > 1 else "."), "ok")
        miss = "".join(self._missing_text(t) for t in self.tracks[:n])
        if miss:
            self.status(self.status_var.get() + miss, "warn")
        return True

    def load_map_entry(self, entry, target=None):
        """Load a note map from the list: into every player (double-click) or into one player (right-click)."""
        try:
            kind, nm = read_any(entry.path)
            if kind != "map":
                raise ValueError(f"{entry.path.name} is a song, not a note map.")
        except ValueError as e:
            messagebox.showerror("Can't open note map", str(e), parent=self.root)
            return
        if target is not None:
            if target >= self.n_tracks():
                self.set_players(target + 1)
            self.apply_map(target, entry.path, nm)
            return
        n = self.n_tracks()
        for i in range(n):
            self.apply_map(i, entry.path, nm)
        text = f"Using {entry.name} for " + ("Player 1." if n == 1 else f"all {n} players.")
        miss = "".join(self._missing_text(t) for t in self.tracks[:n])
        if not nm.relative:
            text += " Old-style map: keep the game window where it was when you made it, or make a new one."
        self.status(text + miss, "warn" if (miss or not nm.relative) else "ok")

    def delete_song(self, entry):
        """Permanently remove a song variant and its player-part files after confirmation."""
        if not self.allow_song_delete_var.get():
            return
        paths = list(entry.files(include_silent=True).values())
        if not paths:
            return
        files_text = "\n".join(f"• {path.name}" for path in paths)
        if not messagebox.askyesno(
            "Delete song?",
            f"Permanently delete {entry.name!r} and its {len(paths)} file(s)?\n\n{files_text}",
            parent=self.root,
        ):
            return
        targets = {str(path.resolve()).casefold() for path in paths}
        loaded_tracks = [
            track for track in self.tracks
            if track.song_path and str(track.song_path.resolve()).casefold() in targets
        ]
        if loaded_tracks:
            self.engine.stop()
        errors, deleted = [], set()
        for path in paths:
            try:
                path.unlink(missing_ok=True)
                deleted.add(str(path.resolve()).casefold())
            except OSError as e:
                errors.append(f"{path.name}: {e}")
        self.settings["favorites"] = [p for p in self.settings["favorites"] if str(p).casefold() not in deleted]
        self.settings["last_song"] = ["" if str(p).casefold() in deleted else p for p in self.settings["last_song"]]
        for track in loaded_tracks:
            track.song, track.song_path, track.song_name, track.played = None, None, "", 0
        self.settings.save()
        self.after_tracks_changed()
        self.refresh_library()
        if errors:
            messagebox.showerror("Could not delete every song file", "\n".join(errors), parent=self.root)
            self.status(f"Deleted {len(paths) - len(errors)} of {len(paths)} song files.", "warn")
        else:
            self.status(f"Deleted {entry.name}.", "ok")

    def mark_song_style(self, entry, style):
        """Right-click 'Mark as': put the style in the song's file name so the style filter can find it."""
        try:
            retag_song(entry, style)
        except FileExistsError as e:
            messagebox.showwarning("Can't rename", f"{e} already exists.", parent=self.root)
            return
        except OSError as e:
            messagebox.showerror("Can't rename", str(e), parent=self.root)
            return
        self.refresh_library()
        self.status(f"Marked {entry.name} as {STYLE_NAMES[style] or 'no style'}.", "ok")

    def open_files_dialog(self, target=None):
        paths = filedialog.askopenfilenames(parent=self.root, initialdir=str(self.library_dir),
                                            title="Open songs and note maps",
                                            filetypes=[("Songs and note maps", "*.json"), ("All files", "*.*")])
        if paths:
            self.smart_load(list(paths), target)

    def restore_session(self):
        for i in range(4):
            sp, mp = self.settings["last_song"][i], self.settings["last_map"][i]
            if mp and Path(mp).is_file():
                self.load_map_file(mp, i, quiet=True)
            if sp and Path(sp).is_file():
                self.load_song_file(sp, i, quiet=True)
        if any(t.song or t.notemap for t in self.tracks[: self.n_tracks()]):
            self.status("Restored your last session. Press Start (9) when the game is ready.", "info")

    # ---------- playlist queue ----------
    def _queue_button_text(self):
        return f"Queue ({len(getattr(self, 'song_queue', ()))})"

    def _refresh_queue_button(self, selected=None):
        button = getattr(self, "queue_btn", None)
        if button is not None:
            try:
                button.config(text=self._queue_button_text())
            except tk.TclError:
                pass
        self._refresh_queue_window(selected)

    def queue_song(self, entry, next_up=False):
        selected = self._queue_listbox.curselection() if self._queue_listbox is not None else ()
        if next_up:
            self.song_queue.insert(0, entry)
            message = f"Added {entry.name} to the front of the queue."
        else:
            self.song_queue.append(entry)
            message = f"Added {entry.name} to the queue."
        self._refresh_queue_button(selected[0] + int(next_up) if selected else None)
        self.status(message, "ok")

    def _refresh_queue_window(self, selected=None):
        box = self._queue_listbox
        if box is None:
            return
        try:
            if box.winfo_exists():
                if selected is None:
                    previous = box.curselection()
                    selected = previous[0] if previous else 0
                box.delete(0, "end")
                for number, entry in enumerate(self.song_queue, 1):
                    box.insert("end", f"{number:02d}.  {entry.name}  ·  {entry.count}P")
                if self.song_queue:
                    selected = min(selected, len(self.song_queue) - 1)
                    box.selection_set(selected)
                    box.activate(selected)
                    box.see(selected)
                self._update_queue_controls()
        except tk.TclError:
            self._queue_listbox = None

    def show_queue(self):
        window = self._queue_window
        try:
            if window is not None and window.winfo_exists():
                window.deiconify()
                window.lift()
                self._refresh_queue_window()
                return
        except tk.TclError:
            pass
        window = tk.Toplevel(self.root)
        self._queue_window = window
        window.title("Playlist queue")
        window.configure(bg=THEME["BG"])
        window.transient(self.root)
        window.geometry("430x360")
        window.minsize(340, 260)
        set_dark_titlebar(window)
        tk.Label(window, text="Up next", bg=THEME["BG"], fg=THEME["TEXT"],
                 font=FONT_BOLD, anchor="w").pack(fill="x", padx=14, pady=(14, 8))
        body = tk.Frame(window, bg=THEME["PANEL"], highlightthickness=1,
                        highlightbackground=THEME["BORDER"])
        body.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self._queue_listbox = tk.Listbox(
            body, bg=THEME["PANEL"], fg=THEME["TEXT"], selectbackground=THEME["ACCENT"],
            selectforeground=contrast_text(THEME["ACCENT"]), font=FONT, relief="flat", borderwidth=0,
            highlightthickness=0, activestyle="none", exportselection=False
        )
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=self._queue_listbox.yview)
        self._queue_listbox.configure(yscrollcommand=scrollbar.set)
        self._queue_listbox.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scrollbar.pack(side="right", fill="y", padx=(0, 6), pady=8)
        buttons = tk.Frame(window, bg=THEME["BG"])
        buttons.pack(fill="x", padx=14, pady=(0, 12))

        def selected_index():
            selected = self._queue_listbox.curselection()
            return selected[0] if selected else None

        def move_selected(step):
            index = selected_index()
            if index is None:
                return
            target = max(0, min(len(self.song_queue) - 1, index + step))
            if target == index:
                return
            entry = self.song_queue.pop(index)
            self.song_queue.insert(target, entry)
            self._refresh_queue_button(target)

        def remove_selected():
            index = selected_index()
            if index is not None:
                self.song_queue.pop(index)
                self._refresh_queue_button()

        def play_selected():
            index = selected_index()
            if index is None:
                return
            self._play_queued_index(index)

        self._queue_buttons = {}
        for label, command, style in (
                ("Play selected", play_selected, "success"), ("↑", lambda: move_selected(-1), "secondary"),
                ("↓", lambda: move_selected(1), "secondary"), ("Remove", remove_selected, "secondary"),
                ("Clear", self.clear_queue, "ghost")):
            button = make_button(buttons, label, command, style, font=FONT_SMALL, padx=8)
            button.pack(side="right" if label == "Clear" else "left", padx=(0, 4))
            self._queue_buttons[label] = button
        self._queue_listbox.bind("<<ListboxSelect>>", lambda _e: self._update_queue_controls())
        window.bind("<Return>", lambda _e: play_selected())
        window.protocol("WM_DELETE_WINDOW", window.withdraw)
        self._refresh_queue_window()
        self._cache_accent_widgets()

    def clear_queue(self):
        self.song_queue.clear()
        self._refresh_queue_button()

    def _update_queue_controls(self):
        if self._queue_listbox is None:
            return
        selection = self._queue_listbox.curselection()
        index = selection[0] if selection else -1
        size = len(self.song_queue)
        valid = 0 <= index < size
        buttons = self._queue_buttons
        buttons["Play selected"].set_enabled(valid and self.engine.state == Engine.IDLE, "success")
        buttons["↑"].set_enabled(index > 0, "secondary")
        buttons["↓"].set_enabled(valid and index < size - 1, "secondary")
        buttons["Remove"].set_enabled(valid, "secondary")
        buttons["Clear"].set_enabled(size > 0, "ghost")

    def _play_queued_index(self, index):
        if self.engine.state != Engine.IDLE:
            self.status("Stop playback before starting a queued song.", "warn")
            return
        entry = self.song_queue[index]
        if self.open_entry(entry) and self.cmd_start():
            self.song_queue.pop(index)
            self._refresh_queue_button()

    def play_next_queued(self):
        if self.song_queue and self.engine.state == Engine.IDLE:
            self._play_queued_index(0)

    # ---------- library ----------
    def refresh_library(self):
        try:
            self.library.refresh()
        except Exception as e:
            self.status(f"Could not read the library folder: {e}", "warn")

    def choose_library(self):
        d = filedialog.askdirectory(parent=self.root, initialdir=str(self.library_dir), title="Choose your library folder")
        if d:
            self.library_dir = Path(d)
            self.settings["library_dir"] = str(self.library_dir)
            self.settings.save()
            self.refresh_library()

    def open_library_folder(self):
        try:
            self.library_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        open_in_explorer(self.library_dir)

    # ---------- Growtopia instances ----------
    def open_instances_menu(self):
        menu = tk.Menu(self.root, tearoff=0, bg=THEME["PANEL"], fg=THEME["TEXT"],
                       activebackground=THEME["ACCENT"], activeforeground=contrast_text(THEME["ACCENT"]),
                       font=FONT, bd=0)
        for count in (2, 3, 4):
            menu.add_command(label=f"Open {count} instances", command=lambda n=count: self.launch_instances(n))
        menu.tk_popup(self.open_instances_btn.winfo_rootx(),
                      self.open_instances_btn.winfo_rooty() + self.open_instances_btn.winfo_height())

    def launch_instances(self, count):
        if not IS_WINDOWS:
            self.status("The instance launcher is available on Windows only.", "warn")
            return
        if self.engine.state != Engine.IDLE:
            self.status("Stop playback before opening more game windows.", "warn")
            return

        launcher = APP_DIR / "Growtopia-Multi.ps1"
        handle = APP_DIR / "handle64.exe"
        missing = [p.name for p in (launcher, handle) if not p.is_file()]
        if missing:
            messagebox.showerror(
                "Instance launcher files missing",
                "Place these files beside the Music Suite, then try again:\n\n" + "\n".join(missing),
                parent=self.root,
            )
            return

        try:
            subprocess.Popen(
                ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                 "-File", str(launcher), "-Count", str(count)],
                cwd=str(APP_DIR),
                creationflags=subprocess.CREATE_NEW_CONSOLE,
            )
        except OSError as e:
            messagebox.showerror("Could not open instances", str(e), parent=self.root)
            return
        self.status(f"Opening {count} Growtopia instances. Approve the administrator prompt.", "info")

    # ---------- tools ----------
    def open_calibrator(self, idx=None):
        if self.engine.state != Engine.IDLE:
            self.status("Stop playback before making a note map.", "warn")
            return
        if idx is None:                                    # first player that has no map yet
            idx = next((t.index for t in self.tracks[: self.n_tracks()] if t.notemap is None), 0)
        if self.calibrator is not None:
            try:
                if self.calibrator.winfo_exists():
                    self.calibrator.lift()
                    return
            except tk.TclError:
                pass
        self.calibrator = Calibrator(self, idx, self._calibrated)

    def _calibrated(self, idx, nm, path):
        self.refresh_library()
        self.apply_map(idx, path, nm)
        self.status(f"Saved and loaded {Path(path).name}. Try it with a song.", "ok")

    def on_library_scanned(self, maps):
        self.maps = maps

    def import_midi(self, path=None):
        if mido is None:
            messagebox.showinfo("One more package needed",
                                "MIDI import needs the 'mido' package.\n\nRun install.bat again, or run:\n"
                                "python -m pip install mido", parent=self.root)
            return
        if path is None:
            downloads = Path.home() / "Downloads"
            path = filedialog.askopenfilename(parent=self.root, initialdir=str(downloads if downloads.is_dir() else self.library_dir),
                                              title="Choose a MIDI file",
                                              filetypes=[("MIDI files", "*.mid *.midi"), ("All files", "*.*")])
        if path:
            MidiImportDialog(self, path)

    def import_latest_midi(self):
        """Import the newest MIDI file in the Downloads folder."""
        downloads = Path.home() / "Downloads"
        try:
            found = [p for p in downloads.iterdir() if p.suffix.lower() in (".mid", ".midi") and p.is_file()]
        except OSError:
            found = []
        if not found:
            self.status("No MIDI files found in your Downloads folder.", "warn")
            return
        self.import_midi(str(max(found, key=lambda p: p.stat().st_mtime)))

    def finish_import(self, files, result, generated_counts=()):
        self.refresh_library()
        n = result.players
        loaded = {idx: (path, parse_song(part)) for idx, (path, part) in
                  enumerate(zip(files, result.parts)) if part}
        self._load_parts(n, loaded)
        text = result.summary()
        dropped = result.stats["dropped"]
        if dropped and result.style == "balanced":
            text += " More options has a longer allowed shift."
        if generated_counts:
            text += " Saved player versions: " + ", ".join(f"{count}P" for count in generated_counts) + "."
        miss = "".join(self._missing_text(t) for t in self.tracks[:n])
        self.status(text + miss, "warn" if (dropped or miss) else "ok")

    # ---------- game windows ----------
    def _wanted_rects(self):
        """Where each player's window should be: its remembered spot, else the spot its map was made at."""
        slots, wanted = self.settings["slots"], []
        for i in range(self.n_tracks()):
            r = tuple(slots[i]) if i < len(slots) and len(slots[i]) == 4 else None
            nm = self.tracks[i].notemap
            if r is None and nm is not None and nm.relative and nm.window:
                w = nm.window
                r = (int(w["left"]), int(w["top"]), int(w["width"]), int(w["height"]))
            wanted.append(r)
        return wanted

    def arrange_windows(self):
        """Arrange game windows at their remembered positions and sizes."""
        self._arrange_windows_with_size()

    def _arrange_windows_with_size(self):
        """Place windows at their remembered positions or tiled positions, with an optional client size."""
        if self.engine.state != Engine.IDLE:
            self.status("Stop playback before arranging the windows.", "warn")
            return
        wins = sorted(list_game_windows(), key=lambda w: (w.left, w.top))
        n = self.n_tracks()
        if not wins:
            self.status("No Growtopia windows found. Start the game first.", "warn")
            return
        wanted = self._wanted_rects()
        plan = plan_layout(wanted, monitor_rects(self.root))
        placed = sum(1 for i in range(min(n, len(wins))) if move_window(wins[i], plan[i]))
        found = min(n, len(wins))
        if found < n:
            self.status(f"Found {len(wins)} game window(s) for {n} players. Placed {placed}.", "warn")
        elif placed < found:
            self.status(f"Placed {placed} of {found} windows. The rest would not move.", "warn")
        else:
            self.status("Game windows are in place." if found > 1 else "Game window is in place.", "ok")
        self.refresh_window_status()

    def remember_positions(self):
        """Save where the game windows are now (left-most = Player 1) so Arrange windows can restore it."""
        wins = sorted(list_game_windows(), key=lambda w: (w.left, w.top))[: self.n_tracks()]
        if not wins:
            self.status("No Growtopia windows found.", "warn")
            return
        slots = [list(s) for s in self.settings["slots"]] + [[], [], []]
        for i, w in enumerate(wins):
            slots[i] = list(win_rect(w))
        self.settings["slots"] = slots[:4]
        self.settings.save()
        self.status(f"Remembered where {len(wins)} game window(s) are. Arrange windows puts them back.", "ok")

    # ---------- keyboard ----------
    def _bind_keys(self):
        self.root.bind("<Escape>", lambda _e: self.show_about() if self.about_panel is not None else None, add="+")
        self.root.bind("<Escape>", lambda _e: self._close_song_picker(), add="+")
        self.root.bind("<ButtonPress-1>", self._dismiss_song_picker, add="+")
        self.root.bind("<Control-f>", self._focus_song_search)

    def _dismiss_song_picker(self, event):
        if self._song_picker is None or event.widget is self.song_picker_btn:
            return
        widget = event.widget
        while widget is not None:
            if widget is self._song_picker:
                return
            widget = getattr(widget, "master", None)
        self._close_song_picker()

    # ---------- playback commands ----------
    def cmd_start(self):
        eng = self.engine
        if eng.state == Engine.PAUSED:
            resumed = eng.start()
            if not resumed:
                self.status(eng.pause_reason, "warn")
            return resumed
        if eng.state != Engine.IDLE:
            return False
        err, warns = eng.preflight()
        if err:
            self.status(err, "error")
            return False
        eng.loop = self.loop_var.get()
        if not eng.start():
            return False
        self.status("Playing. " + " ".join(warns), "warn" if warns else "ok")
        return True

    def cmd_pause(self):
        if self.engine.toggle_pause() is False:
            self.status(self.engine.pause_reason, "warn")

    def cmd_stop(self):
        self.engine.stop()
        old = self._last_state
        pending = self._queue_after is not None
        if pending:
            self.root.after_cancel(self._queue_after)
            self._queue_after = None
        self._last_state = Engine.IDLE
        self._update_controls(Engine.IDLE)
        self.progress_var.set(0)
        self.lbl_time.config(text="00:00")
        if old != Engine.IDLE or pending:
            self.status("Stopped.", "info")

    def cmd_speed(self, steps):
        self.set_tempo(self.tempo + steps * TEMPO_STEP)

    def _on_loop(self):
        self.engine.loop = self.loop_var.get()
        self.settings["loop"] = self.loop_var.get()
        self.settings.save()

    def _on_topmost(self):
        self.root.attributes("-topmost", self.topmost_var.get())
        self.settings["topmost"] = self.topmost_var.get()
        self.settings.save()

    def _on_fixsize(self):
        self.engine.fix_size = self.fixsize_var.get()
        self.settings["fix_size"] = self.engine.fix_size
        self.settings.save()

    def _on_song_delete_toggle(self):
        self.settings["allow_song_delete"] = bool(self.allow_song_delete_var.get())
        self.settings.save()

    def _on_midi_import_options(self):
        self.settings["replace_same_name"] = bool(self.replace_same_name_var.get())
        self.settings["midi_generate_players"] = [
            count for count, var in self.midi_generate_vars.items() if var.get()
        ]
        self.settings.save()

    def _on_generated_player_toggle(self, count):
        if not any(var.get() for var in self.midi_generate_vars.values()):
            self.midi_generate_vars[count].set(True)
            self.status("Keep at least one player version selected.", "warn")
        self._on_midi_import_options()

    def _on_hotkeys_toggle(self):
        self.hotkeys_on = self.hotkeys_var.get()
        self.settings["hotkeys"] = self.hotkeys_on
        self.settings.save()
        if self.hotkeys_on:
            self.status("Hotkeys on. 9 start, 8 pause, 0 stop, - slower, = faster.", "ok")
        else:
            self.status("Hotkeys off. 9, 8, 0, - and = do nothing, so you can type freely. F10 still stops a song.", "warn")

    # ---------- speed ----------
    def _on_knob(self, value):
        self.tempo = snap_tempo(value)
        self.engine.tempo = self.tempo                   # applies instantly, playback stays smooth
        self.settings["tempo"] = float(self.tempo)

    def set_tempo(self, value):
        self.tempo = snap_tempo(float(value))
        self.knob.set(self.tempo)
        self.engine.tempo = self.tempo
        self.settings["tempo"] = float(self.tempo)

    # ---------- seeking ----------
    def _on_seek_release(self, _e):
        self._seeking = False
        if self.engine.duration > 0:
            self.engine.seek(self.progress_var.get())

    # ---------- hotkeys ----------
    PANIC_KEY = "f10"

    def setup_hotkeys(self):
        if keyboard is None:
            self.status("Hotkeys are off because the 'keyboard' package is missing. The buttons still work.", "warn")
            return

        def put(cmd, always=False):
            def callback():
                if not always and (not self.hotkeys_on or getattr(self, "_song_picker", None) is not None):
                    return
                calibrator = self.calibrator
                if (not always and calibrator is not None and calibrator.page in ("grid", "review")
                        and cmd in ("start", "stop")):
                    if cmd == "stop":
                        calibrator._stop_test()
                    self.cmd_q.put((cmd, calibrator))
                    return
                if cmd == "stop":
                    if calibrator is not None:
                        calibrator._stop_test()  # Signals the worker without calling Tk.
                    self.engine.stop()
                self.cmd_q.put(cmd)
            return callback
        try:
            for key, cmd in (("9", "start"), ("8", "pause"), ("0", "stop"), ("-", "slower"), ("=", "faster")):
                keyboard.add_hotkey(key, put(cmd), suppress=False, trigger_on_release=False)
            keyboard.add_hotkey(self.PANIC_KEY, put("stop", always=True))     # works even with hotkeys switched off
        except Exception as e:
            self.status(f"Hotkeys could not be set up ({e}). The buttons still work.", "warn")

    def _drain_commands(self):
        try:
            while True:
                cmd = self.cmd_q.get_nowait()
                if isinstance(cmd, tuple):
                    action, dialog = cmd
                    if dialog is self.calibrator and dialog.page in ("grid", "review"):
                        if action == "start":
                            dialog._test_play()
                        else:
                            dialog._stop_test()
                    continue
                if cmd == "stop" and self.calibrator is not None:
                    self.calibrator._stop_test()
                {"start": self.cmd_start, "pause": self.cmd_pause, "stop": self.cmd_stop,
                 "slower": lambda: self.cmd_speed(-1), "faster": lambda: self.cmd_speed(1)}[cmd]()
        except queue.Empty:
            pass

    # ---------- window status ----------
    def refresh_window_status(self):
        if self.engine.state != Engine.IDLE:
            return
        used = set()
        for i in range(self.n_tracks()):
            tr, box = self.tracks[i], self.boxes[i]
            if tr.notemap is None and not (tr.song and not tr.song.needs_map):
                box.set_window_status(None)
                continue
            info = locate_window(tr, used, restore=False)
            if info["window"] is not None:
                used.add(_win_id(info["window"]))
            box.set_window_status(info)

    # ---------- main loop (Tk thread only) ----------
    def _update_controls(self, state):
        idle = state == Engine.IDLE
        self.btn_start.set_enabled(idle, "success")
        self.btn_stop.set_enabled(not idle or self._queue_after is not None, "secondary")
        self.btn_pause.config(text="Resume" if state == Engine.PAUSED else "Pause")
        self.btn_pause.set_enabled(not idle, "success" if state == Engine.PAUSED else "warn")
        self._update_queue_controls()

    def _drain_completions(self):
        while True:
            try:
                generation, reason = self.engine.completions.get_nowait()
            except queue.Empty:
                return
            if generation != self.engine.generation:
                continue
            if reason == "finished":
                self.status("Finished.", "info")
                if self.song_queue:
                    if self._queue_after is not None:
                        self.root.after_cancel(self._queue_after)
                    def advance_if_current(run=generation):
                        self._queue_after = None
                        self._update_controls(self.engine.state)
                        # Stop invalidates the run even if playback is already idle.
                        if self.engine.generation == run and self.engine.end_reason == "finished":
                            self.play_next_queued()

                    self._queue_after = self.root.after(100, advance_if_current)
                    self._update_controls(self.engine.state)
            elif reason == "failsafe":
                self.status("Emergency stop: the mouse reached the screen corner.", "warn")
            elif reason.startswith("error"):
                self.status(f"Playback stopped. {reason[7:]}", "error")
            self.progress_var.set(0)
            self.lbl_time.config(text="00:00")

    def _on_state_change(self, old, new):
        self._update_controls(new)
        if new == Engine.PAUSED:
            reason = self.engine.pause_reason
            self.status(reason or "Paused.", "warn" if reason else "info")
        elif new == Engine.PLAYING and old == Engine.PAUSED:
            self.status("Playing.", "ok")

    def _tick(self):
        if self._rebuilding:                                  # the window is being rebuilt (theme change)
            self._tick_id = self.root.after(33, self._tick)
            return
        try:
            self._drain_commands()
            try:
                while True:
                    level, text = self.engine.messages.get_nowait()
                    self.status(text, level)
            except queue.Empty:
                pass
            eng = self.engine
            self._drain_completions()
            state, pos = eng.state, eng.pos
            if state != self._last_state:
                self._on_state_change(self._last_state, state)
                self._last_state = state
            shown = self.progress_var.get() if self._seeking else pos
            track_count = self.n_tracks()
            key = (round(shown, 3), track_count)
            if key != self._last_piano:
                if not self._seeking:
                    self.progress_var.set(pos)
                if self._last_piano is None or fmt_time(self._last_piano[0]) != fmt_time(key[0]):
                    self.lbl_time.config(text=fmt_time(key[0]))
                self._last_piano = key
                self.piano.render(shown)
            for box in self.boxes[:track_count]:
                box.tick(shown)
            now = time.monotonic()
            if self.settings["theme_preset"] in SCENES and now >= self._scene_next:
                self._scene_next = now + (0.03 if self.scene in ANIMATED_THEMES else 0.08)
                if self.piano.winfo_ismapped():
                    self.piano.animate_scene(now)
            if self.settings["theme_preset"] in ANIMATED_THEMES and now >= self._rainbow_next:
                self._rainbow_next = now + 0.22
                menus_open = False
                for menu in self._settings_menus:
                    try:
                        if menu.winfo_ismapped():
                            menus_open = True
                            break
                    except tk.TclError:
                        pass
                if not menus_open:
                    self._animate_theme_colors()
            if now >= self._next_layout_check:
                self._next_layout_check = now + 0.3
                if self.root.winfo_reqheight() > self.root.winfo_height() + 2:  # content grew: never clip it
                    self.fit_height()
            if state == Engine.IDLE and now - self._last_window_check > 3.0:
                self._last_window_check = now
                self.refresh_window_status()
        except tk.TclError:
            if self._closing:
                return
        except Exception:
            import traceback
            traceback.print_exc()
        if not self._closing:
            self._tick_id = self.root.after(33, self._tick)

    # ---------- closing ----------
    def on_close(self):
        self._closing = True
        try:
            self.root.after_cancel(self._tick_id)
        except Exception:
            pass
        try:
            self.engine.stop()
        except Exception:
            pass
        if keyboard is not None:
            try:
                keyboard.unhook_all_hotkeys()
            except Exception:
                pass
        try:
            if self.root.state() == "normal":
                self.settings["geometry"] = self.root.geometry()
            else:
                self.settings["geometry"] = f"{max(520, self._width)}x{max(0, self._height)}{self._pos}"
            self.settings.save()
        except Exception:
            pass
        end_high_res_timer()
        self.root.destroy()


# ---------------------------
# 16. ENTRY POINT
# ---------------------------

def main():
    root = tk.Tk()
    begin_high_res_timer()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
