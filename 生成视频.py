"""
NVC非暴力沟通抖音短视频 - 一键生成
直接运行即可：python 生成视频.py
"""

import sys, os, io, asyncio, json, subprocess
import numpy as np
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJECT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT)

# ============================================================
# 第一部分：画面渲染（Pillow 微信截图）
# ============================================================
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920

# ── 全局配色主题 ──────────────────────────────────────────
THEME = {
    False: {  # 浅色模式 —— 参照微信真实截图优化
        "canvas_bg":        "#111111",
        "title_text":       "#FFFFFF",
        "subtitle_text":    "#AAAAAA",
        "phone_bg":         "#111111",
        # 导航栏 & 状态栏：浅色（参照截图）
        "nav_bg":           "#E8EBE6",
        "nav_text":         "#111111",
        "nav_border":       "#D0D5CE",
        "nav_arrow":        "#111111",
        "nav_dots":         "#111111",
        "status_bar_bg":    "#E8EBE6",
        # 聊天背景（不做修改）
        "chat_bg":          "#EDEDED",
        "chat_dots":        "#D8D8D8",
        # 气泡：参照截图绿色 #A9EA7A，白色纯白
        "bubble_green":     "#A9EA7A",
        "bubble_white":     "#FFFFFF",
        "bubble_green_hl":  "#BDF595",
        "bubble_white_hl":  "#FFFFFF",
        # 文字颜色
        "text_regular":     "#111111",
        "text_green":       "#111111",
        "text_red":         "#CC2222",
        # 标签
        "label_bg_green":   "#E8F8EE",
        "label_bg_red":     "#FFF0EE",
        "label_text_green": "#2ED573",
        "label_text_red":   "#FF4757",
        # 名字 & 时间
        "name_text":        "#999999",
        "timestamp_text":   "#999999",
        "timestamp_bg":     "#C8C8C8",
        # 输入栏
        "input_bar_bg":     "#F7F7F7",
        "input_hint":       "#BBBBBB",
        "input_icon":       "#999999",
        # 头像环
        "avatar_ring":      "#E0E0E0",
        # Hook / Summary / Concept
        "hook_text":        "#FFFFFF",
        "hook_sub":         "#999999",
        "hook_hint":        "#555555",
        "summary_bg":       "#111111",
        "summary_title":    "#FFFFFF",
        "summary_point":    "#FFFFFF",
        "summary_cta_bg":   "#FF4757",
        "summary_cta_text": "#FFFFFF",
        "summary_account":  "#666666",
        "summary_numbers":  ["#FF6B81","#FFD93D","#6BCB77","#4D96FF"],
        "concept_bg":          "#FAFAF8",
        "concept_badge":       "#888888",
        "concept_title":       "#1A1A1A",
        "concept_desc":        "#555555",
        "concept_bad_bg":      "#FFF0EE",
        "concept_bad_border":  "#FF4757",
        "concept_bad_text":    "#1A1A1A",
        "concept_good_bg":     "#E8F8EE",
        "concept_good_border": "#2ED573",
        "concept_good_text":   "#1A1A1A",
        # Overlay cards
        "overlay_card_bg":       (0, 0, 0, 160),
        "overlay_border_red":    (255, 71, 87, 220),
        "overlay_border_green":  (46, 213, 115, 220),
        "overlay_text_red":      "#FF4757",
        "overlay_text_green":    "#2ED573",
    },
    True: {  # 深色模式
        "canvas_bg":        "#000000",
        "title_text":       "#DDDDDD",
        "subtitle_text":    "#888888",
        "phone_bg":         "#191919",
        "nav_bg":           "#1C1C1E",
        "nav_text":         "#E0E0E0",
        "nav_border":       "#2A2A2A",
        "nav_arrow":        "#E0E0E0",
        "nav_dots":         "#E0E0E0",
        "chat_bg":          "#111111",
        "chat_dots":        "#1C1C1C",
        # 深色模式气泡：绿色降低饱和度，白色用深灰
        "bubble_green":     "#5A9A4A",
        "bubble_white":     "#2C2C2E",
        "bubble_green_hl":  "#6AAA5A",
        "bubble_white_hl":  "#3C3C3E",
        "text_regular":     "#E8E8E8",
        "text_green":       "#E8E8E8",
        "text_red":         "#FF6B7A",
        "label_bg_green":   "#1A3320",
        "label_bg_red":     "#331A1D",
        "label_text_green": "#7ED957",
        "label_text_red":   "#FF6B7A",
        "name_text":        "#777777",
        "timestamp_text":   "#777777",
        "timestamp_bg":     "#2A2A2A",
        "input_bar_bg":     "#2C2C2C",
        "input_hint":       "#666666",
        "input_icon":       "#777777",
        "status_bar_bg":    "#1C1C1E",
        "avatar_ring":      "#333333",
        # Hook / Summary / Concept
        "hook_text":        "#DDDDDD",
        "hook_sub":         "#888888",
        "hook_hint":        "#555555",
        "summary_bg":       "#000000",
        "summary_title":    "#DDDDDD",
        "summary_point":    "#DDDDDD",
        "summary_cta_bg":   "#FF4757",
        "summary_cta_text": "#FFFFFF",
        "summary_account":  "#777777",
        "summary_numbers":  ["#FF6B81","#FFD93D","#6BCB77","#4D96FF"],
        "concept_bg":          "#1A1A1A",
        "concept_badge":       "#888888",
        "concept_title":       "#DDDDDD",
        "concept_desc":        "#AAAAAA",
        "concept_bad_bg":      "#2A1A1D",
        "concept_bad_border":  "#FF6B7A",
        "concept_bad_text":    "#DDDDDD",
        "concept_good_bg":     "#1A2A20",
        "concept_good_border": "#7ED957",
        "concept_good_text":   "#DDDDDD",
        # Overlay cards
        "overlay_card_bg":       (0, 0, 0, 200),
        "overlay_border_red":    (255, 107, 122, 220),
        "overlay_border_green":  (126, 217, 87, 220),
        "overlay_text_red":      "#FF6B7A",
        "overlay_text_green":    "#7ED957",
    },
}


def _font(size=32, bold=False):
    # Windows 字体路径
    for fp in ["C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf"]:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except:
                pass
    # Linux 字体路径（云端部署）
    for fp in [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc",
    ]:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except:
                pass
    # 项目目录下的字体文件
    for fp in ["NotoSansCJK-Regular.ttc", "font.ttf", "font.ttc"]:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except:
                pass
    return ImageFont.load_default()


def _wrap(text, font, max_w):
    lines, cur = [], ""
    for ch in text:
        t = cur + ch
        if font.getbbox(t)[2] - font.getbbox(t)[0] > max_w:
            lines.append(cur)
            cur = ch
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def _rrect(draw, x1, y1, x2, y2, r, fill=None, outline=None, w=1):
    """圆角矩形 —— fill / outline 支持 hex 字符串和 RGBA 元组"""
    d = r * 2
    draw.pieslice([x1, y1, x1 + d, y1 + d], 180, 270, fill=fill, outline=outline, width=w)
    draw.pieslice([x2 - d, y1, x2, y1 + d], 270, 360, fill=fill, outline=outline, width=w)
    draw.pieslice([x1, y2 - d, x1 + d, y2], 90, 180, fill=fill, outline=outline, width=w)
    draw.pieslice([x2 - d, y2 - d, x2, y2], 0, 90, fill=fill, outline=outline, width=w)
    draw.rectangle([x1 + r, y1, x2 - r, y2], fill=fill)
    draw.rectangle([x1, y1 + r, x2, y2 - r], fill=fill)
    if outline:
        draw.line([x1 + r, y1, x2 - r, y1], fill=outline, width=w)
        draw.line([x1 + r, y2, x2 - r, y2], fill=outline, width=w)
        draw.line([x1, y1 + r, x1, y2 - r], fill=outline, width=w)
        draw.line([x2, y1 + r, x2, y2 - r], fill=outline, width=w)


