#!/usr/bin/env python3
"""
Generate a 3.0-second (90-frame, 1080x1920 @ 30fps) physical fold-up parchment
map intro on a warm walnut desk, zooming smoothly from 0.85x to 1.00x and
landing pixel-seamlessly on frame 0 of Jacks-Travels-Full (1).mp4.

Physics of the single vertical fold-up:
- 0.00s -> 0.20s: Folded map rests on the desk (bottom half shows the aged beige
  parchment back-cover of the folded top half).
- 0.20s -> 1.00s (angle 0 -> 90 deg): The beige parchment flap folds UP toward
  the center crease (y=960), revealing the crisp, unstretched bottom half of the
  real map underneath with a soft fold shadow.
- 1.00s -> 1.85s (angle 90 -> 180 deg): Past vertical, the top half of the real
  map ("Jack's Travels 2026" + compass) unfolds smoothly upward from the center
  crease onto the desk, brightening as it lays flat.
- 0.60s -> 2.80s: Smooth camera zoom from 0.85x on the walnut table to 1.00x,
  landing pixel-for-pixel on frame0.png.
"""

import os
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEO_IN = os.path.join(BASE_DIR, "Jacks-Travels-Full (1).mp4")
WORK_DIR = os.path.join(BASE_DIR, "work")
FRAME0_PNG = os.path.join(WORK_DIR, "frame0.png")
INTRO_MP4 = os.path.join(WORK_DIR, "intro_unfold.mp4")

DUR = 3.0
FPS = 30


