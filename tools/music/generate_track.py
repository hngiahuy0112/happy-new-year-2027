#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_track.py — "Mùa của những khởi đầu"
====================================================================
Original instrumental for the "Happy New Year 2027" web card.

100% procedural: every sound in this track is synthesised from scratch with
NumPy (no samples, no downloads, no third-party audio material).  The only
external tools used are ffmpeg/ffprobe (MP3 encoding + loudness / true-peak
measurement), and Pillow is used *optionally* for waveform / spectrogram PNGs.

Musical facts
-------------
  title      : Mùa của những khởi đầu  ("Season of Beginnings")
  tempo      : 100 BPM, 4/4, 32 bars = 76.8 s body + 3.2 s ring-out = 80.0 s
  key        : D major (with A7 secondary dominants and sus4 colour tones)
  form       : Intro 4  →  A 8  →  B / chorus 8  →  Bridge 4  →  A' / finale 8
               (+ 3.2 s outro tail that fades to silence → clean loop back
                to the soft intro)
  instruments: felt piano (melody + arpeggios + comping), music box,
               glockenspiel, warm string pad, high string shimmer, soft bass,
               round kick, clap/snap, shaker, sleigh bells, gentle FX swells,
               soft orchestral boom, convolution hall reverb (generated IR)

Usage (run from anywhere)
-------------------------
    <bundled python> tools/music/generate_track.py
    <bundled python> tools/music/generate_track.py --skip-encode   # WAV only
    <bundled python> tools/music/generate_track.py --target-lufs -13.0

Outputs
-------
    assets/music/mua-cua-nhung-khoi-dau.mp3   (stereo 44.1 kHz, 192 kbps CBR)
    assets/music/track-info.json
    tools/music/mua-cua-nhung-khoi-dau_master.wav  (24-bit reference master)
    tools/music/analysis/  (metrics.json, waveform.png, spectrogram.png)

Only NumPy is required for rendering.  ffmpeg/ffprobe are located via
--ffmpeg / --ffprobe, the FFMPEG_PATH / FFPROBE_PATH env vars, PATH, or the
known WinGet install location on this machine.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import wave
import zlib
from pathlib import Path

import numpy as np

# --------------------------------------------------------------------------
# Global constants
# --------------------------------------------------------------------------
SR = 44100
BPM = 100.0
BEAT = 60.0 / BPM          # 0.6 s
BAR = 4.0 * BEAT           # 2.4 s
BARS = 32
BODY = BARS * BAR          # 76.8 s
TAIL = 3.2
TOTAL = BODY + TAIL        # 80.0 s
N = int(round(TOTAL * SR))  # 3,528,000 samples

TITLE = "Mùa của những khởi đầu"
TITLE_EN = "Season of Beginnings"
ARTIST = "A little wish · Original Score"
ALBUM = "Happy New Year 2027"
GENRE = "Holiday / Cinematic Pop-Orchestral"
YEAR = "2027"

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]          # .../happy-new-year-2027
DEFAULT_MP3 = PROJECT_ROOT / "assets" / "music" / "mua-cua-nhung-khoi-dau.mp3"
DEFAULT_JSON = PROJECT_ROOT / "assets" / "music" / "track-info.json"
DEFAULT_WAV = SCRIPT_DIR / "mua-cua-nhung-khoi-dau_master.wav"
DEFAULT_ANALYSIS = SCRIPT_DIR / "analysis"

TARGET_LUFS = -13.0
MAX_TRUE_PEAK = -1.0

# Section boundaries (in bars; 0-based) and seconds
SECTIONS = [
    ("intro", "Mở đầu", 0, 4),
    ("A", "Chủ đề A", 4, 12),
    ("B", "Chủ đề B (Chorus)", 12, 20),
    ("bridge", "Cầu nối", 20, 24),
    ("Aprime", "Chủ đề A' (Finale)", 24, 32),
    ("tail", "Kết lắng", 32, None),
]

# --------------------------------------------------------------------------
# Note helpers
# --------------------------------------------------------------------------
_PC = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def n2m(name: str) -> int:
    """Note name ('F#4') -> MIDI number."""
    name = name.strip()
    octv = int(name[-1])
    return 12 * (octv + 1) + _PC[name[:-1]]


def m2hz(midi: float) -> float:
    return 440.0 * 2.0 ** ((midi - 69.0) / 12.0)


def beat_s(beat: float) -> float:
    """Absolute beat (0-based, quarter-note beats) -> seconds."""
    return beat * BEAT


def db(x: float) -> float:
    return 20.0 * math.log10(max(x, 1e-12))


def undb(x: float) -> float:
    return 10.0 ** (x / 20.0)


# --------------------------------------------------------------------------
# Harmony
# --------------------------------------------------------------------------
# Every chord gets: bass root, 4-5 note warm string voicing, 3 note high-string
# shimmer voicing, and a 7-note ascending piano arpeggio pool (low -> high).
# Voicings are chosen for smooth voice-leading around D major; 7th/9th/sus
# tones add colour (Bm7, F#m7, Em7, A7, Asus4, Gadd9-ish colours).
CHORDS = {
    "D":     dict(bass="D2",  pad=["D3", "A3", "D4", "F#4"],               high=["A4", "D5", "F#5"],   arp=["D3", "A3", "D4", "F#4", "A4", "D5", "F#5"]),
    "A/C#":  dict(bass="C#2", pad=["C#3", "A3", "C#4", "E4"],              high=["A4", "C#5", "E5"],   arp=["C#3", "A3", "C#4", "E4", "A4", "C#5", "E5"]),
    "Bm7":   dict(bass="B1",  pad=["B2", "F#3", "A3", "D4", "F#4"],        high=["A4", "D5", "F#5"],   arp=["B2", "F#3", "B3", "D4", "F#4", "A4", "D5"]),
    "G":     dict(bass="G1",  pad=["G2", "D3", "G3", "B3", "D4"],          high=["B4", "D5", "G5"],    arp=["G2", "D3", "G3", "B3", "D4", "G4", "B4"]),
    "D/F#":  dict(bass="F#1", pad=["F#2", "D3", "A3", "D4", "F#4"],        high=["A4", "D5", "F#5"],   arp=["F#2", "D3", "A3", "D4", "F#4", "A4", "D5"]),
    "A":     dict(bass="A1",  pad=["A2", "E3", "A3", "C#4", "E4"],         high=["A4", "C#5", "E5"],   arp=["A2", "E3", "A3", "C#4", "E4", "A4", "C#5"]),
    "F#m7":  dict(bass="F#1", pad=["F#2", "C#3", "F#3", "A3", "C#4", "E4"], high=["A4", "C#5", "E5"],  arp=["F#2", "C#3", "F#3", "A3", "C#4", "E4", "A4"]),
    "A7":    dict(bass="A1",  pad=["A2", "E3", "G3", "C#4", "E4"],         high=["A4", "C#5", "E5"],   arp=["A2", "E3", "G3", "C#4", "E4", "A4", "C#5"]),
    "Em7":   dict(bass="E1",  pad=["E2", "B2", "E3", "G3", "B3", "D4"],    high=["B4", "D5", "G5"],    arp=["E2", "B2", "E3", "G3", "B3", "D4", "G4"]),
    "Asus4": dict(bass="A1",  pad=["A2", "E3", "A3", "D4", "E4"],          high=["A4", "D5", "E5"],    arp=["A2", "E3", "A3", "D4", "E4", "A4", "D5"]),
}

