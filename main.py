
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import telebot

BOT_TOKEN = os.getenv("BOT_TOKEN", "9275413196:AAFGo_p1wSiBGTovbNkUctFR61GstmNHtE8")
bot = telebot.TeleBot(BOT_TOKEN)

W = H = 480
RAMP = " .·:;˙!*+длятебяДЛЯТЕБЯ"   # от редких символов к плотным

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/dejavu/DejaVuSansMono.ttf",
    "DejaVuSansMono.ttf",   # можно положить файл рядом с main.py
]

def load_font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise FileNotFoundError("Скачай DejaVuSansMono.ttf и положи рядом с main.py")

FONT = load_font(14)

def hsv(h, s, v):
    h = h % 1.0
    i = int(h * 6) % 6
    f = h * 6 - int(h * 6)
    p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    return [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]

def make_petals(t):
    cx, cy = W / 2, H / 2 + 5
    R = 205.0
    petals = [(cx, cy, R * 0.36)]
    for ring, n, dmul, smul, phase in ((1, 6, 0.52, 0.42, 0.0),
                                       (2, 8, 0.88, 0.42, 0.35)):
        for i in range(n):
            a = i * 2 * math.pi / n + phase + math.sin(t * 0.4) * 0.12
            petals.append((cx + math.cos(a) * R * dmul,
                           cy + math.sin(a) * R * dmul,
                           R * smul))
    return petals

def flower_field(t):
    cw, ch = 9, 15
    petals = make_petals(t)
    vals = {}
    for gy in range(0, H, ch):
        for gx in range(0, W, cw):
            x, y = gx + cw / 2, gy + ch / 2
            inten = 0.0
            for (px, py, s) in petals:
                d = math.hypot(x - px, y - py)
                u = d / s
                if u > 1.12:
                    continue
                core = max(0.0, 1 - u) ** 0.8 * 0.9
                edge = math.exp(-((u - 0.9) ** 2) / 0.008)
                inten = max(inten, max(core, edge))
            inten = min(1.0, inten * 1.2)
            if inten < 0.06:
                continue
            inten *= 0.72 + 0.28 * math.sin(t * 2.2 + x * 0.012 + y * 0.014)
            vals[(gx, gy)] = max(0.06, inten)
    return vals

def frame(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    vals = flower_field(t)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for (gx, gy), inten in vals.items():
        idx = min(len(RAMP) - 1, int(inten * len(RAMP)))
        c = RAMP[idx]
        hue = (0.88 + 0.09 * math.sin(t * 0.9 + gy * 0.012)) % 1.0
        col = tuple(int(255 * x) for x in hsv(hue, 0.72, 0.4 + 0.6 * inten))
        gd.text((gx, gy), c, font=FONT, fill=col)
        d.text((gx, gy), c, font=FONT, fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    return ImageChops.add(img, glow)

def build_gif(n_frames=20, duration=90):
    frames = [frame(i * 2 * math.pi / n_frames) for i in range(n_frames)]
    buf = io.BytesIO()
    frames[0].save(buf, save_all=True, append_images=frames[1:],
                   duration=duration, loop=0, optimize=True, format="GIF")
    buf.seek(0)
    return buf

print("Рисую цветок...")
FLOWER_GIF = build_gif()
print("Готово, бот запущен")

@bot.message_handler(commands=["start"])
def start(m):
    bot.send_message(m.chat.id, "Напиши /flower — и цветок зацветёт 🌸")

@bot.message_handler(commands=["flower"])
def flower(m):
    bot.send_animation(m.chat.id, FLOWER_GIF)

bot.infinity_polling()