def build_intro():
    os.makedirs(WORK_DIR, exist_ok=True)

    # 1. Extract exact frame 0 from Jacks-Travels-Full (1).mp4
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", VIDEO_IN, "-frames:v", "1", FRAME0_PNG],
        check=True,
    )

    # Smoothstep fold progress u in [0, 1] over t = 0.20s -> 1.85s
    # u = 0.0 -> angle = 0 deg (beige back-cover lying flat over bottom half)
    # u = 0.5 -> angle = 90 deg (flap vertical at center crease y=960)
    # u = 1.0 -> angle = 180 deg (top half of real map lying flat on top!)
    uf = "min(max((t-0.20)/1.65\\,0)\\,1)"
    sf = f"({uf}*{uf}*(3-2*{uf}))"

    # Phase 1 (sf < 0.5): beige flap height shrinks from 960 -> 0 as cos(sf * PI)
    # Phase 2 (sf >= 0.5): top map half height grows from 0 -> 960 as -cos(sf * PI)
    beige_h = f"max(2\\,2*trunc((960*max(0\\,cos({sf}*PI)))/2))"
    top_h   = f"max(2\\,2*trunc((960*max(0\\,-cos({sf}*PI)))/2))"

    # Smooth camera zoom from 0.85x on the desk to exact 1.00x over t = 0.65s -> 2.75s
    uz = "min(max((t-0.65)/2.10\\,0)\\,1)"
    sz = f"({uz}*{uz}*(3-2*{uz}))"
    zoom = f"(0.85+0.15*{sz})"

    # Canvas dimensions of the map at current zoom
    zw = f"max(2\\,2*trunc((1080*{zoom})/2))"
    zh = f"max(2\\,2*trunc((1920*{zoom})/2))"

    # Folded map shadow footprint: covers bottom half while beige flap is down,
    # expands upward as top half opens!
    # Unscaled map spans y in [960 - top_h, 1920].
    filter_complex = (
        # 1. Warm dark walnut table background with gentle spotlight
        f"color=c=#24170f:s=1080x1920:r={FPS}:d={DUR},"
        f"vignette=angle=PI/3.5[desk];"

        # 2. Build the 1080x1920 unzoomed map-unfold stage on transparent background
        f"color=c=black@0.0:s=1080x1920:r={FPS}:d={DUR},format=rgba[stage0];"
        f"[0:v]loop=loop=-1:size=1:start=0,fps={FPS},trim=duration={DUR},format=rgba,split=2[m_top][m_bot];"

        # Bottom half of the real map: ALWAYS crisp & unstretched at y=960..1920!
        f"[m_bot]crop=1080:960:0:960[bot_half];"

        # Soft shadow cast onto the bottom half while the beige flap is lifting (0 < sf < 0.55)
        f"color=c=black@0.35:s=1080x960:r={FPS}:d={DUR},format=rgba,"
        f"geq=r='0':g='0':b='0':a='if(lt(Y\\,960*max(0\\,cos(min(max((T-0.20)/1.65\\,0)\\,1)*min(max((T-0.20)/1.65\\,0)\\,1)*(3-2*min(max((T-0.20)/1.65\\,0)\\,1))*PI))+120)\\,90*sin(min(max((T-0.20)/1.65\\,0)\\,1)*PI)\\,0)'[bot_shad];"

        # Beige parchment back-cover flap (warm aged cream #e3d0a2 with subtle border & noise texture)
        f"color=c=#e3d0a2:s=1080x960:r={FPS}:d={DUR},format=rgba,"
        f"drawbox=x=18:y=18:w=1044:h=924:color=#8c744c@0.55:t=4,"
        f"drawbox=x=30:y=30:w=1020:h=900:color=#8c744c@0.30:t=2,"
        f"eq=brightness='-0.18*sin(min(max({sf}\\,0)\\,0.5)*PI)':eval=frame,"
        f"scale=w=1080:h='{beige_h}':eval=frame:flags=bicubic[beige_flap];"

        # Top half of the real map: hinges upward from y=960 -> y=0 as sf goes 0.5 -> 1.0
        f"[m_top]crop=1080:960:0:0,"
        f"eq=brightness='-0.16*max(0\\,sin(max({sf}\\,0.5)*PI))':eval=frame,"
        f"scale=w=1080:h='{top_h}':eval=frame:flags=bicubic[top_flap];"

        # Soft center crease line along y=960 that fades away smoothly as map flattens (1.55s -> 2.05s)
        f"color=c=#2b1c10@0.26:s=1080x8:r={FPS}:d={DUR},format=rgba,"
        f"fade=t=in:st=0.95:d=0.12:alpha=1,fade=t=out:st=1.55:d=0.50:alpha=1[crease];"

        # Assemble the unzoomed map onto transparent stage:
        #   bottom half (y=960) -> shadow -> beige flap (visible while sf < 0.5) -> top flap (visible while sf >= 0.5)
        f"[stage0][bot_half]overlay=0:960:shortest=1[st1];"
        f"[st1][bot_shad]overlay=0:960:enable='between(t,0.20,1.15)':shortest=1[st2];"
        f"[st2][beige_flap]overlay=0:960:enable='lt(t,1.025)':shortest=1[st3];"
        f"[st3][top_flap]overlay=x=0:y='960-h':eval=frame:enable='gte(t,1.025)':shortest=1[st4];"
        f"[st4][crease]overlay=0:955:enable='between(t,0.95,2.20)':shortest=1[map_stage];"

        # 3. Zoom the assembled map smoothly from 0.85x -> 1.00x on the walnut desk
        f"[map_stage]split=2[ms_vis][ms_sh];"
        f"[ms_sh]lutrgb=r=0:g=0:b=0,colorchannelmixer=aa=0.55,"
        f"scale=w='{zw}':h='{zh}':eval=frame:flags=fast_bilinear,"
        f"pad=1080:1920:(1080-iw)/2+16:(1920-ih)/2+24:color=0x00000000,"
        f"boxblur=18:1[desk_shadow];"
        f"[ms_vis]scale=w='{zw}':h='{zh}':eval=frame:flags=bicubic[map_zoomed];"

        # Composite desk -> drop shadow -> zoomed unfolding map -> crisp fade-in
        f"[desk][desk_shadow]overlay=0:0:shortest=1[out0];"
        f"[out0][map_zoomed]overlay=(W-w)/2:(H-h)/2:shortest=1,"
        f"fade=t=in:st=0:d=0.22,"
        f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[vout]"
    )

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", FRAME0_PNG,
            "-filter_complex", filter_complex,
            "-map", "[vout]",
            "-an",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1",
            "-preset", "fast", "-crf", "20.5",
            "-maxrate", "12M", "-bufsize", "20M",
            "-g", "60", "-bf", "2",
            "-video_track_timescale", "30000",
            INTRO_MP4,
        ],
        check=True,
    )
    print(f"Rendered physical fold-up intro: {INTRO_MP4}")


if __name__ == "__main__":
    build_intro()