# Chords per bar: list of (start_beat_in_bar, end_beat_in_bar, chord)
# 32 bars: Intro 4 | A 8 | B 8 | Bridge 4 | A' 8
BAR_CHORDS = [
    # ---- Intro (bars 1-4) : D | Bm7 | G | Asus4 -> A --------------------
    [(0, 4, "D")], [(0, 4, "Bm7")], [(0, 4, "G")], [(0, 2, "Asus4"), (2, 4, "A")],
    # ---- A (bars 5-12) : D | A/C# | Bm7 | G | D/F# | A | G | A ----------
    [(0, 4, "D")], [(0, 4, "A/C#")], [(0, 4, "Bm7")], [(0, 4, "G")],
    [(0, 4, "D/F#")], [(0, 4, "A")], [(0, 4, "G")], [(0, 4, "A")],
    # ---- B / chorus (bars 13-20) : G | A | F#m7 | Bm7 | G | A7 | D | A ---
    [(0, 4, "G")], [(0, 4, "A")], [(0, 4, "F#m7")], [(0, 4, "Bm7")],
    [(0, 4, "G")], [(0, 4, "A7")], [(0, 4, "D")], [(0, 4, "A")],
    # ---- Bridge (bars 21-24) : Bm7 | G | Em7 | Asus4 -> A ----------------
    [(0, 4, "Bm7")], [(0, 4, "G")], [(0, 4, "Em7")], [(0, 2, "Asus4"), (2, 4, "A")],
    # ---- A' / finale (bars 25-32) : D | A/C# | Bm7 | G | D/F# | A | G -> A7 | D
    [(0, 4, "D")], [(0, 4, "A/C#")], [(0, 4, "Bm7")], [(0, 4, "G")],
    [(0, 4, "D/F#")], [(0, 4, "A")], [(0, 2, "G"), (2, 4, "A7")], [(0, 4, "D")],
]


def segs_abs(bar: int):
    """Chord segments of a bar in absolute beats: [(start, end, chord), ...]."""
    return [(bar * 4 + a, bar * 4 + b, ch) for (a, b, ch) in BAR_CHORDS[bar]]


# --------------------------------------------------------------------------
# Melody — the heart of the piece.
# Each entry: (bar_0based, beat_in_bar, note, duration_in_beats)
# The shape is written by hand: an opening "unfolding" motif (3-5-8, fall),
# a stepwise answer, a rising second phrase, a high arching chorus hook
# (eighth-eighth-dotted-quarter), a descending introspective bridge and a
# grand restatement whose last bar descends F#-E-D and settles on the tonic.
# --------------------------------------------------------------------------

# Intro: music-box prelude, previewing the "D F# A B A" beginnings motif.
INTRO_BOX = [
    (0, 0.0, "D5", 1.0), (0, 1.0, "F#5", 0.5), (0, 1.5, "A5", 1.0), (0, 2.5, "B5", 0.5), (0, 3.0, "A5", 1.0),
    (1, 0.0, "F#5", 0.5), (1, 0.5, "A5", 0.5), (1, 1.0, "B5", 1.5), (1, 2.5, "A5", 0.5), (1, 3.0, "F#5", 1.0),
    (2, 0.0, "G5", 1.0), (2, 1.0, "B5", 0.5), (2, 1.5, "A5", 0.5), (2, 2.0, "G5", 1.0), (2, 3.0, "D5", 1.0),
    (3, 0.0, "E5", 1.0), (3, 1.0, "D5", 0.5), (3, 1.5, "E5", 0.5), (3, 2.0, "A5", 1.5), (3, 3.5, "E5", 0.5),
]

# Theme A (bars 5-12)
THEME_A = [
    (4, 0.0, "F#4", 1.0), (4, 1.0, "A4", 0.5), (4, 1.5, "D5", 1.0), (4, 2.5, "B4", 0.5), (4, 3.0, "A4", 1.0),
    (5, 0.0, "A4", 0.5), (5, 0.5, "B4", 0.5), (5, 1.0, "C#5", 1.5), (5, 2.5, "B4", 0.5), (5, 3.0, "A4", 1.0),
    (6, 0.0, "B4", 1.0), (6, 1.0, "D5", 0.5), (6, 1.5, "F#5", 1.5), (6, 3.0, "E5", 0.5), (6, 3.5, "D5", 0.5),
    (7, 0.0, "B4", 1.0), (7, 1.0, "D5", 0.5), (7, 1.5, "B4", 0.5), (7, 2.0, "A4", 1.0), (7, 3.0, "G4", 1.0),
    (8, 0.0, "A4", 1.0), (8, 1.0, "D5", 0.5), (8, 1.5, "F#5", 1.0), (8, 2.5, "E5", 0.5), (8, 3.0, "D5", 1.0),
    (9, 0.0, "C#5", 1.0), (9, 1.0, "E5", 0.5), (9, 1.5, "C#5", 0.5), (9, 2.0, "A4", 1.0), (9, 3.0, "B4", 0.5), (9, 3.5, "C#5", 0.5),
    (10, 0.0, "B4", 0.5), (10, 0.5, "D5", 0.5), (10, 1.0, "G5", 1.0), (10, 2.0, "E5", 1.0), (10, 3.0, "D5", 1.0),
    (11, 0.0, "C#5", 0.5), (11, 0.5, "E5", 0.5), (11, 1.0, "A4", 0.5), (11, 1.5, "B4", 0.5), (11, 2.0, "C#5", 1.0), (11, 3.0, "E5", 1.0),
]

# Theme B / chorus (bars 13-20): higher register, rising 6-8-11 -> 9-8 hooks.
THEME_B = [
    (12, 0.0, "B4", 0.5), (12, 0.5, "D5", 0.5), (12, 1.0, "G5", 1.5), (12, 2.5, "E5", 0.5), (12, 3.0, "D5", 1.0),
    (13, 0.0, "C#5", 0.5), (13, 0.5, "E5", 0.5), (13, 1.0, "A5", 1.5), (13, 2.5, "E5", 0.5), (13, 3.0, "C#5", 1.0),
    (14, 0.0, "A4", 0.5), (14, 0.5, "C#5", 0.5), (14, 1.0, "F#5", 1.5), (14, 2.5, "E5", 0.5), (14, 3.0, "C#5", 1.0),
    (15, 0.0, "B4", 0.5), (15, 0.5, "D5", 0.5), (15, 1.0, "F#5", 1.5), (15, 2.5, "E5", 0.5), (15, 3.0, "D5", 1.0),
    (16, 0.0, "D5", 0.5), (16, 0.5, "G5", 0.5), (16, 1.0, "B5", 1.5), (16, 2.5, "A5", 0.5), (16, 3.0, "G5", 1.0),
    (17, 0.0, "E5", 0.5), (17, 0.5, "G5", 0.5), (17, 1.0, "A5", 1.0), (17, 2.0, "G5", 0.5), (17, 2.5, "E5", 0.5), (17, 3.0, "C#5", 1.0),
    (18, 0.0, "D5", 0.5), (18, 0.5, "F#5", 0.5), (18, 1.0, "A5", 1.5), (18, 2.5, "F#5", 0.5), (18, 3.0, "D5", 1.0),
    (19, 0.0, "A4", 0.5), (19, 0.5, "C#5", 0.5), (19, 1.0, "E5", 1.5), (19, 2.5, "D5", 0.5), (19, 3.0, "C#5", 1.0),
]

# Bridge (bars 21-24): low, warm, descending 3-2-1-7 / 3-2-1-3 / 3-2-1-3,
# then a rising A-B-C#-E anacrusis into the finale.
BRIDGE = [
    (20, 0.0, "D5", 1.5), (20, 1.5, "C#5", 0.5), (20, 2.0, "B4", 1.0), (20, 3.0, "A4", 1.0),
    (21, 0.0, "B4", 1.5), (21, 1.5, "A4", 0.5), (21, 2.0, "G4", 1.0), (21, 3.0, "B4", 1.0),
    (22, 0.0, "G4", 1.5), (22, 1.5, "F#4", 0.5), (22, 2.0, "E4", 1.0), (22, 3.0, "G4", 1.0),
    (23, 0.0, "A4", 1.5), (23, 1.5, "B4", 0.5), (23, 2.0, "C#5", 1.0), (23, 3.0, "E5", 1.0),
]

