"""인스타 카드뉴스(캐러셀) 1080x1350 — 정보성 글용.
slide(img, 번호, 제목, 설명)  /  cover(img, 작은위, 큰제목, 아래)  /  swatch(번호, 제목, 설명, [(색이름, (r,g,b))])  /  cta()
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from watermark import apply as wm
W, H = 1080, 1350
BOLD = os.path.join(D, "fonts", "Pretendard-Bold.otf"); MED = os.path.join(D, "fonts", "Pretendard-Medium.otf")
INK, SAND, BROWN = (32, 29, 26), (244, 239, 231), (156, 118, 82)
def F(p, s): return ImageFont.truetype(p, s)
def tw(d, s, f): b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]
def fit(im, w, h):
    r = w / h
    if im.width / im.height > r: nw = round(im.height * r); x = (im.width - nw) // 2; im = im.crop((x, 0, x + nw, im.height))
    else: nh = round(im.width / r); y = (im.height - nh) // 2; im = im.crop((0, y, im.width, y + nh))
    return im.resize((w, h), Image.LANCZOS)
def grad(im, start=0.45, mx=225):
    g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(mx * max(0, (y - H * start) / (H * (1 - start))) ** 1.2))
    return Image.composite(Image.new("RGB", (W, H), (14, 12, 10)), im, g.resize((W, H)))
def lines(d, x, y, text, f, fill, gap):
    for l in text.split("\n"): d.text((x, y), l, font=f, fill=fill); y += gap
    return y
def foot(d, page, total, light=True):
    c = (230, 222, 210) if light else (120, 110, 100)
    d.text((64, H - 70), "@deurium", font=F(MED, 30), fill=c)
    s = f"{page} / {total}"; d.text((W - 64 - tw(d, s, F(MED, 30)), H - 70), s, font=F(MED, 30), fill=c)
def cover(img, kicker, title, sub, total):
    im = grad(wm(fit(img.convert("RGB"), W, H)), 0.3, 235); d = ImageDraw.Draw(im)
    d.text((64, 760), kicker, font=F(MED, 40), fill=(235, 225, 210))
    y = lines(d, 64, 820, title, F(BOLD, 128), (255, 255, 255), 150)
    d.text((64, y + 20), sub, font=F(MED, 40), fill=(235, 225, 210)); foot(d, 1, total); return im
def slide(img, num, title, desc, page, total):
    im = grad(wm(fit(img.convert("RGB"), W, H))); d = ImageDraw.Draw(im)
    d.text((64, 820), num, font=F(BOLD, 64), fill=(214, 184, 150))
    y = lines(d, 64, 900, title, F(BOLD, 76), (255, 255, 255), 92)
    lines(d, 64, y + 24, desc, F(MED, 40), (230, 222, 210), 58); foot(d, page, total); return im
def swatch(num, title, desc, colors, page, total):
    im = Image.new("RGB", (W, H), SAND); d = ImageDraw.Draw(im)
    d.text((64, 140), num, font=F(BOLD, 64), fill=BROWN)
    y = lines(d, 64, 220, title, F(BOLD, 76), INK, 92)
    lines(d, 64, y + 20, desc, F(MED, 40), (100, 90, 80), 58)
    n = len(colors); sw = (W - 128 - 24 * (n - 1)) // n
    for i, (name, c) in enumerate(colors):
        x = 64 + i * (sw + 24); d.rounded_rectangle((x, 700, x + sw, 1100), 28, fill=c)
        d.text((x + (sw - tw(d, name, F(BOLD, 36))) // 2, 1125), name, font=F(BOLD, 36), fill=INK)
    foot(d, page, total, light=False); return im
def cta(page, total, note=""):
    im = Image.new("RGB", (W, H), SAND); d = ImageDraw.Draw(im)
    y = lines(d, 64, 300, "우리 집엔\n어떤 게 맞을까?", F(BOLD, 96), INK, 116)
    y = lines(d, 64, y + 30, "원단 샘플 들고 직접 찾아가\n창에 대 보며 골라 드려요", F(MED, 44), (100, 90, 80), 64)
    ev = "이번 달 예약 시 10% 할인"; f = F(BOLD, 46); w = tw(d, ev, f)
    d.rounded_rectangle((64, y + 50, 64 + w + 72, y + 140), 45, fill=BROWN); d.text((100, y + 66), ev, font=f, fill=(255, 255, 255))
    d.text((64, y + 200), "010-8353-5979", font=F(BOLD, 84), fill=INK)
    d.text((64, y + 310), "DM · 카카오톡 · 프로필 링크  |  방문 실측 · 견적 무료", font=F(MED, 34), fill=(100, 90, 80))
    if note: d.text((64, H - 140), note, font=F(MED, 26), fill=(140, 130, 120))
    foot(d, page, total, light=False); return im
