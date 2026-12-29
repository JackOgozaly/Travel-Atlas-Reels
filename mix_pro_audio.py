#!/opt/homebrew/bin/python3.11
"""
Studio-grade audio mastering & seamless video assembly for Jack's Travels 2026 (Pro Edition).

Assembles:
  - work/pro_intro.mp4   (3.50s = 105 frames: 3D unfolding parchment atlas on walnut desk)
  - Jacks-Travels-Full (1).mp4 (89.80s = 2694 frames: original full 65-leg travel atlas)
  - work/pro_outro.mp4   (8.40s = 252 frames: Year-in-Review hold -> 3D fold-closed -> wax seal)

Total duration: 101.70s (3051 frames @ 30 fps)
Output: Jacks-Travels-Full-Curated-Audio.mp4 (lossless H.264 video + 2-pass mastered -14 LUFS AAC)
"""

import json
import math
import os
import re
import struct
import subprocess
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INTRO_MP4 = os.path.join(BASE_DIR, "work", "pro_intro.mp4")
VIDEO_IN = os.path.join(BASE_DIR, "Jacks-Travels-Full (1).mp4")
OUTRO_MP4 = os.path.join(BASE_DIR, "work", "pro_outro.mp4")
VIDEO_OUT = os.path.join(BASE_DIR, "Jacks-Travels-Full-Curated-Audio.mp4")

AUDIO_DIR = os.path.join(BASE_DIR, "audio")
CIV_DIR = os.path.join(AUDIO_DIR, "civ-soundtracks")
MUSIC_DIR = os.path.join(AUDIO_DIR, "music")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
HORN_DIR = os.path.join(AUDIO_DIR, "disney-cruise-horns")

INTRO_OFFSET = 3.50
MAIN_DUR = 89.80
OUTRO_DUR = 8.40
TOTAL_DUR = INTRO_OFFSET + MAIN_DUR + OUTRO_DUR  # 101.70s
SR = 48000

# Music cues: (full_path, src_start, timeline_start, timeline_end, fade_in, fade_out, gain_offset_db)
MUSIC_CUES = [
    # 00:00.10 - 00:10.05: Unfolding Folio -> Opening -> D.C. -> Orlando (Orchestra warming up)
    # 1.6s silky fade-out into crisp 0.20s concert-hall breath before Spain enters on ATL->JFK!
    (os.path.join(SFX_DIR, "orchestra-tuning-warmup.mp3"), 1.5, 0.10, 10.05, 0.70, 1.60, -1.0),
    # 00:10.25 - 00:22.65: Spain by Rail (swells in on ATL->JFK @ 10.27s -> guitar -> palmas -> fiddle)
    (os.path.join(CIV_DIR, "civ7-spain-exploration.mp3"), 3.8, 10.25, 19.15 + INTRO_OFFSET, 0.95, 1.00, 0.5),
    # 00:21.70 - 00:30.40: Pennsylvania & Spring in Florida (Working in the Coal Mine instrumental)
    # Tighter 0.75s exit right before Mexico so the funky groove hands off cleanly without rhythmic clash
    (os.path.join(MUSIC_DIR, "working-in-the-coal-mine-instrumental.mp3"), 0.0, 18.20 + INTRO_OFFSET, 26.90 + INTRO_OFFSET, 0.75, 0.75, -0.5),
    # 00:29.80 - 00:40.70: Mexico (Civ 7 Mexico Modern Age: clean downbeat into El Son de la Negra!)
    (os.path.join(CIV_DIR, "civ7-mexico-modern.mp3"), 30.2, 26.30 + INTRO_OFFSET, 37.20 + INTRO_OFFSET, 0.85, 1.20, 0.0),
    # 00:39.50 - 00:48.30: Scotland (Civ 6 Scotland Ancient Era - solo bagpipes)
    (os.path.join(CIV_DIR, "civ6-scotland-ancient.mp3"), 2.0, 36.00 + INTRO_OFFSET, 44.80 + INTRO_OFFSET, 1.20, 1.00, 1.0),
    # 00:47.30 - 00:53.80: Eurostar -> Paris (Civ 7 French Empire monumental brass intro fanfare!)
    (os.path.join(CIV_DIR, "civ7-french-empire.mp3"), 0.0, 43.80 + INTRO_OFFSET, 50.30 + INTRO_OFFSET, 0.45, 1.05, 0.5),
    # 00:52.70 - 01:03.10: Guatemala (Civ 6 Maya Ancient Era - clay flutes & percussion)
    (os.path.join(CIV_DIR, "civ6-maya-ancient.mp3"), 12.0, 49.20 + INTRO_OFFSET, 59.60 + INTRO_OFFSET, 1.10, 1.20, 0.0),
    # 01:01.90 - 01:20.60: Vancouver -> Alaska Disney Cruise -> Yukon (Civ 6 Canada Ancient Era)
    (os.path.join(CIV_DIR, "civ6-canada-ancient.mp3"), 2.0, 58.40 + INTRO_OFFSET, 77.10 + INTRO_OFFSET, 1.20, 1.10, 0.0),
    # 01:19.80 - 01:41.70: GRAND FINALE! Andy Williams "It's the Most Wonderful Time of the Year" (reprise -> ending!)
    #   src 128.35 @ t=79.80: "It's the MOST wonderful time!" (Thanksgiving)
    #   src 132.00 @ t=83.45: "Yes, the MOST wonderful time!" (NYC)
    #   src 135.75 @ t=87.20: "Oh, the MOST wonderful time..." (Christmas)
    #   src 140.75 @ t=92.20: "...OF THE YEEEEEEEAAAAR!!" (Year in Review 65 routes full bloom!)
    #   src 147.85 @ t=99.30: FINAL BRASS BUTTON HIT -> 3D Crimson Wax Seal stamps onto closed folio!
    #   src 150.25 @ t=101.70: Natural orchestral decay to silence!
    (os.path.join(MUSIC_DIR, "most-wonderful-time-of-the-year.mp3"), 128.35, 79.80, TOTAL_DUR, 1.00, 0.80, 0.7),
]

