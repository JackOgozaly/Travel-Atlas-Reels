#!/opt/homebrew/bin/python3.11
"""
Build studio-grade 3D perspective bookends for Jack's Travels 2026:
  1. work/pro_intro.mp4 (3.50s, 105 frames @ 30fps):
     Folded textured parchment atlas folio on a dark walnut wood-grain desk
     -> true 3D perspective fold-up with Lambertian lighting & cast shadow
     -> smooth dolly zoom landing pixel-for-pixel on frame0 of the film.
  2. work/pro_outro.mp4 (8.40s, 252 frames @ 30fps):
     Seamless hold on final Year-in-Review world map with subtle warm glow
     -> smooth dolly pull-back onto walnut desk + 3D perspective fold-closed
     -> 3D sculpted crimson wax seal stamps onto the closed folio right on
        the final brass button hit of "It's the Most Wonderful Time of the Year"
     -> warm lingering hold & fade to black.
"""

import math
import os
import subprocess
import tempfile
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEO_IN = os.path.join(BASE_DIR, "Jacks-Travels-Full (1).mp4")
WORK_DIR = os.path.join(BASE_DIR, "work")
FONTS_DIR = os.path.join(BASE_DIR, "fonts")

INTRO_MP4 = os.path.join(WORK_DIR, "pro_intro.mp4")
OUTRO_MP4 = os.path.join(WORK_DIR, "pro_outro.mp4")

W, H = 1080, 1920
HH = H // 2  # 960
FPS = 30
INTRO_FRAMES = 105  # 3.50s
OUTRO_FRAMES = 252  # 8.40s

FONT_PLAYFAIR = os.path.join(FONTS_DIR, "playfair-display", "PlayfairDisplay_700Bold_Italic.ttf")
FONT_BARLOW = os.path.join(FONTS_DIR, "barlow-condensed", "BarlowCondensed_700Bold.ttf")
FONT_JOST = os.path.join(FONTS_DIR, "jost", "Jost_700Bold.ttf")


def clip01(v: float) -> float:
    return max(0.0, min(1.0, v))


def smoothstep(v: float) -> float:
    t = clip01(v)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(v: float) -> float:
    t = clip01(v)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def load_png_rgb(path: str, w: int, h: int) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)


def save_rgb_png(arr: np.ndarray, path: str):
    h, w, _ = arr.shape
    raw = np.clip(arr, 0, 255).astype(np.uint8).tobytes()
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{w}x{h}", "-i", "pipe:0", path],
        input=raw,
        check=True,
    )