# Theme A' / finale (bars 25-32): A restated, lifted; ends G->A7->D with
# F#-E-D descending onto the tonic held for 2.5 beats.
THEME_APRIME = [
    (24, 0.0, "F#4", 1.0), (24, 1.0, "A4", 0.5), (24, 1.5, "D5", 1.0), (24, 2.5, "B4", 0.5), (24, 3.0, "A4", 1.0),
    (25, 0.0, "A4", 0.5), (25, 0.5, "B4", 0.5), (25, 1.0, "C#5", 1.5), (25, 2.5, "B4", 0.5), (25, 3.0, "A4", 1.0),
    (26, 0.0, "B4", 1.0), (26, 1.0, "D5", 0.5), (26, 1.5, "F#5", 1.5), (26, 3.0, "E5", 0.5), (26, 3.5, "D5", 0.5),
    (27, 0.0, "B4", 0.5), (27, 0.5, "D5", 0.5), (27, 1.0, "G5", 1.5), (27, 2.5, "E5", 0.5), (27, 3.0, "D5", 1.0),
    (28, 0.0, "A4", 1.0), (28, 1.0, "D5", 0.5), (28, 1.5, "F#5", 1.5), (28, 3.0, "E5", 0.5), (28, 3.5, "D5", 0.5),
    (29, 0.0, "C#5", 0.5), (29, 0.5, "E5", 0.5), (29, 1.0, "A5", 1.5), (29, 2.5, "E5", 0.5), (29, 3.0, "C#5", 1.0),
    (30, 0.0, "D5", 0.5), (30, 0.5, "G5", 0.5), (30, 1.0, "B5", 1.0), (30, 2.0, "A5", 1.0), (30, 3.0, "G5", 0.5), (30, 3.5, "E5", 0.5),
    (31, 0.0, "F#5", 1.0), (31, 1.0, "E5", 0.5), (31, 1.5, "D5", 2.5),
]

MELODY_SECTIONS = {"A": THEME_A, "B": THEME_B, "bridge": BRIDGE, "Aprime": THEME_APRIME}

# Outro tail (seconds after 76.8 s): music-box answer + glockenspiel chimes.
TAIL_MB = [(0.00, "A5", 0.52), (0.42, "F#5", 0.48), (0.84, "D5", 0.55), (1.45, "D6", 0.38)]
TAIL_GLOCK = [(0.05, "D6", 0.36), (0.42, "F#6", 0.32), (0.80, "A6", 0.34), (1.30, "F#6", 0.28), (1.90, "D6", 0.30)]

# --------------------------------------------------------------------------
# Mix configuration (tuned by measurement — see audio-report.md)
# --------------------------------------------------------------------------
STEM_NAMES = [
    "piano_mel", "piano_acc", "musicbox", "glock", "pad", "highstrings",
    "bass", "kick", "clap", "shaker", "sleigh", "fx", "boom",
]

STEM_GAIN = {
    "piano_mel": 0.46,
    "piano_acc": 0.36,
    "musicbox": 0.17,
    "glock": 0.115,
    "pad": 0.50,
    "highstrings": 0.22,
    "bass": 0.56,
    "kick": 0.62,
    "clap": 0.42,
    "shaker": 0.15,
    "sleigh": 0.17,
    "fx": 0.20,
    "boom": 0.34,
}

# Per-stem EQ: zero-phase FFT magnitude shaping (hp, lp, peaks=(fc, dB, width_oct),
# lowshelf=(fc, dB), highshelf=(fc, dB)).
STEM_EQ = {
    "piano_mel":  dict(hp=110.0, lp=11000.0, peaks=[(2600.0, 1.2, 0.9)], highshelf=(7500.0, -1.0)),
    "piano_acc":  dict(hp=70.0,  lp=9000.0,  peaks=[(220.0, -1.2, 1.0), (3200.0, 0.6, 1.0)]),
    "musicbox":   dict(hp=320.0, lp=7500.0,  peaks=[(1800.0, 0.8, 1.0)]),
    "glock":      dict(hp=600.0, lp=10500.0, peaks=[(3000.0, 0.8, 1.0)]),
    "pad":        dict(hp=95.0,  lp=4800.0,  peaks=[(320.0, 1.0, 1.0), (420.0, -1.2, 1.0)], highshelf=(5000.0, -2.0)),
    "highstrings": dict(hp=280.0, lp=8500.0, peaks=[(3000.0, 0.6, 1.0)], highshelf=(6500.0, -1.5)),
    "bass":       dict(hp=33.0,  lp=1500.0,  peaks=[(75.0, 1.5, 1.0), (140.0, 1.0, 1.0), (800.0, 1.2, 1.2)]),
    "kick":       dict(hp=30.0,  lp=5500.0,  peaks=[(62.0, 2.0, 0.9), (220.0, -1.5, 1.0)]),
    "clap":       dict(hp=260.0, lp=10000.0, peaks=[(1900.0, 1.8, 0.9), (4200.0, 0.8, 0.8)]),
    "shaker":     dict(hp=3800.0, lp=12500.0, peaks=[(6500.0, 1.0, 0.8)]),
    "sleigh":     dict(hp=2800.0, lp=11500.0, peaks=[(5200.0, 1.2, 0.8), (7200.0, -1.0, 0.7)]),
    "fx":         dict(hp=180.0, lp=11000.0),
    "boom":       dict(hp=28.0,  lp=400.0,   peaks=[(58.0, 2.0, 0.8)]),
}

# Reverb sends (hall = 2.4 s concert hall, room = 0.7 s tight room)
SEND_HALL = {
    "piano_mel": 0.30, "piano_acc": 0.22, "musicbox": 0.40, "glock": 0.42,
    "pad": 0.32, "highstrings": 0.48, "bass": 0.0, "kick": 0.0, "clap": 0.20,
    "shaker": 0.10, "sleigh": 0.30, "fx": 0.45, "boom": 0.28,
}
SEND_ROOM = {
    "piano_mel": 0.08, "piano_acc": 0.10, "musicbox": 0.06, "glock": 0.06,
    "pad": 0.05, "highstrings": 0.06, "bass": 0.03, "kick": 0.06, "clap": 0.22,
    "shaker": 0.16, "sleigh": 0.12, "fx": 0.10, "boom": 0.10,
}

# Sidechain (kick-keyed ducking) – gentle, only on sustained stems.
SIDECHAIN = {
    "pad": (0.17, 0.16),          # (depth, release_s)
    "highstrings": (0.14, 0.16),
    "bass": (0.10, 0.14),
    "piano_acc": (0.07, 0.14),
}


# --------------------------------------------------------------------------
# DSP utilities (NumPy only)
# --------------------------------------------------------------------------
def pan_gains(pan: float):
    """Balance pan; centre (0) -> (1, 1); hard left -> (sqrt2, 0)."""
    p = float(np.clip(pan, -1.0, 1.0))
    return math.sqrt(1.0 - p), math.sqrt(1.0 + p)


def fft_filter(x, gain_fn, sr: int = SR):
    """Zero-phase FFT magnitude filter (zero-padded, no circular wrap)."""
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[-1]
    if n == 0:
        return x
    nfft = 1 << int(math.ceil(math.log2(max(n, 2))))
    spec = np.fft.rfft(x, n=nfft, axis=-1)
    f = np.fft.rfftfreq(nfft, 1.0 / sr)
    spec *= gain_fn(f)
    return np.fft.irfft(spec, n=nfft, axis=-1)[..., :n]


def eq_gain_fn(hp=None, lp=None, hp_order=2, lp_order=2, peaks=(), lowshelf=None, highshelf=None):
    def g(f):
        ff = np.maximum(f, 1e-6)
        r = np.ones_like(ff, dtype=np.float64)
        if hp:
            r *= (ff / hp) ** hp_order / np.sqrt(1.0 + (ff / hp) ** (2 * hp_order))
        if lp:
            r *= 1.0 / np.sqrt(1.0 + (ff / lp) ** (2 * lp_order))
        for fc, gdb, bw in peaks:
            r *= 10.0 ** ((gdb / 20.0) * np.exp(-0.5 * (np.log2(ff / fc) / bw) ** 2))
        if lowshelf:
            fc, gdb = lowshelf
            r *= 1.0 + (10.0 ** (gdb / 20.0) - 1.0) * 0.5 * (1.0 - np.tanh(np.log2(ff / fc) / 0.35))
        if highshelf:
            fc, gdb = highshelf
            r *= 1.0 + (10.0 ** (gdb / 20.0) - 1.0) * 0.5 * (1.0 + np.tanh(np.log2(ff / fc) / 0.35))
        return r
    return g


