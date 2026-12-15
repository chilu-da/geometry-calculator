import tkinter as tk
import math
try:
    from PIL import Image, ImageDraw, ImageTk
    try:
        from PIL import ImageFilter, ImageFont
    except Exception:
        ImageFilter = None
        ImageFont = None
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

# 設定
root = tk.Tk() 
root.title('多機能電卓')
root.geometry('640x890')
root.configure(bg='#ffffff')

radius = 0

# 追加する図形リスト
shapetype = ["球","円錐","三角形","長方形","ひし形","直方体","三角錐","四角錐","三角柱"]
shapes = "球"
# ボタン参照を保持
shape_buttons = {}


def cal_sphere(r):
    display = (4 * math.pi * r ** 3) / 3
    show_label.configure(text=f'体積: {display:.3f} cm³', fg='black')


def cal_cone(r, h):
    display = math.pi * r ** 2 * h / 3
    show_label.configure(text=f'体積: {display:.3f} cm³', fg='black')


def compute():
    global shapes
    # 球
    if shapes == '球':
        try:
            r = float(entry_v.get())
            if r < 0:
                raise ValueError
        except Exception:
            Label_1.configure(text='有効な数値を入力してください', fg='#ff6b6b')
            return
        cal_sphere(r)
        draw_shape()
        return

    # 円錐
    if shapes == '円錐':
        try:
            r = float(entry_v.get())
            h = float(entry_h.get())
        except Exception:
            Label_1.configure(text='有効な数値を入力してください', fg='#ff6b6b')
            return
        cal_cone(r, h)
        draw_shape()
        return

    # shapetype に含まれる2D/3D図形
    if shapes in shapetype:
        t = shapetype.index(shapes)
        try:
            # 三角形・長方形: v,b
            if t < 2:
                v = float(entry_v.get())
                b = float(entry_b.get())
                if v < 0 or b < 0:
                    raise ValueError
            # ひし形: 対角線2本
            elif t == 2:
                v = float(entry_v.get())
                b = float(entry_b.get())
                if v < 0 or b < 0:
                    raise ValueError
            # 直方体, 三角錐, 四角錐, 三角柱: v,b,h
            else:
                v = float(entry_v.get())
                b = float(entry_b.get())
                h = float(entry_h.get())
                if v < 0 or b < 0 or h < 0:
                    raise ValueError
        except Exception:
            Label_1.configure(text='有効な数値を入力してください', fg='#ff6b6b')
            return

        # 計算
        match shapes:
            case "三角形":
                display = v * b / 2
                show_label.configure(text=f'面積: {display:.3f} cm²', fg='black')
            case "長方形":
                display = v * b
                show_label.configure(text=f'面積: {display:.3f} cm²', fg='black')
            case "ひし形":
                display = v * b / 2
                show_label.configure(text=f'面積: {display:.3f} cm²', fg='black')
            case "直方体":
                display = v * b * h
                show_label.configure(text=f'体積: {display:.3f} cm³', fg='black')
            case "三角錐":
                display = v * b / 2 * h / 3
                show_label.configure(text=f'体積: {display:.3f} cm³', fg='black')
            case "四角錐":
                display = v * b * h / 3
                show_label.configure(text=f'体積: {display:.3f} cm³', fg='black')
            case "三角柱":
                display = v * b / 2 * h
                show_label.configure(text=f'体積: {display:.3f} cm³', fg='black')
            case _:
                show_label.configure(text='対応していない図形です', fg='#ff6b6b')

        draw_shape()
        return


def select_shape(s):
    global shapes
    shapes = s
    # 表示される入力欄を切り替え
    if s == '球':
        label_v.configure(text='半径')
        entry_v.delete(0, tk.END)
        entry_b.delete(0, tk.END)
        entry_h.delete(0, tk.END)
        entry_b.configure(state='disabled')
        entry_h.configure(state='disabled')
    elif s == '円錐':
        label_v.configure(text='半径')
        label_b.configure(text='(未使用)')
        entry_v.configure(state='normal')
        entry_b.configure(state='disabled')
        entry_h.configure(state='normal')
    elif s in shapetype:
        t = shapetype.index(s)
        if t < 2 or t == 2:
            label_v.configure(text='縦 / 対角線1')
            label_b.configure(text='横 / 対角線2')
            entry_v.configure(state='normal')
            entry_b.configure(state='normal')
            entry_h.configure(state='disabled')
        else:
            label_v.configure(text='縦')
            label_b.configure(text='横')
            label_h.configure(text='高さ')
            entry_v.configure(state='normal')
            entry_b.configure(state='normal')
            entry_h.configure(state='normal')
    else:
        label_v.configure(text='入力1')
        entry_v.configure(state='normal')
        entry_b.configure(state='disabled')
        entry_h.configure(state='disabled')

    # ボタンの色を更新（選択中は青、その他は白）
    for name, btn in shape_buttons.items():
        if name == s:
            btn.configure(bg='#007acc', fg='white')
        else:
            btn.configure(bg='white', fg='black')

    # 即時描画
    draw_shape()