def make_smooth_noise(h: int, w: int, scale: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    gh, gw = max(2, h // scale + 2), max(2, w // scale + 2)
    grid = rng.uniform(0.0, 1.0, size=(gh, gw)).astype(np.float32)
    ys = np.linspace(0, gh - 2, h, dtype=np.float32)
    xs = np.linspace(0, gw - 2, w, dtype=np.float32)
    y0 = ys.astype(np.int32)
    x0 = xs.astype(np.int32)
    fy = (ys - y0)[:, None]
    fx = (xs - x0)[None, :]
    fy = fy * fy * (3.0 - 2.0 * fy)
    fx = fx * fx * (3.0 - 2.0 * fx)
    top = grid[y0[:, None], x0[None, :]] * (1 - fx) + grid[y0[:, None], x0[None, :] + 1] * fx
    bot = grid[y0[:, None] + 1, x0[None, :]] * (1 - fx) + grid[y0[:, None] + 1, x0[None, :] + 1] * fx
    return top * (1 - fy) + bot * fy


def make_wood_desk() -> np.ndarray:
    """Rich procedural dark walnut cartographer's desk with warm overhead lamp spotlight."""
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :]

    # Vertical wood planks (5 planks across 1080px)
    plank_w = W / 5.0
    px = np.arange(W, dtype=np.float32)[None, :]
    plank_idx = np.floor(px / plank_w).astype(np.int32)
    plank_local = (px % plank_w) / plank_w
    plank_tint = np.array([1.00, 0.92, 1.04, 0.95, 0.99], dtype=np.float32)[plank_idx]

    # Subtle dark bevel seam between wooden planks
    seam = np.clip(np.minimum(plank_local, 1.0 - plank_local) * 45.0, 0.45, 1.0)

    # Multi-scale anisotropic wood grain fibers stretched vertically
    n_coarse = make_smooth_noise(H, W, 90, seed=42)
    n_med = make_smooth_noise(H, W, 28, seed=99)
    n_fine = make_smooth_noise(H, W, 8, seed=137)

    # Organic straight-grained walnut fibers (photorealistic quarter-sawn look)
    grain_phase = (px * 0.14 + n_coarse * 3.1 + n_med * 0.9 + plank_idx * 4.3)
    grain_rings = 0.5 + 0.5 * np.sin(grain_phase + 0.25 * np.sin(grain_phase * 2.0))
    fine_fibers = 0.5 + 0.5 * np.sin(px * 0.95 + n_fine * 2.2)
    wood = 0.52 * grain_rings + 0.30 * fine_fibers + 0.18 * n_med

    # Base walnut palette (rich warm dark mahogany/walnut)
    r = (34.0 + 26.0 * wood) * plank_tint * seam
    g = (21.0 + 16.0 * wood) * plank_tint * seam
    b = (12.5 + 9.5 * wood) * plank_tint * seam

    # Warm overhead brass desk-lamp pool of light + soft vignette
    dx = (x - 0.50) * 1.15
    dy = (y - 0.50) * 1.05
    dist2 = dx * dx + dy * dy
    lamp = 0.26 + 0.95 * np.exp(-dist2 * 2.35)

    desk = np.stack([r * lamp, g * lamp * 0.97, b * lamp * 0.93], axis=-1)
    # Subtle organic film grain
    rng = np.random.default_rng(7)
    desk += rng.normal(0.0, 1.4, size=desk.shape).astype(np.float32)
    return np.clip(desk, 0, 255)


def extract_compass_medallion(frame0: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Extract Jack's actual compass rose circle cleanly from frame0.png with gold rim."""
    # Compass on frame0 is centered at (x=531, y=371), inner ring radius ~104
    cx0, cy0 = 531, 371
    R_out = 114
    R_in = 104
    sz = R_out * 2
    crop = frame0[cy0 - R_out:cy0 + R_out, cx0 - R_out:cx0 + R_out].copy()

    yy, xx = np.mgrid[-R_out:R_out, -R_out:R_out].astype(np.float32)
    rr = np.sqrt(xx * xx + yy * yy)

    alpha = np.clip((R_out - rr) * 0.8, 0.0, 1.0)
    # Clean antique gold + deep teal ring around the exact compass circle
    ring_gold = np.clip(1.0 - np.abs(rr - (R_in + 4.5)) / 4.0, 0.0, 1.0)
    ring_ink = np.clip(1.0 - np.abs(rr - (R_in + 9.0)) / 2.2, 0.0, 1.0)
    ring_in_ink = np.clip(1.0 - np.abs(rr - (R_in + 0.5)) / 1.8, 0.0, 1.0)

    gold_col = np.array([205.0, 169.0, 96.0], dtype=np.float32)
    ink_col = np.array([22.0, 48.0, 56.0], dtype=np.float32)

    out = crop.copy()
    # Slightly warm-blend outer compass into parchment feel while keeping crisp face
    for mask, col in [(ring_gold, gold_col), (ring_ink, ink_col), (ring_in_ink, ink_col)]:
        m = mask[:, :, None]
        out = out * (1.0 - m) + col[None, None, :] * m

    return out, alpha


def make_parchment_cover(frame0: np.ndarray, mode: str) -> np.ndarray:
    """Create a museum-grade textured parchment folio cover (1080x960) with Jack's fonts & compass."""
    ch, cw = HH, W
    y = np.linspace(0, 1, ch, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, cw, dtype=np.float32)[None, :]

    # Multi-scale aged paper fibers
    n1 = make_smooth_noise(ch, cw, 64, seed=101 if mode == "intro" else 202)
    n2 = make_smooth_noise(ch, cw, 16, seed=103 if mode == "intro" else 204)
    n3 = make_smooth_noise(ch, cw, 4, seed=105 if mode == "intro" else 206)
    tex = 0.50 * n1 + 0.30 * n2 + 0.20 * n3

    # Warm tea-stained edge darkening
    edge_x = np.minimum(x, 1.0 - x)
    edge_y = np.minimum(y, 1.0 - y)
    edge_d = np.minimum(edge_x * 1.4, edge_y * 1.4)
    stain = 0.86 + 0.14 * np.clip(edge_d * 5.0, 0.0, 1.0)

    # Warm parchment color matching Jack's atlas land palette (#e6d4a8)
    r = (224.0 + 18.0 * (tex - 0.5)) * stain
    g = (205.0 + 16.0 * (tex - 0.5)) * stain
    b = (161.0 + 14.0 * (tex - 0.5)) * stain
    img = np.stack([r, g, b], axis=-1)

    # Subtle paper micro-grain
    rng = np.random.default_rng(19 if mode == "intro" else 29)
    img += rng.normal(0.0, 2.0, size=img.shape).astype(np.float32)

    # Cartographic ornamental borders (matching Jack's deep teal #142f36 & antique gold #b89143)
    teal = np.array([20.0, 47.0, 54.0], dtype=np.float32)
    gold = np.array([178.0, 140.0, 66.0], dtype=np.float32)

    def draw_rect_outline(pad_x: int, pad_y: int, thick: int, col: np.ndarray, alpha: float = 1.0):
        x0, x1 = pad_x, cw - pad_x
        y0, y1 = pad_y, ch - pad_y
        mask = np.zeros((ch, cw), dtype=np.float32)
        mask[y0:y0 + thick, x0:x1] = 1.0
        mask[y1 - thick:y1, x0:x1] = 1.0
        mask[y0:y1, x0:x0 + thick] = 1.0
        mask[y0:y1, x1 - thick:x1] = 1.0
        m = (mask * alpha)[:, :, None]
        img[:] = img * (1.0 - m) + col[None, None, :] * m

    draw_rect_outline(28, 28, 5, teal, 0.88)
    draw_rect_outline(40, 40, 2, gold, 0.85)
    draw_rect_outline(48, 48, 1, teal, 0.45)

    # Corner diamond filigree accents
    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    for cx_c, cy_c in [(66, 66), (cw - 66, 66), (66, ch - 66), (cw - 66, ch - 66)]:
        d = np.abs(xx - cx_c) + np.abs(yy - cy_c)
        dm = np.clip((10.5 - d) * 0.9, 0.0, 1.0)[:, :, None]
        img[:] = img * (1.0 - dm * 0.85) + gold[None, None, :] * (dm * 0.85)

    # Decorative horizontal rules flanking the year
    rule_y = 635 if mode == "intro" else 512
    for x0, x1 in [(190, 405), (cw - 405, cw - 190)]:
        img[rule_y - 1:rule_y + 2, x0:x1] = img[rule_y - 1:rule_y + 2, x0:x1] * 0.25 + gold * 0.75
        img[rule_y + 6:rule_y + 7, x0 + 24:x1 - 24] = img[rule_y + 6:rule_y + 7, x0 + 24:x1 - 24] * 0.45 + teal * 0.55

    # Composite Jack's actual compass rose medallion
    comp_rgb, comp_a = extract_compass_medallion(frame0)
    csz = comp_rgb.shape[0]
    cy_pos = 250 if mode == "intro" else 198
    cx_pos = cw // 2
    y0, x0 = cy_pos - csz // 2, cx_pos - csz // 2
    # Soft drop shadow under medallion
    sh_y0, sh_x0 = y0 + 5, x0 + 4
    sa = comp_a[:, :, None] * 0.22
    img[sh_y0:sh_y0 + csz, sh_x0:sh_x0 + csz] *= (1.0 - sa)
    ca = comp_a[:, :, None]
    img[y0:y0 + csz, x0:x0 + csz] = img[y0:y0 + csz, x0:x0 + csz] * (1.0 - ca) + comp_rgb * ca

    # Render crisp FreeType typography via FFmpeg drawtext using Jack's exact project TTFs
    with tempfile.TemporaryDirectory() as tmp:
        raw_png = os.path.join(tmp, "base.png")
        txt_png = os.path.join(tmp, "titled.png")
        save_rgb_png(img, raw_png)

        if mode == "intro":
            vf = (
                f"drawtext=fontfile='{FONT_PLAYFAIR}':text='Jack’s Travels':"
                f"fontcolor=#142f36:fontsize=104:x=(w-text_w)/2:y=430:"
                f"shadowcolor=#f5ecd2@0.75:shadowx=0:shadowy=3,"
                f"drawtext=fontfile='{FONT_BARLOW}':text='2  0  2  6':"
                f"fontcolor=#9b2615:fontsize=58:x=(w-text_w)/2:y=605,"
                f"drawtext=fontfile='{FONT_JOST}':text='A   T R A V E L   A T L A S':"
                f"fontcolor=#3f2e1d@0.88:fontsize=30:x=(w-text_w)/2:y=725"
            )
        else:
            vf = (
                f"drawtext=fontfile='{FONT_PLAYFAIR}':text='Jack’s Travels':"
                f"fontcolor=#142f36:fontsize=94:x=(w-text_w)/2:y=342:"
                f"shadowcolor=#f5ecd2@0.75:shadowx=0:shadowy=3,"
                f"drawtext=fontfile='{FONT_BARLOW}':text='2  0  2  6':"
                f"fontcolor=#9b2615:fontsize=52:x=(w-text_w)/2:y=484,"
                f"drawtext=fontfile='{FONT_JOST}':text='12 JOURNEYS   ·   7 COUNTRIES   ·   65 LEGS':"
                f"fontcolor=#3d2c1b@0.90:fontsize=27:x=(w-text_w)/2:y=572"
            )

        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", raw_png, "-vf", vf, txt_png],
            check=True,
        )
        titled = load_png_rgb(txt_png, cw, ch)

    return titled


def make_wax_seal(size: int = 260) -> tuple[np.ndarray, np.ndarray]:
    """Generate a 3D sculpted crimson ruby wax seal with embossed antique-gold 8-point compass star."""
    half = size / 2.0
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) - half
    rr = np.sqrt(xx * xx + yy * yy)
    phi = np.arctan2(yy, xx)

    # Organic hand-poured melted wax puddle boundary
    r_outer = (
        94.0
        + 6.2 * np.sin(3.0 * phi + 0.4)
        + 4.4 * np.cos(5.0 * phi - 0.8)
        + 2.3 * np.sin(7.0 * phi + 1.3)
        + 1.4 * np.cos(2.0 * phi + 2.1)
    )
    alpha = np.clip((r_outer - rr) * 0.9, 0.0, 1.0)

    # 3D sculpted wax heightfield:
    # 1. Rounded outer wax dome rim (r ~ 62..r_outer)
    rim_t = np.clip((rr - 62.0) / np.maximum(1.0, (r_outer - 62.0)), 0.0, 1.0)
    outer_rim = np.maximum(0.0, np.sin(rim_t * math.pi)) ** 0.72 * 10.5
    # 2. Flat recessed inner stamp basin
    basin = np.where(rr < 64.0, 3.8, 0.0).astype(np.float32)
    # 3. Raised inner embossed ring
    inner_ring = np.exp(-((rr - 56.0) / 3.0) ** 2) * 3.2
    # 4. Embossed 8-point compass star in center
    star_ang4 = np.abs(((phi + math.pi / 4.0) % (math.pi / 2.0)) - math.pi / 4.0)
    star_r_main = 45.0 / (np.cos(star_ang4) + 3.2 * np.sin(star_ang4) + 1e-5)
    star_ang4b = np.abs(((phi) % (math.pi / 2.0)) - math.pi / 4.0)
    star_r_sub = 30.0 / (np.cos(star_ang4b) + 3.2 * np.sin(star_ang4b) + 1e-5)
    star_r = np.maximum(star_r_main, star_r_sub)
    star_mask = np.clip((star_r - rr) * 0.65, 0.0, 1.0)
    center_dot = np.clip((8.0 - rr) * 0.7, 0.0, 1.0)
    emboss = np.maximum(star_mask * 3.0, center_dot * 3.6)

    # Combine heightfield smoothly
    height = (outer_rim + basin + inner_ring + emboss) * alpha

    # Compute 3D surface normals via gradient
    gy, gx = np.gradient(height)
    nx, ny, nz = -gx * 0.55, -gy * 0.55, np.ones_like(height)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx, ny, nz = nx / nlen, ny / nlen, nz / nlen

    # Overhead-left warm studio key light
    lx, ly, lz = -0.48, -0.58, 0.66
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    # Blinn-Phong glossy wax specular highlight
    hx, hy, hz = lx, ly, lz + 1.0
    hlen = math.sqrt(hx * hx + hy * hy + hz * hz)
    hx, hy, hz = hx / hlen, hy / hlen, hz / hlen
    spec = np.clip(nx * hx + ny * hy + nz * hz, 0.0, 1.0) ** 28.0

    # Deep ruby wax color (#9f1f16) with warm gold shimmer on embossed compass star & inner ring
    gold_catch = np.clip(star_mask * 0.65 + (inner_ring / 3.2) * 0.50 + center_dot * 0.6, 0.0, 1.0)
    base_r = 148.0 * (1.0 - gold_catch) + 216.0 * gold_catch
    base_g = 24.0 * (1.0 - gold_catch) + 174.0 * gold_catch
    base_b = 18.0 * (1.0 - gold_catch) + 84.0 * gold_catch

    lit = 0.42 + 0.72 * diff
    rgb = np.stack([
        base_r * lit + 95.0 * spec,
        base_g * lit + 68.0 * spec,
        base_b * lit + 52.0 * spec,
    ], axis=-1)

    return np.nan_to_num(np.clip(rgb, 0, 255), nan=0.0), np.nan_to_num(alpha, nan=0.0)


