<div align="center">

# 🧭 Travel Atlas Reels — 2026

**An illustrated, vintage-cartography portrait film & 3D motion-design pipeline**
*12 Journeys · 7 Countries · 65 Legs — rendered procedurally in Python, Cairo, NumPy & FFmpeg*

<p>
  <img src="https://img.shields.io/badge/Resolution-1080×1920%20@%2030fps-132e35?style=flat-square" alt="Resolution">
  <img src="https://img.shields.io/badge/Python-3.11+-b89242?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Graphics-Cairo%20%2B%20NumPy-9b2615?style=flat-square" alt="Cairo + NumPy">
  <img src="https://img.shields.io/badge/Audio-FFmpeg%202--Pass%20--14%20LUFS-2f4f4f?style=flat-square" alt="FFmpeg Mastering">
</p>

<br>

<img src="assets/preview.gif" width="360" alt="Travel Atlas 2026 animated preview — 3D unfolding parchment folio, animated rail & cruise routes, and wax-sealed closing bookend">

</div>

---

## ✨ Highlights

<table>
  <tr>
    <td align="center" width="25%">
      <img src="assets/still-intro.png" alt="3D Unfolding Parchment Folio Intro"><br>
      <sub><b>3D Unfolding Atlas</b><br>Perspective hinge fold on walnut desk</sub>
    </td>
    <td align="center" width="25%">
      <img src="assets/still-spain.png" alt="Spain by Rail animated route"><br>
      <sub><b>Spain by High-Speed Rail</b><br>Illustrated parchment cartography</sub>
    </td>
    <td align="center" width="25%">
      <img src="assets/still-alaska.png" alt="Alaska Disney Wonder cruise route"><br>
      <sub><b>Alaska by Sea</b><br>Inside Passage &amp; Disney Wonder</sub>
    </td>
    <td align="center" width="25%">
      <img src="assets/still-outro.png" alt="Wax-sealed closed folio outro"><br>
      <sub><b>Wax-Sealed Bookend</b><br>3D sculpted crimson seal finale</sub>
    </td>
  </tr>
</table>

---

## 🗺️ What This Project Does

**Travel Atlas Reels** turns a structured travel itinerary (`Atlas-2026.json`) into a vertical `1080 × 1920` animated travelogue styled after a classic 20th-century engraved atlas—complete with hand-styled coastlines, relief shading, moving planes/trains/ships/ATVs, boarding-pass ticket cards, 3D paper-folding bookends, and frame-locked broadcast audio mastering.

### Core Modules
- **Cartography & Film Engine (`maps.py`, `art.py`, `film.py`, `shots.py`)** — Renders parchment basemaps from Natural Earth vector outlines (`boundaries.npz`), custom vintage compasses/cartouches/vehicles, camera pans, and animated route paths at 30 fps for both a **59.5s Highlights Reel** (38 legs) and an **89.8s Full Cut** (all 65 legs).
- **3D Perspective Bookends (`build_pro_bookends.py`)** — Uses closed-form horizontal-hinge 3D perspective inversion in vectorized NumPy to render:
  - A procedural quarter-sawn **dark walnut cartographer's desk** under a warm overhead lamp spotlight.
  - Aged, fiber-textured **parchment folio covers** typeset with the project's bundled SIL OFL fonts (`Playfair Display`, `Barlow Condensed`, `Jost`).
  - Realistic Lambertian directional shading, feathered cast fold shadows, and a **3D sculpted crimson wax seal** stamped onto the closed folio on the finale's closing beat.
- **Studio Audio Mastering (`mix_pro_audio.py`)** — Frame-accurate FFmpeg audio pipeline driven by `timing-full.json`, featuring RMS-matched sine crossfades, smooth volume ducking, multi-tap open-air fjord reverb on the ship horn, synthesized tactile desk thump for the wax seal, and true **2-pass `loudnorm`** mastering (`-14.0 LUFS` / `-1.0 dBTP`, `48 kHz` stereo AAC).

> **Note on audio assets:** Third-party soundtracks and sound effects are intentionally excluded from this repository via `.gitignore`. To run the audio mastering script locally, place your own audio clips in `audio/` matching the paths in [`mix_pro_audio.py`](mix_pro_audio.py).

---

## 🧭 The 2026 Itinerary

