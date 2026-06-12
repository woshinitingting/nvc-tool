# -*- coding: utf-8 -*-
"""
NVC 非暴力沟通 · 图文轮播图一键生成 v2
优化：统一视觉标识、精致排版、信息图风格
"""
import sys, os, io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJECT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT)

_orig_stdout = sys.stdout
from PIL import Image, ImageDraw, ImageFont
import numpy as np

W, H = 1080, 1920

from 生成视频 import (
    make_chat, make_concept,
    _font, _wrap, _rrect,
)

sys.stdout = _orig_stdout
if sys.platform == "win32" and hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


# ══════════════════════════════════════════════════════════════
#  统一品牌色
# ══════════════════════════════════════════════════════════════
ACCENT  = "#FF4757"   # 珊瑚红（品牌主色）
GREEN   = "#2ED573"   # 正确/积极
GOLD    = "#D4A06A"   # 装饰金
WHITE   = "#FFF8F0"   # 暖白
DARK_BG = "#161210"   # 深色底
WARM_BG = "#FDF8F3"   # 浅色暖底


def _gradient(w, h, stops):
    """纵向渐变"""
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for i in range(len(stops) - 1):
        y1, y2 = int(stops[i][0] * h), int(stops[i+1][0] * h)
        if y2 <= y1: continue
        c1 = np.array(stops[i][1], dtype=np.float64)
        c2 = np.array(stops[i+1][1], dtype=np.float64)
        for y in range(y1, y2):
            arr[y, :] = (c1 * (1 - (y-y1)/(y2-y1)) + c2 * ((y-y1)/(y2-y1))).astype(np.uint8)
    return Image.fromarray(arr)


