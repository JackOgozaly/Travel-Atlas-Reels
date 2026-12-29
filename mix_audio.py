#!/usr/bin/env python3
"""
Build a curated, frame-synced soundtrack + SFX mix for Jacks-Travels-Full (1).mp4
prepended with the 3.00s unfolding parchment map intro (work/intro_unfold.mp4).

Total duration: 3.00s (unfold intro) + 89.80s (timing-full.json) = 92.80s @ 30 fps.

Usage:
    python3 mix_audio.py
"""

import math
import os
import struct
import subprocess
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INTRO_MP4 = os.path.join(BASE_DIR, "work", "intro_unfold.mp4")
VIDEO_IN = os.path.join(BASE_DIR, "Jacks-Travels-Full (1).mp4")
VIDEO_OUT = os.path.join(BASE_DIR, "Jacks-Travels-Full-Curated-Audio.mp4")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
CIV_DIR = os.path.join(AUDIO_DIR, "civ-soundtracks")
MUSIC_DIR = os.path.join(AUDIO_DIR, "music")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
HORN_DIR = os.path.join(AUDIO_DIR, "disney-cruise-horns")

INTRO_OFFSET = 3.00  # 3.00s unfolding map + zoom-in intro
TOTAL_DUR = 89.80 + INTRO_OFFSET  # 92.80s
SR = 48000

# Music segments: (full_path, src_start_sec, timeline_start, timeline_end, fade_in, fade_out, gain_offset_db)
# Overlapping timeline_end / timeline_start creates smooth equal-power-like sine crossfades.
MUSIC_CUES = [
    # 00:00.15 - 00:09.55: Unfolding Map -> Opening -> D.C. -> Orlando (Orchestra tuning / warming up)
    # Smooth 1.6s fade-out into a brief 0.2s breath right before Spain swells in on the way to New York!
    (os.path.join(SFX_DIR, "orchestra-tuning-warmup.mp3"), 1.5, 0.15, 9.55, 0.7, 1.6, -1.0),
    # 00:09.75 - 00:22.20: Spain by Rail (starts right as ATL->JFK begins at 9.77s, swells smoothly into guitar -> palmas -> fiddle)
    (os.path.join(CIV_DIR, "civ7-spain-exploration.mp3"), 3.8, 9.75, 19.2 + INTRO_OFFSET, 0.95, 1.0, 0.5),
    # 00:21.20 - 00:30.40: Pennsylvania & Spring in Florida (Working in the Coal Mine instrumental)
    (os.path.join(MUSIC_DIR, "working-in-the-coal-mine-instrumental.mp3"), 0.0, 18.2 + INTRO_OFFSET, 27.4 + INTRO_OFFSET, 0.8, 1.1, -0.5),
    # 00:29.30 - 00:40.20: Mexico (Civ 7 Mexico Modern Age: upbeat El Son de la Negra brass & strings)
    (os.path.join(CIV_DIR, "civ7-mexico-modern.mp3"), 30.5, 26.3 + INTRO_OFFSET, 37.2 + INTRO_OFFSET, 1.1, 1.2, 0.0),
    # 00:39.00 - 00:47.80: Scotland (Civ 6 Scotland Ancient Era - solo bagpipes)
    (os.path.join(CIV_DIR, "civ6-scotland-ancient.mp3"), 2.0, 36.0 + INTRO_OFFSET, 44.8 + INTRO_OFFSET, 1.2, 1.0, 1.0),
    # 00:46.80 - 00:53.30: Eurostar -> Paris (Civ 7 French Empire dramatic intro fanfare)
    (os.path.join(CIV_DIR, "civ7-french-empire.mp3"), 0.0, 43.8 + INTRO_OFFSET, 50.3 + INTRO_OFFSET, 0.5, 1.1, 0.5),
    # 00:52.20 - 01:02.60: Guatemala (Civ 6 Maya Ancient Era - clay flutes)
    (os.path.join(CIV_DIR, "civ6-maya-ancient.mp3"), 12.0, 49.2 + INTRO_OFFSET, 59.6 + INTRO_OFFSET, 1.1, 1.2, 0.0),
    # 01:01.40 - 01:20.10: Vancouver -> Alaska Disney Cruise -> Yukon (Civ 6 Canada Ancient Era)
    (os.path.join(CIV_DIR, "civ6-canada-ancient.mp3"), 2.0, 58.4 + INTRO_OFFSET, 77.1 + INTRO_OFFSET, 1.2, 1.1, 0.0),
    # 01:19.00 - 01:32.80: Thanksgiving -> NYC -> Christmas -> Year in Review (Most Wonderful Time of the Year)
    (os.path.join(MUSIC_DIR, "most-wonderful-time-of-the-year.mp3"), 1.0, 76.0 + INTRO_OFFSET, TOTAL_DUR, 1.0, 2.0, 0.5),
]