# ── 渐变背景生成（numpy 加速）────────────────────────────────
def _make_gradient(w, h, stops):
    """创建纵向渐变图。stops: [(0~1位置, (R,G,B)), ...] 从上到下"""
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for i in range(len(stops) - 1):
        y1 = int(stops[i][0] * h)
        y2 = int(stops[i + 1][0] * h)
        if y2 <= y1:
            continue
        c1 = np.array(stops[i][1], dtype=np.float64)
        c2 = np.array(stops[i + 1][1], dtype=np.float64)
        for y in range(y1, y2):
            t = (y - y1) / (y2 - y1)
            arr[y, :] = (c1 * (1 - t) + c2 * t).astype(np.uint8)
    return Image.fromarray(arr)


# ── 气泡（三角接缝修复版）────────────────────────────────
def _bubble(draw, x, y, w, h, side, fill_color, outline=None, ow=0, r=10, hl_color=None):
    """
    绘制微信气泡。先画三角尾巴，再画圆角矩形本体覆盖在上，
    确保 outline 模式下三角两侧和底边有描边，与本体无缝衔接。
    hl_color: 顶部高光线颜色，None 则不绘制
    """
    t = 10  # 三角宽度

    if side == "right":
        tx, ty = x + w - 16, y + h
        tri = [(tx, ty), (tx + t, ty), (tx + t // 2, ty + t)]
    else:
        tx, ty = x + 16, y + h
        tri = [(tx, ty), (tx - t, ty), (tx - t // 2, ty + t)]

    # 1. 三角填充
    draw.polygon(tri, fill=fill_color)

    # 2. 三角描边（左腰、右腰、底边；顶边由圆角矩形覆盖）
    if outline and ow > 0:
        draw.line([tri[0], tri[1]], fill=outline, width=ow)  # 腰1
        draw.line([tri[0], tri[2]], fill=outline, width=ow)  # 腰2
        draw.line([tri[1], tri[2]], fill=outline, width=ow)  # 底边

    # 3. 圆角矩形本体（覆盖三角顶边，消除接缝）
    _rrect(draw, x, y, x + w, y + h, r, fill=fill_color, outline=outline, w=ow)

    # 4. 顶部微高光（非常 subtle，参照真实微信气泡的扁平风格）
    if ow == 0 and hl_color and hl_color != fill_color:
        draw.line([x + r + 4, y + 2, x + w - r - 4, y + 2], fill=hl_color, width=1)


# ── 头像（带环）────────────────────────────────────────────
def _avatar(draw, cx, cy, name, color, s=68, ring_color=None):
    x, y = cx - s // 2, cy - s // 2
    # 环
    if ring_color:
        draw.ellipse([x - 1, y - 1, x + s + 1, y + s + 1], fill=ring_color)
    # 头像圆
    draw.ellipse([x, y, x + s, y + s], fill=color)
    # 首字
    f = _font(30, True)
    init = name[0] if name else "?"
    bb = f.getbbox(init)
    draw.text((cx - bb[2] // 2, cy - bb[3] // 2 - 2), init, fill="white", font=f)


# ── 状态栏 ─────────────────────────────────────────────────
def _draw_status_bar(draw, left, top, width, dark=False):
    """iOS 风格状态栏：时间 + 信号条 + 电池（含背景填充）"""
    t = THEME[dark]
    bar_h = 28
    cy = top + bar_h // 2

    # 背景填充
    draw.rectangle([left, top, left + width, top + bar_h], fill=t["status_bar_bg"])

    # 时间（左对齐）
    tf = _font(24, True)
    time_text = "9:41"
    bb = tf.getbbox(time_text)
    draw.text((left + 28, top + 5), time_text, fill=t["nav_text"], font=tf)

    # 信号条（右侧）
    sx = left + width - 110
    bar_w, gap = 4, 2
    heights = [6, 10, 14, 18]
    for i, bh in enumerate(heights):
        bx = sx + i * (bar_w + gap)
        by = cy + 10 - bh
        draw.rectangle([bx, by, bx + bar_w, cy + 10], fill=t["nav_text"])

    # 电池
    bx = left + width - 30
    _rrect(draw, bx, cy - 6, bx + 22, cy + 6, 3, outline=t["nav_text"], w=1)
    draw.rectangle([bx + 22, cy - 3, bx + 24, cy + 3], fill=t["nav_text"])
    draw.rectangle([bx + 2, cy - 4, bx + 16, cy + 4], fill=t["nav_text"])


# ── 输入栏 ─────────────────────────────────────────────────
def _draw_input_bar(draw, left, top, width, dark=False):
    """微信底部输入栏：语音 + 输入框 + 表情 + 加号"""
    t = THEME[dark]
    bar_h = 44
    bar_w = width - 16
    bar_x = left + 8
    bar_y = top

    # 输入栏背景
    _rrect(draw, bar_x, bar_y, bar_x + bar_w, bar_y + bar_h, 10, fill=t["input_bar_bg"])

    cy = bar_y + bar_h // 2

    # 语音按钮（左侧）
    voice_x = bar_x + 14
    draw.ellipse([voice_x - 2, bar_y + 10, voice_x + 14, bar_y + 34],
                 outline=t["input_icon"], width=2)
    # 声波线
    for wi in range(2):
        wx = voice_x + 16 + wi * 4
        wy = bar_y + 18 + wi * 2
        wh = 16 - wi * 4
        draw.arc([wx, wy, wx + 5, wy + wh], -90, 90, fill=t["input_icon"], width=2)

    # 输入框（中间）
    field_x = voice_x + 36
    field_w = bar_x + bar_w - 100 - field_x
    _rrect(draw, field_x, bar_y + 6, field_x + field_w, bar_y + bar_h - 6, 5,
           fill=t["chat_bg"], outline=t["nav_border"], w=1)
    hint = "输入消息..."
    sf = _font(26)
    bb = sf.getbbox(hint)
    draw.text((field_x + 10, bar_y + 8), hint, fill=t["input_hint"], font=sf)

    # 表情按钮
    emoji_x = field_x + field_w + 12
    ef = _font(26)
    draw.text((emoji_x, bar_y + 7), "😊", font=ef)

    # 加号按钮
    plus_x = emoji_x + 32
    pf = _font(32, True)
    draw.text((plus_x, bar_y + 3), "+", fill=t["input_icon"], font=pf)


# ── 时间戳 ─────────────────────────────────────────────────
def _draw_timestamp(draw, cx, cy, text, dark=False):
    """居中时间戳药丸，返回消耗的 y 高度（含上下留白）"""
    t = THEME[dark]
    tf = _font(22)
    bb = tf.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    padding_x, padding_y = 10, 5
    bw, bh = tw + padding_x * 2, th + padding_y * 2
    margin_top = 16
    bx = cx - bw // 2
    by = cy + margin_top

    # 半透明灰色药丸
    _rrect(draw, bx, by, bx + bw, by + bh, 3, fill=t["timestamp_bg"])
    draw.text((bx + padding_x, by + padding_y - 1), text, fill=t["timestamp_text"], font=tf)
    return margin_top + bh + 16  # 上留白 + 药丸 + 下留白


# ── 聊天截图 ───────────────────────────────────────────────
def make_chat(messages, title=None, subtitle=None, header_name="聊天",
              annotations=None, dark=False, scene_badge=None, pure=False,
              fullscreen=False):
    """生成一张微信聊天截图（深色模式支持 + 状态栏 + 输入栏 + 时间戳）

    scene_badge: 可选 ("错误示范", "red") 或 ("正确示范", "green")
    pure:        True = 纯净模式，无标题条、无标注浮层
    fullscreen:  True = 全屏模式，无手机框，聊天铺满整张图
    """
    t = THEME[dark]
    img = Image.new("RGB", (W, H), t["canvas_bg"])
    d = ImageDraw.Draw(img)

    # ── 顶部标题条（纯净模式跳过）──
    cy = 0
    if title and not pure:
        d.rectangle([0, 0, W, 100], fill=t["canvas_bg"])
        tf_ = _font(36, True)
        bb = tf_.getbbox(title)
        tw = bb[2] - bb[0]
        title_x = (W - tw) // 2

        # 场景标签（标题右侧）
        if scene_badge:
            badge_text, badge_color = scene_badge
            bf = _font(20, True)
            bb2 = bf.getbbox(badge_text)
            bw2, bh2 = bb2[2] - bb2[0], bb2[3] - bb2[1]
            # 标签放在标题右边
            badge_x = title_x + tw + 16
            badge_y = 22 + (bb[3] - bb[1]) // 2 - bh2 // 2 + 2
            badge_pad_x, badge_pad_y = 10, 5
            badge_bg_x1 = badge_x - badge_pad_x
            badge_bg_y1 = badge_y - badge_pad_y + 4
            badge_bg_x2 = badge_x + bw2 + badge_pad_x
            badge_bg_y2 = badge_y + bh2 + badge_pad_y + 4
            # 小圆点
            dot_color = t["label_text_red"] if badge_color == "red" else t["label_text_green"]
            dot_r = 5
            dot_x = badge_bg_x1 + 2
            dot_y = badge_bg_y1 + (badge_bg_y2 - badge_bg_y1) // 2
            d.ellipse([dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r], fill=dot_color)
            # 标签文字
            d.text((badge_x + 4, badge_y), badge_text, fill=dot_color, font=bf)
            # 调整标题居中（因为有标签占位，整体左移标签宽度的一半）
            badge_total_w = bw2 + badge_pad_x * 2 + 12
            title_x -= badge_total_w // 2

        d.text((title_x, 22), title, fill=t["title_text"], font=tf_)
        if subtitle:
            sf_ = _font(26)
            bb = sf_.getbbox(subtitle)
            sw = bb[2] - bb[0]
            d.text(((W - sw) // 2, 62), subtitle, fill=t["subtitle_text"], font=sf_)
        cy = 100
    else:
        cy = 20

    # ── 布局 ──
    if fullscreen:
        # 全屏模式：聊天铺满整张图，无手机框
        inner_left, inner_right = 0, W
        inner_top, inner_bottom = 0, H
        inner_w = W
    else:
        # 手机框模式
        pw, px = 940, (W - 940) // 2
        ph = min(H - cy - 60, 1700)
        py = cy + 20
        _rrect(d, px, py, px + pw, py + ph, 28, fill=t["phone_bg"])
        inner_left = px + 16
        inner_right = px + pw - 16
        inner_top = py + 16
        inner_bottom = py + ph - 16
        inner_w = inner_right - inner_left

    # ── 状态栏 & 导航栏 ──
    if pure or fullscreen:
        # 纯净/全屏模式：状态栏、导航栏全去掉
        cby = inner_top
    else:
        _draw_status_bar(d, inner_left, inner_top, inner_w, dark)
        nav_top = inner_top + 28
        nav_h = 40
        _rrect(d, inner_left, nav_top, inner_right, nav_top + nav_h, 12, fill=t["nav_bg"])
        draw_line_y = nav_top + nav_h
        d.line([inner_left + 12, draw_line_y, inner_right - 12, draw_line_y],
               fill=t["nav_border"], width=1)
        af = _font(40)
        d.text((inner_left + 16, nav_top + 4), "<", fill=t["nav_arrow"], font=af)
        nf = _font(32, True)
        bb = nf.getbbox(header_name)
        nw = bb[2] - bb[0]
        d.text((px + pw // 2 - nw // 2, nav_top + 6), header_name, fill=t["nav_text"], font=nf)
        df_ = _font(44)
        d.text((inner_right - 66, nav_top - 6), "…", fill=t["nav_dots"], font=df_)
        cby = nav_top + nav_h

    # ── 聊天区域 ──
    input_bar_h = 0 if (pure or fullscreen) else 48
    input_gap = 0 if (pure or fullscreen) else 8
    cbh = inner_bottom - cby - input_bar_h - input_gap

    # 聊天背景
    d.rectangle([inner_left, cby, inner_right, cby + cbh], fill=t["chat_bg"])

    # 背景纹理
    dot_spacing = 5
    for gx in range(inner_left + 4, inner_right - 4, dot_spacing):
        for gy in range(cby + 4, cby + cbh - 4, dot_spacing):
            if (gx // dot_spacing + gy // dot_spacing) % 2 == 0:
                d.point((gx, gy), fill=t["chat_dots"])

    # ── 输入栏 + Home 指示条（纯净/全屏模式跳过）──
    if not pure and not fullscreen:
        iy = cby + cbh + input_gap
        _draw_input_bar(d, inner_left, iy, inner_w, dark)
        home_bar_y = inner_bottom - 8
        home_bar_w, home_bar_h = 134, 5
        _rrect(d, (inner_left + inner_right) // 2 - home_bar_w // 2,
               home_bar_y, (inner_left + inner_right) // 2 + home_bar_w // 2,
               home_bar_y + home_bar_h, home_bar_h // 2, fill=t["nav_text"])

    # ── 消息 ──
    ml, mr = inner_left + 24, inner_right - 24
    mf = _font(32)
    mtw = 580 - 44
    line_h = 48

    by = cby + 24
    prev_side = None

    for mi, msg in enumerate(messages):
        # 时间戳分支
        if msg.get("type") == "timestamp":
            consumed = _draw_timestamp(d, inner_left + inner_w // 2, by, msg["text"], dark)
            by += consumed
            prev_side = None
            continue

        # 打字指示器
        if msg.get("type") == "typing":
            side = msg.get("side", "left")
            dot_x = (ml + 44 + 20) if side == "left" else (mr - 44 - 20 - 60)
            dot_y = by + 16
            dot_r = 7
            dot_fill = t["chat_dots"]
            # 小灰气泡底板
            _rrect(d, dot_x - 12, dot_y - 12, dot_x + 3 * (dot_r * 2 + 6) - 6 + 12, dot_y + dot_r * 2 + 12, 14, fill=dot_fill)
            # 三个跳动圆点
            for di in range(3):
                dx = dot_x + di * (dot_r * 2 + 6)
                dy = dot_y - (2 if di == 1 else 0)
                d.ellipse([dx, dy, dx + dot_r * 2, dy + dot_r * 2], fill=t["name_text"])
            by += 52
            prev_side = side
            continue

        text = msg.get("text", "")
        side = msg.get("side", "left")
        name = msg.get("name", "")
        ac = msg.get("avatar_color", "#4D96FF")
        hl = msg.get("highlight")
        label = msg.get("label")

        lines = _wrap(text, mf, mtw)
        bw = min(max((mf.getbbox(l)[2] - mf.getbbox(l)[0]) for l in lines) + 56, 580)
        bh = len(lines) * line_h + 32

        # 标签高度（如有）
        label_h = 0
        if label:
            lf = _font(22, True)
            bb_tmp = lf.getbbox(label)
            label_h = (bb_tmp[3] - bb_tmp[1]) + 20  # 标签高度 + 间距

        # 自适应间距：同侧 6px，异侧 14px（有标签时额外 +8）
        extra_gap = 8 if label else 0
        if mi > 0 and prev_side is not None:
            by += (6 if side == prev_side else 14) + extra_gap
        elif label and mi > 0:
            by += label_h

        if by + bh + label_h > cby + cbh - 20:
            break

        # 有标签时，整体下移腾出标签空间
        if label:
            by += label_h

        # 高亮设置
        oc, ow = None, 0
        if hl == "red":
            oc, ow = t["label_text_red"], 4
        elif hl == "green":
            oc, ow = t["label_text_green"], 4

        # 气泡位置
        if side == "right":
            acx = mr - 44
            bx = acx - 44 - 20 - bw
            bubble_fill = t["bubble_green"]
        else:
            acx = ml + 44
            bx = acx + 44 + 20
            bubble_fill = t["bubble_white"]

        # 标签（画在气泡上方）
        if label:
            lf = _font(22, True)
            lc = t["label_text_red"] if hl == "red" else t["label_text_green"]
            lbg = t["label_bg_red"] if hl == "red" else t["label_bg_green"]
            bb_ = lf.getbbox(label)
            lw, lh = bb_[2] - bb_[0] + 16, bb_[3] - bb_[1] + 10
            lx = bx + (bw - lw) // 2
            ly = by - lh - 8
            _rrect(d, lx, ly, lx + lw, ly + lh, 10, fill=lbg, outline=lc, w=2)
            d.text((lx + 8, ly + 4), label, fill=lc, font=lf)

        # 头像
        _avatar(d, acx, by + 20, name, ac, s=68, ring_color=t["avatar_ring"])

        # 气泡
        bubble_hl = t["bubble_green_hl"] if side == "right" else t["bubble_white_hl"]
        _bubble(d, bx, by, bw, bh, side, bubble_fill, outline=oc, ow=ow, r=10, hl_color=bubble_hl)

        # 文字
        if hl == "red":
            tc = t["text_red"]
        elif hl == "green":
            tc = t["text_green"]
        else:
            tc = t["text_regular"]

        tx, ty = bx + 22, by + 16
        for line in lines:
            d.text((tx, ty), line, fill=tc, font=mf)
            ty += line_h

        # 名字
        nf2 = _font(18)
        bb2 = nf2.getbbox(name)
        nw2 = bb2[2] - bb2[0]
        d.text((acx - nw2 // 2, by + 88), name, fill=t["name_text"], font=nf2)

        by = max(by + bh, by + 100)
        prev_side = side

    # ── 标注浮层（RGBA 叠加）── 纯净模式跳过 ──
    if annotations and not pure:
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)

        card_w = int(inner_w * 0.85)
        card_x = inner_left + (inner_w - card_w) // 2
        # 底部对齐
        base_y = cby + cbh - 16

        af2 = _font(26)
        ov_line_h = 36

        # 先计算所有卡片的总高度
        cards = []
        total_h = 0
        for a in annotations:
            ac_ = a.get("color", "red")
            at = a.get("text", "")
            lines = _wrap(at, af2, card_w - 40)
            card_h = len(lines) * ov_line_h + 24
            cards.append((ac_, at, lines, card_h))
            total_h += card_h + 8
        total_h -= 8  # 去掉最后一个间距

        card_y = base_y - total_h
        for ac_, at, lines, card_h in cards:
            is_red = (ac_ == "red")
            border_color = t["overlay_border_red"] if is_red else t["overlay_border_green"]
            text_color = t["overlay_text_red"] if is_red else t["overlay_text_green"]
            icon = "✕" if is_red else "✓"

            # 半透明卡片背景
            _rrect(od, card_x, card_y, card_x + card_w, card_y + card_h, 10,
                   fill=t["overlay_card_bg"])
            # 左侧彩色边条
            od.rectangle([card_x + 2, card_y + 8, card_x + 6, card_y + card_h - 8],
                         fill=border_color)
            # 文字
            ty_ = card_y + 12
            for line in lines:
                od.text((card_x + 20, ty_), f"{icon} {line}", fill=text_color, font=af2)
                ty_ += ov_line_h
            card_y += card_h + 8

        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    return img


# ── Hook 开场 ──────────────────────────────────────────────
def make_hook(question, conflict=None, dark=False):
    """氛围感开场页：深色渐变 + 径向柔光 + 大号标题 + 金线分隔"""
    # ── 多层暖色渐变背景（numpy 加速） ──
    img = _make_gradient(W, H, [
        (0.0,  (10, 4, 6)),
        (0.22, (28, 10, 16)),
        (0.42, (50, 20, 28)),
        (0.60, (35, 13, 19)),
        (0.78, (18, 7, 11)),
        (1.0,  (6, 3, 5)),
    ])
    d = ImageDraw.Draw(img)

    # ── 中心径向柔光（多层椭圆，递减透明度） ──
    glow_cy = 430
    for i in range(10):
        alpha = max(0, 20 - i * 2)
        ry = 280 + i * 130
        rx = int(ry * 0.65)
        d.ellipse([W // 2 - rx, glow_cy - ry, W // 2 + rx, glow_cy + ry],
                  fill=(alpha + 10, alpha // 3 + 4, alpha // 4 + 2))

    # ── 顶部：细线 + 菱形装饰 ──
    line_y = 132
    d.line([W // 2 - 76, line_y, W // 2 + 76, line_y], fill=(105, 44, 50), width=1)
    d.ellipse([W // 2 - 4, line_y - 4, W // 2 + 4, line_y + 4], fill=(128, 58, 63))

    # ── 标签药丸 ──
    tag_font = _font(22, True)
    tag = "💡 沟通技巧"
    bb = tag_font.getbbox(tag)
    tag_w, tag_h = bb[2] - bb[0], bb[3] - bb[1]
    tag_x = (W - tag_w) // 2
    tag_y = 152
    _rrect(d, tag_x - 14, tag_y - 5, tag_x + tag_w + 14, tag_y + tag_h + 9, 12,
           fill=(40, 17, 23))
    d.text((tag_x, tag_y + 2), tag, fill=(215, 160, 150), font=tag_font)

    # ── 巨型水印问号 ──
    qm_font = _font(260, True)
    qm = "？"
    bb = qm_font.getbbox(qm)
    qm_w = bb[2] - bb[0]
    d.text((W // 2 - qm_w // 2, 220), qm, fill=(30, 10, 15), font=qm_font)

    # ── 核心问题文字 —— 大号 + 阴影 + 暖白 ──
    qf = _font(60, True)
    qy = 470
    for line in _wrap(question, qf, W - 170):
        bb = qf.getbbox(line)
        lw = bb[2] - bb[0]
        d.text(((W - lw) // 2 + 3, qy + 3), line, fill=(0, 0, 0), font=qf)
        d.text(((W - lw) // 2, qy), line, fill="#FFF7EF", font=qf)
        qy += 78

    # ── 痛点冲突区域 —— 金色分隔线 + 雅金文字 ──
    if conflict:
        sep_y = qy + 38
        # 分隔线 + 两端圆点 + 中心菱形
        d.line([W // 2 - 58, sep_y, W // 2 + 58, sep_y], fill="#C48E55", width=2)
        d.ellipse([W // 2 - 64, sep_y - 3, W // 2 - 57, sep_y + 3], fill="#C48E55")
        d.ellipse([W // 2 + 57, sep_y - 3, W // 2 + 64, sep_y + 3], fill="#C48E55")
        d.ellipse([W // 2 - 4, sep_y - 4, W // 2 + 4, sep_y + 4], fill="#D4A06A")

        cf = _font(34, True)
        cy = sep_y + 38
        for line in _wrap(conflict, cf, W - 250):
            bb = cf.getbbox(line)
            lw = bb[2] - bb[0]
            d.text(((W - lw) // 2, cy), line, fill="#DDBA78", font=cf)
            cy += 48

    # ── 底部引导药丸 ──
    hint_y = H - 235
    hf = _font(26, True)
    hint = "↓ 往下看，马上学会"
    bb = hf.getbbox(hint)
    hw, hh = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 28, 14
    pill_w = hw + pad_x * 2
    pill_h = hh + pad_y * 2
    pill_x = (W - pill_w) // 2
    _rrect(d, pill_x, hint_y, pill_x + pill_w, hint_y + pill_h, pill_h // 2,
           fill=(35, 15, 20))
    _rrect(d, pill_x, hint_y, pill_x + pill_w, hint_y + pill_h, pill_h // 2,
           outline=(60, 30, 38), w=1)
    d.text(((W - hw) // 2, hint_y + pad_y), hint, fill=(190, 148, 138), font=hf)

    return img


# ── 概念卡片 ───────────────────────────────────────────────
def make_concept(title, description, example_bad, example_good, dark=False):
    """精致概念讲解页：暖白渐变背景 + 大标题 + 左右对比卡片（带阴影和彩色左边条）"""
    t = THEME[dark]

    # ── 暖白纸质感渐变背景 ──
    img = _make_gradient(W, H, [
        (0.0,  (250, 245, 238)),
        (0.35, (253, 249, 244)),
        (0.70, (248, 243, 236)),
        (1.0,  (240, 234, 226)),
    ])
    d = ImageDraw.Draw(img)

    y = 180

    # ── 徽章标签 ──
    bf = _font(24, True)
    badge = "NVC 核心概念"
    bb = bf.getbbox(badge)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    badge_x = (W - bw) // 2
    _rrect(d, badge_x - 16, y - 5, badge_x + bw + 16, y + bh + 9, 12,
           fill=(247, 240, 232), outline=(210, 195, 180), w=1)
    d.text((badge_x, y + 2), badge, fill=(145, 125, 110), font=bf)
    y += bh + 40

    # ── 大标题 ──
    tf = _font(56, True)
    bb = tf.getbbox(title)
    tw = bb[2] - bb[0]
    d.text(((W - tw) // 2, y), title, fill=(38, 32, 28), font=tf)
    y += 80

    # 标题下方短下划线
    d.line([W // 2 - 48, y + 2, W // 2 + 48, y + 2], fill=(195, 175, 155), width=3)
    y += 38

    # ── 描述文字 ──
    df = _font(32)
    for line in _wrap(description, df, W - 200):
        bb = df.getbbox(line)
        lw = bb[2] - bb[0]
        d.text(((W - lw) // 2, y), line, fill=(128, 115, 100), font=df)
        y += 44

    y += 55

    # ── 示例卡片 ──
    card_x, card_w = 80, W - 160
    accent_w = 5

    # ▼ 错误示例卡片
    bad_h = 135
    # 投影
    _rrect(d, card_x + 4, y + 4, card_x + card_w + 4, y + bad_h + 4, 14,
           fill=(222, 215, 206))
    # 卡片主体
    _rrect(d, card_x, y, card_x + card_w, y + bad_h, 14, fill=(255, 245, 243))
    # 红色左边条
    d.rectangle([card_x + 12, y + 22, card_x + 12 + accent_w, y + bad_h - 22],
                fill=(245, 75, 90))
    # 标签
    bf2 = _font(28, True)
    d.text((card_x + 32, y + 20), "x 暴力沟通", fill=(210, 58, 68), font=bf2)
    # 示例文字
    btf = _font(33)
    d.text((card_x + 32, y + 68), example_bad, fill=(70, 55, 48), font=btf)
    y += bad_h + 28

    # ▼ 正确示例卡片
    good_h = 135
    # 投影
    _rrect(d, card_x + 4, y + 4, card_x + card_w + 4, y + good_h + 4, 14,
           fill=(215, 220, 210))
    # 卡片主体
    _rrect(d, card_x, y, card_x + card_w, y + good_h, 14, fill=(244, 253, 245))
    # 绿色左边条
    d.rectangle([card_x + 12, y + 22, card_x + 12 + accent_w, y + good_h - 22],
                fill=(50, 210, 110))
    # 标签
    d.text((card_x + 32, y + 20), "+ 非暴力沟通", fill=(35, 160, 80), font=bf2)
    # 示例文字
    d.text((card_x + 32, y + 68), example_good, fill=(70, 55, 48), font=btf)

    return img


# ── 总结画面 ───────────────────────────────────────────────
def make_summary(takeaways, cta="关注我，学会好好说话", account="", dark=False):
    """高级总结页：深色渐变 + 标题装饰线 + 编号卡片 + CTA 按钮"""
    t = THEME[dark]

    # ── 深色高级渐变背景 ──
    img = _make_gradient(W, H, [
        (0.0,  (12, 7, 6)),
        (0.28, (26, 14, 12)),
        (0.50, (20, 11, 9)),
        (0.75, (28, 15, 13)),
        (1.0,  (8, 4, 3)),
    ])
    d = ImageDraw.Draw(img)

    # ── 顶部柔和光晕 ──
    for i in range(7):
        alpha = max(0, 16 - i * 3)
        ry = 180 + i * 100
        rx = int(ry * 1.3)
        d.ellipse([W // 2 - rx, 80 - ry, W // 2 + rx, 80 + ry],
                  fill=(alpha + 6, alpha // 2 + 2, alpha // 3 + 1))

    # ── 标题：两侧装饰线 + 居中大字 ──
    tf = _font(46, True)
    title = "关键要点"
    bb = tf.getbbox(title)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    title_y = 150
    line_len = 45
    gap = 20
    mid_y = title_y + th // 2
    # 左线
    d.line([W // 2 - tw // 2 - gap - line_len, mid_y,
            W // 2 - tw // 2 - gap, mid_y],
           fill=(135, 88, 75), width=2)
    # 右线
    d.line([W // 2 + tw // 2 + gap, mid_y,
            W // 2 + tw // 2 + gap + line_len, mid_y],
           fill=(135, 88, 75), width=2)
    # 标题文字
    d.text(((W - tw) // 2, title_y), title, fill="#F0E2D2", font=tf)

    # ── 编号要点卡片 ──
    card_x, card_w = 85, W - 170
    card_h = 115
    y = 300
    num_size = 58

    number_colors = [
        (255, 105, 125),   # 暖玫红
        (252, 195, 55),    # 暖金
        (105, 200, 115),   # 暖绿
        (78, 150, 250),    # 蓝
    ]

    for i, point in enumerate(takeaways):
        # 卡片投影
        _rrect(d, card_x + 3, y + 3, card_x + card_w + 3, y + card_h + 3, 14,
               fill=(18, 10, 8))
        # 卡片主体（半透明深色）
        _rrect(d, card_x, y, card_x + card_w, y + card_h, 14, fill=(30, 19, 16))

        # 编号圆形
        nc = number_colors[i % 4]
        num_cx = card_x + 42
        num_cy = y + card_h // 2
        d.ellipse([num_cx - num_size // 2, num_cy - num_size // 2,
                   num_cx + num_size // 2, num_cy + num_size // 2], fill=nc)
        nf = _font(30, True)
        n_str = str(i + 1)
        bb_n = nf.getbbox(n_str)
        d.text((num_cx - bb_n[2] // 2, num_cy - bb_n[3] // 2 - 2),
               n_str, fill="white", font=nf)

        # 要点文字
        pf = _font(32)
        text_x = num_cx + num_size // 2 + 26
        text_y = y + 22
        for line in _wrap(point, pf, card_w - 155):
            d.text((text_x, text_y), line, fill=(238, 222, 208), font=pf)
            text_y += 42

        y += card_h + 18

    y += 55

    # ── CTA 按钮 ──
    cf = _font(34, True)
    bb = cf.getbbox(cta)
    cw, ch = bb[2] - bb[0] + 64, bb[3] - bb[1] + 30
    cx = (W - cw) // 2
    _rrect(d, cx, y, cx + cw, y + ch, ch // 2, fill=(225, 68, 82))
    # 顶部高光条（细线模拟）
    d.line([cx + 10, y + 4, cx + cw - 10, y + 4], fill=(245, 105, 115), width=2)
    d.text((cx + 32, y + 15), cta, fill="white", font=cf)

    # ── 账号 ──
    if account:
        af = _font(24)
        bb_a = af.getbbox(account)
        d.text(((W - bb_a[2]) // 2, y + ch + 24), account, fill=(155, 135, 125), font=af)

    return img


# ============================================================
# 第二部分：TTS 配音
# ============================================================
import edge_tts

VOICES = {
    "narrator": "zh-CN-XiaoxiaoNeural",
    "xiaomei": "zh-CN-XiaoyiNeural",
    "dawei": "zh-CN-YunxiNeural",
}


async def gen_audio(text, voice_key, out_path, emotion=None):
    voice = VOICES.get(voice_key, VOICES["narrator"])

    # 情感参数（edge-tts 原生支持 rate/pitch）
    rate = "+0%"
    pitch = "+0Hz"
    if emotion == "angry":
        rate = "+10%"
        pitch = "+8Hz"
    elif emotion == "calm":
        rate = "-6%"
        pitch = "-3Hz"
    elif emotion == "firm":
        rate = "+3%"
        pitch = "+2Hz"

    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await communicate.save(out_path)


def get_duration(file_path):
    try:
        from mutagen.mp3 import MP3
        return MP3(file_path).info.length
    except:
        try:
            return os.path.getsize(file_path) * 8 / 48000
        except:
            return 1.0


async def gen_all_audio(scenes, out_dir):
    import hashlib
    os.makedirs(out_dir, exist_ok=True)

    # 音频缓存文件
    cache_path = os.path.join(out_dir, "audio_cache.json")
    cache = {}
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cache = json.load(f)
        except:
            cache = {}

    manifest = {"scenes": [], "total_duration": 0}
    total = 0
    skipped = 0

    for si, scene in enumerate(scenes):
        lines = scene.get("lines", [])
        audio_files = []
        for li, line in enumerate(lines):
            text = line.get("text", "")
            voice = line.get("voice", "narrator")
            if not text:
                continue
            emotion = line.get("emotion", None)

            # 计算缓存 key（文本+语音+情绪 的哈希）
            key_str = f"{text}|{voice}|{emotion or ''}"
            key = hashlib.md5(key_str.encode()).hexdigest()

            fname = f"s{si:02d}_l{li:02d}.mp3"
            fpath = os.path.join(out_dir, fname)

            # 命中缓存且文件存在 → 跳过 TTS
            if key in cache and os.path.exists(fpath) and os.path.getsize(fpath) > 100:
                dur = cache[key]
                skipped += 1
            else:
                await gen_audio(text, voice, fpath, emotion=emotion)
                dur = get_duration(fpath)
                cache[key] = round(dur, 2)

            audio_files.append({
                "file": fname, "path": fpath, "text": text,
                "voice": voice, "duration": round(dur, 2),
            })

        hint = scene.get("duration_hint", 3.0)
        audio_sum = sum(a["duration"] for a in audio_files)
        sd = max(hint, audio_sum)
        manifest["scenes"].append({
            "id": scene.get("id", f"s{si}"),
            "type": scene.get("type", "chat"),
            "start_time": round(total, 2),
            "duration": round(sd, 2),
            "audio_files": audio_files,
        })
        total += sd

    # 保存缓存
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

    manifest["total_duration"] = round(total, 1)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    if skipped:
        print(f"  [缓存] {skipped} 条配音复用缓存，跳过 TTS 合成")
    return manifest


# ============================================================
# 第三部分：视频合成
# ============================================================
from moviepy import (
    ImageClip, AudioFileClip, CompositeAudioClip, CompositeVideoClip,
    concatenate_videoclips, vfx, AudioArrayClip,
)
from moviepy.audio.fx import MultiplyVolume as AudioMultiplyVolume


# ── 字幕图片生成 ─────────────────────────────────────────────
def make_subtitle_frame(text, canvas_w=1080, reveal_chars=None):
    """渲染暖色半透明底 + 米白字字幕条。
    reveal_chars: 只显示前 N 个字符（None=全显示），用于逐字动画。
    """
    font = _font(44, True)
    max_w = canvas_w - 180
    full_lines = _wrap(text, font, max_w)
    full_text = ''.join(full_lines)

    # 当前应显示的文字
    if reveal_chars is not None and reveal_chars < len(full_text):
        shown_text = full_text[:reveal_chars]
        shown_lines = _wrap(shown_text, font, max_w)
    else:
        shown_lines = full_lines

    line_h = 60
    pad_x, pad_y = 28, 20
    total_h = len(full_lines) * line_h + pad_y * 2

    img = Image.new("RGBA", (canvas_w, total_h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 药丸宽度基于完整文本
    max_lw = max((font.getbbox(l)[2] - font.getbbox(l)[0]) for l in full_lines)
    pill_w = max_lw + pad_x * 2
    pill_x = (canvas_w - pill_w) // 2
    pill_y = 10

    # 暖棕色半透明底
    _rrect(d, pill_x, pill_y, pill_x + pill_w, pill_y + total_h, 16,
           fill=(50, 28, 18, 170))

    # 米黄暖色文字
    ty = pill_y + pad_y
    for line in shown_lines:
        bb = font.getbbox(line)
        tx = (canvas_w - (bb[2] - bb[0])) // 2
        d.text((tx, ty), line, fill=(255, 238, 210, 252), font=font)
        ty += line_h

    return img


# ── BGM 背景音乐合成 ──────────────────────────────────────────
def gen_bgm(duration, rate=44100):
    """用 numpy 合成 C 大调环境音垫，无版权风险"""
    t = np.linspace(0, duration, int(rate * duration), endpoint=False)
    signal = (
        0.05 * np.sin(2 * np.pi * 130.81 * t) +   # C3
        0.03 * np.sin(2 * np.pi * 261.63 * t) +   # C4
        0.02 * np.sin(2 * np.pi * 392.00 * t)     # G4
    )
    # 淡入淡出
    fade = min(int(rate * 0.5), len(signal) // 4)
    signal[:fade] *= np.linspace(0, 1, fade)
    signal[-fade:] *= np.linspace(1, 0, fade)
    return signal


# ── SFX 音效合成 ──────────────────────────────────────────────
def gen_sfx(sfx_type, rate=44100):
    """生成短音效：pop / chime / ding"""
    dur = 0.15
    t = np.linspace(0, dur, int(rate * dur), endpoint=False)

    if sfx_type == "pop":
        # 短促 pop 声（消息发送）
        sig = np.sin(2 * np.pi * 600 * t) * np.exp(-t * 30)
    elif sfx_type == "chime":
        # 柔和 chime（概念揭示）
        dur = 0.35
        t = np.linspace(0, dur, int(rate * dur), endpoint=False)
        sig = (np.sin(2 * np.pi * 523 * t) + 0.5 * np.sin(2 * np.pi * 784 * t)) * np.exp(-t * 5)
    elif sfx_type == "ding":
        # 清脆 ding（要点出现）
        dur = 0.25
        t = np.linspace(0, dur, int(rate * dur), endpoint=False)
        sig = np.sin(2 * np.pi * 659 * t) * np.exp(-t * 8)
    elif sfx_type == "whoosh":
        # 转场 whoosh
        dur = 0.3
        t = np.linspace(0, dur, int(rate * dur), endpoint=False)
        sig = np.sin(2 * np.pi * (300 + 800 * t / dur) * t) * np.exp(-t * 6)
    else:
        sig = np.zeros(int(rate * 0.1))

    # 归一化 + 低音量
    peak = np.max(np.abs(sig))
    if peak > 0:
        sig = sig / peak * 0.35
    return sig


def _mk_audio_clip(signal, rate=44100):
    """numpy 数组 → MoviePy AudioArrayClip"""
    # AudioArrayClip 需要 (nsamples, nchannels) 形状，与 AudioFileClip 一致
    stereo = np.column_stack([signal, signal])
    return AudioArrayClip(stereo, fps=rate)


# ── 聊天逐帧生成 ─────────────────────────────────────────────
def make_chat_frames(messages, title=None, subtitle=None, header_name="聊天",
                     annotations=None, dark=False, scene_badge=None, pure=False):
    """生成渐进式聊天帧列表，用于消息逐条弹入动画。
    返回 [(frame_image, msg_count), ...] 其中 msg_count 是当前可见消息数。
    """
    frames = []
    visible = []

    for m in messages:
        mt = m.get("type", "")
        if mt == "timestamp":
            visible.append(m)  # 时间戳随后续消息一起出现
        elif mt == "typing":
            visible.append(m)  # 打字指示器也一样
        else:
            visible.append(m)
            img = make_chat(list(visible), title, subtitle, header_name,
                           annotations=None if len(visible) < len([x for x in messages if x.get("type") not in ("timestamp", "typing")]) else annotations,
                           dark=dark, scene_badge=scene_badge, pure=pure)
            frames.append(img)

    return frames


# ── 视频合成 ─────────────────────────────────────────────────

def _bake_subtitle_on_frame(frame_img, sub_img, canvas_w=1080, y_pos=1480):
    """将字幕图片粘贴到帧图片上，返回新的合成图片（PIL Image）。"""
    import copy
    result = frame_img.copy()
    # 字幕水平居中
    sub_w = sub_img.width
    paste_x = (canvas_w - sub_w) // 2
    # 粘贴字幕（使用 alpha 通道作为 mask）
    if sub_img.mode == 'RGBA':
        result.paste(sub_img, (paste_x, y_pos), sub_img)
    else:
        result.paste(sub_img, (paste_x, y_pos))
    return result


def compose(manifest, frames_dir, out_path, progress_cb=None):
    """合成视频：先用 PIL 把字幕烘培到帧上，再用 MoviePy 拼接，避免逐帧合成。"""
    total_dur = manifest["total_duration"]
    scene_videos = []  # 每个场景是一个完整的小视频片段
    total_scenes = len(manifest["scenes"])

    for i, sc in enumerate(manifest["scenes"]):
        if progress_cb:
            progress_cb(i / total_scenes, f"合成场景 {i+1}/{total_scenes}: {sc['id']}")
        dur = sc["duration"]
        sc_type = sc.get("type", "chat")
        ip = os.path.join(frames_dir, f"scene_{i:02d}.png")
        if not os.path.exists(ip):
            print(f"  [跳过] 缺少截图 scene_{i:02d}.png")
            continue

        base_frame = Image.open(ip).convert('RGBA')

        # ── 聊天场景：准备渐进帧 ──
        chat_frames = None
        char_offsets = []
        if sc_type == "chat":
            chat_frames = []
            fi = 0
            while True:
                ffp = os.path.join(frames_dir, f"scene_{i:02d}_f{fi:02d}.png")
                if os.path.exists(ffp):
                    chat_frames.append(Image.open(ffp).convert('RGBA'))
                    fi += 1
                else:
                    break
            if chat_frames:
                t_offset = 0.0
                for af in sc.get("audio_files", []):
                    voice = af.get("voice", "")
                    if voice in ("xiaomei", "dawei"):
                        char_offsets.append(t_offset)
                    t_offset += af.get("duration", 1.0)

        # ── 逐句烘培字幕到帧上 ──
        line_clips = []
        offset = 0.0
        n_sub = 0

        for af in sc.get("audio_files", []):
            adur = af.get("duration", 1.0)
            text = af.get("text", "")

            # 选取当前时间点对应的底图
            if chat_frames and char_offsets:
                # 找到当前 offset 对应的聊天帧索引
                frame_idx = 0
                for ci, ct in enumerate(char_offsets):
                    if offset >= ct - 0.01:
                        frame_idx = min(ci, len(chat_frames) - 1)
                cur_base = chat_frames[frame_idx]
            else:
                cur_base = base_frame

            # 烘培字幕到帧上（如果有字幕文字）
            if text and adur > 0.3:
                sub_img = make_subtitle_frame(text)
                composite_frame = _bake_subtitle_on_frame(cur_base, sub_img)
                n_sub += 1
            else:
                composite_frame = cur_base

            # 转为 numpy 数组 → MoviePy ImageClip
            frame_arr = np.array(composite_frame.convert('RGB'))
            try:
                lc = ImageClip(frame_arr, duration=adur)
            except:
                lc = ImageClip(frame_arr).with_duration(adur)

            # Ken Burns 微缩放
            try:
                lc = lc.resized(lambda t: 1.0 + 0.06 * t / max(adur, 0.1))
            except:
                pass

            line_clips.append(lc)
            offset += adur

        # ── 拼接场景内的所有句子片段 ──
        if len(line_clips) == 1:
            scene_clip = line_clips[0]
        else:
            scene_clip = concatenate_videoclips(line_clips, method="chain")

        # ── 场景转场 ──
        if i > 0:
            try:
                scene_clip = scene_clip.with_effects([vfx.FadeIn(0.3)])
            except:
                pass
        if i < total_scenes - 1:
            try:
                scene_clip = scene_clip.with_effects([vfx.FadeOut(0.3)])
            except:
                pass

        # ── 组装音频 ──
        aclips = []
        if sc_type == "chat":
            try:
                chime = gen_sfx("chime")
                chime_ac = _mk_audio_clip(chime * 0.6)
                chime_ac = chime_ac.with_start(0.02)
                aclips.append(chime_ac)
            except:
                pass

        offset = 0.0
        for af in sc.get("audio_files", []):
            afp = af.get("path", "")
            if os.path.exists(afp) and os.path.getsize(afp) > 100:
                try:
                    ac = AudioFileClip(afp)
                    if offset > 0.01:
                        ac = ac.with_start(offset)
                    aclips.append(ac)
                except:
                    pass
            offset += af.get("duration", 1.0)

        if aclips:
            try:
                scene_clip = scene_clip.with_audio(CompositeAudioClip(aclips))
            except:
                pass

        scene_videos.append(scene_clip)
        print(f"  [{i}] {sc['id']}: {dur:.1f}s (字幕:{n_sub}条)")

    # ── 拼接所有场景 → 写出最终视频 ──
    if progress_cb:
        progress_cb(0.95, "正在编码视频...")
    print(f"合成中... ({len(scene_videos)}个场景)")
    final = concatenate_videoclips(scene_videos, method="compose")
    final.write_videofile(out_path, fps=30, codec="libx264", audio_codec="aac",
                          bitrate="5000k", threads=4, preset="ultrafast",
                          ffmpeg_params=["-pix_fmt", "yuv420p"])
    for c in scene_videos:
        try:
            c.close()
        except:
            pass
    try:
        final.close()
    except:
        pass
    return out_path


# ============================================================
# 第四部分：视频脚本（在这改内容！）
# ============================================================

SCRIPT = {
    "title": "别再这样说话了！一句话毁掉一段关系",
    "dark": False,  # 改为 True 即启用深色模式聊天截图
    "scenes": [
        # ── Hook 开场 ──
        {
            "id": "hook", "type": "hook", "duration_hint": 5,
            "question": "你有没有遇到过这样的情况？",
            "conflict": "你明明想好好沟通，\n结果越说越糟，对方直接炸了...",
            "lines": [
                {"text": "明明想好好沟通，结果对方直接炸了——你也遇到过吧？", "voice": "narrator"},
            ],
        },
        # ── 错误示范 ──
        {
            "id": "bad", "type": "chat", "duration_hint": 12.5,
            "title": "✕ 你可能是这样说的",
            "subtitle": "充满评判和指责 — 暴力沟通",
            "header_name": "小美 & 大伟",
            "messages": [
                {"type": "timestamp", "text": "下午 3:42"},
                {"text": "你永远都不洗碗！我真的受够了！", "side": "right", "name": "小美",
                 "avatar_color": "#FF6B81", "highlight": "red", "label": "✕ 评判"},
                {"type": "timestamp", "text": "下午 3:44"},
                {"text": "我昨天才洗过！你总是挑我毛病！", "side": "left", "name": "大伟",
                 "avatar_color": "#4D96FF", "highlight": "red", "label": "✕ 防御"},
                {"text": "你每次都这么说！从来没有做到过！", "side": "right", "name": "小美",
                 "avatar_color": "#FF6B81", "highlight": "red", "label": "✕ 翻旧账"},
            ],
            "annotations": [
                {"text": "把评论当事实说出口，对方感受到的是攻击，自然会反击", "color": "red"},
            ],
            "lines": [
                {"text": "你永远都不洗碗，我真的受够了！", "voice": "xiaomei", "emotion": "angry"},
                {"text": "我昨天才洗过，你总是挑我毛病！", "voice": "dawei", "emotion": "angry"},
                {"text": "你每次都这么说，从来没有做到过！", "voice": "xiaomei", "emotion": "angry"},
                {"text": "评判和指责一出口，对方感受到的就是攻击，自然会反击。", "voice": "narrator"},
            ],
        },
        # ── 概念讲解 ──
        {
            "id": "concept", "type": "concept", "duration_hint": 7,
            "title": "观察 vs 评论",
            "description": "像摄像机一样，只说客观事实，不加主观判断",
            "example_bad": "「你永远不洗碗！」",
            "example_good": "「我看到水池里有三个碗。」",
            "lines": [
                {"text": "非暴力沟通第一步：区分观察和评论。", "voice": "narrator"},
                {"text": "像摄像机一样，只说你看到的，不加主观判断。", "voice": "narrator"},
            ],
        },
        # ── 正确示范 ──
        {
            "id": "good", "type": "chat", "duration_hint": 16,
            "title": "✓ 换一种说法试试",
            "subtitle": "只说观察 + 表达感受 + 提出请求",
            "header_name": "小美 & 大伟",
            "messages": [
                {"type": "timestamp", "text": "下午 4:15"},
                {"text": "我看到水池里有三个碗，从昨晚就在那里了。", "side": "right", "name": "小美",
                 "avatar_color": "#FF6B81", "highlight": "green", "label": "✓ 说事实"},
                {"type": "timestamp", "text": "下午 4:16"},
                {"text": "嗯...是的，昨晚太累了没来得及洗。", "side": "left", "name": "大伟",
                 "avatar_color": "#4D96FF"},
                {"text": "我感到有点不舒服，因为我希望公共空间保持整洁。", "side": "right", "name": "小美",
                 "avatar_color": "#FF6B81", "highlight": "green", "label": "✓ 说感受"},
                {"text": "我理解了，说事实就好。", "side": "left", "name": "大伟",
                 "avatar_color": "#4D96FF"},
                {"text": "你愿意吃完晚饭把碗洗掉吗？", "side": "right", "name": "小美",
                 "avatar_color": "#FF6B81", "highlight": "green", "label": "✓ 提请求"},
            ],
            "annotations": [
                {"text": "说事实 → 对方不会觉得被攻击", "color": "green"},
                {"text": "说感受 → 对方理解你的需求", "color": "green"},
            ],
            "lines": [
                {"text": "我看到水池里有三个碗，从昨晚就在那里了。", "voice": "xiaomei", "emotion": "firm"},
                {"text": "嗯...是的，昨晚太累了没来得及洗。", "voice": "dawei", "emotion": "calm"},
                {"text": "我感到有点不舒服，因为我希望公共空间保持整洁。", "voice": "xiaomei", "emotion": "calm"},
                {"text": "我理解了，说事实就好。", "voice": "dawei", "emotion": "calm"},
                {"text": "你愿意吃完晚饭把碗洗掉吗？", "voice": "xiaomei", "emotion": "calm"},
                {"text": "同样的事，换个说法，完全不一样。", "voice": "narrator"},
            ],
        },
        # ── 总结 ──
        {
            "id": "summary", "type": "summary", "duration_hint": 7.5,
            "takeaways": [
                "用「我看到」代替「你总是」",
                "像摄像机一样，只说事实，不加评判",
                "对方听到事实会合作，听到评判会反击",
            ],
            "cta": "关注我，学会好好说话 ❤️",
            "account": "@我爱NVC",
            "lines": [
                {"text": "记住：说我看到，不说你总是。说事实对方合作，说评判对方反击。", "voice": "narrator"},
                {"text": "关注我，每天一句，学会好好说话。", "voice": "narrator"},
            ],
        },
    ],
}


# ============================================================
# 第五部分：主流程
# ============================================================

async def main():
    scenes = SCRIPT["scenes"]
    title = SCRIPT["title"]
    dark = SCRIPT.get("dark", False)

    frames_dir = os.path.join(PROJECT, "output", "frames")
    audio_dir = os.path.join(PROJECT, "output", "audio")
    os.makedirs(frames_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)

    print(f"\n{'='*50}")
    print(f"  {title}")
    print(f"  模式: {'深色' if dark else '浅色'}")
    print(f"{'='*50}")

    # 1. 渲染画面
    print("\n[1/3] 渲染画面...")
    renderers = {
        "hook": lambda s: make_hook(s.get("question", ""), s.get("conflict", ""), dark=dark),
        "chat": lambda s: make_chat(
            s.get("messages", []), s.get("title"), s.get("subtitle"),
            s.get("header_name", "聊天"), s.get("annotations"), dark=dark,
            scene_badge=("错误示范", "red") if s.get("id") == "bad" else (
                ("正确示范", "green") if s.get("id") == "good" else None),
        ),
        "concept": lambda s: make_concept(
            s.get("title", ""), s.get("description", ""),
            s.get("example_bad", ""), s.get("example_good", ""), dark=dark,
        ),
        "summary": lambda s: make_summary(
            s.get("takeaways", []), s.get("cta", ""), s.get("account", ""), dark=dark,
        ),
    }
    for i, sc in enumerate(scenes):
        st = sc.get("type", "chat")
        rfn = renderers.get(st, renderers["chat"])
        img = rfn(sc)
        fp = os.path.join(frames_dir, f"scene_{i:02d}.png")
        img.save(fp, quality=95)

        # 聊天场景：额外生成渐进帧用于消息逐条弹入动画
        if st == "chat":
            chat_frames = make_chat_frames(
                sc.get("messages", []), sc.get("title"), sc.get("subtitle"),
                sc.get("header_name", "聊天"), sc.get("annotations"), dark=dark,
                scene_badge=("错误示范", "red") if sc.get("id") == "bad" else (
                    ("正确示范", "green") if sc.get("id") == "good" else None),
            )
            for fi, f_img in enumerate(chat_frames):
                ffp = os.path.join(frames_dir, f"scene_{i:02d}_f{fi:02d}.png")
                f_img.save(ffp, quality=95)
            print(f"  [{i}] {sc['id']} ({st}) +{len(chat_frames)}帧 ✓")
        else:
            print(f"  [{i}] {sc['id']} ({st}) ✓")

    # 2. 生成配音
    print("\n[2/3] 生成配音...")
    manifest = await gen_all_audio(scenes, audio_dir)
    print(f"  总时长: {manifest['total_duration']:.0f}秒")

    # 3. 合成视频
    print(f"\n[3/3] 合成视频...")
    out_path = os.path.join(PROJECT, "output", "nvc_video.mp4")
    compose(manifest, frames_dir, out_path)

    if os.path.exists(out_path):
        mb = os.path.getsize(out_path) / 1048576
        print(f"\n{'='*50}")
        print(f"  完成! nvc_video.mp4")
        print(f"  时长: {manifest['total_duration']:.0f}秒 | {mb:.1f}MB")
        print(f"  路径: {out_path}")
        print(f"{'='*50}")


if __name__ == "__main__":
    asyncio.run(main())