def draw_shape():
    canvas.delete('all')
    s = shapes
    w = int(canvas['width'])
    h = int(canvas['height'])
    cx, cy = w // 2, h // 2

    def safe_float(entry, default=0.0):
        try:
            return float(entry.get())
        except Exception:
            return default

    # 初期の簡易プリチェックは無し。描画は下でPillowまたはフォールバックで行う。

    # 高品質描画が可能ならPillowで描画（アンチエイリアス、グラデ、影）
    if PIL_AVAILABLE:
        # supersample for smooth edges
        W, H = w * 2, h * 2
        img = Image.new('RGBA', (W, H), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)

        # 互換性のあるテキスト幅・高さ取得
        def measure_text(txt, font=None):
            try:
                # Pillow >= 8.0
                bbox = draw.textbbox((0, 0), txt, font=font)
                return (bbox[2] - bbox[0], bbox[3] - bbox[1])
            except Exception:
                try:
                    # 旧 API
                    return draw.textsize(txt, font=font)
                except Exception:
                    try:
                        return font.getsize(txt)
                    except Exception:
                        return (len(txt) * 8, 12)

        def to_box(cx, cy, d):
            return (int(cx - d/2), int(cy - d/2), int(cx + d/2), int(cy + d/2))

        # 共通色定義（全図形で使う）
        outline_col = (0, 128, 0, 255)
        shadow_col = (0, 0, 0, 140)

        # ソフトシャドウを別レイヤで描画してブラー合成するヘルパー
        def apply_soft_shadow(draw_fn, blur=12):
            nonlocal img, draw
            shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(shadow)
            # draw_fn draws filled shape(s) onto sd
            draw_fn(sd)
            if ImageFilter:
                shadow = shadow.filter(ImageFilter.GaussianBlur(radius=blur))
            try:
                img = Image.alpha_composite(img, shadow)
            except Exception:
                img.paste(shadow, (0, 0), shadow)
            draw = ImageDraw.Draw(img)

        # 線形グラデ（上→下）を矩形領域に適用する簡易ヘルパー
        def linear_gradient_rect(box, top_color, bottom_color, steps=24):
            x0, y0, x1, y1 = box
            h = max(1, y1 - y0)
            for i in range(steps):
                t0 = i / steps
                t1 = (i + 1) / steps
                yc0 = int(y0 + t0 * h)
                yc1 = int(y0 + t1 * h)
                r = int(top_color[0] * (1 - t0) + bottom_color[0] * t0)
                g = int(top_color[1] * (1 - t0) + bottom_color[1] * t0)
                b = int(top_color[2] * (1 - t0) + bottom_color[2] * t0)
                a = int(top_color[3] * (1 - t0) + bottom_color[3] * t0)
                draw.rectangle([x0, yc0, x1, yc1], fill=(r, g, b, a))

        # 同心楕円を使ったラジアルグラデ（外→内）
        def radial_gradient_ellipse(box, inner_color, outer_color, steps=24):
            x0, y0, x1, y1 = box
            cxr = (x0 + x1) / 2.0
            cyr = (y0 + y1) / 2.0
            rx = (x1 - x0) / 2.0
            ry = (y1 - y0) / 2.0
            for i in range(steps, 0, -1):
                t = i / steps
                r = int(inner_color[0] * t + outer_color[0] * (1 - t))
                g = int(inner_color[1] * t + outer_color[1] * (1 - t))
                b = int(inner_color[2] * t + outer_color[2] * (1 - t))
                a = int(inner_color[3] * t + outer_color[3] * (1 - t))
                bx = (int(cxr - rx * t), int(cyr - ry * t), int(cxr + rx * t), int(cyr + ry * t))
                draw.ellipse(bx, fill=(r, g, b, a))

        if s == '球':
            r = safe_float(entry_v, 0)
            # diameter in pixels (supersampled)
            d = int(min(2 * r * 40 if r>0 else min(w, h) - 40, min(W, H) - 40))
            bx = to_box(W//2, H//2, d)
            outline_col = (0,128,0,255)
            shadow_col = (0,0,0,120)
            # soft shadow (use separate blurred layer)
            sh_off = max(6, d//30)
            def _draw_sphere_shadow(sd):
                sd.ellipse((bx[0]+sh_off, bx[1]+sh_off, bx[2]+sh_off, bx[3]+sh_off), fill=shadow_col)
            apply_soft_shadow(_draw_sphere_shadow, blur=max(10, d//40))
            # main sphere gradient (inner lighter -> outer darker)
            inner = (170, 170, 170, 255)
            outer = (60, 60, 60, 255)
            radial_gradient_ellipse(bx, inner, outer, steps=28)
            # outline
            draw.ellipse(bx, outline=outline_col, width=6)
            # smooth highlight using translucent ellipse
            hi_w = int(d * 0.38)
            hi_box = (W//2 - hi_w//2, H//2 - int(d*0.28), W//2 + hi_w//2, H//2 + int(d*0.12))
            draw.ellipse(hi_box, fill=(255,255,255,100))
            # dashed equator (small arc segments)
            for ang in range(0, 360, 8):
                if (ang // 8) % 2 == 0:
                    draw.arc(bx, start=ang, end=ang+6, fill=(0,128,0,220), width=4)
            # annotate (center-right)
            txt = f'r={r}'
            try:
                font = ImageFont.truetype('arial.ttf', max(12, d//10)) if ImageFont else None
            except Exception:
                font = None
            tw, th = measure_text(txt, font)
            draw.text((W - tw - 12, H//2 - th//2), txt, fill=outline_col, font=font)

        elif s == '円錐':
            r = safe_float(entry_v, 0)
            hh = safe_float(entry_h, 0)
            base = int(min(2 * r * 30 if r>0 else w*0.6, w - 40)) * 2
            height = int(min(hh * 30 if hh>0 else h*0.6, h - 40)) * 2
            cx2, cy2 = W//2, H//2
            x0 = cx2 - base//2
            x1 = cx2 + base//2
            yb = cy2 + height//4
            yt = yb - height
            # shadow under cone
            draw.polygon([(x0+10, yb+8), (x1+10, yb+8), (cx2+10, yt+8)], fill=(0,0,0,100))
            # body
            draw.polygon([(x0, yb), (x1, yb), (cx2, yt)], fill=(100,100,100,255), outline=(0,128,0,255))
            # subtle rim highlight
            draw.line([(x0+6, yb-6), (cx2, yt+8), (x1-6, yb-6)], fill=(220,220,220,120), width=2)
            # base ellipse (dashed)
            be = to_box(cx2, yb+ base//20, base)
            for ang in range(0, 360, 8):
                if (ang // 8) % 2 == 0:
                    draw.arc(be, start=ang, end=ang+6, fill=(0,128,0,220), width=4)
            try:
                font = ImageFont.truetype('arial.ttf', max(12, base//12)) if ImageFont else None
            except Exception:
                font = None
            txt = f'r={r}\n h={hh}'
            tw, th = measure_text(txt, font)
            draw.text((W - tw - 12, yb - height//2 - th//2), txt, fill=outline_col, font=font)

        else:
            # other shapes: draw in monochrome with subtle shading
            if s == '長方形':
                v = safe_float(entry_v, 0)
                b = safe_float(entry_b, 0)
                width = int(min(b * 20 if b>0 else w*0.6, w - 40)) * 2
                height = int(min(v * 20 if v>0 else h*0.6, h - 40)) * 2
                x0 = W//2 - width//2
                y0 = H//2 - height//2
                x1 = x0 + width
                y1 = y0 + height
                # soft shadow via separate layer
                def _rect_shadow(sd):
                    sd.rectangle([x0+12, y0+12, x1+12, y1+12], fill=shadow_col)
                apply_soft_shadow(_rect_shadow, blur=14)
                # gradient fill (top lighter -> bottom darker)
                topc = (150,150,150,255)
                botc = (70,70,70,255)
                linear_gradient_rect((x0, y0, x1, y1), topc, botc, steps=48)
                # outline
                draw.rectangle([x0, y0, x1, y1], outline=outline_col, width=6)
                draw.text((W*0.5-30, H*0.5-8), f'縦={v}  横={b}', fill=outline_col)

            elif s == '三角形':
                v = safe_float(entry_v, 0)
                b = safe_float(entry_b, 0)
                base = int(min(b * 20 if b>0 else w*0.6, w - 40)) * 2
                height = int(min(v * 20 if v>0 else h*0.6, h - 40)) * 2
                x0 = W//2 - base//2
                x1 = W//2 + base//2
                yb = H//2 + height//4
                yt = yb - height
                pts = [(x0, yb), (x1, yb), (W//2, yt)]
                # soft shadow
                def _tri_shadow(sd):
                    sd.polygon([(x0+8,yb+8),(x1+8,yb+8),(W//2+8,yt+8)], fill=shadow_col)
                apply_soft_shadow(_tri_shadow, blur=10)
                # main fill (base darker)
                outer = (95,95,95,255)
                inner = (150,150,150,200)
                draw.polygon(pts, fill=outer, outline=outline_col)
                # inset lighter polygon for highlight
                cxp = sum(p[0] for p in pts) / 3.0
                cyp = sum(p[1] for p in pts) / 3.0
                inset_pts = [((px * 0.6 + cxp * 0.4), (py * 0.6 + cyp * 0.4)) for (px, py) in pts]
                draw.polygon(inset_pts, fill=inner)
                draw.text((W//2-30, H//2-8), f'縦={v}\n横={b}', fill=outline_col)

            elif s == 'ひし形':
                d1 = safe_float(entry_v, 0)
                d2 = safe_float(entry_b, 0)
                dx = int(min(d2 * 10 if d2>0 else w*0.4, w/2)) * 2
                dy = int(min(d1 * 10 if d1>0 else h*0.4, h/2)) * 2
                cx2, cy2 = W//2, H//2
                pts = [(cx2, cy2-dy), (cx2+dx, cy2), (cx2, cy2+dy), (cx2-dx, cy2)]
                # shadow (offset each point)
                shadow_pts = [(x+8, y+8) for (x, y) in pts]
                draw.polygon(shadow_pts, fill=(0,0,0,110))
                draw.polygon(pts, fill=(125,125,125,255), outline=(0,128,0,255))
                draw.text((cx2-30, cy2-8), f'd1={d1}\nd2={d2}', fill=outline_col)

            elif s == '直方体':
                v = safe_float(entry_v, 0)
                b = safe_float(entry_b, 0)
                hgt = safe_float(entry_h, 0)
                w0 = int(min(b*15 if b>0 else 180, 220)) * 2
                h0 = int(min(v*15 if v>0 else 120, 140)) * 2
                offset = 40
                x0 = W//2 - w0//2
                y0 = H//2 - h0//2
                x1 = x0 + w0
                y1 = y0 + h0
                draw.rectangle([x0,y0,x1,y1], fill=(100,110,120,255), outline=(0,128,0,255), width=5)
                draw.rectangle([x0+offset,y0-offset,x1+offset,y1-offset], fill=(120,130,140,255), outline=(0,128,0,255), width=4)
                draw.line([(x0,y0),(x0+offset,y0-offset)], fill=(0,128,0,255), width=4)
                draw.line([(x1,y0),(x1+offset,y0-offset)], fill=(0,128,0,255), width=4)
                draw.line([(x1,y1),(x1+offset,y1-offset)], fill=(0,128,0,255), width=4)
                draw.text((W//2-40, H//2-10), f'縦={v}\n横={b}\n高={hgt}', fill=outline_col)

            elif s == '三角錐':
                v = safe_float(entry_v, 0)
                b = safe_float(entry_b, 0)
                hgt = safe_float(entry_h, 0)
                base = int(min(b * 20 if b>0 else w*0.6, w - 40)) * 2
                height = int(min(hgt * 20 if hgt>0 else h*0.6, h - 40)) * 2
                x0 = W//2 - base//2
                x1 = W//2 + base//2
                yb = H//2 + height//4
                yt = yb - height
                draw.polygon([(x0,yb),(x1,yb),(W//2,yt)], fill=(100,90,80,255), outline=(0,128,0,255))
                draw.text((W//2-30, H//2-8), f'底辺={b}\n高={hgt}', fill=outline_col)

            elif s == '四角錐':
                v = safe_float(entry_v, 0)
                b = safe_float(entry_b, 0)
                hgt = safe_float(entry_h, 0)
                size = int(min(b*15 if b>0 else 160, 200)) * 2
                x0 = W//2 - size//2
                y0 = H//2 - size//2
                x1 = x0 + size
                y1 = y0 + size
                draw.polygon([(x0,y1),(x1,y1),(W//2,y0 - size//6)], fill=(110,100,120,255), outline=(0,128,0,255))
                draw.text((W//2-30, H//2-8), f'底辺={b}\n高={hgt}', fill=outline_col)

            elif s == '三角柱':
                v = safe_float(entry_v, 0)
                b = safe_float(entry_b, 0)
                hgt = safe_float(entry_h, 0)
                base = int(min(b * 20 if b>0 else w*0.4, w - 60)) * 2
                height = int(min(v * 20 if v>0 else h*0.4, h - 60)) * 2
                x0 = W//2 - base//2
                x1 = W//2 + base//2
                yb = H//2 + height//6
                yt = yb - height
                draw.polygon([(x0,yb),(x1,yb),(W//2,yt)], fill=(100,120,100,255), outline=(0,128,0,255))
                # extrude
                draw.polygon([(x0+60,yb-20),(x1+60,yb-20),(W//2+60,yt-20)], fill=(90,110,90,255), outline=(0,128,0,255))
                draw.line([(x0,yb),(x0+60,yb-20)], fill=(0,128,0,255), width=4)
                draw.line([(x1,yb),(x1+60,yb-20)], fill=(0,128,0,255), width=4)
                draw.text((W//2-20, H//2-10), f'縦={v}\n横={b}\n高={hgt}', fill=outline_col)

        # downsample and render
        img2 = img.resize((w, h), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img2)
        canvas.create_image(0, 0, anchor='nw', image=photo)
        canvas.image_ref = photo
        return

    # Pillowが無い場合はフォールバックでCanvasに描画（モノトーン＋緑の外線＋破線）
    if s == '球':
        r = safe_float(entry_v, 0)
        scale = 40 if r > 0 else 1
        d = min(2 * r * scale, min(w, h) - 20) if r > 0 else min(w, h) - 40
        x0, y0 = cx - d/2, cy - d/2
        x1, y1 = cx + d/2, cy + d/2
        # shadow (offset filled oval)
        sh = max(4, d*0.04)
        canvas.create_oval(x0+sh, y0+sh, x1+sh, y1+sh, outline='', fill='#00000040')
        # simple radial shading using concentric ovals
        steps = 6
        for i in range(steps):
            t = i / steps
            gray = int(90 + 50 * t)
            canvas.create_oval(x0 + i*2, y0 + i*2, x1 - i*2, y1 - i*2, outline='', fill=f'#{gray:02x}{gray:02x}{gray:02x}')
        # outer green outline
        canvas.create_oval(x0, y0, x1, y1, outline='#008000', width=4)
        # dashed equator
        canvas.create_oval(x0 + d*0.15, cy - d*0.08, x1 - d*0.15, cy + d*0.08, outline='#008000', dash=(8,4), width=3)
        canvas.create_text(cx + int(d*0.18), cy, text=f'r={r}', font=('Helvetica', 12, "bold"), fill='#008000')

    elif s == '円錐':
        r = safe_float(entry_v, 0)
        hh = safe_float(entry_h, 0)
        base = min(2 * r * 30 if r>0 else w*0.6, w - 40)
        height = min(hh * 30 if hh>0 else h*0.6, h - 40)
        x0 = cx - base/2
        x1 = cx + base/2
        yb = cy + height/4
        yt = yb - height
        # shadow
        canvas.create_polygon(x0+6, yb+6, x1+6, yb+6, cx+6, yt+6, outline='', fill='#00000040')
        # body
        canvas.create_polygon(x0, yb, x1, yb, cx, yt, outline='#008000', fill='#bfbfbf', width=3)
        # dashed base
        canvas.create_oval(x0 + base*0.05, yb - base*0.05, x1 - base*0.05, yb + base*0.05, outline='#008000', dash=(8,4), width=3)
        canvas.create_text(cx, yb - height/2, text=f'r={r}\n h={hh}', font=('Helvetica', 12, "bold"), fill='#008000')

    elif s == '三角形':
        v = safe_float(entry_v, 0)
        b = safe_float(entry_b, 0)
        base = min(b * 20 if b>0 else w*0.6, w - 40)
        height = min(v * 20 if v>0 else h*0.6, h - 40)
        x0 = cx - base/2
        x1 = cx + base/2
        yb = cy + height/4
        yt = yb - height
        canvas.create_polygon(x0, yb, x1, yb, cx, yt, outline='#008000', fill='#dfe8df')
        canvas.create_text(cx, cy, text=f'縦={v}\n横={b}', font=('Helvetica', 12), fill='#008000')

    elif s == '長方形':
        v = safe_float(entry_v, 0)
        b = safe_float(entry_b, 0)
        width = min(b * 20 if b>0 else w*0.6, w - 40)
        height = min(v * 20 if v>0 else h*0.6, h - 40)
        x0, y0 = cx - width/2, cy - height/2
        x1, y1 = cx + width/2, cy + height/2
        canvas.create_rectangle(x0, y0, x1, y1, outline='#008000', fill='#e0dfe6')
        canvas.create_text(cx, cy, text=f'縦={v}  横={b}', font=('Helvetica', 12), fill='#008000')

    elif s == 'ひし形':
        d1 = safe_float(entry_v, 0)
        d2 = safe_float(entry_b, 0)
        dx = min(d2 * 10 if d2>0 else w*0.4, w/2)
        dy = min(d1 * 10 if d1>0 else h*0.4, h/2)
        pts = [cx, cy-dy, cx+dx, cy, cx, cy+dy, cx-dx, cy]
        canvas.create_polygon(pts, outline='#008000', fill='#f0f0df')
        canvas.create_text(cx, cy, text=f'd1={d1}\nd2={d2}', font=('Helvetica', 12), fill='#008000')

    elif s == '直方体':
        v = safe_float(entry_v, 0)
        b = safe_float(entry_b, 0)
        hgt = safe_float(entry_h, 0)
        # simple 3D box
        w0, h0 = min(b*15 if b>0 else 180, 220), min(v*15 if v>0 else 120, 140)
        offset = 30
        x0, y0 = cx - w0/2, cy - h0/2
        x1, y1 = x0 + w0, y0 + h0
        canvas.create_rectangle(x0, y0, x1, y1, outline='#008000', fill='#dfeffb')
        canvas.create_rectangle(x0+offset, y0-offset, x1+offset, y1-offset, outline='#008000', fill='#dfeffb')
        canvas.create_line(x0, y0, x0+offset, y0-offset)
        canvas.create_line(x1, y0, x1+offset, y0-offset)
        canvas.create_line(x1, y1, x1+offset, y1-offset)
        canvas.create_text(cx, cy, text=f'縦={v}\n横={b}\n高={hgt}', font=('Helvetica', 12), fill='#008000')

    elif s == '三角錐':
        v = safe_float(entry_v, 0)
        b = safe_float(entry_b, 0)
        hgt = safe_float(entry_h, 0)
        base = min(b * 20 if b>0 else w*0.6, w - 40)
        height = min(hgt * 20 if hgt>0 else h*0.6, h - 40)
        x0 = cx - base/2
        x1 = cx + base/2
        yb = cy + height/4
        yt = yb - height
        canvas.create_polygon(x0, yb, x1, yb, cx, yt, outline='#008000', fill='#e6dcd0')
        canvas.create_text(cx, cy, text=f'底辺={b}\n高={hgt}', font=('Helvetica', 12), fill='#008000')

    elif s == '四角錐':
        v = safe_float(entry_v, 0)
        b = safe_float(entry_b, 0)
        hgt = safe_float(entry_h, 0)
        size = min(b*15 if b>0 else 160, 200)
        x0, y0 = cx - size/2, cy - size/2
        x1, y1 = cx + size/2, cy + size/2
        canvas.create_polygon(x0, y1, x1, y1, cx, y0- size/4, outline='#008000', fill='#efe6ff')
        canvas.create_text(cx, cy, text=f'底辺={b}\n高={hgt}', font=('Helvetica', 12), fill='#008000')

    elif s == '三角柱':
        v = safe_float(entry_v, 0)
        b = safe_float(entry_b, 0)
        hgt = safe_float(entry_h, 0)
        base = min(b * 20 if b>0 else w*0.4, w - 60)
        height = min(v * 20 if v>0 else h*0.4, h - 60)
        # triangle face
        x0 = cx - base/2
        x1 = cx + base/2
        yb = cy + height/6
        yt = yb - height
        canvas.create_polygon(x0, yb, x1, yb, cx, yt, outline='#008000', fill='#e8ffe8')
        # extrude
        canvas.create_polygon(x0+30, yb-10, x1+30, yb-10, cx+30, yt-10, outline='#008000', fill='#d9f2d9')
        canvas.create_line(x0, yb, x0+30, yb-10)
        canvas.create_line(x1, yb, x1+30, yb-10)
        canvas.create_text(cx+10, cy-10, text=f'縦={v}\n横={b}\n高={hgt}', font=('Helvetica', 12), fill='#008000')

    else:
        canvas.create_text(cx, cy, text='未選択または対応外', font=('Helvetica', 14))


# 描画

Label_1 = tk.Label(root, text='半径を入力',fg='#1f1f1f',bg='#ffffff',font=('IBM Plex Sans JP', 24, 'bold'))
Label_1.pack(pady=(12,6))

# 入力欄: v, b, h を用意
frame_inputs = tk.Frame(root, bg='#ffffff')
frame_inputs.pack(pady=6)

label_v = tk.Label(frame_inputs, text='半径 (r)', fg='#1f1f1f', bg='#ffffff', font=('IBM Plex Sans JP', 14))
label_v.grid(row=0, column=0, padx=6, pady=4)
entry_v = tk.Entry(frame_inputs, width=12, fg='#1f1f1f', bg='#ffffff', font=('IBM Plex Sans JP', 14))
entry_v.grid(row=0, column=1, padx=6, pady=4)

label_b = tk.Label(frame_inputs, text='(未使用)', fg='#1f1f1f', bg='#ffffff', font=('IBM Plex Sans JP', 14))
label_b.grid(row=1, column=0, padx=6, pady=4)
entry_b = tk.Entry(frame_inputs, width=12, fg='#1f1f1f', bg='#ffffff', font=('IBM Plex Sans JP', 14))
entry_b.grid(row=1, column=1, padx=6, pady=4)

label_h = tk.Label(frame_inputs, text='高さ (h)', fg='#1f1f1f', bg='#ffffff', font=('IBM Plex Sans JP', 14))
label_h.grid(row=2, column=0, padx=6, pady=4)
entry_h = tk.Entry(frame_inputs, width=12, fg='#1f1f1f', bg='#ffffff', font=('IBM Plex Sans JP', 14))
entry_h.grid(row=2, column=1, padx=6, pady=4)

# Enterキーで計算を実行
entry_v.bind('<Return>', lambda e: compute())
entry_b.bind('<Return>', lambda e: compute())
entry_h.bind('<Return>', lambda e: compute())

# 図形選択ボタン
frame_shapes = tk.Frame(root, bg='#ffffff')
frame_shapes.pack(pady=8)

# shapetype ボタン（フォントを正しく指定し、ボタン参照を保存）
for i, s in enumerate(shapetype, start=0):
    font_tuple = ('IBM Plex Sans JP', 12)
    b = tk.Button(frame_shapes, text=s, command=lambda s=s: select_shape(s), fg='black', bg='white', font=font_tuple)
    b.grid(row=i // 4, column=i % 4, padx=4, pady=4)
    shape_buttons[s] = b

# 描画キャンバス
canvas = tk.Canvas(root, width=480, height=240, bg='white', highlightthickness=1, highlightbackground='#cccccc')
canvas.pack(pady=6)

# 計算ボタン
compute_button = tk.Button(root, text='計算', command=compute, fg='white', bg='#28a745', font=('IBM Plex Sans JP', 16, 'bold'))
compute_button.pack(pady=8)

show_label = tk.Label(root, text='結果:',fg='#1f1f1f',bg='#ffffff',font=('IBM Plex Sans JP', 16,'bold'))
show_label.pack(pady=6)

# 初期状態の入力欄設定
entry_b.configure(state='disabled')
entry_h.configure(state='disabled')
select_shape(shapes)


# 計算はボタンから実行されます


root.mainloop()