# SFX cues: (full_path, src_start, clip_dur, timeline_start, fade_in, fade_out, target_rms_db, highpass_hz)
SFX_CUES = [
    # Parchment map unfolding right across the 3.0s unfolding map animation
    (os.path.join(SFX_DIR, "paper-map-unfold.mp3"), 1.7, 2.7, 0.05, 0.15, 0.65, -22.5, 200),
    # Subtle vintage prop plane flyby as first flight leaves ATL -> IAD (frame 61 = 2.03s + 3.0s = 5.03s)
    (os.path.join(SFX_DIR, "plane-prop-flyby.mp3"), 3.2, 3.0, 2.00 + INTRO_OFFSET, 0.5, 0.9, -28.0, 120),
    # High-speed rail pass-by as Spain by Rail begins (ATO -> BCN, 9.70s + 3.0s = 12.70s)
    (os.path.join(SFX_DIR, "train-highspeed-passby.mp3"), 0.8, 3.0, 9.75 + INTRO_OFFSET, 0.4, 0.9, -27.0, 120),
    # High-speed train transition from Edinburgh -> London -> Paris (42.90s + 3.0s = 45.90s)
    (os.path.join(SFX_DIR, "train-highspeed-passby.mp3"), 1.0, 2.4, 42.90 + INTRO_OFFSET, 0.35, 0.8, -28.0, 120),
    # ATV rev on the Guatemala volcano ATV leg (53.43s + 3.0s = 56.43s)
    (os.path.join(SFX_DIR, "atv-engine-rev.mp3"), 7.1, 2.2, 53.35 + INTRO_OFFSET, 0.25, 0.6, -25.0, 100),
    # Harbor waves & seagulls bed right as we reach Vancouver & board the cruise (60.10s + 3.0s = 63.10s)
    (os.path.join(SFX_DIR, "ocean-waves-seagulls.mp3"), 0.0, 7.8, 60.10 + INTRO_OFFSET, 0.8, 1.5, -29.0, 150),
    # HERO MOMENT: Disney Cruise Line "When You Wish Upon a Star" horn right as ship leaves Vancouver dock (63.60s)!
    (os.path.join(HORN_DIR, "When You Wish Upon A Star (Classic).mp3"), 0.25, 6.2, 60.60 + INTRO_OFFSET, 0.1, 0.8, -14.0, 80),
    # Subtle Amtrak train pass-by on Philly -> NYC (80.60s + 3.0s = 83.60s)
    (os.path.join(SFX_DIR, "train-highspeed-passby.mp3"), 1.2, 2.4, 80.60 + INTRO_OFFSET, 0.35, 0.8, -29.0, 120),
    # Soft parchment rustle as "Year in review" summary appears (86.80s + 3.0s = 89.80s)
    (os.path.join(SFX_DIR, "paper-map-unfold.mp3"), 5.2, 2.2, 86.80 + INTRO_OFFSET, 0.2, 0.7, -25.0, 200),
]