def bilinear_sample(img: np.ndarray, ys: np.ndarray, xs: np.ndarray) -> np.ndarray:
    """Vectorized bilinear sampling of an (H, W, 3) float32 image at float coords (ys, xs)."""
    ih, iw, _ = img.shape
    ys_c = np.clip(ys, 0.0, ih - 1.001)
    xs_c = np.clip(xs, 0.0, iw - 1.001)
    y0 = ys_c.astype(np.int32)
    x0 = xs_c.astype(np.int32)
    fy = (ys_c - y0)[..., None]
    fx = (xs_c - x0)[..., None]
    tl = img[y0, x0]
    tr = img[y0, x0 + 1]
    bl = img[y0 + 1, x0]
    br = img[y0 + 1, x0 + 1]
    return (tl * (1 - fx) + tr * fx) * (1 - fy) + (bl * (1 - fx) + br * fx) * fy


def render_3d_fold_frame(
    desk: np.ndarray,
    full_map: np.ndarray,
    cover: np.ndarray,
    theta: float,
    zoom: float,
    crease_strength: float,
    cam_y_shift: float = 0.0,
    warm_glow: float = 0.0,
    wax_seal: tuple[np.ndarray, np.ndarray] | None = None,
    wax_scale: float = 0.0,
    wax_alpha: float = 0.0,
    shake_xy: tuple[float, float] = (0.0, 0.0),
    fade_black: float = 1.0,
) -> np.ndarray:
    """
    Render a single 1080x1920 frame of the physical 3D horizontal-hinge parchment fold
    resting on the walnut desk at camera zoom `zoom`, using exact closed-form perspective
    inversion in vectorized numpy.

    cam_y_shift shifts the hinge vertically on screen (e.g., -390px centers the closed
    bottom-half folio dead-center in the 1080x1920 frame; 0px centers the full open map).
    """
    focal = 2550.0
    canvas = desk.copy()

    # Screen coordinates mapped into unzoomed map-space (origin at hinge)
    sx_off, sy_off = shake_xy
    hinge_y_screen = H * 0.5 + cam_y_shift + sy_off
    x_grid = (np.arange(W, dtype=np.float32) - W * 0.5 - sx_off) / zoom
    y_grid = (np.arange(H, dtype=np.float32) - hinge_y_screen) / zoom

    # 1. Determine visible footprint on desk to draw a realistic soft drop shadow
    # Bottom half ALWAYS occupies map-space y in [0, +HH], x in [-W/2, +W/2]
    # Top half occupies y in [y_top_edge, 0] when theta > pi/2
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    if theta <= math.pi * 0.5:
        y_flap_edge = (HH * cos_t * focal) / max(300.0, focal - HH * sin_t)
        y_min_map = 0.0
        y_max_map = float(HH)
    else:
        y_flap_edge = (HH * cos_t * focal) / max(300.0, focal - HH * sin_t)  # negative (upward)
        y_min_map = max(-float(HH), y_flap_edge)
        y_max_map = float(HH)

    # Soft drop shadow cast by the folio/map onto the wood desk
    if zoom < 0.996:
        sh_dx = 16.0
        sh_dy = 24.0
        sh_blur = 34.0
        # Signed distance to map rectangle in map-space (shifted by shadow offset)
        dx_box = np.maximum(np.abs(x_grid[None, :] - sh_dx) - W * 0.5, 0.0)
        y_mid = 0.5 * (y_min_map + y_max_map) + sh_dy
        y_half = 0.5 * (y_max_map - y_min_map)
        dy_box = np.maximum(np.abs(y_grid[:, None] - y_mid) - y_half, 0.0)
        dist = np.sqrt(dx_box * dx_box + dy_box * dy_box)
        sh_strength = 0.68 * (1.0 - smoothstep((zoom - 0.92) / 0.08))
        shadow_a = sh_strength * np.exp(-(dist / sh_blur) ** 2)
        canvas *= (1.0 - shadow_a[:, :, None])

    # 2. Composite crisp, unstretched bottom half of the map (map-space y in [0, HH])
    in_x = np.abs(x_grid) <= (W * 0.5 - 0.5)
    in_bot_y = (y_grid >= 0.0) & (y_grid <= HH - 0.5)
    bx_idx = np.where(in_x)[0]
    by_idx = np.where(in_bot_y)[0]

    if len(bx_idx) > 0 and len(by_idx) > 0:
        src_x = x_grid[bx_idx] + W * 0.5
        src_y = y_grid[by_idx] + HH
        bot_patch = bilinear_sample(full_map, src_y[:, None], src_x[None, :])

        # Realistic feathered cast shadow from the lifting parchment flap onto the bottom map
        if 0.01 < theta < math.pi * 0.85:
            # Shadow edge extends slightly past the projected flap edge downward
            sh_reach = max(40.0, y_flap_edge + 170.0 * sin_t) if theta < math.pi * 0.5 else 150.0 * sin_t
            dy_local = y_grid[by_idx][:, None]
            t_sh = np.clip(1.0 - dy_local / max(1.0, sh_reach), 0.0, 1.0)
            cast_dark = 0.42 * (sin_t ** 0.7) * (t_sh ** 1.35)
            bot_patch *= (1.0 - cast_dark[:, :, None])

        # Soft ambient occlusion crease right along y = 0 (center hinge)
        if crease_strength > 0.001:
            dy_c = y_grid[by_idx][:, None]
            ao = crease_strength * 0.28 * np.exp(-(dy_c / 14.0) ** 2)
            bot_patch *= (1.0 - ao[:, :, None])

        canvas[by_idx[0]:by_idx[-1] + 1, bx_idx[0]:bx_idx[-1] + 1] = bot_patch

    # 3. Render the 3D perspective rotating flap (hinged along y = 0 in map-space!)
    #    - For theta < pi/2: draws the aged parchment COVER lifting upward from [0, +y_flap_edge]
    #    - For theta > pi/2: draws the TOP HALF of the real map swinging downward onto [y_flap_edge, 0]
    if abs(cos_t) > 0.012:
        if theta < math.pi * 0.5:
            # Flap covers screen rows where map-space y in [0, y_flap_edge]
            row_mask = (y_grid >= 0.0) & (y_grid <= y_flap_edge)
            src_img = cover
            is_cover = True
            # Surface normal of cover facing camera as it lifts: (0, -sin_t, cos_t)
            # Overhead-upper-left light dir L = (0, -0.35, 0.94)
            ndotl = max(0.0, (-sin_t) * (-0.35) + cos_t * 0.94)
            shade = 0.74 + 0.26 * min(1.0, ndotl / 0.94)
        else:
            # Top half of real map covers screen rows where map-space y in [y_flap_edge, 0]
            row_mask = (y_grid >= y_flap_edge) & (y_grid <= 0.0)
            src_img = full_map[:HH, :, :]
            is_cover = False
            # Normal of top half opening toward desk: (0, sin_t, -cos_t)
            ndotl = max(0.0, sin_t * (-0.30) + (-cos_t) * 0.95)
            shade = 0.72 + 0.28 * min(1.0, ndotl / 0.95)

        fy_idx = np.where(row_mask)[0]
        if len(fy_idx) > 0:
            dy = y_grid[fy_idx]  # signed distance from hinge in map-space
            # Exact closed-form perspective inversion:
            #   dy = (v * cos_t * f) / (f - v * sin_t)
            #   => v = (dy * f) / (f * cos_t + dy * sin_t)
            denom = focal * cos_t + dy * sin_t
            v = (dy * focal) / np.where(np.abs(denom) < 1e-3, 1e-3, denom)
            v_valid = (v >= 0.0) & (v <= HH - 0.5)
            fy_idx = fy_idx[v_valid]
            v = v[v_valid]

            if len(fy_idx) > 0:
                # Perspective horizontal foreshortening factor per row
                inv_scale = (focal - v * sin_t) / focal  # < 1 when flap lifts closer to camera!
                # Map u = x_grid * inv_scale into [0, W-1]
                u_mat = x_grid[None, :] * inv_scale[:, None] + W * 0.5
                valid_x = (u_mat >= 0.0) & (u_mat <= W - 1.001)

                # Source v coordinate inside cover (0 at top hinge -> HH at bottom)
                # or inside top half of map (HH at bottom hinge -> 0 at top)
                src_v = v if is_cover else (HH - 1.0 - v)
                src_v_mat = np.broadcast_to(src_v[:, None], u_mat.shape)

                flap_rgb = bilinear_sample(src_img, src_v_mat, u_mat)

                # Subtle shading gradient along the paper curvature + hinge ambient occlusion
                v_norm = (v / HH)[:, None, None]
                grad_shade = shade * (0.94 + 0.06 * v_norm)
                flap_rgb *= grad_shade

                if crease_strength > 0.001:
                    ao_f = crease_strength * 0.26 * np.exp(-(v[:, None] / 14.0) ** 2)
                    flap_rgb *= (1.0 - ao_f[:, :, None])

                # Subtle warm edge highlight on the lifting paper edge when angled
                if sin_t > 0.15:
                    edge_hl = (np.exp(-((HH - v) / 6.0) ** 2) * 28.0 * sin_t)[:, None, None]
                    flap_rgb = np.clip(flap_rgb + edge_hl, 0.0, 255.0)

                # Anti-aliased horizontal edges of the perspective trapezoid
                aa_l = np.clip(u_mat * 0.9, 0.0, 1.0)
                aa_r = np.clip((W - 1.0 - u_mat) * 0.9, 0.0, 1.0)
                aa_mask = np.where(valid_x, np.minimum(aa_l, aa_r), 0.0)[:, :, None]

                dest = canvas[fy_idx, :]
                canvas[fy_idx, :] = dest * (1.0 - aa_mask) + flap_rgb * aa_mask

    # 4. Optional subtle warm golden studio vignette glow (for Year-in-Review hold)
    if warm_glow > 0.001:
        yy_n = (np.arange(H, dtype=np.float32) / H - 0.5)[:, None]
        xx_n = (np.arange(W, dtype=np.float32) / W - 0.5)[None, :]
        r2 = xx_n * xx_n + yy_n * yy_n
        glow = 1.0 + warm_glow * 0.07 * np.exp(-r2 * 4.5) - warm_glow * 0.14 * r2
        canvas[:, :, 0] *= (glow * (1.0 + warm_glow * 0.025))
        canvas[:, :, 1] *= (glow * (1.0 + warm_glow * 0.010))
        canvas[:, :, 2] *= glow

    # 5. Optional 3D crimson wax seal stamped onto the closed outro folio!
    if wax_seal is not None and wax_alpha > 0.001 and wax_scale > 0.05:
        seal_rgb, seal_a = wax_seal
        ssz = seal_rgb.shape[0]
        # Target center in screen coords: bottom-center of folded cover (map-space x=0, y=755)
        cx_s = W * 0.5 + sx_off
        cy_s = hinge_y_screen + 755.0 * zoom
        eff_scale = zoom * wax_scale
        half_out = int(math.ceil(ssz * 0.5 * eff_scale)) + 20

        y0 = max(0, int(cy_s) - half_out)
        y1 = min(H, int(cy_s) + half_out)
        x0 = max(0, int(cx_s) - half_out)
        x1 = min(W, int(cx_s) + half_out)

        gy = (np.arange(y0, y1, dtype=np.float32) - cy_s) / eff_scale + ssz * 0.5
        gx = (np.arange(x0, x1, dtype=np.float32) - cx_s) / eff_scale + ssz * 0.5

        # Soft drop shadow under wax seal
        sh_gy = (np.arange(y0, y1, dtype=np.float32) - (cy_s + 9.0 * eff_scale)) / eff_scale + ssz * 0.5
        sh_gx = (np.arange(x0, x1, dtype=np.float32) - (cx_s + 6.0 * eff_scale)) / eff_scale + ssz * 0.5
        sh_in = (sh_gy[:, None] >= 0) & (sh_gy[:, None] < ssz - 1) & (sh_gx[None, :] >= 0) & (sh_gx[None, :] < ssz - 1)
        sh_mask = np.where(sh_in, seal_a[np.clip(sh_gy, 0, ssz - 1).astype(np.int32)[:, None],
                                         np.clip(sh_gx, 0, ssz - 1).astype(np.int32)[None, :]], 0.0)
        canvas[y0:y1, x0:x1] *= (1.0 - (sh_mask * 0.36 * wax_alpha)[:, :, None])

        # Bilinear-sampled wax seal composite
        in_s = (gy[:, None] >= 0) & (gy[:, None] < ssz - 1.001) & (gx[None, :] >= 0) & (gx[None, :] < ssz - 1.001)
        s_rgb = bilinear_sample(seal_rgb, np.broadcast_to(gy[:, None], in_s.shape), np.broadcast_to(gx[None, :], in_s.shape))
        s_a_img = np.broadcast_to(seal_a[:, :, None], (ssz, ssz, 3))
        s_a = bilinear_sample(s_a_img, np.broadcast_to(gy[:, None], in_s.shape), np.broadcast_to(gx[None, :], in_s.shape))[:, :, 0]
        m = np.where(in_s, s_a * wax_alpha, 0.0)[:, :, None]
        canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1.0 - m) + s_rgb * m

    if fade_black < 0.999:
        canvas *= fade_black

    return np.clip(canvas, 0, 255).astype(np.uint8)


