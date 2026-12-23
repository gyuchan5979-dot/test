"""숏폼 v2 — 잘 되는 계정 스타일 (2026.12 시장 조사 반영)
- 화면 꽉 차게(풀블리드), 가로 사진은 천천히 옆으로 패닝
- 첫 장면 큰 후킹 문구 + 흰 말풍선 박스
- 비포 · 애프터는 위아래로 쌓아서 한 화면에 (아래가 밀려 올라오며 등장)
- 컷당 1.5~2.5초, 전체 12~16초
- 마지막: '저장' 유도 + 견적 안내
장면
  ("pan",   img, 큰문구|None, 박스문구|None, 초)
  ("stack", before, after, 아래문구, 초)
  ("end",   큰문구, 작은문구, 초)
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from watermark import apply as wm

W, H, FPS = 1080, 1920, 30
BOLD = os.path.join(D, "fonts", "Pretendard-Bold.otf")
MED = os.path.join(D, "fonts", "Pretendard-Medium.otf")
PHONE = "010-8353-5979"
def F(p, s): return ImageFont.truetype(p, s)
def tw(d, s, f): b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

_shade = None
def shade():
    """위 · 아래 어두운 그라데이션(글자 잘 보이게)."""
    global _shade
    if _shade is None:
        g = Image.new("L", (1, H))
        for y in range(H):
            top = max(0, 1 - y / (H * 0.42)); bot = max(0, (y - H * 0.70) / (H * 0.30))
            g.putpixel((0, y), int(185 * max(top ** 1.4, bot ** 1.4)))
        _shade = g.resize((W, H))
    return _shade

def darken(fr):
    return Image.composite(Image.new("RGB", (W, H), (12, 10, 9)), fr, shade())

def headline(d, y, text, size=96):
    f = F(BOLD, size)
    for line in text.split("\n"):
        x = (W - tw(d, line, f)) // 2
        for dx, dy in ((3, 3), (0, 3)): d.text((x + dx, y + dy), line, font=f, fill=(0, 0, 0))
        d.text((x, y), line, font=f, fill=(255, 255, 255)); y += int(size * 1.22)
    return y

def bubble(d, y, text, size=48):
    f = F(BOLD, size); w = tw(d, text, f); x = (W - w) // 2
    d.rounded_rectangle((x - 34, y - 14, x + w + 34, y + size + 26), 20, fill=(255, 255, 255))
    d.text((x, y), text, font=f, fill=(25, 23, 21)); return y + size + 60

def caption(d, text, y=1560, size=56):
    f = F(BOLD, size)
    for line in text.split("\n"):
        x = (W - tw(d, line, f)) // 2
        d.text((x + 3, y + 3), line, font=f, fill=(0, 0, 0)); d.text((x, y), line, font=f, fill=(255, 255, 255)); y += int(size * 1.3)

def brand(d):
    f = F(MED, 30); s = "@deurium  ·  드리움 커튼&블라인드"
    d.text(((W - tw(d, s, f)) // 2, 1830), s, font=f, fill=(225, 215, 200))

def pan_frames(im, n, push=0.06):
    """가로 사진 → 9:16 창을 왼쪽에서 오른쪽으로 이동. 세로 사진 → 천천히 확대."""
    im = im.convert("RGB")
    s = H / im.height * (1 + push); big = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    for i in range(n):
        t = ease(i / max(1, n - 1))
        if big.width - W > 60:
            x = round((big.width - W) * (0.15 + 0.7 * t)); y = (big.height - H) // 2
            yield big.crop((x, y, x + W, y + H))
        else:
            z = 1 + 0.06 * t; bw = round(W * z); bh = round(big.height * bw / big.width)
            b2 = big.resize((bw, bh), Image.LANCZOS) if bh >= H else cover(im, W, H).resize((bw, round(H * z)))
            x = (b2.width - W) // 2; y = (b2.height - H) // 2
            yield b2.crop((x, y, x + W, y + H))

def cover(im, w, h):
    r = w / h
    if im.width / im.height > r:
        nw = round(im.height * r); x = (im.width - nw) // 2; im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = round(im.width / r); y = (im.height - nh) // 2; im = im.crop((0, y, im.width, y + nh))
    return im.resize((w, h), Image.LANCZOS)

def label(d, x, y, s, dark):
    f = F(BOLD, 38); w = tw(d, s, f)
    d.rounded_rectangle((x, y, x + w + 44, y + 66), 33, fill=(25, 23, 21) if dark else (255, 255, 255))
    d.text((x + 22, y + 10), s, font=f, fill=(255, 255, 255) if dark else (25, 23, 21))

def frames(sc):
    k = sc[0]
    if k == "pan":
        _, im, top, box, sec = sc; n = int(sec * FPS)
        for i, fr in enumerate(pan_frames(im.convert("RGB"), n)):
            fr = darken(wm(fr)); d = ImageDraw.Draw(fr); a = min(1, i / 6)
            y = 300
            if top: y = headline(d, y, top)
            if box: bubble(d, y + 20, box)
            brand(d); yield fr
    elif k == "stack":
        _, b4, af, text, sec = sc; n = int(sec * FPS)
        A = wm(cover(b4.convert("RGB"), W, 810)); B = wm(cover(af.convert("RGB"), W, 810))
        bg = cover(af.convert("RGB"), W // 6, H // 6).filter(ImageFilter.GaussianBlur(6)).resize((W, H))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (12, 10, 9)), 0.6)
        top_y, bot_y = 70, 70 + 810 + 12
        for i in range(n):
            t = ease(i / (FPS * 0.6))
            fr = bg.copy(); fr.paste(A, (0, top_y))
            yb = round(H - (H - bot_y) * t); fr.paste(B, (0, yb))
            d = ImageDraw.Draw(fr)
            label(d, 30, top_y + 30, "BEFORE", True)
            if t > 0.9: label(d, 30, bot_y + 30, "AFTER", False)
            if text and t > 0.9: caption(d, text, y=1720, size=48 if "\n" in text else 54)
            yield fr
    elif k == "end":
        _, big, small, sec = sc
        fr = Image.new("RGB", (W, H), (244, 239, 231)); d = ImageDraw.Draw(fr)
        f1, f2, f3 = F(BOLD, 84), F(MED, 46), F(BOLD, 96)
        y = 560
        for line in big.split("\n"):
            d.text(((W - tw(d, line, f1)) // 2, y), line, font=f1, fill=(35, 31, 28)); y += 108
        y += 30
        for line in small.split("\n"):
            d.text(((W - tw(d, line, f2)) // 2, y), line, font=f2, fill=(110, 100, 90)); y += 66
        y += 70
        ev = "이번 달 예약 시 10% 할인"; fe = F(BOLD, 48); w = tw(d, ev, fe)
        d.rounded_rectangle(((W - w) // 2 - 40, y - 10, (W + w) // 2 + 40, y + 76), 43, fill=(156, 118, 82))
        d.text(((W - w) // 2, y), ev, font=fe, fill=(255, 255, 255)); y += 150
        d.text(((W - tw(d, PHONE, f3)) // 2, y), PHONE, font=f3, fill=(35, 31, 28)); y += 130
        s = "DM · 카카오톡 · 프로필 링크"; d.text(((W - tw(d, s, f2)) // 2, y), s, font=f2, fill=(110, 100, 90))
        s = "DEURIUM 드리움"; d.text(((W - tw(d, s, F(BOLD, 40))) // 2, 1720), s, font=F(BOLD, 40), fill=(156, 118, 82))
        for _ in range(int(sec * FPS)): yield fr

def make(scenes, out):
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for sc in scenes:
        for fr in frames(sc): p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); return out

END = ("end", "저장해 두고\n견적 받을 때 보여주세요", "같은 구성으로 바로 상담해 드려요\n방문 실측 · 견적 무료", 3.2)
