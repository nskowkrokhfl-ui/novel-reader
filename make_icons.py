# បង្កើតរូបតំណាងកម្មវិធី (App Icon) ពី icon.png ហើយដាក់ក្នុងគម្រោង Android
# ដំណើរការដោយស្វ័យប្រវត្តិក្នុង build.yml ក្រោយ "npx cap add android"
import os
from PIL import Image, ImageDraw

SRC = "icon.png"
RES = "android/app/src/main/res"
DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}

im = Image.open(SRC).convert("RGB")
W, H = im.size

# រកស៊ុមមាសនៃរូប (ដើម្បីដាក់ឱ្យចំកណ្តាល)
px = im.load()
xs, ys = [], []
step = max(1, W // 400)
for y in range(0, H, step):
    for x in range(0, W, step):
        r, g, b = px[x, y]
        if r > 170 and g > 130 and b < 110:
            xs.append(x); ys.append(y)
if xs:
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
else:
    x0, x1, y0, y1 = 0, W - 1, 0, H - 1
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
aw, ah = x1 - x0, y1 - y0
art = max(aw, ah)
bg = px[4, 4]  # ពណ៌ផ្ទៃខាងក្រោយនៅជ្រុងរូប
bg_hex = "#%02X%02X%02X" % bg


def crop_sq(side):
    side = int(round(side))
    left, top = int(round(cx - side / 2)), int(round(cy - side / 2))
    canvas = Image.new("RGB", (side, side), bg)
    canvas.paste(im, (-left, -top))
    return canvas


def rounded(img, radius_frac):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], radius=int(img.size[0] * radius_frac), fill=255)
    out = img.convert("RGBA"); out.putalpha(m); return out


def circle(img):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, img.size[0] - 1, img.size[1] - 1], fill=255)
    out = img.convert("RGBA"); out.putalpha(m); return out


adaptive_src = crop_sq(art / 0.865)   # រូបគំនូរ = ~86% នៃការកាត់
legacy_src = crop_sq(art * 1.02)
round_src = crop_sq(art * 1.22)

for name, d in DENS.items():
    folder = os.path.join(RES, "mipmap-" + name)
    os.makedirs(folder, exist_ok=True)
    # Adaptive foreground: 108dp, រូបគំនូរនៅក្នុងតំបន់សុវត្ថិភាព (66dp)
    size = int(108 * d)
    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    inner = adaptive_src.resize((int(76 * d), int(76 * d)), Image.LANCZOS).convert("RGBA")
    fg.paste(inner, ((size - inner.size[0]) // 2, (size - inner.size[1]) // 2))
    fg.save(os.path.join(folder, "ic_launcher_foreground.png"))
    # Legacy (Android 7 ចុះក្រោម)
    s = int(48 * d)
    rounded(legacy_src.resize((s, s), Image.LANCZOS), 0.19).save(os.path.join(folder, "ic_launcher.png"))
    circle(round_src.resize((s, s), Image.LANCZOS)).save(os.path.join(folder, "ic_launcher_round.png"))

os.makedirs(os.path.join(RES, "values"), exist_ok=True)
open(os.path.join(RES, "values", "ic_launcher_background.xml"), "w").write(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">%s</color>\n</resources>\n' % bg_hex)
adaptive = ('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@color/ic_launcher_background"/>\n'
            '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n')
os.makedirs(os.path.join(RES, "mipmap-anydpi-v26"), exist_ok=True)
for f in ("ic_launcher.xml", "ic_launcher_round.xml"):
    open(os.path.join(RES, "mipmap-anydpi-v26", f), "w").write(adaptive)
print("OK: icons written, background", bg_hex, "art", art, "center", cx, cy)