# SFX cues: (full_path, src_start, clip_dur, timeline_start, fade_in, fade_out, target_rms_db, extra_filter)
SFX_CUES = [
    # 1. Parchment unfolding synced tightly to the 3D fold-up (0.30s -> 2.35s)
    (os.path.join(SFX_DIR, "paper-map-unfold.mp3"), 1.75, 2.35, 0.25, 0.12, 0.55, -22.0, "highpass=f=220"),
    # 2. Subtle vintage prop plane flyby on first flight ATL -> IAD (5.53s)
    (os.path.join(SFX_DIR, "plane-prop-flyby.mp3"), 3.2, 2.8, 2.00 + INTRO_OFFSET, 0.45, 0.85, -28.0, "highpass=f=120,lowpass=f=6000"),
    # 3. Crisp high-speed rail pass-by as Spain by Rail begins (13.20s)
    (os.path.join(SFX_DIR, "train-highspeed-passby.mp3"), 0.9, 2.0, 9.75 + INTRO_OFFSET, 0.30, 0.70, -27.5, "highpass=f=140"),
    # 4. Tight high-speed train transition Edinburgh -> London -> Paris (46.40s)
    (os.path.join(SFX_DIR, "train-highspeed-passby.mp3"), 1.0, 2.0, 42.90 + INTRO_OFFSET, 0.30, 0.70, -28.0, "highpass=f=140"),
    # 5. Punchy ATV rev with warm valley EQ on Guatemala Pacaya volcano leg (56.85s)
    (os.path.join(SFX_DIR, "atv-engine-rev.mp3"), 7.2, 1.8, 53.35 + INTRO_OFFSET, 0.20, 0.55, -25.5, "highpass=f=120,lowpass=f=5200"),
    # 6. Harbor waves & distant gulls bed right as ship leaves Vancouver dock (63.40s -> 71.50s)
    (os.path.join(SFX_DIR, "ocean-waves-seagulls.mp3"), 0.0, 8.1, 59.90 + INTRO_OFFSET, 0.85, 1.60, -28.5, "highpass=f=150"),
    # 7. HERO MOMENT: Disney Wonder "When You Wish Upon a Star" horn with open-air fjord/harbor spatial echo!
    (
        os.path.join(HORN_DIR, "When You Wish Upon A Star (Classic).mp3"),
        0.25, 7.2, 60.60 + INTRO_OFFSET, 0.08, 1.10, -13.5,
        "highpass=f=75,aecho=0.84:0.78:145|310:0.25|0.12",
    ),
    # 8. Subtle Amtrak pass-by on Philly -> NYC (84.10s)
    (os.path.join(SFX_DIR, "train-highspeed-passby.mp3"), 1.2, 1.9, 80.60 + INTRO_OFFSET, 0.30, 0.65, -29.0, "highpass=f=140"),
    # 9. Outro bookend: crisp parchment fold-shut rustle as the Atlas folds closed onto the walnut desk (95.85s -> 98.25s)
    (os.path.join(SFX_DIR, "paper-map-unfold.mp3"), 5.1, 2.4, INTRO_OFFSET + MAIN_DUR + 2.55, 0.18, 0.60, -23.0, "highpass=f=220"),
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
    for p in (INTRO_MP4, VIDEO_IN, OUTRO_MP4):
        if not os.path.exists(p):
            raise FileNotFoundError(f"Missing {p}")

    music_target_rms = -20.0

    with tempfile.TemporaryDirectory() as tmp:
        # 0. Losslessly concatenate pro_intro + original film + pro_outro
        concat_txt = os.path.join(tmp, "concat.txt")
        with open(concat_txt, "w") as f:
            f.write(f"file '{INTRO_MP4}'\n")
            f.write(f"file '{VIDEO_IN}'\n")
            f.write(f"file '{OUTRO_MP4}'\n")
        concat_mp4 = os.path.join(tmp, "video_full.mp4")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", concat_txt, "-map", "0:v:0", "-c", "copy",
             "-video_track_timescale", "30000", concat_mp4],
            check=True,
        )

        # 1. Render music bed with smooth equal-power-like crossfades & smooth horn ducking
        music_inputs = []
        music_filters = []
        music_labels = []

        for idx, (path, src_start, t_start, t_end, fi, fo, offset_db) in enumerate(MUSIC_CUES):
            dur = t_end - t_start
            cur_rms = measure_rms_db(path, src_start, min(dur, 18.0))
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

        # Duck Canada music smoothly under the Disney Wonder Horn + fjord echo (63.65s -> 71.40s)
        h_st = 60.15 + INTRO_OFFSET
        h_mid1 = 60.60 + INTRO_OFFSET
        h_mid2 = 66.85 + INTRO_OFFSET
        h_end = 67.95 + INTRO_OFFSET
        duck_expr = (
            f"if(between(t,{h_st:.2f},{h_mid1:.2f}), 1 - 0.74*(t-{h_st:.2f})/0.45,"
            f" if(between(t,{h_mid1:.2f},{h_mid2:.2f}), 0.26,"
            f"  if(between(t,{h_mid2:.2f},{h_end:.2f}), 0.26 + 0.74*(t-{h_mid2:.2f})/1.10, 1)))"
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

        # 2. Synthesize a subtle tactile wooden-desk wax-seal impact thump right at t = 99.32s (outro t = 6.02s)
        thump_wav = os.path.join(tmp, "seal_thump.wav")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi",
                "-i", "aevalsrc=0.45*exp(-22*t)*sin(2*PI*(88*exp(-6*t)+36)*t)+0.18*exp(-40*t)*sin(2*PI*195*t):s=48000:d=0.35",
                "-af", "aformat=channel_layouts=stereo,lowpass=f=320",
                "-c:a", "pcm_s24le", thump_wav,
            ],
            check=True,
        )

        # 3. Render spatial SFX + Disney Horn + wax seal thump layer
        sfx_inputs = []
        sfx_filters = []
        sfx_labels = []

        all_sfx = list(SFX_CUES) + [
            (thump_wav, 0.0, 0.35, INTRO_OFFSET + MAIN_DUR + 6.02, 0.005, 0.12, -20.0, "lowpass=f=300"),
        ]

        for idx, (path, src_start, dur, t_start, fi, fo, target_rms, extra_flt) in enumerate(all_sfx):
            cur_rms = measure_rms_db(path, src_start, min(dur, 4.0))
            gain_db = max(-24.0, min(24.0, target_rms - cur_rms))
            delay_ms = int(round(t_start * 1000))
            fade_out_st = max(0.0, dur - fo)

            sfx_inputs += ["-ss", f"{src_start:.3f}", "-t", f"{dur:.3f}", "-i", path]
            lbl = f"s{idx}"
            flt_chain = f"{extra_flt}," if extra_flt else ""
            sfx_filters.append(
                f"[{idx}:a]aformat=sample_rates={SR}:channel_layouts=stereo,"
                f"{flt_chain}"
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

        # 4. Combine music + SFX to unmastered stereo bus
        bus_wav = os.path.join(tmp, "bus.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error",
             "-i", music_wav, "-i", sfx_wav,
             "-filter_complex",
             f"[0:a][1:a]amix=inputs=2:duration=first:normalize=0,"
             f"afade=t=out:st={TOTAL_DUR - 0.6:.3f}:d=0.6:curve=hsin,"
             f"atrim=0:{TOTAL_DUR:.3f}[bus]",
             "-map", "[bus]", "-c:a", "pcm_s24le", bus_wav],
            check=True,
        )

        # 5. True TWO-PASS broadcast mastering to -14.0 LUFS / -1.0 dBTP (strict zero clipping!)
        p1 = subprocess.run(
            ["ffmpeg", "-i", bus_wav,
             "-af", "loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json",
             "-f", "null", "-"],
            capture_output=True, text=True, check=True,
        )
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
        if not m:
            raise RuntimeError("Failed to parse loudnorm pass-1 stats")
        stats = json.loads(m.group(0))

        master_wav = os.path.join(tmp, "master.wav")
        ln_pass2 = (
            f"loudnorm=I=-14:TP=-1.0:LRA=9:"
            f"measured_I={stats['input_i']}:"
            f"measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:"
            f"measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:"
            f"linear=true:print_format=summary,"
            f"aresample={SR}"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", bus_wav,
             "-af", ln_pass2, "-c:a", "pcm_s24le", master_wav],
            check=True,
        )

        # 6. Mux losslessly onto H.264 video with Instagram-ready 48kHz stereo AAC 256k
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

    print(f"Rendered Pro Master: {VIDEO_OUT}")


if __name__ == "__main__":
    build_mix()
