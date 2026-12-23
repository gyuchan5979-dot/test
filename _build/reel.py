"""세로 숏폼(릴스 · 쇼츠) 만들기 — 1080x1920, 30fps, mp4.

장면 종류
  ("hook",  img, 큰문구, 작은문구, 초)        첫 장면: 사진 + 큰 후킹 문구
  ("photo", img, 라벨, 아래문구, 초)          사진 천천히 확대 + 라벨(BEFORE/AFTER 등)
  ("wipe",  before, after, 아래문구, 초)      왼쪽→오른쪽으로 쓸어 넘기며 전 → 후
  ("end",   제목, [줄들], 이벤트, 초)          마지막 견적 안내 카드
사용:  python3 reel.py  (아래 SAMPLES 참고)  또는  make(scenes, out_path)
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from watermark import apply as wm

W, H, FPS = 1080, 1920, 30
BOLD = os.path.join(D, "fonts", "Pretendard-Bold.otf")
MED = os.path.join(D, "fonts", "Pretendard-Medium.otf")
PHONE = "010-8353-5979"
BOX = (40, 560, 1040, 1310)   # 사진 영역 (가로 1000 x 세로 750, 4:3)


def F(p, s): return ImageFont.truetype(p, s)
def tw(d, s, f): b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]
def ease(t): return t * t * (3 - 2 * t)


def cover(im, w, h):
    r = w / h
    if im.width / im.height > r:
        nw = round(im.height * r); x = (im.width - nw) // 2; im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = round(im.width / r); y = (im.height - nh) // 2; im = im.crop((0, y, im.width, y + nh))
    return im.resize((w, h), Image.LANCZOS)


def background(im):
    bg = cover(im, W // 4, H // 4).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    return Image.blend(bg, Image.new("RGB", (W, H), (20, 18, 16)), 0.55)


def zoomed(im, z):
    """4:3 사진을 z배 확대해 BOX 크기로 가운데 자르기."""
    bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
    base = cover(im, round(bw * z), round(bh * z))
    x = (base.width - bw) // 2; y = (base.height - bh) // 2
    return base.crop((x, y, x + bw, y + bh))


def center_text(d, y, s, f, fill, shadow=True):
    x = (W - tw(d, s, f)) // 2
    if shadow: d.text((x + 3, y + 3), s, font=f, fill=(0, 0, 0))
    d.text((x, y), s, font=f, fill=fill)


def wrap_lines(d, y, text, f, fill, gap):
    for line in text.split("\n"):
        center_text(d, y, line, f, fill); y += gap
    return y


def pill(d, x, y, s, f, bg, fg):
    w = tw(d, s, f)
    d.rounded_rectangle((x, y, x + w + 48, y + 72), 36, fill=bg)
    d.text((x + 24, y + 12), s, font=f, fill=fg)


def frame_photo(bg, im, z, label=None, top=None, sub=None, bottom=None, alpha=1.0):
    fr = bg.copy()
    fr.paste(zoomed(im, z), BOX[:2])
    d = ImageDraw.Draw(fr)
    if label:
        dark = label.upper().startswith("BEFORE")
        pill(d, BOX[0] + 24, BOX[1] + 24, label, F(BOLD, 40), (30, 28, 26) if dark else (255, 255, 255), (255, 255, 255) if dark else (30, 28, 26))
    if top: wrap_lines(d, 250, top, F(BOLD, 76), (255, 255, 255), 100)
    if sub: center_text(d, 470, sub, F(MED, 40), (235, 225, 210))
    if bottom: wrap_lines(d, 1400, bottom, F(BOLD, 54), (255, 255, 255), 76)
    # 하단 브랜드
    center_text(d, 1760, "DEURIUM  드리움 커튼&블라인드", F(MED, 34), (220, 210, 195), shadow=False)
    return fr


def scene_frames(sc):
    kind = sc[0]
    if kind in ("hook", "photo"):
        _, im, a, b, sec = sc
        im = wm(im.convert("RGB")); bg = background(im); n = int(sec * FPS)
        for i in range(n):
            z = 1.0 + 0.08 * (i / max(1, n - 1))
            if kind == "hook": yield frame_photo(bg, im, z, top=a, sub=b)
            else: yield frame_photo(bg, im, z, label=a, bottom=b)
    elif kind == "wipe":
        _, b4, af, text, sec = sc
        b4 = wm(b4.convert("RGB")); af = wm(af.convert("RGB")); bg = background(af); n = int(sec * FPS)
        bw = BOX[2] - BOX[0]
        A, B = zoomed(b4, 1.08), zoomed(af, 1.0)
        for i in range(n):
            t = ease(min(1, i / (n * 0.7)))
            x = round(bw * t)
            ph = A.copy(); ph.paste(B.crop((0, 0, x, B.height)), (0, 0))
            fr = bg.copy(); fr.paste(ph, BOX[:2]); d = ImageDraw.Draw(fr)
            if 0 < x < bw: d.rectangle((BOX[0] + x - 4, BOX[1], BOX[0] + x + 4, BOX[3]), fill=(255, 255, 255))
            pill(d, BOX[0] + 24, BOX[1] + 24, "AFTER" if t > 0.5 else "BEFORE", F(BOLD, 40),
                 (255, 255, 255) if t > 0.5 else (30, 28, 26), (30, 28, 26) if t > 0.5 else (255, 255, 255))
            if text: wrap_lines(d, 1400, text, F(BOLD, 54), (255, 255, 255), 76)
            center_text(d, 1760, "DEURIUM  드리움 커튼&블라인드", F(MED, 34), (220, 210, 195), shadow=False)
            yield fr
    elif kind == "end":
        _, title, lines, event, sec = sc
        fr = Image.new("RGB", (W, H), (246, 241, 234)); d = ImageDraw.Draw(fr)
        y = 520
        center_text(d, y, title, F(BOLD, 88), (40, 36, 32), shadow=False); y += 170
        if event:
            f = F(BOLD, 50); w = tw(d, event, f)
            d.rounded_rectangle(((W - w) // 2 - 44, y - 12, (W + w) // 2 + 44, y + 80), 46, fill=(156, 118, 82))
            d.text(((W - w) // 2, y), event, font=f, fill=(255, 255, 255)); y += 150
        for s in lines:
            center_text(d, y, s, F(MED, 50), (70, 64, 58), shadow=False); y += 84
        y += 60
        center_text(d, y, PHONE, F(BOLD, 92), (40, 36, 32), shadow=False); y += 130
        center_text(d, y, "DM · 카카오톡 · 프로필 링크", F(MED, 42), (120, 110, 100), shadow=False)
        center_text(d, 1700, "DEURIUM  드리움 커튼&블라인드", F(BOLD, 40), (156, 118, 82), shadow=False)
        for i in range(int(sec * FPS)): yield fr


def make(scenes, out):
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                          "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for sc in scenes:
        for fr in scene_frames(sc): p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    return out


END = ("end", "견적이 궁금하다면?", ["방문 실측 · 견적 무료", "원단 샘플 들고 직접 찾아가요", "서울 · 경기 · 인천 전 지역"], "이번 달 예약 시 10% 할인", 3.5)