| # | Journey | Highlights | Modes |
| :-: | :--- | :--- | :--- |
| 01 | **Washington, D.C.** | Atlanta ↔ Dulles / Reagan National | Plane |
| 02 | **Orlando** | Winter getaway | Plane |
| 03 | **Spain by Rail** | Madrid · Barcelona · Seville · Córdoba | Plane, High-Speed Rail |
| 04 | **Pennsylvania** | Newark · Easton · Carbondale | Plane, Car |
| 05 | **Spring in Florida** | Atlanta → Orlando | Plane |
| 06 | **Mexico** | Mexico City · Teotihuacan · Cabo San Lucas | Plane, Car |
| 07 | **Scotland to Paris** | Edinburgh · Glasgow · Isle of Skye · London · Paris | Plane, Bus, Minibus, Rail, Eurostar |
| 08 | **Guatemala** | Guatemala City · Antigua · Pacaya Volcano | Plane, Taxi, ATV |
| 09 | **Alaska by Sea** | Vancouver · Inside Passage · Skagway · Yukon · Icy Strait · Ketchikan · Seattle | Plane, Cruise Ship, Bus, Car |
| 10 | **Thanksgiving** | Atlanta ↔ Orlando | Plane |
| 11 | **New York City** | Philadelphia → Penn Station (Amtrak Keystone) | Plane, Rail |
| 12 | **Christmas in Florida** | Atlanta → Orlando + **65-Leg Year in Review** | Plane |

---

## 🚀 Quickstart

### Prerequisites
- Python **3.11+**
- **FFmpeg** (with `libx264` and `freetype` / `drawtext`)
- **Cairo** & `pkg-config` (required only if rebuilding the base map frames via `build.py`; macOS: `brew install cairo pkg-config ffmpeg`)

### 1. Rebuild the Base Illustrated Videos
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt

# Render both cuts (Highlights + Full) and the JPEG cover
python3 build.py

# Or render a single cut / preview a single frame (e.g. Spain rail shot 5, frame 27)
python3 build.py full
python3 build.py still 5 27
```

Set `JOBS=2` to reduce memory usage during parallel rendering. After editing `shots.py`, run `python3 timeline.py` to regenerate `timing-full.json` and `timing-highlights.json`.

### 2. Render the 3D Perspective Bookends
```bash
python3 build_pro_bookends.py
# Produces work/pro_intro.mp4 (3.5s) and work/pro_outro.mp4 (8.4s)
```

### 3. Assemble & Master Audio (Optional, Bring Your Own Audio)
```bash
python3 mix_pro_audio.py
# Losslessly concatenates intro + full cut + outro and masters audio to -14 LUFS
```

---

## 📁 Project Structure

```text
Travel-Atlas-Reels/
├── Atlas-2026.json           # Full 2026 itinerary, WGS84 route paths, and place metadata
├── boundaries.npz            # Natural Earth coastlines, borders, and geographic outlines
├── build.py                  # Entry point for generating map backgrounds & base cuts
├── maps.py                   # Parchment basemap, relief, coastlines, and texture generator
├── art.py                    # Vector illustrations (compasses, vehicles, stars, typography)
├── shots.py                  # Framing, camera bounds, and Highlights/Full edit definitions
├── film.py                   # Frame renderer, route animation, boarding-pass tickets, titles
├── timeline.py               # Exports frame-accurate cue sheets (timing-*.json)
├── build_pro_bookends.py     # Vectorized NumPy 3D perspective fold intro & wax-seal outro
├── mix_pro_audio.py          # Frame-synced FFmpeg audio mixer & 2-pass broadcast master
├── timing-full.json          # 30 fps frame/timecode cue sheet (65 legs)
├── timing-highlights.json    # 30 fps frame/timecode cue sheet (38 legs)
├── fonts/                    # Bundled open-source fonts (SIL Open Font License)
└── assets/                   # README showcase GIF & preview stills
```

---

## 📄 Credits & Licenses

- **Map outlines** (`boundaries.npz`): Derived from QGIS `world_map.gpkg` layers based on [Natural Earth](https://www.naturalearthdata.com/).
- **Typography** (`fonts/`): Playfair Display, Cormorant Garamond, Lora, Barlow Condensed, Jost, and DM Mono under their respective **SIL Open Font Licenses**.