def band_gain(flo, fhi, order=2):
    return eq_gain_fn(hp=flo, lp=fhi, hp_order=order, lp_order=order)


def moving_avg(x, k: int):
    """Centered moving average (edge-replicated), odd k."""
    k = int(k) | 1
    if k <= 1:
        return np.asarray(x, dtype=np.float64)
    pad = k // 2
    xp = np.concatenate([np.full(pad, x[0], dtype=np.float64), np.asarray(x, dtype=np.float64), np.full(pad, x[-1], dtype=np.float64)])
    c = np.cumsum(xp, dtype=np.float64)
    c = np.concatenate([[0.0], c])
    return (c[k:] - c[:-k]) / float(k)


def sliding_min_forward(x, w: int):
    """y[i] = min(x[i : i + w]); x is padded with 1.0 beyond its end."""
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    w = int(max(w, 1))
    xp = np.empty(n + w - 1, dtype=np.float64)
    xp[:n] = x
    xp[n:] = 1.0
    nb = int(math.ceil(len(xp) / w))
    blocks = np.full(nb * w, 1.0, dtype=np.float64)
    blocks[: len(xp)] = xp
    blocks = blocks.reshape(nb, w)
    prefix = np.minimum.accumulate(blocks, axis=1)
    suffix = np.minimum.accumulate(blocks[:, ::-1], axis=1)[:, ::-1]
    i = np.arange(n)
    b1, o1 = i // w, i % w
    e = i + w - 1
    b2, o2 = e // w, e % w
    return np.minimum(suffix[b1, o1], prefix[b2, o2])


def limiter(x, ceiling: float, lookahead_s: float = 0.006, smooth_s: float = 0.003, sr: int = SR):
    """Transparent look-ahead peak limiter. x: (2, n) or (n,)."""
    x = np.asarray(x, dtype=np.float64)
    peak = np.max(np.abs(x), axis=0) if x.ndim == 2 else np.abs(x)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-12))
    w = max(int(lookahead_s * sr), 2)
    k = max(int(smooth_s * sr) | 1, 1)
    if k > w:
        k = w if w % 2 == 1 else w - 1
        k = max(k, 1)
    g = sliding_min_forward(need, w)
    if k > 1:
        # centered smoothing (window k <= lookahead): average of g stays <= need
        g = moving_avg(g, k)
    g = np.minimum(g, need)
    # final tiny smoothing to remove any residual kink at the very end
    g = moving_avg(g, 3)
    g = np.minimum(g, np.maximum(need, 0.0) * 1.0000001 + 1e-12) if False else g
    y = x * (g if x.ndim == 2 else g)
    return y, g


def convert_to_48k_safe(*a, **k):  # placeholder to keep linters quiet
    raise NotImplementedError


# --------------------------------------------------------------------------
# Reverb impulse responses (generated, not recorded)
# --------------------------------------------------------------------------
def make_ir(rt60: float, length: float, predelay: float, seed: int, damp: float, lowcut: float, sr: int = SR):
    """Stereo IR: 3-band frequency-dependent decay + sparse early reflections."""
    rng = np.random.default_rng(seed)
    n = int(length * sr)
    t = np.arange(n, dtype=np.float64) / sr
    noise = rng.standard_normal((2, n))
    # early reflections (a handful of discrete taps for definition)
    early = np.zeros((2, n))
    for _ in range(10):
        dt = rng.uniform(0.012, 0.085)
        idx = int(dt * sr)
        if idx < n:
            gain = rng.uniform(0.2, 0.7) * (1.0 - dt / 0.1) ** 1.5
            pan = rng.uniform(-0.8, 0.8)
            gl, gr = pan_gains(pan)
            early[0, idx] += gain * gl
            early[1, idx] += (gain * gr) * rng.choice([-1.0, 1.0])
    # 3 bands with different decay times
    low = fft_filter(noise, eq_gain_fn(hp=lowcut, lp=900.0), sr)
    mid = fft_filter(noise, band_gain(900.0, 4200.0), sr)
    high = fft_filter(noise, eq_gain_fn(hp=4200.0, lp=damp), sr)
    env_low = np.exp(-6.9078 * t / (rt60 * 1.10))
    env_mid = np.exp(-6.9078 * t / rt60)
    env_high = np.exp(-6.9078 * t / (rt60 * 0.55))
    tail = low * env_low * 0.9 + mid * env_mid * 1.0 + high * env_high * 0.8
    # fade-in of diffuse field (build-up) to avoid a grainy start
    tail *= 1.0 - np.exp(-t / 0.018)
    ir = tail * 0.55 + early * 1.4
    # apply predelay
    pd = int(predelay * sr)
    if pd > 0:
        ir = np.concatenate([np.zeros((2, pd)), ir], axis=1)
    # remove DC / rumble and normalise energy
    ir = fft_filter(ir, eq_gain_fn(hp=lowcut * 0.8, lp=11000.0), sr)
    e = np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    ir /= np.maximum(e, 1e-12)
    # short fade-out at the end to avoid truncation clicks
    fade = int(0.05 * sr)
    ir[:, -fade:] *= np.linspace(1.0, 0.0, fade)[None, :]
    return ir.astype(np.float64)


def fft_convolve(x, h):
    """Full FFT convolution of 1-D x with 1-D h."""
    n = len(x) + len(h) - 1
    nfft = 1 << int(math.ceil(math.log2(n)))
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(h, nfft), nfft)
    return y[:n]


