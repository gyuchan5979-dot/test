"""인스타그램 슬라이드 만들기: 표지(정보 문구), 비포·애프터, 견적 문의 카드.

사용 예)
    from insta_cover import cover, before_after, quote_card
    cover(im, "영등포 사무실", "아이보리 콤비블라인드", ["연창 7장 분할", "사무공간"])
    before_after(before_im, after_im)
    quote_card()
모든 결과는 1440x1080(4:3) RGB 이미지이고, 드리움 워터마크까지 들어간 상태로 돌려준다.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from watermark import apply as wm

W, H = 1440, 1080
D = os.path.dirname(os.path.abspath(__file__))
BOLD = os.path.join(D, "fonts", "Pretendard-Bold.otf")
MED = os.path.join(D, "fonts", "Pretendard-Medium.otf")
PHONE = "010-8353-5979"


def set_size(w, h):
    """슬라이드 크기 변경. 세로 사진 현장은 set_size(1080, 1350) (4:5)."""
    global W, H
    W, H = w, h


def _f(path, size):
    return ImageFont.truetype(path, size)


def _fit(im, w=None, h=None):
    """가운데 기준으로 잘라 w x h 로 맞춘다."""
    w = w or W; h = h or H
    r = w / h
    if im.width / im.height > r:
        nw = round(im.height * r); x = (im.width - nw) // 2
        im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = round(im.width / r); y = (im.height - nh) // 2
        im = im.crop((0, y, im.width, y + nh))
    return im.resize((w, h), Image.LANCZOS)


def _tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]


def cover(im, place, product, chips=(), tag="시공 후기"):
    """표지: 사진 위 아래쪽에 어두운 그라데이션 + 지역/제품/요약 문구."""
    im = wm(_fit(im.convert("RGB")))
    grad = Image.new("L", (1, H))
    for y in range(H):
        t = max(0, (y - H * 0.38) / (H * 0.62))
        grad.putpixel((0, y), int(215 * t ** 1.3))
    shade = Image.new("RGB", (W, H), (18, 16, 14))
    im = Image.composite(shade, im, grad.resize((W, H)))
    d = ImageDraw.Draw(im)
    x, y = 72, H - 400
    ft, fp, fr, fc = _f(MED, 34), _f(BOLD, 92), _f(BOLD, 60), _f(MED, 34)
    # 태그 알약
    tw = _tw(d, tag, ft)
    d.rounded_rectangle((x, y, x + tw + 44, y + 60), 30, fill=(255, 255, 255))
    d.text((x + 22, y + 11), tag, font=ft, fill=(30, 28, 26))
    y += 88
    d.text((x, y), place, font=fp, fill=(255, 255, 255)); y += 110
    d.text((x, y), product, font=fr, fill=(240, 228, 210)); y += 92
    cx = x
    for c in chips:
        cw = _tw(d, c, fc)
        d.rounded_rectangle((cx, y, cx + cw + 40, y + 56), 28, outline=(255, 255, 255), width=2)
        d.text((cx + 20, y + 9), c, font=fc, fill=(255, 255, 255))
        cx += cw + 56
    return im


def before_after(before, after):
    """비포 · 애프터를 좌우로 나란히."""
    half = (W - 12) // 2
    out = Image.new("RGB", (W, H), (255, 255, 255))
    f = _f(BOLD, 44)
    for i, (src, lab) in enumerate(((before, "BEFORE"), (after, "AFTER"))):
        p = _fit(src.convert("RGB"), half, H)
        d = ImageDraw.Draw(p)
        lw = _tw(d, lab, f)
        bg = (40, 38, 36) if i == 0 else (255, 255, 255)
        fg = (255, 255, 255) if i == 0 else (30, 28, 26)
        d.rounded_rectangle((32, 32, 32 + lw + 48, 32 + 72), 36, fill=bg)
        d.text((56, 44), lab, font=f, fill=fg)
        out.paste(p, (i * (half + 12), 0))
    return wm(out)


def quote_card(lines=("방문 실측 · 견적 무료", "원단 샘플 들고 직접 찾아가요", "서울 · 경기 · 인천 전 지역"),
               title="견적이 궁금하다면?", event="이번 달 예약 시 10% 할인"):
    """마지막 장: 견적 문의 안내 카드. event 문구가 있으면 강조 띠로 넣는다."""
    im = Image.new("RGB", (W, H), (246, 241, 234))
    d = ImageDraw.Draw(im)
    fT, fL, fP, fS = _f(BOLD, 84), _f(MED, 46), _f(BOLD, 72), _f(MED, 36)
    y = 150 + max(0, (H - 1080) // 2)
    d.text(((W - _tw(d, title, fT)) // 2, y), title, font=fT, fill=(40, 36, 32)); y += 150
    if event:
        ew = _tw(d, event, fL)
        d.rounded_rectangle(((W - ew) // 2 - 40, y - 10, (W + ew) // 2 + 40, y + 70), 40, fill=(156, 118, 82))
        d.text(((W - ew) // 2, y + 2), event, font=fL, fill=(255, 255, 255)); y += 120
    for s in lines:
        d.text(((W - _tw(d, "· " + s, fL)) // 2, y), "· " + s, font=fL, fill=(70, 64, 58)); y += 76
    y += 40
    d.text(((W - _tw(d, PHONE, fP)) // 2, y), PHONE, font=fP, fill=(40, 36, 32)); y += 100
    s = "DM · 카카오톡 · 프로필 링크로 문의 주세요"
    d.text(((W - _tw(d, s, fS)) // 2, y), s, font=fS, fill=(120, 110, 100))
    return im


# 해시태그 묶음 — 지역 태그 + 제품 태그 + 공통 태그를 합쳐 20~25개로
COMMON_TAGS = ["드리움", "드리움커튼", "커튼블라인드", "커튼시공", "블라인드시공", "맞춤커튼", "맞춤블라인드",
               "인테리어", "집꾸미기", "홈스타일링", "커튼추천", "블라인드추천", "무료견적", "방문견적"]


def hashtags(region_tags, product_tags, extra=(), limit=28):
    seen, out = set(), []
    for t in list(region_tags) + list(product_tags) + list(extra) + COMMON_TAGS:
        t = t.lstrip("#").replace(" ", "")
        if t and t not in seen:
            seen.add(t); out.append("#" + t)
    return " ".join(out[:limit])