def open_ffmpeg_writer(out_path: str):
    return subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
            "-i", "pipe:0",
            "-an",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1",
            "-preset", "fast", "-crf", "19.5",
            "-maxrate", "12M", "-bufsize", "20M",
            "-g", "60", "-bf", "2",
            "-video_track_timescale", "30000",
            out_path,
        ],
        stdin=subprocess.PIPE,
    )


def main():
    os.makedirs(WORK_DIR, exist_ok=True)
    f0_path = os.path.join(WORK_DIR, "frame0.png")
    fl_path = os.path.join(WORK_DIR, "frame_last.png")

    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VIDEO_IN, "-frames:v", "1", f0_path], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.05", "-i", VIDEO_IN, "-frames:v", "1", fl_path], check=True)

    print("Generating procedural walnut desk, vintage parchment covers & 3D wax seal...", flush=True)
    frame0 = load_png_rgb(f0_path, W, H)
    frame_last = load_png_rgb(fl_path, W, H)
    desk = make_wood_desk()
    cover_intro = make_parchment_cover(frame0, mode="intro")
    cover_outro = make_parchment_cover(frame0, mode="outro")
    wax_seal = make_wax_seal(260)

    # ── 1. RENDER PRO INTRO (3.50s = 105 frames) ──
    print("Rendering 3D perspective unfolding intro (105 frames)...", flush=True)
    proc = open_ffmpeg_writer(INTRO_MP4)
    f0_u8 = np.clip(frame0, 0, 255).astype(np.uint8)
    for f in range(INTRO_FRAMES):
        t = f / FPS
        if f >= INTRO_FRAMES - 3:
            # Exact pixel-for-pixel handoff to frame 0 of Jacks-Travels-Full (1).mp4
            proc.stdin.write(f0_u8.tobytes())
            continue
        p_fold = smootherstep((t - 0.30) / 1.90)
        theta = p_fold * math.pi
        p_zoom = smootherstep((t - 0.85) / 2.45)
        zoom = 0.82 + 0.18 * p_zoom
        # Start with closed folio centered dead-center on the desk (-390px), pan smoothly to 0 as map opens!
        p_pan = smootherstep((t - 0.55) / 1.85)
        cam_y = -390.0 * (1.0 - p_pan)
        crease = (1.0 - smoothstep((t - 2.05) / 0.65)) * smoothstep((t - 0.30) / 0.25)
        fade_in = smoothstep(t / 0.25)
        img = render_3d_fold_frame(desk, frame0, cover_intro, theta, zoom, crease, cam_y_shift=cam_y, fade_black=fade_in)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("Intro render failed")
    print(f"Rendered: {INTRO_MP4}", flush=True)

    # ── 2. RENDER PRO OUTRO (8.40s = 252 frames) ──
    print("Rendering 3D perspective fold-closed & wax-seal outro (252 frames)...", flush=True)
    proc = open_ffmpeg_writer(OUTRO_MP4)
    fl_u8 = np.clip(frame_last, 0, 255).astype(np.uint8)
    for f in range(OUTRO_FRAMES):
        t = f / FPS
        if f == 0:
            # Exact pixel-for-pixel continuity from last frame of main film
            proc.stdin.write(fl_u8.tobytes())
            continue

        # 0.00s -> 2.35s: Regal hold on finished world map with warm golden glow
        # 2.25s -> 5.10s: Smooth camera pull-back 1.00x -> 0.82x onto walnut desk
        # 2.55s -> 4.95s: Top half physically folds BACK DOWN (pi -> 0) into closed folio!
        p_pull = smootherstep((t - 2.25) / 2.85)
        zoom = 1.00 - 0.18 * p_pull

        p_close = smootherstep((t - 2.55) / 2.40)
        theta = (1.0 - p_close) * math.pi

        # Smoothly pan camera downward as the atlas folds shut so closed wax-sealed folio sits dead-center!
        p_pan_out = smootherstep((t - 2.90) / 2.20)
        cam_y = -390.0 * p_pan_out

        warm_glow = smoothstep(t / 0.80) * (1.0 - smoothstep((t - 2.20) / 1.00))
        crease = smoothstep((t - 2.55) / 0.35) * (1.0 - smoothstep((t - 4.75) / 0.35))

        # Wax seal stamps right on the FINAL BRASS BUTTON HIT (outro t = 5.95s -> 6.18s)!
        wax_alpha = 0.0
        wax_scale = 1.0
        shake_xy = (0.0, 0.0)
        if t >= 5.88:
            u = clip01((t - 5.88) / 0.22)
            wax_alpha = smoothstep(u * 1.6)
            # Crisp physical stamp press: descends from 1.38x -> 0.96x -> settles to 1.00x
            if u < 0.72:
                k = smootherstep(u / 0.72)
                wax_scale = 1.38 - 0.42 * k
            else:
                k = smoothstep((u - 0.72) / 0.28)
                wax_scale = 0.96 + 0.04 * k
            # Subtle 3px tactile desk thump vibration right at impact (t = 6.02s -> 6.24s)
            if 6.02 <= t <= 6.24:
                dt = t - 6.02
                env = math.exp(-dt * 18.0)
                shake_xy = (2.5 * env * math.sin(dt * 95.0), 3.8 * env * math.cos(dt * 80.0))

        # Clean fade to rich black over the final 1.0s (7.40s -> 8.40s) as final chord dies out
        fade_out = 1.0 - smoothstep((t - 7.40) / 1.00)

        img = render_3d_fold_frame(
            desk, frame_last, cover_outro, theta, zoom, crease,
            cam_y_shift=cam_y,
            warm_glow=warm_glow,
            wax_seal=wax_seal,
            wax_scale=wax_scale,
            wax_alpha=wax_alpha,
            shake_xy=shake_xy,
            fade_black=fade_out,
        )
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("Outro render failed")
    print(f"Rendered: {OUTRO_MP4}", flush=True)


if __name__ == "__main__":
    main()
