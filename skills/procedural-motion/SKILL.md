# Procedural Motion

Animate still images with code-drawn motion — steam, pouring, stirring cues —
using only PIL + numpy + ffmpeg. No cloud, no tokens, no account, no browser,
no downloads. Built because video generation is blocked for this account and
Gemini image generation is at quota zero, so cooking videos are stills + motion.

## When to use
- A video built from generated stills (cooking format, Amul Huzni format) that
  needs to feel alive: steam rising, liquid pouring, something stirring.
- Any time the alternative would be a cloud video tool with daily credits,
  a sign-in, or a watermark. This runs entirely on the VM, unlimited, free.

## When NOT to use
- It cannot move anything painted in the still: hands, spatulas, ladles stay
  frozen. It only adds overlays (steam, highlights, ripples, arcs) and whole-
  frame moves (zoom). If the shot needs a hand to actually chop or stir, this
  cannot do it — no local tool on this VM can (see "Local AI video" below).

## Install
Nothing to install. Requires Python 3 + Pillow + numpy (both already on the
VM) and ffmpeg. Script: `procedural.py` in this skill folder.

## How to use
1. Pick the stills (already generated in the locked style, hands-only).
2. View each still and note the anchor points as fractions of the frame
   (x 0–1 left→right, y 0–1 top→bottom):
   - steam: where vapour rises from (pot, wok, bowl), and how high it goes
   - pour: stream start (cup/ladle lip) and end (broth surface), impact point
   - stir: centre of the pan/paste and its radius
3. Edit the `SCENES` dict in `procedural.py`: one entry per scene with the
   still path, on-screen title, and effect anchors.
4. Run: `python3 procedural.py` — writes 7 s × 30 fps frames per scene
   (about 20 s render for 3 scenes) as `compare/procedural/<scene>/fNNNN.jpg`.
5. Encode each scene and burn in its title, then concat with a title card:
   ```bash
   ffmpeg -y -v error -framerate 30 -i procedural/<scene>/f%04d.jpg \
     -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -r 30 procedural/<scene>.mp4
   ffmpeg -y -v error -i procedural/<scene>.mp4 -vf \
     "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='<title>':fontsize=32:fontcolor=white:x=(w-text_w)/2:y=h-80:box=1:boxcolor=black@0.55:boxborderw=12" \
     -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -an procedural/scene-<n>.mp4
   # title card + scenes, concat, mobile transcode (854x480, faststart, ~800k maxrate)
   ```
6. Verify frames before delivering: check the mid-frame of each scene for
   overlay artefacts (see lessons).

## Effects (all in procedural.py)
- **steam**: soft radial-gradient blobs drifting up, alpha fading in/out,
  slight sideways sway. Anchors: list of (x, y_start, y_end, phase, speed,
  scale, max_alpha). Keep max_alpha 50–70 — subtle reads as steam, strong
  reads as smoke.
- **pour**: a soft glow blob sliding down the painted stream column (heavily
  blurred, no hard edges) + 3 expanding ripple rings at the impact point.
- **stir**: a soft golden arc + 3 bright dots orbiting the pan centre, one
  revolution per ~3.5 s. Plus a slow polar rotation of the pan region
  (kept, but see lesson: it is nearly invisible on its own).
- **zoom**: slow zoom-in 1.00→1.05/1.06 over the clip.

## Lessons (learned 2026-12-02, soto tamanan test)
- Hard-edged highlight dashes running down a stream look like floating white
  blocks. Use one heavily blurred glow blob instead — no edges, no artefacts.
- Rotating a concentric texture is invisible: the wok paste is already a
  circular swirl, so a polar rotation changes almost nothing. The moving arc
  + orbiting dots are what read as stirring.
- Steam sprites need a soft alpha falloff (radial gradient ** 1.6) or they
  read as balls.
- Verify with two frames from the same scene at different times: if the
  effect cannot be told apart between them, it is too subtle.

## Local AI video — checked, not viable (2026-12-02)
Wan 2.1 (the open video model) needs 8.19 GB VRAM, or ~16 GB RAM on CPU.
This VM has 7.9 GB total RAM with ~0.8 GB available and no GPU. The smallest
CPU model (ModelScope T2V 1.7B, 256 px) took 203 s for 1 s of video on an
8-core machine; this VM has 4 shared cores. Do not attempt local AI video
generation here — procedural motion is the installable substitute.

## Cloud alternatives (for reference only — all need accounts/credits)
Google Flow (Veo 3.1 Lite): 50 free credits/day ≈ five 8 s 720p clips, no
visible watermark. LoReMotion: unlimited ad-supported. Qwen: free ~5 s clips.
Kling/Hailuo/Pika/Luma free tiers all shrank or ended in 2026. These are NOT
installed skills — they are web tools with sign-ins and daily limits, which is
exactly what this skill avoids.