def measure_rms_db(path: str, start: float, dur: float) -> float:
    cmd = [
        "ffmpeg", "-v", "error",
        "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
        "-i", path,
        "-ac", "1", "-ar", "16000", "-f", "s16le", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    if len(raw) < 4:
        return -30.0
    samples = struct.unpack(f"<{len(raw)//2}h", raw)
    rms = math.sqrt(sum(s * s for s in samples) / len(samples)) / 32768.0
    return 20.0 * math.log10(rms) if rms > 1e-6 else -60.0


def build_mix():
    if not os.path.exists(INTRO_MP4):
        raise FileNotFoundError(f"Missing {INTRO_MP4} — run make_intro.py first.")

    music_target_rms = -20.0  # Consistent music bed level before final loudnorm

    with tempfile.TemporaryDirectory() as tmp:
        # 0. Concatenate unfolding intro + main video losslessly
        concat_txt = os.path.join(tmp, "concat.txt")
        with open(concat_txt, "w") as f:
            f.write(f"file '{INTRO_MP4}'\n")
            f.write(f"file '{VIDEO_IN}'\n")
        concat_mp4 = os.path.join(tmp, "video_with_intro.mp4")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", concat_txt, "-map", "0:v:0", "-c", "copy",
             "-video_track_timescale", "30000", concat_mp4],
            check=True,
        )

        # 1. Render music bed (all 9 cues normalized & smoothly crossfaded)
        music_inputs = []
        music_filters = []
        music_labels = []

        for idx, (path, src_start, t_start, t_end, fi, fo, offset_db) in enumerate(MUSIC_CUES):
            dur = t_end - t_start
            cur_rms = measure_rms_db(path, src_start, dur)
            gain_db = (music_target_rms + offset_db) - cur_rms
            delay_ms = int(round(t_start * 1000))
            fade_out_st = max(0.0, dur - fo)

            music_inputs += ["-ss", f"{src_start:.3f}", "-t", f"{dur:.3f}", "-i", path]
            lbl = f"m{idx}"
            music_filters.append(
                f"[{idx}:a]aformat=sample_rates={SR}:channel_layouts=stereo,"
                f"volume={gain_db:.2f}dB,"
                f"afade=t=in:st=0:d={fi:.3f}:curve=hsin,"
                f"afade=t=out:st={fade_out_st:.3f}:d={fo:.3f}:curve=hsin,"
                f"adelay={delay_ms}|{delay_ms}[{lbl}]"
            )
            music_labels.append(f"[{lbl}]")

        # Smoothly duck Canada music under the Disney Cruise horn (63.2s - 70.3s)
        h_st = 60.2 + INTRO_OFFSET
        h_mid1 = 60.6 + INTRO_OFFSET
        h_mid2 = 66.4 + INTRO_OFFSET
        h_end = 67.3 + INTRO_OFFSET
        duck_expr = (
            f"if(between(t,{h_st:.2f},{h_mid1:.2f}), 1 - 0.72*(t-{h_st:.2f})/0.4,"
            f" if(between(t,{h_mid1:.2f},{h_mid2:.2f}), 0.28,"
            f"  if(between(t,{h_mid2:.2f},{h_end:.2f}), 0.28 + 0.72*(t-{h_mid2:.2f})/0.9, 1)))"
        )
        music_filter_graph = (
            ";".join(music_filters)
            + f";{''.join(music_labels)}amix=inputs={len(music_labels)}:duration=longest:normalize=0,"
            f"volume='{duck_expr}':eval=frame,"
            f"atrim=0:{TOTAL_DUR:.3f}[music]"
        )

        music_wav = os.path.join(tmp, "music_bed.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", *music_inputs,
             "-filter_complex", music_filter_graph,
             "-map", "[music]", "-c:a", "pcm_s24le", music_wav],
            check=True,
        )

        # 2. Render SFX + Horn layer
        sfx_inputs = []
        sfx_filters = []
        sfx_labels = []

        for idx, (path, src_start, dur, t_start, fi, fo, target_rms, hp_hz) in enumerate(SFX_CUES):
            cur_rms = measure_rms_db(path, src_start, dur)
            gain_db = max(-24.0, min(24.0, target_rms - cur_rms))
            delay_ms = int(round(t_start * 1000))
            fade_out_st = max(0.0, dur - fo)

            sfx_inputs += ["-ss", f"{src_start:.3f}", "-t", f"{dur:.3f}", "-i", path]
            lbl = f"s{idx}"
            sfx_filters.append(
                f"[{idx}:a]aformat=sample_rates={SR}:channel_layouts=stereo,"
                f"highpass=f={hp_hz},"
                f"volume={gain_db:.2f}dB,"
                f"afade=t=in:st=0:d={fi:.3f}:curve=hsin,"
                f"afade=t=out:st={fade_out_st:.3f}:d={fo:.3f}:curve=hsin,"
                f"adelay={delay_ms}|{delay_ms}[{lbl}]"
            )
            sfx_labels.append(f"[{lbl}]")

        sfx_filter_graph = (
            ";".join(sfx_filters)
            + f";{''.join(sfx_labels)}amix=inputs={len(sfx_labels)}:duration=longest:normalize=0,"
            f"atrim=0:{TOTAL_DUR:.3f}[sfx]"
        )

        sfx_wav = os.path.join(tmp, "sfx_bed.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", *sfx_inputs,
             "-filter_complex", sfx_filter_graph,
             "-map", "[sfx]", "-c:a", "pcm_s24le", sfx_wav],
            check=True,
        )

        # 3. Combine music + SFX, master to Instagram Reels loudness (-14 LUFS, -1.0 dBTP), and mux onto MP4
        master_filter = (
            "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,"
            "loudnorm=I=-14:TP=-1.0:LRA=9,"
            f"afade=t=out:st={TOTAL_DUR - 1.2:.3f}:d=1.2:curve=hsin,"
            f"atrim=0:{TOTAL_DUR:.3f}[aout]"
        )
        master_wav = os.path.join(tmp, "master.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error",
             "-i", music_wav, "-i", sfx_wav,
             "-filter_complex", master_filter,
             "-map", "[aout]", "-c:a", "pcm_s24le", master_wav],
            check=True,
        )

        # Mux losslessly onto the concatenated H.264 video with Instagram-ready 48kHz AAC 256k audio
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error",
             "-i", concat_mp4, "-i", master_wav,
             "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "256k",
             "-movflags", "+faststart",
             "-shortest",
             VIDEO_OUT],
            check=True,
        )

    print(f"Rendered: {VIDEO_OUT}")


if __name__ == "__main__":
    build_mix()