def _center_text(d, text, font, y, fill, max_w=None):
    """居中绘制文字，返回下一行 y"""
    mw = max_w or W - 160
    for line in _wrap(text, font, mw):
        bb = font.getbbox(line)
        lw = bb[2] - bb[0]
        d.text(((W - lw) // 2, y), line, fill=fill, font=font)
        y += int((bb[3] - bb[1]) * 1.4)
    return y


def _draw_glow(d, cx, cy, rx, ry, color, steps=6):
    """径向柔光"""
    for i in range(steps):
        a = max(0, 18 - i * 3)
        rxi, ryi = rx + i * 80, ry + i * 80
        d.ellipse([cx - rxi, cy - ryi, cx + rxi, cy + ryi],
                  fill=(min(255, color[0]//3 + a),
                        min(255, color[1]//3 + a//2),
                        min(255, color[2]//3 + a//2)))


# ══════════════════════════════════════════════════════════════
#  Slide 1: 封面 — 杂志风：黑顶 + 暖白身 + 红装饰 + 人物插图 + 黑底
# ══════════════════════════════════════════════════════════════
def slide_cover(title, hook, illustration=None):
    """封面：黑顶栏 + 暖白中区（可插自定义插图）+ 黑底栏"""
    img = Image.new("RGB", (W, H), "#FFF6E5")  # 暖白底
    d = ImageDraw.Draw(img)

    # ── 顶部黑色区域 ──
    header_h = 200
    d.rectangle([0, 0, W, header_h], fill="#0D0B0A")

    # 标题（白色，垂直居中于黑条）
    title_font = _font(62, True)
    lines = _wrap(title, title_font, W - 120)
    total_h = len(lines) * 90
    title_y = (header_h - total_h) // 2 + 10
    for line in lines:
        bb = title_font.getbbox(line)
        lw = bb[2] - bb[0]
        d.text(((W - lw) // 2, title_y), line, fill="#FFFFFF", font=title_font)
        title_y += 90

    # ── 中央插图区域 ──
    illu_top = header_h + 210
    illu_h = 860
    illu_w = W - 60

    if illustration:
        iw, ih = illustration.size
        scale = min(illu_w / iw, illu_h / ih)
        new_w, new_h = int(iw * scale), int(ih * scale)
        illu_resized = illustration.resize((new_w, new_h), Image.LANCZOS)
        paste_x = (W - new_w) // 2
        paste_y = illu_top + (illu_h - new_h) // 2
        img.paste(illu_resized, (paste_x, paste_y))
    else:
        illu_cy = illu_top + illu_h // 2
        draw_angry_person(d, cx=330, cy=illu_cy, flip=False, gender="female")
        draw_angry_person(d, cx=750, cy=illu_cy, flip=True, gender="male")
        draw_hurt_arrow(d, 460, illu_cy - 70, 620, illu_cy - 70, "#D9354A")
        draw_hurt_arrow(d, 620, illu_cy - 20, 460, illu_cy - 20, "#D9354A")
        heart_cx, heart_cy = 540, illu_cy - 45
        draw_broken_heart(d, heart_cx, heart_cy)

    # ── Hook 文字（大字 + 大行距，\n 显式换行）──
    hook_font = _font(48, True)
    hook_y = illu_top + illu_h + 60
    # 先按 \n 拆行，每行再自动换行
    hook_lines = []
    for para in hook.split("\n"):
        hook_lines.extend(_wrap(para, hook_font, W - 120))
    for line in hook_lines:
        bb = hook_font.getbbox(line)
        lw = bb[2] - bb[0]
        d.text(((W - lw) // 2, hook_y), line, fill=(70, 45, 40), font=hook_font)
        hook_y += 64

    # 底部无黑色栏

    return img


def draw_angry_person(d, cx, cy, flip=False, gender="male"):
    """画卡通生气小人：男/女，愤怒表情，手指对方"""
    is_female = (gender == "female")
    head_r = 44
    head_top = cy - 170

    # ── 头发 ──
    hair_color = "#3A2018" if is_female else "#1A100E"
    if is_female:
        # 女生：中长发，两侧垂下
        d.pieslice([cx - head_r - 4, head_top - head_r - 4,
                     cx + head_r + 4, head_top + head_r + 6],
                   180, 360, fill=hair_color)
        # 两侧发缕
        d.rectangle([cx - head_r - 6, head_top + 10,
                      cx - head_r + 8, head_top + head_r + 20], fill=hair_color)
        d.rectangle([cx + head_r - 8, head_top + 10,
                      cx + head_r + 6, head_top + head_r + 20], fill=hair_color)
        # 刘海
        d.ellipse([cx - head_r - 2, head_top - 8,
                   cx + head_r + 2, head_top + 18], fill=hair_color)
    else:
        # 男生：短寸发
        d.pieslice([cx - head_r - 2, head_top - head_r - 2,
                     cx + head_r + 2, head_top + head_r + 2],
                   180, 360, fill=hair_color)

    # ── 脸 ──
    d.ellipse([cx - head_r, head_top, cx + head_r, head_top + head_r * 2],
              fill="#F5D5C8")

    # ── 眼睛 ──
    eye_y = head_top + head_r - 6
    for ex in [cx - 15, cx + 15]:
        d.ellipse([ex - 9, eye_y - 7, ex + 9, eye_y + 5], fill="white")
        pupil_x = ex - 3 if (ex < cx) ^ flip else ex + 3
        d.ellipse([pupil_x - 3, eye_y - 2, pupil_x + 3, eye_y + 3], fill="#1A1A1A")

    # ── 愤怒眉毛（内侧低，锁眉）──
    brow_y = eye_y - 12
    if flip:
        d.line([cx + 24, brow_y - 2, cx + 4, brow_y + 4], fill="#1A1A1A", width=5)
        d.line([cx - 4, brow_y + 4, cx - 24, brow_y - 2], fill="#1A1A1A", width=5)
    else:
        d.line([cx + 24, brow_y + 4, cx + 4, brow_y - 2], fill="#1A1A1A", width=5)
        d.line([cx - 4, brow_y - 2, cx - 24, brow_y + 4], fill="#1A1A1A", width=5)

    # ── 嘴（下弯生气）──
    mouth_y = eye_y + 18
    mouth_w = 14
    d.arc([cx - mouth_w, mouth_y - 6, cx + mouth_w, mouth_y + 6],
          20, 160, fill="#8B3A3A", width=4)

    # ── 腮红 ──
    blush_y = eye_y + 6
    for bx in [cx - 22, cx + 22]:
        d.ellipse([bx - 6, blush_y, bx + 6, blush_y + 8], fill=(255, 160, 150, 120))

    # ── 脖子 ──
    neck_y = head_top + head_r * 2
    d.rectangle([cx - 10, neck_y, cx + 10, neck_y + 12], fill="#E8C4B5")

    # ── 身体 ──
    body_top = neck_y + 12
    body_w_top, body_w_bot = 48, 60
    body_h = 85
    shirt_color = "#D94A5A" if is_female else "#3A5070"  # 女红 / 男蓝
    d.polygon([
        cx - body_w_top//2, body_top,
        cx + body_w_top//2, body_top,
        cx + body_w_bot//2, body_top + body_h,
        cx - body_w_bot//2, body_top + body_h,
    ], fill=shirt_color)

    # 衣领
    collar_y = body_top + 4
    d.polygon([cx - 14, collar_y, cx, collar_y + 14, cx + 14, collar_y],
              fill="#B03A4A" if is_female else "#2A4058")

    # ── 手臂 ──
    arm_y = body_top + 28
    if flip:
        d.line([cx - 28, arm_y, cx - 80, arm_y - 15], fill=shirt_color, width=14)
        hand_x, hand_y = cx - 80, arm_y - 15
    else:
        d.line([cx + 28, arm_y, cx + 80, arm_y - 15], fill=shirt_color, width=14)
        hand_x, hand_y = cx + 80, arm_y - 15
    d.ellipse([hand_x - 7, hand_y - 7, hand_x + 7, hand_y + 7], fill="#F5D5C8")

    # ── 下半身 ──
    leg_top = body_top + body_h
    if is_female:
        # 裙子
        d.polygon([cx - 30, leg_top, cx + 30, leg_top,
                    cx + 25, leg_top + 35, cx - 25, leg_top + 35],
                  fill="#D94A5A")
        # 腿
        for lx in [cx - 14, cx + 14]:
            d.line([lx, leg_top + 35, lx, leg_top + 65], fill="#F5D5C8", width=9)
    else:
        # 裤子
        for lx in [cx - 17, cx + 17]:
            d.line([lx, leg_top, lx, leg_top + 50], fill="#3A3A40", width=13)

    # 鞋子
    shoe_y = leg_top + (65 if is_female else 50)
    for lx in [cx - 16, cx + 16]:
        d.ellipse([lx - 9, shoe_y - 4, lx + 9, shoe_y + 8], fill="#1A1A1A")


def draw_hurt_arrow(d, x1, y1, x2, y2, color):
    """画扎心箭头：尖头在一端，带刺的线"""
    # 箭杆
    d.line([x1, y1, x2, y2], fill=color, width=4)
    # 箭头（三角形）
    arrow_size = 14
    dx, dy = x2 - x1, y2 - y1
    length = (dx*dx + dy*dy) ** 0.5
    ux, uy = dx/length, dy/length  # 单位方向
    px, py = -uy, ux  # 垂直方向
    d.polygon([
        x2, y2,
        x2 - ux*arrow_size + px*(arrow_size//2), y2 - uy*arrow_size + py*(arrow_size//2),
        x2 - ux*arrow_size - px*(arrow_size//2), y2 - uy*arrow_size - py*(arrow_size//2),
    ], fill=color)


def draw_broken_heart(d, cx, cy):
    """画心碎小图标"""
    r = 14
    # 简化心形：两个半圆 + 三角
    d.ellipse([cx - r, cy - r, cx, cy + r//2], fill="#D9354A")
    d.ellipse([cx, cy - r, cx + r, cy + r//2], fill="#D9354A")
    d.polygon([cx - r + 2, cy, cx + r - 2, cy, cx, cy + r + 4], fill="#D9354A")
    # 中间裂痕
    d.line([cx, cy - 6, cx, cy + 10], fill="#FFF6E5", width=2)


# ══════════════════════════════════════════════════════════════
#  Slide 2 & 4: 聊天截图 — 底部大字 + 图标徽章
# ══════════════════════════════════════════════════════════════
def slide_chat(messages, header_name, badge_text=None, badge_color="red"):
    """聊天截图 + 底部大字标签（圆圈图标 + 文字）"""
    img = make_chat(messages, header_name=header_name, pure=True, fullscreen=True)
    d = ImageDraw.Draw(img)

    if badge_text:
        bc = ACCENT if badge_color == "red" else GREEN
        is_bad = (badge_color == "red")

        # 字号
        text_len = len(badge_text)
        font_size = 74 if text_len <= 4 else (62 if text_len <= 6 else 52)
        bf = _font(font_size, True)

        # 圆圈图标
        circle_r = 40
        icon_font = _font(56, True)
        icon_char = "x" if is_bad else "+"
        icon_bb = icon_font.getbbox(icon_char)
        icon_w = icon_bb[2] - icon_bb[0]
        icon_h = icon_bb[3] - icon_bb[1]

        # 文字尺寸
        bb = bf.getbbox(badge_text)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]

        # 整体 badge 尺寸
        icon_space = circle_r * 2 + 20
        pad_x, pad_y = 30, 20
        badge_w = icon_space + tw + pad_x * 2
        badge_h = max(circle_r * 2, th) + pad_y * 2

        # 位置：底部距边缘 110px
        badge_x = (W - badge_w) // 2
        badge_y = H - badge_h - 110
        center_y = badge_y + badge_h // 2

        # 半透明暗底
        _rrect(d, badge_x, badge_y, badge_x + badge_w, badge_y + badge_h, 16,
               fill=(0, 0, 0, 185))
        _rrect(d, badge_x, badge_y, badge_x + badge_w, badge_y + badge_h, 16,
               outline=bc, w=4)

        # 圆圈图标（垂直居中于 badge）
        circle_cx = badge_x + pad_x + circle_r
        circle_cy = center_y
        d.ellipse([circle_cx - circle_r, circle_cy - circle_r,
                   circle_cx + circle_r, circle_cy + circle_r],
                  fill=bc)
        # 图标文字（精确居中于圆圈）
        d.text((circle_cx - (icon_bb[2] + icon_bb[0]) // 2,
                circle_cy - (icon_bb[3] + icon_bb[1]) // 2),
               icon_char, fill="white", font=icon_font)

        # 标签文字（垂直居中于 badge）
        tx = badge_x + pad_x + icon_space
        ty = center_y - (bb[3] + bb[1]) // 2
        d.text((tx, ty), badge_text, fill=bc, font=bf)

    return img


# ══════════════════════════════════════════════════════════════
#  Slide 3: 概念卡 — 优化排版
# ══════════════════════════════════════════════════════════════
def slide_concept(title, description, example_bad, example_good):
    """精致概念讲解页"""
    img = _gradient(W, H, [
        (0.0,  (252, 247, 240)),
        (0.40, (254, 250, 245)),
        (0.70, (250, 244, 237)),
        (1.0,  (245, 238, 230)),
    ])
    d = ImageDraw.Draw(img)

    # 顶部装饰细线
    d.line([W//2 - 50, 120, W//2 + 50, 120], fill=(200, 180, 160), width=1)

    # 徽章
    badge_font = _font(24, True)
    badge = "NVC 核心概念"
    bb = badge_font.getbbox(badge)
    bw, bh = bb[2]-bb[0], bb[3]-bb[1]
    badge_y = 148
    _rrect(d, (W-bw)//2 - 16, badge_y - 4, (W+bw)//2 + 16, badge_y + bh + 8,
           10, fill=(248, 242, 235), outline=(210, 195, 180), w=1)
    d.text(((W-bw)//2, badge_y), badge, fill=(145, 125, 110), font=badge_font)

    # 大标题
    title_font = _font(58, True)
    y = 240
    y = _center_text(d, title, title_font, y, fill=(34, 28, 24))

    # 标题下划线
    y += 8
    d.line([W//2 - 40, y, W//2 + 40, y], fill=(195, 170, 150), width=3)
    y += 36

    # 描述
    desc_font = _font(32)
    y = _center_text(d, description, desc_font, y, fill=(128, 115, 100))
    y += 60

    # ── 错误示例卡片 ──
    card_x, card_w = 70, W - 140
    card_h = 150

    # 投影
    _rrect(d, card_x+4, y+4, card_x+card_w+4, y+card_h+4, 16, fill=(220, 213, 204))
    # 卡片
    _rrect(d, card_x, y, card_x+card_w, y+card_h, 16, fill=(255, 246, 243))
    # 红色左边条
    d.rectangle([card_x + 16, y + 24, card_x + 20, y + card_h - 24], fill=ACCENT)
    # 标签
    bf2 = _font(30, True)
    d.text((card_x + 36, y + 24), "x 暴力沟通", fill=ACCENT, font=bf2)
    # 示例
    eg_font = _font(34)
    d.text((card_x + 36, y + 78), example_bad, fill=(60, 45, 38), font=eg_font)
    y += card_h + 28

    # ── 正确示例卡片 ──
    _rrect(d, card_x+4, y+4, card_x+card_w+4, y+card_h+4, 16, fill=(210, 218, 206))
    _rrect(d, card_x, y, card_x+card_w, y+card_h, 16, fill=(244, 254, 245))
    d.rectangle([card_x + 16, y + 24, card_x + 20, y + card_h - 24], fill=GREEN)
    d.text((card_x + 36, y + 24), "+ 非暴力沟通", fill=GREEN, font=bf2)
    d.text((card_x + 36, y + 78), example_good, fill=(60, 45, 38), font=eg_font)

    return img


# ══════════════════════════════════════════════════════════════
#  Slide 5: 要点总结 — 书卷风，浅纸底
# ══════════════════════════════════════════════════════════════
def slide_takeaways(takeaways, cta=None):
    img = Image.new("RGB", (W, H), "#FDF8F3")
    d = ImageDraw.Draw(img)

    # 顶部装饰细线
    d.line([W//2 - 50, 80, W//2 + 50, 80], fill=(200, 180, 160), width=1)

    # 标题
    title_font = _font(50, True)
    title = "记住这几点"
    bb = title_font.getbbox(title)
    tw, th = bb[2]-bb[0], bb[3]-bb[1]
    title_y = 120
    mid_y = title_y + th//2
    d.line([W//2 - tw//2 - 30 - 45, mid_y, W//2 - tw//2 - 30, mid_y], fill=(180, 150, 130), width=2)
    d.line([W//2 + tw//2 + 30, mid_y, W//2 + tw//2 + 30 + 45, mid_y], fill=(180, 150, 130), width=2)
    d.text(((W-tw)//2, title_y), title, fill=(50, 38, 32), font=title_font)

    # 要点卡片
    card_x, card_w = 70, W - 140
    card_h = 130
    y = 260
    gap = 20

    num_colors = ["#D9354A", "#E8A030", "#2E9E5A", "#3A70B0"]

    for i, point in enumerate(takeaways):
        # 卡片（浅灰底 + 浅边框）
        _rrect(d, card_x, y, card_x+card_w, y+card_h, 14,
               fill=(255, 252, 248), outline=(220, 210, 200), w=2)

        # 编号圆
        nc = num_colors[i % 4]
        num_r = 26
        num_cx, num_cy = card_x + 44, y + card_h//2
        d.ellipse([num_cx - num_r, num_cy - num_r,
                   num_cx + num_r, num_cy + num_r], fill=nc)
        nf = _font(30, True)
        n_str = str(i + 1)
        bb_n = nf.getbbox(n_str)
        d.text((num_cx - bb_n[2]//2, num_cy - bb_n[3]//2 - 2),
               n_str, fill="white", font=nf)

        # 要点文字
        pf = _font(34)
        tx = num_cx + num_r + 24
        ty = y + 28
        for line in _wrap(point, pf, card_w - 140):
            d.text((tx, ty), line, fill=(60, 45, 38), font=pf)
            ty += 46

        y += card_h + gap

    # CTA 按钮
    if cta:
        y += 50
        cf = _font(34, True)
        bb = cf.getbbox(cta)
        cw, ch = bb[2]-bb[0] + 64, bb[3]-bb[1] + 32
        cx = (W - cw) // 2
        _rrect(d, cx, y, cx+cw, y+ch, ch//2, fill=ACCENT)
        d.line([cx+12, y+4, cx+cw-12, y+4], fill=(255, 130, 140), width=2)
        d.text((cx+32, y+15), cta, fill="white", font=cf)

    return img


# ══════════════════════════════════════════════════════════════
#  Slide 6: 关注页 — 品牌统一
# ══════════════════════════════════════════════════════════════
def slide_follow(account, slogan, topics=None):
    img = _gradient(W, H, [
        (0.0,  (20, 11, 8)),
        (0.50, (38, 20, 15)),
        (1.0,  (16, 8, 5)),
    ])
    d = ImageDraw.Draw(img)

    # 中心光晕
    _draw_glow(d, W//2, H//2 - 60, 280, 320, (60, 30, 20), steps=5)

    # 装饰圆环
    d.ellipse([W//2 - 120, 400, W//2 + 120, 640], outline=(70, 35, 25), width=2)
    d.ellipse([W//2 - 90, 430, W//2 + 90, 610], outline=(50, 25, 18), width=1)

    # 头像圆
    avatar_y = 460
    avatar_r = 70
    d.ellipse([W//2 - avatar_r, avatar_y - avatar_r,
               W//2 + avatar_r, avatar_y + avatar_r],
              fill=(60, 28, 20))
    af = _font(50, True)
    d.text((W//2 - 22, avatar_y - 32), "N", fill=(255, 200, 180), font=af)

    # 账号名
    nf = _font(48, True)
    bb = nf.getbbox(account)
    nw = bb[2] - bb[0]
    d.text(((W - nw)//2, avatar_y + 100), account, fill=WHITE, font=nf)

    # Slogan
    sf = _font(32)
    bb = sf.getbbox(slogan)
    sw = bb[2] - bb[0]
    d.text(((W - sw)//2, avatar_y + 165), slogan, fill=(200, 170, 150), font=sf)

    # 话题标签
    if topics:
        ty = avatar_y + 240
        tf2 = _font(26)
        for topic in topics:
            bb = tf2.getbbox(topic)
            tw, th = bb[2]-bb[0] + 24, bb[3]-bb[1] + 14
            tx = (W - tw) // 2
            _rrect(d, tx, ty, tx+tw, ty+th, th//2,
                   fill=(48, 24, 18), outline=(75, 42, 32), w=1)
            d.text((tx+12, ty+6), topic, fill=(210, 175, 150), font=tf2)
            ty += th + 14

    # CTA
    cta_y = H - 300
    cta_font = _font(38, True)
    cta = "关注我，学会好好说话"
    bb = cta_font.getbbox(cta)
    cw, ch = bb[2]-bb[0] + 64, bb[3]-bb[1] + 32
    cx = (W - cw) // 2
    _rrect(d, cx, cta_y, cx+cw, cta_y+ch, ch//2, fill=ACCENT)
    d.line([cx+12, cta_y+4, cx+cw-12, cta_y+4], fill=(255, 130, 140), width=2)
    d.text((cx+32, cta_y+15), cta, fill="white", font=cta_font)

    return img


# ══════════════════════════════════════════════════════════════
#  帖子配置
# ══════════════════════════════════════════════════════════════

POSTS = [
    {
        "date": "2026-06-12",
        "topic": "洗碗沟通",
        "folder_name": "2026-06-12-洗碗沟通",
        "slides": {
            "cover": {
                "title": "一句话毁掉一段关系",
                "hook": "你明明想好好沟通，\n结果越说越糟……",
                "illustration": "对峙.png",
            },
            "bad_chat": {
                "badge": "错误示范",
                "header_name": "小美 & 大伟",
                "messages": [
                    {"type": "timestamp", "text": "下午 3:42"},
                    {"text": "你永远都不洗碗！我真的受够了！", "side": "right", "name": "小美",
                     "avatar_color": "#FF6B81", "highlight": "red", "label": "x 评判"},
                    {"type": "timestamp", "text": "下午 3:44"},
                    {"text": "我昨天才洗过！你总是挑我毛病！", "side": "left", "name": "大伟",
                     "avatar_color": "#4D96FF", "highlight": "red", "label": "x 防御"},
                    {"text": "你每次都这么说！从来没有做到过！", "side": "right", "name": "小美",
                     "avatar_color": "#FF6B81", "highlight": "red", "label": "x 翻旧账"},
                ],
            },
            "concept": {
                "title": "观察 vs 评论",
                "description": "像摄像机一样，只说客观事实，不加主观判断",
                "example_bad": "「你永远不洗碗！」",
                "example_good": "「我看到水池里有三个碗。」",
            },
            "good_chat": {
                "badge": "正确示范",
                "header_name": "小美 & 大伟",
                "messages": [
                    {"type": "timestamp", "text": "下午 4:15"},
                    {"text": "我看到水池里有三个碗，从昨晚就在那里了。", "side": "right", "name": "小美",
                     "avatar_color": "#FF6B81", "highlight": "green", "label": "+ 说事实"},
                    {"type": "timestamp", "text": "下午 4:16"},
                    {"text": "嗯...是的，昨晚太累了没来得及洗。", "side": "left", "name": "大伟",
                     "avatar_color": "#4D96FF"},
                    {"text": "我感到有点不舒服，因为我希望公共空间保持整洁。", "side": "right", "name": "小美",
                     "avatar_color": "#FF6B81", "highlight": "green", "label": "+ 说感受"},
                    {"text": "我理解了，说事实就好。", "side": "left", "name": "大伟",
                     "avatar_color": "#4D96FF"},
                    {"text": "你愿意吃完晚饭把碗洗掉吗？", "side": "right", "name": "小美",
                     "avatar_color": "#FF6B81", "highlight": "green", "label": "+ 提请求"},
                ],
            },
            "takeaways": {
                "takeaways": [
                    "用「我看到」代替「你总是」",
                    "像摄像机一样，只说事实不加评判",
                    "对方听到事实会合作，听到评判会反击",
                ],
                "cta": "收藏 + 转发给需要的人",
            },
            "follow": {
                "account": "@我爱NVC",
                "slogan": "每天学点非暴力沟通",
                "topics": ["#NVC非暴力沟通", "#亲密关系", "#好好说话"],
            },
        },
        "captions": {
            "xiaohongshu": {
                "title": "别再这样说话了！一句话毁掉一段关系",
                "body": """你有没有遇到过这种情况——
明明想好好沟通，结果越说越糟，对方直接炸了？

其实，问题不在于你想说什么，
而在于你怎么说。

第2张图是「暴力沟通」：评判、指责、翻旧账
第4张图是「非暴力沟通」：说事实、说感受、提请求

同样一件事，换个说法，结果完全不一样。

NVC 非暴力沟通四步法：
1. 观察 —— 像摄像机一样，只说事实
2. 感受 —— 说出你的真实感受
3. 需要 —— 表达你内心的需求
4. 请求 —— 提出具体可执行的请求

记住：说我看到，不说你总是。
说事实对方合作，说评判对方反击。

关注我，每天学一句，学会好好说话""",
                "hashtags": ["NVC非暴力沟通", "亲密关系", "沟通技巧", "情侣吵架", "好好说话", "心理成长", "自我提升"],
            },
            "douyin": {
                "title": "一句话毁掉一段关系，你可能天天在说",
                "body": """明明想好好沟通，结果对方直接炸了？

问题不在你想说什么，而在于你怎么说。

第2张：暴力沟通
第4张：非暴力沟通

记住一句话：说我看到，不说你总是。

关注我，每天学一句，学会好好说话""",
                "hashtags": ["NVC非暴力沟通", "亲密关系", "沟通技巧", "情侣吵架", "好好说话", "心理成长"],
            },
        },
    },
]


# ══════════════════════════════════════════════════════════════
#  生成主流程
# ══════════════════════════════════════════════════════════════

def generate_post(post):
    date = post["date"]
    folder = os.path.join(PROJECT, "output", "图文", post["folder_name"])
    os.makedirs(folder, exist_ok=True)
    slides = post["slides"]

    print("\n" + "="*50)
    print("  {} | {}".format(date, post["topic"]))
    print("="*50)

    images = {}

    # Slide 1: 封面
    c = slides["cover"]
    illu = None
    illu_path = c.get("illustration")
    if illu_path:
        full_path = os.path.join(PROJECT, illu_path)
        if os.path.exists(full_path):
            illu = Image.open(full_path).convert("RGB")
            print("  [1/6] 封面 (插图: {})".format(illu_path))
        else:
            print("  [1/6] 封面 (插图未找到: {})".format(illu_path))
    else:
        print("  [1/5] 封面")
    images["slide_01_封面"] = slide_cover(c["title"], c["hook"], illustration=illu)

    # Slide 2: 错误对话
    bc = slides["bad_chat"]
    images["slide_02_错误对话"] = slide_chat(
        bc["messages"], bc["header_name"],
        badge_text=bc.get("badge"), badge_color="red")
    print("  [2/5] 错误对话")

    # Slide 3: 概念卡
    cc = slides["concept"]
    images["slide_03_概念卡"] = slide_concept(
        cc["title"], cc["description"],
        cc["example_bad"], cc["example_good"])
    print("  [3/5] 概念卡")

    # Slide 4: 正确对话
    gc = slides["good_chat"]
    images["slide_04_正确对话"] = slide_chat(
        gc["messages"], gc["header_name"],
        badge_text=gc.get("badge"), badge_color="green")
    print("  [4/5] 正确对话")

    # Slide 5: 要点总结
    tc = slides["takeaways"]
    images["slide_05_要点总结"] = slide_takeaways(tc["takeaways"], tc.get("cta"))
    print("  [5/5] 要点总结")

    # Slide 6: 关注页（已去掉，只发 5 张）

    # 保存
    for name, img in images.items():
        fp = os.path.join(folder, "{}.png".format(name))
        img.save(fp, quality=95)

    # 文案
    captions = post.get("captions", {})
    for plat, key in [("xiaohongshu", "小红书"), ("douyin", "抖音")]:
        cap = captions.get(plat, {})
        if not cap: continue
        txt_path = os.path.join(folder, "{}文案.txt".format(key))
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("【{}】\n\n".format(cap.get("title", "")))
            f.write(cap.get("body", "").strip() + "\n\n")
            f.write("标签：\n")
            for tag in cap.get("hashtags", []):
                f.write("#{} ".format(tag))
            f.write("\n")

    print("  Done: {}".format(folder))
    return folder


def main():
    print("NVC 图文轮播图生成器 v2")
    for post in POSTS:
        generate_post(post)
    print("\nDone! output/图文/")


if __name__ == "__main__":
    main()
