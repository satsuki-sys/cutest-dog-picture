#!/usr/bin/env python3
"""Cutest Dog Picture Showdown entry.

Procedurally draws one charming puppy portrait with pure Python stdlib
(no third-party deps, no network, no embedded image) and writes it to
/output/entry.png (800x800 PNG, well under 1 MiB).

Idea: a golden puppy peeking over a soft rose blanket, big glossy eyes,
warm sunset-cream light, one tiny daisy on the blanket.
"""

import math
import os
import struct
import zlib

W, H = 800, 800


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def blend(self, x, y, color, alpha=1.0):
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        a = alpha
        for c in range(3):
            self.px[i + c] = int(self.px[i + c] * (1 - a) + color[c] * a)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, shade=0.0):
        """Filled ellipse; shade darkens toward the bottom edge (-1..1)."""
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, int(cy - ry)), min(self.h, int(cy + ry) + 1)):
            dy = (y - cy) / ry
            if abs(dy) >= 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            x0 = max(0, int(cx - dx))
            x1 = min(self.w - 1, int(cx + dx))
            col = color
            if shade:
                f = 1 + shade * dy * 0.5
                col = tuple(max(0, min(255, int(v * f))) for v in color)
            i = (y * self.w + x0) * 3
            for x in range(x0, x1 + 1):
                if alpha >= 1.0:
                    self.px[i] = col[0]
                    self.px[i + 1] = col[1]
                    self.px[i + 2] = col[2]
                else:
                    for c in range(3):
                        self.px[i + c] = int(self.px[i + c] * (1 - alpha) + col[c] * alpha)
                i += 3

    def rot_ellipse(self, cx, cy, rx, ry, angle_deg, color, alpha=1.0):
        """Filled ellipse rotated by angle_deg (clockwise, degrees)."""
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)
        for y in range(max(0, int(cy - max(rx, ry))), min(self.h, int(cy + max(rx, ry)) + 1)):
            for x in range(max(0, int(cx - max(rx, ry))), min(self.w, int(cx + max(rx, ry)) + 1)):
                dx, dy = x - cx, y - cy
                # inverse rotation
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1:
                    self.blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = int(math.hypot(x1 - x0, y1 - y0)) * 2 + 1
        for s in range(steps + 1):
            t = s / steps
            self.circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                        width / 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = int(r * abs(a1 - a0)) + 1
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            self.circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                        width / 2, color)

    def soft_circle(self, cx, cy, r, color, alpha_max=0.35, steps=24):
        """Soft-edged glow: concentric circles fading outward."""
        for i in range(steps, 0, -1):
            t = i / steps
            self.circle(cx, cy, int(r * t), color, alpha_max * (1 - t) * 0.6)

    def save_png(self, path):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            raw.extend(self.px[y * self.w * 3:(y + 1) * self.w * 3])
        data = zlib.compress(bytes(raw), 6)

        def chunk(typ, payload):
            c = struct.pack(">I", len(payload)) + typ + payload
            return c + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", data)
        png += chunk(b"IEND", b"")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def draw():
    c = Canvas(W, H)

    # --- warm background: vertical gradient cream -> peach ---
    top = (255, 238, 208)
    bot = (255, 205, 158)
    for y in range(H):
        t = y / (H - 1)
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        i = y * W * 3
        for x in range(W):
            c.px[i] = col[0]
            c.px[i + 1] = col[1]
            c.px[i + 2] = col[2]
            i += 3

    # --- soft glow behind the puppy's head ---
    c.soft_circle(400, 370, 330, (255, 250, 225), alpha_max=0.5)

    # --- gentle bokeh dots in the corners ---
    for (x, y, r, col) in [
        (110, 130, 26, (255, 190, 190)), (690, 110, 20, (255, 220, 140)),
        (90, 300, 16, (255, 220, 140)), (715, 290, 24, (255, 190, 190)),
        (640, 60, 12, (255, 200, 170)), (150, 60, 12, (255, 225, 160)),
    ]:
        c.soft_circle(x, y, r, col, alpha_max=0.45)

    # --- floppy ears (behind the head) ---
    ear = (178, 118, 58)
    c.rot_ellipse(215, 400, 62, 150, 24, ear)
    c.rot_ellipse(585, 400, 62, 150, -24, ear)
    # inner ear, lighter
    c.rot_ellipse(232, 415, 38, 105, 24, (205, 148, 88))
    c.rot_ellipse(568, 415, 38, 105, -24, (205, 148, 88))

    # --- head ---
    gold = (233, 178, 108)
    c.ellipse(400, 385, 205, 195, gold, shade=0.12)

    # --- forehead tuft ---
    c.ellipse(400, 215, 55, 42, (240, 195, 130))
    c.ellipse(360, 225, 34, 30, (240, 195, 130))
    c.ellipse(440, 225, 34, 30, (240, 195, 130))

    # --- muzzle ---
    c.ellipse(400, 480, 128, 92, (250, 226, 182))

    # --- blush ---
    c.circle(272, 452, 30, (248, 170, 150), alpha=0.55)
    c.circle(528, 452, 30, (248, 170, 150), alpha=0.55)

    # --- eyes: big, dark, glossy ---
    dark = (58, 34, 18)
    for ex in (318, 482):
        c.circle(ex, 362, 36, dark)
        # big glossy highlight, up-left
        c.circle(ex - 13, 348, 12, (255, 255, 255))
        c.circle(ex + 11, 374, 5, (255, 255, 255), alpha=0.9)
        # tiny catchlight
        c.circle(ex - 4, 372, 3, (255, 255, 255), alpha=0.8)
    # gentle eyelid arcs above the eyes
    c.arc(318, 360, 44, math.radians(200), math.radians(340), 7, (214, 158, 92))
    c.arc(482, 360, 44, math.radians(200), math.radians(340), 7, (214, 158, 92))
    # soft eyebrows
    c.rot_ellipse(318, 306, 26, 9, -8, (240, 198, 132))
    c.rot_ellipse(482, 306, 26, 9, 8, (240, 198, 132))

    # --- nose ---
    c.ellipse(400, 462, 34, 24, (122, 66, 52))
    c.circle(389, 454, 7, (255, 255, 255), alpha=0.85)
    # philtrum + smile
    c.thick_line(400, 484, 400, 500, 5, (122, 66, 52))
    c.arc(372, 486, 28, math.radians(15), math.radians(165), 6, (122, 66, 52))
    c.arc(428, 486, 28, math.radians(15), math.radians(165), 6, (122, 66, 52))
    # little tongue peeking
    c.ellipse(400, 528, 22, 12, (244, 150, 150))

    # --- blanket: soft rose, wavy top edge, puppy peeking over it ---
    blanket = (232, 172, 158)
    # draw blanket as stacked rows with a wavy top edge
    for y in range(620, H):
        t = (y - 620) / (H - 620)
        col = tuple(int(blanket[i] + (214 - blanket[i]) * t * 0.4) for i in range(3))
        edge = 628 + int(8 * math.sin(y * 0.05))
        for x in range(W):
            if y >= edge - int(6 * math.sin(x * 0.02 + 1.0)):
                i = (y * W + x) * 3
                c.px[i] = col[0]
                c.px[i + 1] = col[1]
                c.px[i + 2] = col[2]
    # blanket top fold highlight
    for x in range(W):
        y = 628 - int(6 * math.sin(x * 0.02 + 1.0))
        c.circle(x, y, 4, (244, 196, 182), alpha=0.8)

    # --- front paws resting on the blanket edge ---
    paw = (250, 226, 182)
    c.ellipse(322, 652, 52, 34, paw)
    c.ellipse(478, 652, 52, 34, paw)
    # toe lines
    for px in (322, 478):
        for dx in (-18, 0, 18):
            c.thick_line(px + dx, 640, px + dx, 668, 3, (214, 178, 128))

    # --- one tiny daisy on the blanket ---
    stem_x, stem_y = 632, 742
    c.thick_line(stem_x, stem_y, 640, 706, 4, (110, 160, 100))
    for k in range(6):
        a = k * math.pi / 3
        c.ellipse(int(640 + 16 * math.cos(a)), int(694 + 16 * math.sin(a)),
                  12, 12, (255, 255, 255))
    c.circle(640, 694, 10, (255, 205, 80))

    return c


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    canvas = draw()
    size = canvas.save_png(out)
    print(f"wrote {out}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
