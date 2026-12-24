import datetime
import os
from PIL import Image, ImageDraw, ImageFont

# --- 設定項目 ---
# あなたのGitHub Pagesの公開URL（末尾スラッシュなし）に書き換えてください
SITE_URL = "https://mineshi0719ja.github.io/rain-calendar"

# 基準日: 2026年12月26日(土) 0:00 JST
ANCHOR_DATE = datetime.date(2026, 12, 26)
ANCHOR_INDEX = 3       # 狩煉道サイクル4週目 (インデックス3: 上級道)
MUSOU_ANCHOR = 2       # 2026/12/26(土)からの無双素材ローテ番号 (1 または 2)

# 12週間サイクルの定義 (ラベル, 補足, バッジ背景色, 行背景色)
CYCLE = [
    ("通常道 (1/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("通常道 (2/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("通常道 (3/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("上級道 (Adv Road)", "特徴: 6武器種", "#f59e0b", "#2d2318"),
    ("通常道 (1/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("通常道 (2/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("通常道 (3/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("上級道 (Adv Road)", "特徴: 6武器種", "#f59e0b", "#2d2318"),
    ("通常道 (1/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("通常道 (2/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("通常道 (3/3週目)", "特徴: 3〜4種", "#3b82f6", "#1e293b"),
    ("極道 (EX Road)",    "特徴: 全武器種", "#ef4444", "#2e1a21"),
]

def get_current_saturday(jst_now):
    days_since_sat = (jst_now.weekday() - 5) % 7
    return jst_now.date() - datetime.timedelta(days=days_since_sat)

def load_font(size):
    font_paths = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def main():
    jst = datetime.timezone(datetime.timedelta(hours=9))
    now = datetime.datetime.now(jst)
    current_sat = get_current_saturday(now)

    # 8週間分のスケジュールを生成
    weeks = []
    for i in range(8):
        start_date = current_sat + datetime.timedelta(weeks=i)
        end_date = start_date + datetime.timedelta(days=6)
        diff_weeks = (start_date - ANCHOR_DATE).days // 7
        
        cycle_idx = (ANCHOR_INDEX + diff_weeks) % 12
        # 1と2を交互に計算
        musou_num = 1 if ((MUSOU_ANCHOR - 1 + diff_weeks) % 2 == 0) else 2
        
        weeks.append((start_date, end_date, CYCLE[cycle_idx], musou_num, i == 0))

    # 画像キャンバス作成 (1200x630)
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#0f172a")
    draw = ImageDraw.Draw(img)

    font_title = load_font(27)
    font_sub = load_font(18)
    font_row = load_font(21)
    font_small = load_font(17)

    # ヘッダー描画
    draw.text((40, 22), "MHF Rain 狩煉道 ＆ 無双素材ローテーション (直近8週間)", fill="#f8fafc", font=font_title)
    draw.text((880, 28), f"最終更新: {now.strftime('%Y/%m/%d')}", fill="#94a3b8", font=font_sub)

    # 各週の行を描画
    start_y = 75
    row_h = 62
    gap = 6

    for idx, (s_date, e_date, (label, note, badge_color, row_bg), musou_num, is_current) in enumerate(weeks):
        y1 = start_y + idx * (row_h + gap)
        y2 = y1 + row_h

        # 行の背景
        outline_color = "#38bdf8" if is_current else "#334155"
        outline_w = 3 if is_current else 1
        draw.rounded_rectangle([40, y1, W - 40, y2], radius=8, fill=row_bg, outline=outline_color, width=outline_w)

        # ステータスバッジ (今週 / 来週)
        if is_current:
            draw.rounded_rectangle([55, y1 + 14, 130, y2 - 14], radius=6, fill="#0284c7")
            draw.text((70, y1 + 18), "今週", fill="#ffffff", font=font_small)
        elif idx == 1:
            draw.rounded_rectangle([55, y1 + 14, 130, y2 - 14], radius=6, fill="#475569")
            draw.text((70, y1 + 18), "来週", fill="#e2e8f0", font=font_small)

        # 日付期間
        date_str = f"{s_date.strftime('%m/%d')}(土) 〜 {e_date.strftime('%m/%d')}(金)"
        draw.text((145, y1 + 17), date_str, fill="#f1f5f9", font=font_row)

        # 狩煉道ローテーション種別バッジ
        draw.rounded_rectangle([415, y1 + 11, 665, y2 - 11], radius=6, fill=badge_color)
        draw.text((435, y1 + 17), label, fill="#ffffff", font=font_row)

        # 狩煉道の補足テキスト
        draw.text((685, y1 + 19), note, fill="#cbd5e1", font=font_small)

        # 無双素材ローテバッジ (右端に配置)
        musou_bg = "#0d9488" if musou_num == 1 else "#8b5cf6"
        draw.rounded_rectangle([885, y1 + 11, 1140, y2 - 11], radius=6, fill=musou_bg)
        draw.text((925, y1 + 17), f"無双素材ローテ {musou_num}", fill="#ffffff", font=font_row)

    img.save("calendar.png")

    # index.html の生成（OGPタグ更新）
    cur_label, cur_note, _, _ = weeks[0][2]
    cur_musou = weeks[0][3]
    next_label = weeks[1][2][0]
    next_musou = weeks[1][3]
    ver = now.strftime("%Y%m%d%H")

    html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <title>MHF Rain 狩煉道 ＆ 無双素材ローテーション</title>
  <meta property="og:title" content="📅 MHF Rain 狩煉道 ＆ 無双素材ローテーション" />
  <meta property="og:description" content="【今週】{cur_label}（{cur_note}） / 無双素材:{cur_musou} ｜【来週】{next_label} / 無双素材:{next_musou}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{SITE_URL}/" />
  <meta property="og:image" content="{SITE_URL}/calendar.png?v={ver}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
</head>
<body style="background:#0f172a; color:#f8fafc; font-family:sans-serif; text-align:center; padding:20px;">
  <h2>MHF Rain 狩煉道 ＆ 無双素材ローテーション</h2>
  <img src="calendar.png?v={ver}" style="max-width:100%; border-radius:8px;" alt="ローテーションカレンダー">
</body>
</html>
"""
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

if __name__ == "__main__":
    main()