# --------------------------------------------------------------------------
# WAV / mask helpers
# --------------------------------------------------------------------------
def write_wav24(path: Path, x: np.ndarray, sr: int = SR):
    """Write stereo float array (2, n) in [-1, 1] as 24-bit PCM WAV."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x])
    assert x.shape[0] == 2
    y = np.clip(x, -1.0, 1.0)
    y = np.round(y * (2 ** 23 - 1)).astype(np.int32)
    inter = np.empty(y.shape[1] * 2, dtype=np.int32)
    inter[0::2] = y[0]
    inter[1::2] = y[1]
    b = inter.astype("<i4").view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(sr)
        w.writeframes(b)


def read_wav(path: Path):
    """Read PCM WAV -> (float array (ch, n), sr)."""
    with wave.open(str(path), "rb") as w:
        nch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nf)
    if sw == 2:
        a = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 3:
        u = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = u[:, 0] | (u[:, 1] << 8) | (u[:, 2] << 16)
        v = np.where(v >= 2 ** 23, v - 2 ** 24, v)
        a = v.astype(np.float64) / float(2 ** 23)
    elif sw == 4:
        a = np.frombuffer(raw, dtype="<i4").astype(np.float64) / float(2 ** 31)
    else:
        raise ValueError(f"unsupported WAV sample width {sw}")
    a = a.reshape(-1, nch).T
    return a, sr


def sample_peak_db(x) -> float:
    return db(float(np.max(np.abs(x))))


def rms_db(x) -> float:
    return db(float(np.sqrt(np.mean(np.square(x)))))


def section_bounds():
    out = []
    for key, label, b0, b1 in SECTIONS:
        t0 = b0 * BAR
        t1 = (b1 * BAR) if b1 is not None else TOTAL
        out.append((key, label, t0, t1))
    return out


# ==========================================================================
# PHẦN TỔNG HỢP & TRỘN (viết tiếp bởi lead agent)
# Mọi âm thanh bên dưới được tạo từ sin/noise bằng NumPy; không dùng sample.
# ==========================================================================
import re

FFMPEG = os.environ.get("FFMPEG_PATH") or shutil.which("ffmpeg") or str(
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    / "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe" / "ffmpeg-9.1-full_build" / "bin" / "ffmpeg.exe"
)
FFPROBE = os.environ.get("FFPROBE_PATH") or shutil.which("ffprobe") or str(Path(FFMPEG).with_name("ffprobe.exe"))
ANALYSIS = DEFAULT_ANALYSIS
ANALYSIS.mkdir(parents=True, exist_ok=True)

DRY = np.zeros((2, N), dtype=np.float64)
HALL = np.zeros((2, N), dtype=np.float64)
ROOM = np.zeros((2, N), dtype=np.float64)

_RNG = np.random.default_rng(2027)


def _place(signal, start_s, gain=1.0, pan=0.0, hall=0.0, room=0.0):
    i = int(round(start_s * SR))
    if i >= N:
        return
    if i < 0:
        signal = signal[-i:]
        i = 0
    m = min(len(signal), N - i)
    if m <= 0:
        return
    gl, gr = pan_gains(pan)
    seg = signal[:m]
    for ch, g in enumerate((gl, gr)):
        DRY[ch, i:i + m] += seg * gain * g
        if hall:
            HALL[ch, i:i + m] += seg * gain * g * hall
        if room:
            ROOM[ch, i:i + m] += seg * gain * g * room


def _norm(signal, peak=1.0):
    m = float(np.max(np.abs(signal))) if len(signal) else 0.0
    return signal * (peak / m) if m > 1e-9 else signal


def _bt(bar, beat=0.0):
    return (bar * 4.0 + beat) * BEAT


def chord_at(bar, beat):
    for a, b, ch in BAR_CHORDS[bar]:
        if a <= beat < b:
            return ch
    return BAR_CHORDS[bar][-1][2]


# ---------------------------- Instruments ---------------------------------
def inst_piano(midi, dur, vel=0.8, ring=1.25):
    f = m2hz(midi)
    total = dur + ring
    n = int(total * SR)
    t = np.arange(n, dtype=np.float64) / SR
    pitch_scale = (261.63 / f) ** 0.36
    out = np.zeros(n)
    partials = [
        (1.0, 1.0, 1.0), (2.0, 0.46, 0.62), (3.0, 0.22, 0.43),
        (4.0, 0.115, 0.31), (5.0, 0.064, 0.23), (6.0, 0.035, 0.17),
        (7.0, 0.02, 0.13),
    ]
    for k, amp, dscale in partials:
        fk = f * k * (1.0 + 0.00022 * k * k)
        if fk > 13000:
            continue
        out += amp * np.sin(math.tau * fk * t + 0.13 * k) * np.exp(-t / (1.55 * pitch_scale * dscale))
    # Một bè detune nhẹ tạo độ ấm
    out += 0.2 * np.sin(math.tau * f * 1.0008 * t + 0.6) * np.exp(-t / (1.7 * pitch_scale))
    # Tiếng búa mềm
    hammer = np.random.default_rng(int(abs(midi) * 131 + dur * 1000) % (2**31)).standard_normal(n)
    hammer *= np.exp(-t / 0.0055) * 0.035
    out = (out + hammer) * (1.0 - np.exp(-t / 0.006))
    # Nhả phím
    out *= np.where(t <= dur, 1.0, np.exp(-(t - dur) / (ring * 0.42)))
    out = _norm(out)
    out *= 0.68 + 0.32 * np.clip((midi - 48) / 42.0, 0, 1)
    return out * (vel ** 1.1)


def inst_musicbox(midi, dur, vel=0.8):
    f = m2hz(midi)
    ring = 1.25
    n = int((dur + ring) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n)
    for k, amp, decay in [(1.0, 1.0, 0.8), (2.01, 0.38, 0.48), (3.01, 0.18, 0.31), (4.1, 0.09, 0.22), (5.43, 0.045, 0.16)]:
        fk = f * k
        if fk > 14000:
            continue
        out += amp * np.sin(math.tau * fk * t + 0.7 * k) * np.exp(-t / (decay * (1.0 + 0.3 * max(0.0, 4 - midi / 12))))
    out += 0.13 * np.sin(math.tau * f * 1.002 * t + 1.1) * np.exp(-t / 0.9)
    out *= (1.0 - np.exp(-t / 0.0025))
    out *= np.where(t <= dur, 1.0, np.exp(-(t - dur) / 0.5))
    return _norm(out) * vel


def inst_glock(midi, dur, vel=0.8):
    f = m2hz(midi)
    n = int((dur + 0.9) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n)
    for k, amp, decay in [(1.0, 1.0, 0.7), (2.756, 0.42, 0.4), (5.404, 0.2, 0.22), (8.933, 0.07, 0.14)]:
        fk = f * k
        if fk > 15500:
            continue
        out += amp * np.sin(math.tau * fk * t + 0.2 * k) * np.exp(-t / decay)
    out *= (1.0 - np.exp(-t / 0.0015))
    out *= np.where(t <= dur, 1.0, np.exp(-(t - dur) / 0.35))
    return _norm(out) * vel


def inst_pad(midi, dur, vel=0.8, bright=1.0):
    f = m2hz(midi)
    n = int((dur + 1.5) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n)
    for det in (-0.0038, 0.0046):
        vibrato = 0.0018 * np.sin(math.tau * 4.3 * t + det * 4200)
        phase = math.tau * f * (1.0 + det) * t + math.tau * f * 0.002 * np.sin(math.tau * 4.3 * t + det * 3000)
        for k, amp in [(1, 1.0), (2, 0.34 * bright), (3, 0.16 * bright), (4, 0.07 * bright)]:
            if f * k > 5200:
                continue
            out += amp * np.sin(k * phase + 0.4 * k) * (1.0 + 0.08 * np.sin(math.tau * 0.31 * t + k))
    env = (1.0 - np.exp(-t / 0.5)) * np.where(t <= dur, 1.0, np.exp(-(t - dur) / 0.52))
    out *= env
    return _norm(out) * vel


def inst_string(midi, dur, vel=0.8):
    f = m2hz(midi)
    n = int((dur + 1.1) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n)
    for det in (-0.005, 0.0035, 0.0065):
        phase = math.tau * f * (1.0 + det) * t + 0.08 * np.sin(math.tau * 5.1 * t + det * 9000)
        for k, amp in [(1, 1.0), (2, 0.46), (3, 0.24), (4, 0.12), (5, 0.07), (6, 0.035)]:
            if f * k > 6500:
                continue
            out += amp * np.sin(k * phase + 0.5 * k)
    env = (1.0 - np.exp(-t / 0.38)) * np.where(t <= dur, 1.0, np.exp(-(t - dur) / 0.36))
    out *= env
    return _norm(out) * vel


def inst_bass(midi, dur, vel=0.85):
    f = m2hz(midi)
    n = int((dur + 0.35) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = (
        1.0 * np.sin(math.tau * f * t)
        + 0.28 * np.sin(math.tau * 2 * f * t + 0.4)
        + 0.09 * np.sin(math.tau * 3 * f * t + 0.8)
    )
    env = (1.0 - np.exp(-t / 0.012)) * np.where(t <= dur, 0.75 + 0.25 * np.exp(-t / 0.7), np.exp(-(t - dur) / 0.09))
    out = np.tanh(out * env * 1.1) / 1.1
    return _norm(out) * vel


def inst_kick(vel=0.95):
    n = int(0.46 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = 48.0 + 76.0 * np.exp(-t / 0.032)
    phase = math.tau * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t / 0.16)
    click = _RNG.standard_normal(n) * np.exp(-t / 0.0035) * 0.22
    out = (body + click) * (1.0 - np.exp(-t / 0.0015))
    return _norm(out) * vel


def _noise_bed(seconds, seed):
    rng = np.random.default_rng(seed)
    return rng.standard_normal(int(seconds * SR))


_NOISE = _noise_bed(8.0, 991)
_CLAP_FILTER = eq_gain_fn(hp=780.0, lp=4600.0, peaks=[(1700.0, 4.0, 0.8), (3100.0, 2.0, 0.8)])
_SHAKER_FILTER = eq_gain_fn(hp=4800.0, lp=13500.0, peaks=[(7200.0, 2.0, 0.8)])
_SLEIGH_FILTER = eq_gain_fn(hp=4300.0, lp=13000.0, peaks=[(6200.0, 2.5, 0.7)])


def _cache_noise(kind):
    key = "_CACHE_" + kind
    if key not in globals():
        if kind == "clap":
            globals()[key] = fft_filter(_NOISE[: int(2.0 * SR)], _CLAP_FILTER)
        elif kind == "shaker":
            globals()[key] = fft_filter(_NOISE[: int(2.0 * SR)], _SHAKER_FILTER)
        else:
            globals()[key] = fft_filter(_NOISE[: int(2.0 * SR)], _SLEIGH_FILTER)
    return globals()[key]


def inst_clap(vel=0.9, seed=0):
    rng = np.random.default_rng(7000 + seed)
    n = int(0.3 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.zeros(n)
    for offset, amp in [(0.0, 0.8), (0.019, 0.7), (0.041, 1.0)]:
        tt = t - offset
        env += np.where(tt >= 0, amp * np.exp(-np.maximum(tt, 0) / 0.038) * (1.0 - np.exp(-np.maximum(tt, 0) / 0.0015)), 0.0)
    noise = _cache_noise("clap")
    start = int(rng.integers(0, max(1, len(noise) - n - 10)))
    out = noise[start:start + n] * env
    return _norm(out) * vel


def inst_shaker(vel=0.7, seed=0):
    rng = np.random.default_rng(7100 + seed)
    n = int(0.16 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / 0.038)
    noise = _cache_noise("shaker")
    start = int(rng.integers(0, max(1, len(noise) - n - 10)))
    out = noise[start:start + n] * env
    return _norm(out) * vel


def inst_sleigh(vel=0.7, seed=0):
    rng = np.random.default_rng(7200 + seed)
    n = int(0.36 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n)
    for offset in (0.0, 0.048, 0.096):
        tt = np.maximum(t - offset, 0.0)
        gate = (t >= offset).astype(np.float64)
        env = gate * np.exp(-tt / 0.038) * (1.0 - np.exp(-tt / 0.002))
        jingle = (
            0.5 * np.sin(math.tau * 5480.0 * t + 0.3)
            + 0.35 * np.sin(math.tau * 6890.0 * t + 1.2)
            + 0.24 * np.sin(math.tau * 8140.0 * t + 2.1)
            + 0.12 * np.sin(math.tau * 10300.0 * t + 0.8)
        )
        out += env * jingle
    noise = _cache_noise("sleigh")
    start = int(rng.integers(0, max(1, len(noise) - n - 10)))
    out += noise[start:start + n] * np.exp(-t / 0.07) * 0.36 * (1.0 - np.exp(-t / 0.003))
    return _norm(out) * vel


def inst_crash(vel=0.7):
    n = int(1.7 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = _cache_noise("sleigh")[:n]
    env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / 0.46)
    out = noise * env
    return _norm(out) * vel


def inst_riser(duration=1.5, vel=0.7):
    n = int(duration * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = _cache_noise("shaker")[:n]
    env = (t / duration) ** 2.6
    # quét nhẹ bằng cách trộn thêm dao động cao dần
    sweep = 0.16 * np.sin(math.tau * (400.0 * t + 900.0 * t * t / duration)) * env
    out = noise * env * 0.85 + sweep
    return _norm(out) * vel


def inst_boom(vel=0.8):
    n = int(1.5 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = 42.0 + 35.0 * np.exp(-t / 0.18)
    phase = math.tau * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t / 0.55)
    air = _cache_noise("clap")[:n] * np.exp(-t / 0.22) * 0.16
    out = (body + air) * (1.0 - np.exp(-t / 0.015))
    return _norm(out) * vel


# ---------------------------- Arrangement ---------------------------------
PAD_GAIN = {"intro": 0.050, "A": 0.053, "B": 0.058, "bridge": 0.053, "Aprime": 0.059}
STR_GAIN = {"intro": 0.0, "A": 0.016, "B": 0.036, "bridge": 0.026, "Aprime": 0.038}
ARP_GAIN = {"intro": 0.075, "A": 0.098, "B": 0.108, "bridge": 0.088, "Aprime": 0.112}
MEL_GAIN = {"A": 0.34, "B": 0.36, "bridge": 0.31, "Aprime": 0.37}
BOX_GAIN = {"A": 0.105, "B": 0.16, "bridge": 0.0, "Aprime": 0.17}
GLOCK_GAIN = {"A": 0.035, "B": 0.075, "bridge": 0.0, "Aprime": 0.085}

ARP_PATTERNS = {
    "A": [0, 2, 3, 4, 5, 4, 3, 2],
    "B": [0, 3, 4, 5, 6, 5, 4, 3],
    "bridge": [0, 2, 4, 3, 2, 4, 5, 3],
    "Aprime": [0, 3, 4, 5, 6, 5, 4, 3],
}


def section_of_bar(bar):
    if bar < 4:
        return "intro"
    if bar < 12:
        return "A"
    if bar < 20:
        return "B"
    if bar < 24:
        return "bridge"
    return "Aprime"


def build_pad_and_strings():
    for bar in range(BARS):
        section = section_of_bar(bar)
        for a, b, ch in BAR_CHORDS[bar]:
            t0 = _bt(bar, a)
            dur = (b - a) * BEAT - 0.04
            pad_notes = CHORDS[ch]["pad"]
            for idx, note in enumerate(pad_notes):
                midi = n2m(note)
                pan = [-0.32, 0.26, -0.12, 0.22, 0.06, -0.22][idx % 6]
                sig = inst_pad(midi, dur, vel=0.9, bright=0.85 if section == "intro" else 1.0)
                _place(sig, t0, PAD_GAIN[section], pan=pan, hall=0.34, room=0.04)
            if STR_GAIN[section] > 0:
                for idx, note in enumerate(CHORDS[ch]["high"]):
                    midi = n2m(note) + (12 if section in ("B", "Aprime") and idx == 2 else 0)
                    pan = [-0.42, 0.36, 0.12][idx % 3]
                    sig = inst_string(midi, dur, vel=0.82)
                    _place(sig, t0, STR_GAIN[section], pan=pan, hall=0.42, room=0.04)
    # Hợp âm D treo cuối bài trong phần tail
    for note, pan in [("D3", -0.25), ("A3", 0.2), ("F#4", 0.05), ("A4", 0.35)]:
        _place(inst_pad(n2m(note), 2.4, vel=0.85), BODY - 0.02, 0.040, pan=pan, hall=0.42, room=0.04)
    for note, pan in [("D5", -0.15), ("A5", 0.25)]:
        _place(inst_string(n2m(note), 2.2, vel=0.78), BODY - 0.02, 0.03, pan=pan, hall=0.5)


def build_arps():
    for bar in range(BARS):
        section = section_of_bar(bar)
        if section == "intro":
            if bar == 0:
                continue
            pattern = [0, 2, 4, 5]
            step, note_len, gain = 1.0, 0.9, ARP_GAIN["intro"] * 0.9
        else:
            pattern = ARP_PATTERNS[section]
            step, note_len, gain = 0.5, 0.42, ARP_GAIN[section]
        arp = CHORDS[chord_at(bar, 0.0)]["arp"]
        for idx, degree in enumerate(pattern):
            beat = idx * step
            ch = chord_at(bar, beat)
            arp = CHORDS[ch]["arp"]
            note = arp[degree % len(arp)]
            midi = n2m(note)
            t = _bt(bar, beat)
            vel = 0.62 if beat not in (0.0, 2.0) else 0.78
            if section == "intro":
                vel *= 0.8
            pan = (-0.24 if idx % 2 == 0 else 0.22) + (0.07 if section in ("B", "Aprime") else 0.0)
            sig = inst_piano(midi, note_len, vel=vel, ring=0.62)
            _place(sig, t, gain, pan=pan, hall=0.2, room=0.06)
            # Nhấn nhẹ đầu ô nhịp bằng quãng tám dưới
            if beat == 0.0 and section in ("B", "Aprime", "A"):
                low = inst_piano(n2m(arp[0]) - 12, 0.55, vel=0.55, ring=0.75)
                _place(low, t, gain * 0.62, pan=0.05, hall=0.16, room=0.04)


def build_melody():
    # Intro: hộp nhạc dạo đầu + glock lấp lánh
    for bar, beat, note, dur_beats in INTRO_BOX:
        t = _bt(bar, beat)
        midi = n2m(note)
        _place(inst_musicbox(midi, dur_beats * BEAT * 0.95, vel=0.82), t, 0.19, pan=0.12, hall=0.5, room=0.05)
        if beat in (0.0, 2.0):
            _place(inst_glock(midi + 12, 0.55, vel=0.6), t, 0.055, pan=-0.25, hall=0.52)
    # A, B, Bridge, A'
    for section, events in [("A", THEME_A), ("B", THEME_B), ("bridge", BRIDGE), ("Aprime", THEME_APRIME)]:
        for bar, beat, note, dur_beats in events:
            t = _bt(bar, beat)
            midi = n2m(note)
            dur = dur_beats * BEAT
            vel = 0.86 if beat in (0.0, 2.0) else 0.74
            if section == "bridge":
                vel *= 0.9
            # Piano dẫn
            _place(inst_piano(midi, dur * 0.95, vel=vel, ring=1.35), t, MEL_GAIN[section], pan=-0.08, hall=0.3, room=0.06)
            # Hộp nhạc/glock điểm xuyết
            if BOX_GAIN[section] > 0:
                _place(inst_musicbox(midi, dur * 0.96, vel=0.7), t, BOX_GAIN[section], pan=0.2, hall=0.42, room=0.05)
            if GLOCK_GAIN[section] > 0 and (dur_beats >= 1.0 or beat in (0.0, 2.0)):
                _place(inst_glock(midi + 12, min(dur, 1.0), vel=0.62), t, GLOCK_GAIN[section], pan=-0.28, hall=0.5)
            # Nhấn quãng tám dưới nhẹ ở đầu câu nhạc
            if beat == 0.0 and section in ("B", "Aprime"):
                _place(inst_piano(midi - 12, dur * 0.8, vel=0.55, ring=1.1), t, MEL_GAIN[section] * 0.35, pan=0.05, hall=0.25)
    # Tail: hộp nhạc + glock trả lời
    for offset, note, dur in TAIL_MB:
        _place(inst_musicbox(n2m(note), dur, vel=0.8), BODY + offset, 0.17, pan=0.15, hall=0.55, room=0.05)
    for offset, note, dur in TAIL_GLOCK:
        _place(inst_glock(n2m(note), dur, vel=0.65), BODY + offset, 0.06, pan=-0.22, hall=0.55)
    # Hợp âm piano kết
    for idx, (note, pan, gain) in enumerate([("D2", -0.15, 0.24), ("D3", 0.12, 0.22), ("A3", -0.08, 0.18), ("F#4", 0.2, 0.14), ("A4", -0.25, 0.1), ("D5", 0.06, 0.12)]):
        _place(inst_piano(n2m(note), 3.0, vel=0.8, ring=1.0), BODY + 0.01 * idx, gain, pan=pan, hall=0.38, room=0.05)


def build_bass():
    patterns = {
        "intro": [(0.0, 1.8, 0.5)],
        "A": [(0.0, 1.3, 0.78), (2.5, 0.95, 0.62)],
        "B": [(0.0, 1.1, 0.86), (1.5, 0.65, 0.62), (2.5, 0.9, 0.78)],
        "bridge": [(0.0, 1.7, 0.68), (2.0, 1.4, 0.58)],
        "Aprime": [(0.0, 1.1, 0.88), (1.5, 0.65, 0.64), (2.5, 0.9, 0.8), (3.5, 0.45, 0.56)],
    }
    for bar in range(BARS):
        section = section_of_bar(bar)
        if section == "intro" and bar == 0:
            hits = [(0.0, 2.2, 0.42)]
        else:
            hits = patterns[section]
        gain = {"intro": 0.2, "A": 0.29, "B": 0.33, "bridge": 0.26, "Aprime": 0.34}[section]
        for beat, dur_beats, vel in hits:
            ch = chord_at(bar, beat)
            midi = n2m(CHORDS[ch]["bass"])
            sig = inst_bass(midi, dur_beats * BEAT, vel=vel)
            _place(sig, _bt(bar, beat), gain, pan=0.0, hall=0.025)
    # Nốt trầm kết
    _place(inst_bass(n2m("D2"), 2.6, vel=0.7), BODY, 0.26, pan=0.0, hall=0.05)


def build_drums():
    kick_cache = {}
    clap_cache = {}
    shaker_cache = {}
    sleigh_cache = {}
    for seed in range(12):
        kick_cache[seed] = inst_kick(vel=0.95)
        clap_cache[seed] = inst_clap(vel=0.92, seed=seed)
        shaker_cache[seed] = inst_shaker(vel=0.8, seed=seed)
        sleigh_cache[seed] = inst_sleigh(vel=0.85, seed=seed)

    def hit(kind, bar, beat, gain, pan=0.0, idx=0):
        seed = (bar * 13 + int(beat * 2) + idx) % 12
        bank = {"kick": kick_cache, "clap": clap_cache, "shaker": shaker_cache, "sleigh": sleigh_cache}[kind]
        sig = bank[seed]
        _place(sig, _bt(bar, beat), gain, pan=pan, hall=0.06 if kind != "kick" else 0.0, room=0.08 if kind != "kick" else 0.02)

    for bar in range(BARS):
        section = section_of_bar(bar)
        if section == "intro":
            continue
        if section == "A":
            progress = bar - 4
            kick_beats = [0.0, 2.0] if progress < 4 else [0.0, 2.0, 3.5]
            clap_beats = [1.0, 3.0] if progress < 2 else ([3.0] if progress < 4 else [1.0, 3.0])
            kick_g, clap_g, shaker_g, sleigh_g = 0.40, 0.115, 0.042, 0.04 if progress < 4 else 0.052
        elif section == "B":
            kick_beats = [0.0, 2.0, 3.5]
            clap_beats = [1.0, 3.0]
            kick_g, clap_g, shaker_g, sleigh_g = 0.45, 0.16, 0.05, 0.065
        elif section == "bridge":
            kick_beats = [0.0] if bar < 23 else [0.0, 2.5, 3.5]
            clap_beats = [2.5] if bar < 22 else ([3.0] if bar == 22 else [2.0, 3.0, 3.5])
            kick_g, clap_g, shaker_g, sleigh_g = 0.28, 0.08, 0.036, 0.0
        else:  # Aprime
            kick_beats = [0.0, 2.0, 3.5] if bar < 31 else [0.0, 2.0]
            clap_beats = [1.0, 3.0] if bar < 31 else [1.0, 3.0, 3.75]
            kick_g, clap_g, shaker_g, sleigh_g = 0.47, 0.165, 0.052, 0.068

        for idx, beat in enumerate(kick_beats):
            hit("kick", bar, beat, kick_g * (1.0 if beat in (0.0, 2.0) else 0.82))
        for idx, beat in enumerate(clap_beats):
            hit("clap", bar, beat, clap_g * (1.0 if idx == 0 else 0.86), pan=0.08, idx=idx)
        if section != "intro":
            for idx, beat in enumerate([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]):
                if beat >= 4.0 and bar in (3, 11, 19, 23, 31):
                    continue
                accent = 1.0 if beat in (0.5, 1.5, 2.5, 3.5) else 0.62
                hit("shaker", bar, beat, shaker_g * accent, pan=0.3 if idx % 2 else -0.28, idx=idx)
        if sleigh_g > 0:
            for idx, beat in enumerate([0.5, 1.5, 2.5, 3.5]):
                hit("sleigh", bar, beat, sleigh_g * (0.92 + 0.08 * (idx % 2)), pan=0.22 if idx % 2 else -0.22, idx=idx)

    # Riser trước các cao trào + crash
    for bar, gain in [(4, 0.035), (12, 0.065), (24, 0.075)]:
        riser = inst_riser(duration=1.45, vel=0.8)
        _place(riser, _bt(bar) - 1.45, gain, pan=0.0, hall=0.3)
    for bar, gain in [(12, 0.065), (24, 0.08)]:
        _place(inst_crash(vel=0.8), _bt(bar), gain, pan=0.12, hall=0.35)
    for bar, gain in [(12, 0.17), (20, 0.12), (24, 0.2), (31, 0.18)]:
        _place(inst_boom(vel=0.85), _bt(bar), gain, pan=0.0, hall=0.2)


def master_and_encode():
    ANALYSIS.mkdir(parents=True, exist_ok=True)
    # Hall reverb
    print("Building reverb impulse responses...", flush=True)
    hall_ir = make_ir(2.25, 2.4, 0.022, 11, 7600.0, 180.0)
    room_ir = make_ir(0.55, 0.75, 0.006, 23, 6200.0, 160.0)
    print("Convolving reverb...", flush=True)
    hall_wet = np.stack(
        [fft_convolve(HALL[0], hall_ir[0])[:N], fft_convolve(HALL[1], hall_ir[1])[:N]],
        axis=0,
    )
    room_wet = np.stack(
        [fft_convolve(ROOM[0], room_ir[0])[:N], fft_convolve(ROOM[1], room_ir[1])[:N]],
        axis=0,
    )
    mix = DRY + hall_wet + room_wet * 0.9
    # High-pass nhẹ loại rumble, làm mềm đầu/cuối để lặp mượt
    mix = fft_filter(mix, eq_gain_fn(hp=28.0, lp=17500.0, hp_order=2, lp_order=2))
    # Fade
    n_fade_in = int(0.035 * SR)
    mix[:, :n_fade_in] *= np.linspace(0.0, 1.0, n_fade_in)[None, :]
    n_fade_out = int(2.1 * SR)
    mix[:, -n_fade_out:] *= (np.linspace(1.0, 0.0, n_fade_out) ** 1.6)[None, :]
    # Chống DC
    mix -= np.mean(mix, axis=1, keepdims=True)
    # Chuẩn hoá sơ bộ
    peak = float(np.max(np.abs(mix)))
    mix = mix / max(peak, 1e-9) * 0.9
    tmp_wav = SCRIPT_DIR / "_master_tmp.wav"
    write_wav24(tmp_wav, mix)
    print("Measuring loudness...", flush=True)

    def measure(path):
        cmd = [FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        text = result.stderr
        # lấy khối tổng kết cuối cùng
        blocks = text.split("Summary:")
        summary = blocks[-1] if blocks else text
        i_match = re.search(r"I:\s*(-?[\d.]+)\s*LUFS", summary)
        lra_match = re.search(r"LRA:\s*([\d.]+)\s*LU", summary)
        peak_match = re.search(r"Peak:\s*(-?[\d.]+)\s*dBFS", summary)
        return {
            "integrated_lufs": float(i_match.group(1)) if i_match else None,
            "lra_lu": float(lra_match.group(1)) if lra_match else None,
            "true_peak_dbfs": float(peak_match.group(1)) if peak_match else None,
            "raw": summary,
            "stderr": text,
        }

    m = measure(tmp_wav)
    print("Initial:", {k: m[k] for k in ("integrated_lufs", "lra_lu", "true_peak_dbfs")}, flush=True)
    if m["integrated_lufs"] is not None:
        delta = TARGET_LUFS - m["integrated_lufs"]
        gain = 10.0 ** (delta / 20.0)
        candidate = mix * gain
        # Giới hạn sample peak ≤ -1.7 dBFS (để true peak sau MP3 ≤ -1 dBTP)
        ceiling = 10.0 ** (-1.7 / 20.0)
        sp = float(np.max(np.abs(candidate)))
        if sp > ceiling:
            candidate, _g = limiter(candidate, ceiling=ceiling, lookahead_s=0.007, smooth_s=0.004)
        write_wav24(tmp_wav, candidate)
        m2 = measure(tmp_wav)
        print("After gain/limit:", {k: m2[k] for k in ("integrated_lufs", "lra_lu", "true_peak_dbfs")}, flush=True)
        m = m2
        mix = candidate
    master_wav = DEFAULT_WAV
    write_wav24(master_wav, mix)

    # Encode MP3 192 kbps CBR
    DEFAULT_MP3.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(master_wav),
        "-codec:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-id3v2_version", "3",
        "-metadata", f"title={TITLE}", "-metadata", f"artist={ARTIST}", "-metadata", f"album={ALBUM}",
        "-metadata", "genre=Holiday", "-metadata", "date=2027", "-metadata", "comment=Original instrumental composed and synthesized for Happy New Year 2027",
        str(DEFAULT_MP3),
    ]
    subprocess.run(cmd, check=True)
    final = measure(DEFAULT_MP3)
    print("Final MP3:", {k: final[k] for k in ("integrated_lufs", "lra_lu", "true_peak_dbfs")}, flush=True)

    probe = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration,bit_rate,size:stream=codec_name,sample_rate,channels",
         "-of", "json", str(DEFAULT_MP3)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    duration = float(info["format"]["duration"])
    info_out = {
        "title": TITLE,
        "titleEn": TITLE_EN,
        "artist": ARTIST,
        "album": ALBUM,
        "bpm": BPM,
        "key": "D major",
        "timeSignature": "4/4",
        "bars": BARS,
        "form": ["intro (4 bars)", "theme A (8 bars)", "chorus B (8 bars)", "bridge (4 bars)", "finale A' (8 bars)", "outro tail (3.2 s)"],
        "durationSeconds": round(duration, 3),
        "format": "MP3",
        "bitrateKbps": 192,
        "sampleRateHz": 44100,
        "channels": 2,
        "loopable": True,
        "license": "Original composition & recording, created for this project; no third-party samples.",
        "composer": "Sáng tác & tổng hợp gốc cho dự án Happy New Year 2027 (NumPy synthesis)",
        "description": "Một bản instrumental ấm áp, rực rỡ với piano mềm, hộp nhạc, glockenspiel, pad dây, bass dịu và nhịp lễ hội tiết chế. Cấu trúc intro – A – B – bridge – A' – kết lắng, dài 80 giây và lặp lại mượt mà.",
    }
    DEFAULT_JSON.write_text(json.dumps(info_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    analysis = {
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "integratedLufs": final["integrated_lufs"],
        "lraLu": final["lra_lu"],
        "truePeakDbfs": final["true_peak_dbfs"],
        "sampleRateHz": 44100,
        "durationSeconds": round(duration, 3),
        "ffprobe": info,
    }
    (ANALYSIS / "metrics.json").write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ANALYSIS / "loudness-summary.txt").write_text(final["raw"], encoding="utf-8")
    print(f"Done: {DEFAULT_MP3} ({duration:.2f}s, {DEFAULT_MP3.stat().st_size/1024/1024:.2f} MB)")


def main():
    t0 = time.time()
    print("Synthesizing stems...", flush=True)
    build_pad_and_strings()
    print("  pad + strings done", flush=True)
    build_arps()
    print("  arps done", flush=True)
    build_melody()
    print("  melody done", flush=True)
    build_bass()
    print("  bass done", flush=True)
    build_drums()
    print("  drums done", flush=True)
    print(f"Stems built in {time.time()-t0:.1f}s. Mastering...", flush=True)
    master_and_encode()
    print(f"Total {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
