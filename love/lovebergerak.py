import tkinter as tk
import random
import math
import time

WIDTH = 900
HEIGHT = 600
PARTICLE_COUNT = 48
FPS = 60
BG_COLOR = "#070617"
PALLETTE = ["#FF6B9A", "#FF4D85", "#FF8E83", "#FF2D6F", "#FFB3C9"]
GLOM_LAYYERS = 3
MAX_HEART_SIZE = 28
MIN_HEART_SIZE = 10


def clamp(v):
    return max(0, min(255, int(v)))


def hex_blend(color, bg, factor):
    c = color.lstrip("#")
    b = bg.lstrip("#")

    r, g, b_ = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    br, bg_, bb = int(b[0:2], 16), int(b[2:4], 16), int(b[4:6], 16)

    nr = clamp(r * (1 - factor) + br * factor)
    ng = clamp(g * (1 - factor) + bg_ * factor)
    nb = clamp(b_ * (1 - factor) + bb * factor)

    return "#{:02x}{:02x}{:02x}".format(nr, ng, nb)


def heart_pts(cx, cy, size, res=40):
    pts = []
    for i in range(res):
        t = math.pi * 2 * (i / res)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * size * 0.06, cy - y * size * 0.06))

    flat = []
    for x, y in pts:
        flat += (x, y)
    return flat


# ============================================================
#            ANIMATED TEXT: Glow, Heartbeat, Motion
# ============================================================

class MovingText:
    def __init__(self, canvas, text, x, y):
        self.c = canvas
        self.text = text
        self.x = x
        self.y = y

        self.offset = random.uniform(0, 9999)
        self.pulse_speed = 2.1
        self.swing_speed = 1.3

        # color shifting
        self.color_phase = 0

        # glow layers
        self.id1 = self.c.create_text(x, y, text=text, fill="#ff9ac7",
                                      font=("Comic Sans MS", 55, "bold"))
        self.id2 = self.c.create_text(x, y, text=text, fill="#ff6fa5",
                                      font=("Comic Sans MS", 48, "bold"))
        self.id3 = self.c.create_text(x, y, text=text, fill="#FF2D6F",
                                      font=("Comic Sans MS", 42, "bold"))

    def update(self, t):
        # kiri – kanan
        dx = math.sin(t * self.swing_speed + self.offset) * 10

        # heartbeat
        scale = 1 + 0.10 * math.sin(t * self.pulse_speed + self.offset)

        # warna berubah
        self.color_phase += 0.02
        r = int(180 + 70 * math.sin(self.color_phase))
        g = int(40 + 30 * math.sin(self.color_phase + 2))
        b = int(90 + 60 * math.sin(self.color_phase + 4))
        main_color = f"#{r:02x}{g:02x}{b:02x}"

        # update posisi
        self.c.coords(self.id1, self.x + dx, self.y)
        self.c.coords(self.id2, self.x + dx, self.y)
        self.c.coords(self.id3, self.x + dx, self.y)

        # update warna & size
        self.c.itemconfig(self.id3, fill=main_color,
                          font=("Comic Sans MS", int(42 * scale), "bold"))
        self.c.itemconfig(self.id2, font=("Comic Sans MS", int(48 * scale), "bold"))
        self.c.itemconfig(self.id1, font=("Comic Sans MS", int(55 * scale), "bold"))


# ============================================================
#                         HEART PARTICLES
# ============================================================

class Heart:
    def __init__(self, c):
        self.c = c
        self.reset()

    def reset(self):
        self.size = random.uniform(MIN_HEART_SIZE, MAX_HEART_SIZE)
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(-HEIGHT, 0)
        self.speed = random.uniform(0.7, 1.9)
        self.color = random.choice(PALLETTE)
        self.sway_amp = random.uniform(12, 60)
        self.sway_freq = random.uniform(0.009, 0.023)
        self.offset = random.uniform(0, 9999)
        self.pulse_speed = random.uniform(1.1, 2.2)
        self.ids = []

        for layer in range(GLOM_LAYYERS, 0, -1):
            col = hex_blend(self.color, BG_COLOR, layer * 0.30)
            self.ids.append(self.c.create_polygon(
                heart_pts(self.x, self.y, self.size * (1 + layer * 0.20)),
                fill=col, outline="", smooth=True
            ))

        self.ids.append(self.c.create_polygon(
            heart_pts(self.x, self.y, self.size),
            fill=self.color, outline="", smooth=True
        ))

    def update(self, t):
        self.y += self.speed
        self.x += math.sin((self.y * self.sway_freq) + self.offset) * 0.9
        pulse = 1 + 0.08 * math.sin((t + self.offset) * self.pulse_speed)

        if self.y > HEIGHT + 50:
            for obj in self.ids:
                self.c.delete(obj)
            self.reset()
            return

        for i, obj in enumerate(self.ids):
            pts = heart_pts(
                self.x,
                self.y,
                self.size * (1 + (GLOM_LAYYERS - i) * 0.18) * pulse,
            )
            self.c.coords(obj, *pts)


# ============================================================
#                          MAIN APP
# ============================================================

class App:
    def __init__(self, root):
        self.c = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR, highlightthickness=0)
        self.c.pack()

        self.h = [Heart(self.c) for _ in range(PARTICLE_COUNT)]

        # animated name text
        self.text = MovingText(self.c, "KESYA", WIDTH / 2, HEIGHT / 2)

        self.run()

    def run(self):
        t = time.time()
        for p in self.h:
            p.update(t)

        self.text.update(t)

        root.after(int(1000 / FPS), self.run)


root = tk.Tk()
root.title("Love for Kesya")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.resizable(False, False)
app = App(root)
root.mainloop()
