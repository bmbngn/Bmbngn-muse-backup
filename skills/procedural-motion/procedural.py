#!/usr/bin/env python3
"""Procedural motion for the soto comparison reel.

No cloud, no tokens, no browser, no downloads: PIL + numpy + ffmpeg only.
Takes a v2 still and animates it with:
  - steam wisps: soft blobs drifting up, fading in/out, slight sideways sway
  - pour stream: animated highlight dashes running down the painted stream
    column + expanding ripple rings at the impact point
  - swirl: a slow polar rotation of the wok/paste region (reads as stirring)
  - slow zoom-in (same family as the ffmpeg zoompan baseline)

Usage: python3 procedural.py  (writes frames + scene mp4s under compare/procedural/)
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.expanduser("~/workspace/soto-tamanan-video")
OUT = f"{BASE}/compare/procedural"
W, H, FPS, DUR = 854, 480, 30, 7.0
N = int(FPS * DUR)

SCENES = {
    # scene: (still, title, effects)
    "01-stir": {
        "still": f"{BASE}/images-v2/clip03-stageB.png",
        "title": "2 sendok makan minyak",
        "steam": [(0.34, 0.44, 0.10, 0.00, 0.16, 1.0, 70),
                  (0.48, 0.42, 0.08, 0.35, 0.13, 1.2, 60),
                  (0.60, 0.40, 0.12, 0.65, 0.15, 0.9, 55)],
        "swirl": {"cx": 0.45, "cy": 0.62, "r": 150, "max_angle": 0.35},
        "zoom": 0.06,
    },
    "02-pour-santan": {
        "still": f"{BASE}/images-v2/clip05-stageA.png",
        "title": "200 ml santan - 1 sdt garam - 1/2 sdt kaldu",
        "steam": [(0.38, 0.52, 0.30, 0.10, 0.14, 1.0, 55),
                  (0.62, 0.50, 0.28, 0.55, 0.12, 1.1, 50)],
        "pour": {"x0": 0.475, "y0": 0.335, "x1": 0.505, "y1": 0.665,
                 "impact": (0.51, 0.665), "width": 16},
        "zoom": 0.05,
    },
    "03-ladle": {
        "still": f"{BASE}/images-v2/clip07-stageB.png",
        "title": "Nasi - soun - kol - tauge - telur rebus",
        "steam": [(0.42, 0.55, 0.28, 0.05, 0.13, 1.1, 60),
                  (0.68, 0.52, 0.26, 0.45, 0.15, 1.0, 55),
                  (0.55, 0.58, 0.34, 0.80, 0.12, 0.9, 50)],
        "pour": {"x0": 0.465, "y0": 0.375, "x1": 0.495, "y1": 0.585,
                 "impact": (0.50, 0.585), "width": 15},
        "zoom": 0.05,
    },
}


def steam_sprite(size):
    """Soft radial white blob, RGBA."""
    s = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(s)
    d.ellipse([0, 0, size, size], fill=255)
    s = s.filter(ImageFilter.GaussianBlur(size / 3.2))
    a = np.asarray(s).astype(np.float32) / 255.0
    # soften the core so it reads as vapour, not a ball
    a = a ** 1.6
    out = np.zeros((size, size, 4), dtype=np.uint8)
    out[..., 0] = 255; out[..., 1] = 250; out[..., 2] = 240
    out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


SPRITES = {s: steam_sprite(s) for s in (90, 130, 170)}


def load_base(path):
    im = Image.open(path).convert("RGB")
    # centre-crop to 16:9 then resize to reel size
    w, h = im.size
    target = 16 / 9
    if w / h > target:
        nw = int(h * target); x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / target); y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((W, H), Image.LANCZOS)


def swirl_crop(arr, cx, cy, R, angle):
    """Rotate pixels around (cx, cy) by `angle`, falling off to 0 at radius R.
    arr: HxWx3 uint8 numpy array (the crop, centre at cx, cy in crop coords)."""
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx * dx + dy * dy)
    theta = np.arctan2(dy, dx)
    fall = np.clip(1.0 - r / R, 0.0, 1.0) ** 1.5
    th2 = theta - angle * fall
    sx = cx + r * np.cos(th2)
    sy = cy + r * np.sin(th2)
    sx = np.clip(sx, 0, w - 1.001); sy = np.clip(sy, 0, h - 1.001)
    x0 = np.floor(sx).astype(np.int32); y0 = np.floor(sy).astype(np.int32)
    x1 = np.minimum(x0 + 1, w - 1); y1 = np.minimum(y0 + 1, h - 1)
    fx = (sx - x0)[..., None]; fy = (sy - y0)[..., None]
    a = arr[y0, x0].astype(np.float32); b = arr[y0, x1].astype(np.float32)
    c = arr[y1, x0].astype(np.float32); d = arr[y1, x1].astype(np.float32)
    out = (a * (1 - fx) * (1 - fy) + b * fx * (1 - fy)
           + c * (1 - fx) * fy + d * fx * fy)
    mask = (r < R)[..., None]
    return np.where(mask, out, arr.astype(np.float32)).astype(np.uint8)


def render_scene(name, cfg):
    sdir = f"{OUT}/{name}"
    os.makedirs(sdir, exist_ok=True)
    base = load_base(cfg["still"])
    base_np = np.asarray(base)
    zoom = cfg.get("zoom", 0.05)
    sw = cfg.get("swirl")
    pour = cfg.get("pour")
    wisps = cfg.get("steam", [])
    for i in range(N):
        t = i / FPS
        p = i / (N - 1)  # 0..1 progress
        # slow zoom-in
        z = 1.0 + zoom * p
        cw, ch = int(W / z), int(H / z)
        x0, y0 = (W - cw) // 2, (H - ch) // 2
        frame = base.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
        # swirl (stir) on the wok region
        if sw:
            arr = np.array(frame)  # writable copy (asarray of a PIL image is read-only)
            R = sw["r"]
            cx, cy = int(sw["cx"] * W), int(sw["cy"] * H)
            x1, y1 = max(0, cx - R), max(0, cy - R)
            x2, y2 = min(W, cx + R), min(H, cy + R)
            crop = arr[y1:y2, x1:x2]
            ang = sw["max_angle"] * p + 0.03 * math.sin(2 * math.pi * 2 * t / DUR)
            crop2 = swirl_crop(crop, cx - x1, cy - y1, R, ang)
            arr[y1:y2, x1:x2] = crop2
            frame = Image.fromarray(arr)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        # pour stream: soft travelling highlight + impact ripples
        # (hard dash rectangles looked like floating blocks — removed)
        if pour:
            px0, py0 = pour["x0"] * W, pour["y0"] * H
            px1, py1 = pour["x1"] * W, pour["y1"] * H
            wd = pour["width"]
            d.rounded_rectangle([px0 - wd / 2, py0, px1 + wd / 2, py1], radius=wd / 2,
                                fill=(255, 255, 255, 45))
            # one soft glow blob sliding down the stream (heavily blurred, no edges)
            f = ((t * 0.8) % 1.0)
            gy = py0 + f * (py1 - py0)
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            gd.ellipse([px0 - 9, gy - 26, px1 + 9, gy + 26], fill=(255, 255, 255, 110))
            glow = glow.filter(ImageFilter.GaussianBlur(9))
            ov = Image.alpha_composite(ov, glow)
            d = ImageDraw.Draw(ov)
            ix, iy = pour["impact"][0] * W, pour["impact"][1] * H
            for k in range(3):
                f = ((t * 0.5 + k / 3.0) % 1.0)
                rr = 8 + f * 72
                al = int(150 * (1 - f))
                d.ellipse([ix - rr, iy - rr * 0.45, ix + rr, iy + rr * 0.45],
                          outline=(255, 255, 255, al), width=4)
        # stir cue: a soft golden arc + bubbles orbiting the wok centre
        # (the paste is already a concentric swirl, so rotating it is invisible —
        # the moving arc is what reads as stirring)
        if sw:
            cx, cy = sw["cx"] * W, sw["cy"] * H
            ang0 = (t * 103) % 360  # one revolution per ~3.5 s
            arc_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ad = ImageDraw.Draw(arc_layer)
            R = 110
            ad.arc([cx - R, cy - R * 0.55, cx + R, cy + R * 0.55],
                   start=ang0, end=ang0 + 70, fill=(255, 242, 200, 135), width=13)
            for k in range(3):
                a = math.radians(ang0 + k * 120)
                bx = cx + R * 0.95 * math.cos(a)
                by = cy + R * 0.55 * 0.95 * math.sin(a)
                ad.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 255, 255, 200))
            arc_layer = arc_layer.filter(ImageFilter.GaussianBlur(5))
            ov = Image.alpha_composite(ov, arc_layer)
            d = ImageDraw.Draw(ov)
        # steam wisps
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for (fx, fy0, fy1, phase, speed, scale, amax) in wisps:
            f = ((t * speed + phase) % 1.0)
            yy = (fy0 + (fy1 - fy0) * f) * H
            xx = fx * W + 12 * math.sin(2 * math.pi * (t * 0.35 + phase))
            al = amax * math.sin(math.pi * f)
            size = int(150 * scale * (0.7 + 0.6 * f))
            spr = SPRITES[130 if size > 140 else (90 if size < 110 else 130)]
            spr = spr.resize((size, size), Image.LANCZOS)
            a = spr.split()[3].point(lambda v: int(v * al / 255))
            spr.putalpha(a)
            layer.alpha_composite(spr, (int(xx - size / 2), int(yy - size / 2)))
        ov = Image.alpha_composite(ov, layer)
        frame = Image.alpha_composite(frame.convert("RGBA"), ov).convert("RGB")
        frame.save(f"{sdir}/f{i:04d}.jpg", quality=92)
    print(name, "frames done", flush=True)


if __name__ == "__main__":
    for name, cfg in SCENES.items():
        render_scene(name, cfg)
    print("ALL SCENES DONE")
