"""画面仕様書・画面項目定義書"""
from common import *
from data import ITEMS, screens_of
from events import EVENTS

L = 2  # モック内の左余白（列）

ORDERS = [  # サンプルデータ（03_seed_data.sql を 2026/10/25 に実行した場合）
    (7, "ORD-20261025-00007", "2026/10/25", "C0004", "みなと物流株式会社", "受注", "228,800"),
    (6, "ORD-20261024-00006", "2026/10/24", "C0007", "株式会社山手デザイン", "受注", "143,836"),
    (5, "ORD-20261022-00005", "2026/10/22", "C0001", "株式会社青葉商事", "受注", "292,556"),
    (4, "ORD-20261018-00004", "2026/10/18", "C0005", "株式会社東海エンジニアリング", "キャンセル", "704,000"),
    (3, "ORD-20261013-00003", "2026/10/13", "C0002", "北斗システム株式会社", "出荷済", "376,420"),
    (2, "ORD-20260930-00002", "2026/09/30", "C0003", "有限会社さくら文具", "出荷済", "73,040"),
    (1, "ORD-20260915-00001", "2026/09/15", "C0001", "株式会社青葉商事", "出荷済", "856,790"),
]


def draw_common(ws, top):
    m = Mock(ws, top, 16)
    m.navbar(); m.callout(1, 1, 1); m.callout(1, 12, 2); m.callout(1, 16, 3); m.callout(1, 23, 4)
    m.alert(3, L, 56, "顧客「株式会社青葉商事」を更新しました。"); m.callout(3, 59, 5)
    m.alert(4, L, 56, "他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。", ok=False); m.callout(4, 59, 6)
    R, C = m._rc(6, L)
    put(ws, R, C, C + 55, "（各画面の内容）", r2=R + 6, align="center", color="808080", fill=PatternFill("solid", fgColor="FAFAFA"))
    m.footer(); m.callout(14, 59, 7)
    return 16


def draw_top(ws, top):
    m = Mock(ws, top, 23)
    m.navbar(); m.title(3, L, "トップ")
    cards = [("当月の受注件数", "4 件", None), ("当月の受注金額（税込）", "1,041,612 円", None),
             ("未出荷の受注", "3 件", "一覧を見る"), ("マスタ登録数", "顧客 12 件", "商品 10 件")]
    for i, (lab, val, sub) in enumerate(cards):
        c = L + i * 14
        m.card(5, c, 13, 4)
        m.label(5, c + 1, 11, lab, size=8, color="6C757D")
        m.label(6, c + 1, 11, val, size=12 if i < 3 else 9)
        if sub and i == 2:
            m.link(7, c + 1, 5, sub)
        elif sub:
            m.label(7, c + 1, 11, sub)
    m.callout(4, L + 1, 1); m.callout(4, L + 15, 2); m.callout(4, L + 29, 3); m.callout(7, L + 34, 4)
    m.callout(5, L + 55, 5); m.callout(7, L + 55, 6)
    m.label(10, L, 10, "最近の受注", bold=True, size=10); m.callout(10, L + 11, 8)
    m.button(10, L + 46, 10, "受注を登録する"); m.callout(10, L + 45, 7)
    cols = [("受注番号", 13, "left"), ("受注日", 9, "left"), ("顧客名", 19, "left"), ("ステータス", 6, "center"), ("合計金額", 9, "right")]
    x = L
    for i, (_, w, _) in enumerate(cols):
        m.callout(11, x, 9 + i); x += w
    m.grid(12, L, cols, [[("link", o[1]), o[2], o[4], ("badge", o[5]), o[6]] for o in ORDERS[:5]])
    m.footer()
    return 23


def search_card(m, r, h):
    m.card(r, L, 56, h)


def draw_order_list(ws, top):
    m = Mock(ws, top, 28)
    m.navbar(); m.title(3, L, "受注一覧"); m.button(3, L + 49, 7, "新規登録"); m.callout(3, L + 48, 1)
    search_card(m, 5, 5)
    m.label(5, L + 1, 12, "受注番号"); m.label(5, L + 15, 20, "顧客"); m.label(5, L + 39, 14, "ステータス")
    m.input(6, L + 1, 13, "部分一致"); m.select(6, L + 15, 23, "（すべて）"); m.select(6, L + 39, 16, "（すべて）")
    m.callout(5, L + 9, 2); m.callout(5, L + 19, 3); m.callout(5, L + 45, 4)
    m.label(7, L + 1, 12, "受注日（開始）"); m.label(7, L + 15, 12, "受注日（終了）")
    m.input(8, L + 1, 13, "yyyy/mm/dd"); m.input(8, L + 15, 13, "yyyy/mm/dd")
    m.callout(7, L + 10, 5); m.callout(7, L + 24, 6)
    m.button(8, L + 29, 5, "検索"); m.button(8, L + 35, 5, "クリア", "secondary")
    m.callout(7, L + 31, 7); m.callout(7, L + 37, 8)
    m.pager(11, L, "全 7 件中 1 ～ 7 件を表示", pages=False)
    m.callout(11, L + 17, 9)
    R, C = m._rc(11, L + 36)
    for t, w in [("前へ", 3), ("1", 2), ("次へ", 3)]:
        put(ws, R, C, C + w - 1, t, align="center", size=8, fill=Mock.BLUE if t == "1" else None,
            color="FFFFFF" if t == "1" else "0D6EFD"); C += w
    m.callout(11, L + 35, 10)
    m.label(12, L + 45, 11, "※2 ページ以上のとき表示", size=7, color="808080")
    cols = [("受注番号", 12, "left"), ("受注日", 8, "left"), ("顧客", 17, "left"), ("ステータス", 6, "center"),
            ("合計金額（税込）", 8, "right"), ("", 5, "center")]
    x = L
    for i, (_, w, _) in enumerate(cols):
        m.callout(13, x, 12 + i); x += w
    m.callout(14, L + 57, 11)
    m.grid(14, L, cols, [[("link", o[1]), o[2], f"{o[3]} {o[4]}", ("badge", o[5]), o[6],
                          ("btn", "変更") if o[5] == "受注" else ""] for o in ORDERS])
    m.footer()
    return 28


def draw_order_detail(ws, top):
    m = Mock(ws, top, 27)
    m.navbar(); m.title(3, L, "受注詳細")
    m.button(3, L + 26, 4, "変更"); m.button(3, L + 31, 8, "出荷済にする", "success")
    m.button(3, L + 40, 7, "キャンセル", "danger"); m.button(3, L + 48, 8, "一覧へ戻る", "secondary")
    m.callout(2, L + 27, 1); m.callout(2, L + 34, 2); m.callout(2, L + 43, 3); m.callout(2, L + 51, 4)
    dl = [(5, "受注番号", "ORD-20261022-00005", "ステータス", ("badge", "受注")),
          (6, "受注日", "2026/10/22", "顧客", "C0001 株式会社青葉商事"),
          (7, "備考", "月末納品希望", None, None),
          (8, "登録日時", "2026/10/22 09:00", "更新日時", "2026/10/22 09:00")]
    for r, k1, v1, k2, v2 in dl:
        m.label(r, L, 9, k1, bold=True); m.label(r, L + 9, 18 if k2 else 40, v1)
        if k2:
            m.label(r, L + 28, 9, k2, bold=True)
            if isinstance(v2, tuple):
                m.badge(r, L + 37, 4, v2[1])
            else:
                m.label(r, L + 37, 19, v2)
    for n, (r, c) in enumerate([(5, 8), (5, 36), (6, 8), (6, 36), (7, 8), (8, 8), (8, 36)], start=5):
        m.callout(r, L + c, n)
    m.label(10, L, 6, "明細", bold=True, size=10); m.callout(10, L + 5, 12)
    cols = [("No.", 4, "center"), ("商品コード", 9, "left"), ("商品名", 19, "left"), ("単価", 8, "right"), ("数量", 6, "right"), ("金額", 10, "right")]
    x = L
    for i, (_, w, _) in enumerate(cols):
        m.callout(11, x, 13 + i); x += w
    m.grid(12, L, cols, [["1", "P0001", "ノートPC 14型", "128,000", "2", "256,000"],
                         ["2", "P0006", "USB-Cハブ", "4,980", "2", "9,960"]],
           foot=[("小計", "265,960"), ("消費税（10%）", "26,596"), ("合計金額", "292,556")])
    m.callout(15, L + 57, 19); m.callout(16, L + 57, 20); m.callout(17, L + 57, 21)
    m.label(19, L, 56, "※ ①②③ はステータスが「受注」のときのみ表示。②③のフォームは hidden で version ㉒ を送信する。", size=8, color="808080")
    m.footer()
    return 27


def draw_order_edit(ws, top):
    m = Mock(ws, top, 30)
    m.navbar(); m.title(3, L, "受注変更")
    m.alert(4, L, 56, "顧客を選択してください。", ok=False); m.callout(4, L + 57, 1)
    m.label(6, L, 12, "受注番号"); m.label(6, L + 14, 12, "受注日"); m.label(6, L + 28, 20, "顧客")
    m.input(7, L, 13, "ORD-20261022-00005"); m.input(7, L + 14, 13, "2026/10/22"); m.select(7, L + 28, 28, "C0001 株式会社青葉商事")
    m.callout(6, L + 6, 2); m.callout(6, L + 19, 3); m.callout(6, L + 31, 4)
    m.label(8, L, 12, "備考"); m.textarea(9, L, 56, 2, "月末納品希望"); m.callout(8, L + 4, 5)
    m.label(11, L, 50, "（hidden）受注ID ⑥ ／ 受注番号 ⑦ ／ バージョン ⑧", size=8, color="808080")
    m.label(12, L, 6, "明細", bold=True, size=10); m.callout(12, L + 4, 10)
    m.button(12, L + 49, 7, "行を追加", "outline"); m.callout(12, L + 48, 9)
    cols = [("No.", 4, "center"), ("商品", 25, "left"), ("単価", 9, "right"), ("数量", 6, "right"), ("金額", 8, "right"), ("", 4, "center")]
    x = L
    for i, (_, w, _) in enumerate(cols):
        m.callout(13, x, 11 + i); x += w
    m.grid(14, L, cols, [["1", ("input", "P0001 ノートPC 14型　　　　　　▼"), ("input", "128000"), ("input", "2"), "256,000", ("btn", "削除", "danger")],
                         ["2", ("input", "P0006 USB-Cハブ　　　　　　　　▼"), ("input", "4980"), ("input", "2"), "9,960", ("btn", "削除", "danger")],
                         ["3", ("input", "（選択してください）　　　　　▼"), ("input", "0"), ("input", "1"), "", ("btn", "削除", "danger")]],
           foot=[("小計", "265,960"), ("消費税（10%）", "26,596"), ("合計金額", "292,556")], foot_col=4)
    m.callout(18, L + 57, 17); m.callout(19, L + 57, 18); m.callout(20, L + 57, 19)
    m.button(22, L, 5, "更新"); m.button(22, L + 6, 8, "詳細へ戻る", "secondary")
    m.callout(22, L + 5, 20); m.callout(22, L + 14, 21)
    m.label(24, L, 56, "※ 図は変更時。登録時はタイトル「受注登録」、② を表示しない、ボタンは「登録」「一覧へ戻る」。", size=8, color="808080")
    m.footer()
    return 30


def draw_master_list(ws, top, kind):
    m = Mock(ws, top, 26)
    m.navbar()
    if kind == "customer":
        m.title(3, L, "顧客マスタ")
        search_card(m, 5, 3)
        m.label(5, L + 1, 12, "顧客コード"); m.label(5, L + 15, 20, "顧客名・カナ")
        m.input(6, L + 1, 13, "前方一致"); m.input(6, L + 15, 22, "部分一致")
        m.button(6, L + 39, 5, "検索"); m.button(6, L + 45, 5, "クリア", "secondary")
        for n, c in [(2, 7), (3, 22), (4, 41), (5, 47)]:
            m.callout(5, L + c, n)
        base = 6
        cols = [("顧客コード", 7, "left"), ("顧客名", 16, "left"), ("住所", 15, "left"), ("電話番号", 7, "left"), ("更新日時", 7, "left"), ("", 4, "center")]
        rows = [["C0001", "株式会社青葉商事", "東京都千代田区丸の内1-1-1", "03-1111-2222", "2026/10/25 10:00", ("btn", "編集")],
                ["", "アオバショウジ", "", "", "", ("btn", "削除", "danger")],
                ["C0002", "北斗システム株式会社", "北海道札幌市中央区北一条西2-2", "011-222-3333", "2026/10/25 10:00", ("btn", "編集")],
                ["", "ホクトシステム", "", "", "", ("btn", "削除", "danger")],
                ["C0003", "有限会社さくら文具", "大阪府大阪市北区梅田3-3-3", "06-3333-4444", "2026/10/25 10:00", ("btn", "編集")],
                ["", "サクラブング", "", "", "", ("btn", "削除", "danger")]]
        heads = [9, 10, 12, 13, 14, 15]
        total = "全 12 件中 1 ～ 10 件を表示"
    else:
        m.title(3, L, "商品マスタ")
        search_card(m, 5, 3)
        m.label(5, L + 1, 9, "商品コード"); m.label(5, L + 11, 18, "商品名"); m.label(5, L + 31, 12, "カテゴリ")
        m.input(6, L + 1, 9, "前方一致"); m.input(6, L + 11, 19, "部分一致"); m.select(6, L + 31, 13, "（すべて）")
        m.button(6, L + 45, 5, "検索"); m.button(6, L + 51, 5, "クリア", "secondary")
        for n, c in [(2, 6), (3, 15), (4, 35), (5, 47), (6, 53)]:
            m.callout(5, L + c, n)
        base = 7
        cols = [("商品コード", 7, "left"), ("商品名", 17, "left"), ("カテゴリ", 9, "left"), ("単価", 7, "right"), ("更新日時", 9, "left"), ("", 7, "center")]
        rows = [["P0001", "ノートPC 14型", "パソコン", "128,000", "2026/10/25 10:00", ("btn", "編集　削除")],
                ["P0002", "デスクトップPC", "パソコン", "98,000", "2026/10/25 10:00", ("btn", "編集　削除")],
                ["P0003", "24型液晶モニター", "周辺機器", "24,800", "2026/10/25 10:00", ("btn", "編集　削除")],
                ["P0004", "ワイヤレスマウス", "周辺機器", "2,980", "2026/10/25 10:00", ("btn", "編集　削除")],
                ["P0005", "メカニカルキーボード", "周辺機器", "12,800", "2026/10/25 10:00", ("btn", "編集　削除")]]
        heads = [10, 11, 12, 13, 14, 15]
        total = "全 10 件中 1 ～ 10 件を表示"
    m.button(3, L + 49, 7, "新規登録"); m.callout(3, L + 48, 1)
    m.pager(9, L, total)
    m.callout(9, L + 17, base); m.callout(9, L + 35, base + 1)
    x = L
    for n, (_, w, _) in zip(heads, cols):
        m.callout(11, x, n); x += w
    m.callout(12, L + 57, base + 2)
    if kind == "customer":
        m.callout(14, L - 1, 11); m.callout(14, L + 57, 16)
    else:
        m.callout(11, L + 54, 16)
    m.grid(12, L, cols, rows)
    m.footer()
    return 26


def draw_master_edit(ws, top, kind):
    m = Mock(ws, top, 21)
    m.navbar()
    if kind == "customer":
        m.title(3, L, "顧客編集")
        m.alert(4, L, 56, "顧客コード「C0002」は既に使用されています。", ok=False); m.callout(4, L + 57, 1)
        f = [(6, 0, 13, "顧客コード", "C0001", 2), (8, 0, 28, "顧客名", "株式会社青葉商事", 3), (8, 28, 28, "顧客名カナ", "アオバショウジ", 4),
             (10, 0, 13, "郵便番号", "100-0005", 5), (10, 14, 42, "住所", "東京都千代田区丸の内1-1-1", 6),
             (12, 0, 18, "電話番号", "03-1111-2222", 7), (12, 19, 37, "メールアドレス", "info@aoba.example.jp", 8)]
        hid, btn_r, nums = "（hidden）顧客ID ⑨ ／ バージョン ⑩", 16, (11, 12)
    else:
        m.title(3, L, "商品編集")
        m.alert(4, L, 56, "商品コード「P0002」は既に使用されています。", ok=False); m.callout(4, L + 57, 1)
        f = [(6, 0, 13, "商品コード", "P0001", 2), (6, 14, 42, "商品名", "ノートPC 14型", 3),
             (8, 0, 27, "カテゴリ", "パソコン", 4), (8, 28, 12, "単価", "128000", 5)]
        hid, btn_r, nums = "（hidden）商品ID ⑥ ／ バージョン ⑦", 12, (8, 9)
    for r, c, w, lab, val, n in f:
        m.label(r, L + c, w, lab); m.callout(r, L + c + min(w - 1, len(lab) + 4), n)
        if lab == "単価":
            m.input(r + 1, L + c, w - 2, val, align="right"); m.label(r + 1, L + c + w - 2, 2, "円", align="center")
        else:
            m.input(r + 1, L + c, w - 1, val)
    m.label(btn_r - 2, L, 40, hid, size=8, color="808080")
    m.button(btn_r, L, 5, "更新"); m.button(btn_r, L + 6, 8, "一覧へ戻る", "secondary")
    m.callout(btn_r, L + 5, nums[0]); m.callout(btn_r, L + 14, nums[1])
    m.label(btn_r + 2, L, 56, "※ 図は編集時。登録時はタイトル「〇〇登録」、ボタンは「登録」。項目の入力エラーは各項目の下に赤字で表示する。", size=8, color="808080")
    m.footer()
    return 21


DRAW = {
    "SCR-00": draw_common, "SCR-01": draw_top, "SCR-11": draw_order_list, "SCR-12": draw_order_detail,
    "SCR-13": draw_order_edit,
    "SCR-21": lambda ws, t: draw_master_list(ws, t, "customer"), "SCR-22": lambda ws, t: draw_master_edit(ws, t, "customer"),
    "SCR-31": lambda ws, t: draw_master_list(ws, t, "product"), "SCR-32": lambda ws, t: draw_master_edit(ws, t, "product"),
}

NOTES = {
    "SCR-00": ["メッセージは、更新系の処理（POST）の後にリダイレクトした先の画面で 1 回だけ表示する（TempData）。",
               "削除・出荷済・キャンセルのボタンは、送信前に確認ダイアログ（confirm）を表示する。フォームの data-confirm 属性に文言を書き、site.js が表示する。",
               "日付は yyyy/MM/dd、日時は yyyy/MM/dd HH:mm、金額・件数は 3 桁区切りで表示する。",
               "画面幅が狭いとき（576px 未満）はメニューを折りたたみ、ハンバーガーボタンで開閉する（Bootstrap 標準）。"],
    "SCR-01": ["集計の「当月」はサーバーの日付で判定する。", "キャンセルの受注は当月実績に含めない。未出荷件数は期間に関係なくステータス＝受注の件数。"],
    "SCR-11": ["検索条件は GET のクエリ文字列で送る。ページャのボタンも検索フォームの中にあり、条件ごと送信する。",
               "削除済みの顧客の受注も表示する。顧客のプルダウンには削除済みの顧客を出さない。"],
    "SCR-12": ["ステータスが受注以外（出荷済・キャンセル）の受注は参照のみ。"],
    "SCR-13": ["明細の行操作と金額計算は order-edit.js（JavaScript）で行う。画面の金額は表示用で、保存する金額はサーバーで計算し直す。",
               "クライアント側の入力チェック（jQuery Validation）は使わない。入力チェックはサーバー側で行い、エラーはエラーサマリにまとめて表示する。",
               "商品を選んでいない明細行は、登録時に無視する。"],
    "SCR-21": ["削除は論理削除。削除済みの顧客は一覧に表示しない。"],
    "SCR-22": ["入力チェックはクライアント側（jQuery Validation）とサーバー側の両方で行う。", "編集時も顧客コードを変更できる（重複チェックあり）。"],
    "SCR-31": ["カテゴリのプルダウンは、削除されていない商品に登録されているカテゴリの重複なし一覧（昇順）。"],
    "SCR-32": ["入力チェックはクライアント側（jQuery Validation）とサーバー側の両方で行う。", "単価は受注明細の単価の初期値として使う。変更しても既存の受注明細の単価は変わらない。"],
}


def screen_list_sheet(wb, doc, screens):
    ws = grid_sheet(wb, "画面一覧")
    r = header_block(ws, doc, "画面一覧")
    r = section(ws, r, "画面一覧")
    table(ws, r, [("No", 2), ("画面ID", 4), ("画面名", 8), ("URL", 11), ("概要", 19), ("Controller.Action", 10), ("View", 10)],
          [[str(i + 1), *s] for i, s in enumerate(screens)], center_cols=(0, 1))


def transition_table(ws, r, sids):
    r = section(ws, r, "画面遷移一覧")
    rows = []
    for sid in sids:
        for e in EVENTS[sid]:
            if e["dest"] not in ("自画面", "―"):
                rows.append([sid, e["name"], e["trigger"], e["req"], e["dest"]])
    table(ws, r, [("遷移元", 5), ("イベント", 9), ("契機", 20), ("リクエスト", 14), ("遷移先", 16)],
          rows, center_cols=(0,))


def transition_sheet(wb, doc):
    """全画面の遷移図（共通設計書）"""
    ws = grid_sheet(wb, "画面遷移図")
    r = header_block(ws, doc, "画面遷移図")
    r = section(ws, r, "画面遷移図")
    r += 1
    box = PatternFill("solid", fgColor="FFF2CC")

    def b(rr, c, t):
        put(ws, rr, c, c + 9, t, r2=rr + 1, align="center", fill=box, bold=True)

    def arrow(rr, c1, c2, t):
        put(ws, rr, c1, c2, t, border=False, align="center", size=8, color="404040")

    base = r
    b(base, 2, "SCR-01\nトップ")
    arrow(base, 12, 17, "メニュー／一覧を見る →")
    b(base, 18, "SCR-11\n受注一覧")
    arrow(base, 28, 33, "受注番号 →")
    b(base, 34, "SCR-12\n受注詳細")
    arrow(base, 44, 49, "変更 ⇄ 更新成功")
    b(base, 50, "SCR-13\n受注登録・変更")
    arrow(base + 2, 18, 59, "SCR-11「新規登録」・SCR-01「受注を登録する」→ SCR-13（登録） ／ 登録成功 → SCR-12")
    arrow(base + 3, 34, 44, "出荷済・キャンセル → 自画面")
    b(base + 5, 18, "SCR-21\n顧客一覧")
    arrow(base + 5, 28, 33, "新規登録・編集 →\n← 登録・更新成功")
    ws.row_dimensions[base + 5].height = 26
    b(base + 5, 34, "SCR-22\n顧客登録・編集")
    b(base + 8, 18, "SCR-31\n商品一覧")
    arrow(base + 8, 28, 33, "新規登録・編集 →\n← 登録・更新成功")
    ws.row_dimensions[base + 8].height = 26
    b(base + 8, 34, "SCR-32\n商品登録・編集")
    arrow(base + 6, 2, 16, "メニュー（全画面から） →")
    arrow(base + 9, 2, 16, "メニュー（全画面から） →")
    r = base + 12
    transition_table(ws, r, list(EVENTS))


def common_spec_sheet(wb, doc):
    ws = grid_sheet(wb, "共通仕様")
    r = header_block(ws, doc, "共通仕様")
    r = section(ws, r, "共通仕様")
    spec = [
        ("画面方式", "サーバーで HTML を生成する方式（ASP.NET Core MVC + Razor）。画面の部品は Bootstrap 5。"),
        ("対応ブラウザ", "Microsoft Edge／Google Chrome の最新版（JavaScript 有効）。"),
        ("文字コード", "UTF-8"),
        ("認証", "なし（ログイン画面・権限による表示制御は無い）。"),
        ("画面遷移", "参照系は GET、更新系は POST。POST が成功したら一覧または詳細へリダイレクトする（PRG パターン）。ブラウザの再読込で二重登録しない。"),
        ("入力エラー時", "入力画面を再表示し、入力内容を残す。"),
        ("排他制御", "楽観的排他制御。画面表示時のバージョンを hidden で持ち、更新時に一致しなければ MSG-90 を表示する。"),
        ("一覧", "1 ページ 10 件。検索条件は GET のクエリ文字列で送る。ページャは全ページ番号を表示する。"),
        ("CSRF 対策", "POST のフォームには偽造防止トークンを入れ、サーバー側で検証する（ValidateAntiForgeryToken）。"),
        ("存在しないデータ", "URL の ID に該当するデータが無いときは HTTP 404 を返す。"),
        ("表示形式", "日付 yyyy/MM/dd、日時 yyyy/MM/dd HH:mm、金額・件数 #,0（3 桁区切り）。金額は右寄せ。"),
        ("ステータス表示", "受注＝青、出荷済＝緑、キャンセル＝灰 のバッジで表示する。"),
    ]
    table(ws, r, [("項目", 10), ("内容", 54)], spec)


def screen_sheet(wb, doc, s, item_ref="「画面項目定義書」の項目 No."):
    sid, name = s[0], s[1]
    ws = grid_sheet(wb, sid)
    r = header_block(ws, doc, f"{sid} {name}")
    r = section(ws, r, "画面概要")
    r = table(ws, r, [("画面ID", 6), ("画面名", 10), ("URL", 14), ("概要", 34)], [[sid, name, s[2], s[3]]])
    r += 1
    r = section(ws, r, "画面レイアウト")
    r = note(ws, r, f"※ 丸数字は{item_ref}に対応する。データはサンプルデータの例。", color="C00000", size=8)
    r += DRAW[sid](ws, r) + 1
    if sid in EVENTS:
        r = section(ws, r, "イベント一覧")
        r = table(ws, r, [("No", 2), ("イベント", 8), ("契機", 16), ("リクエスト", 12), ("処理概要", 14), ("遷移先", 12)],
                  [[str(i + 1), e["name"], e["trigger"], e["req"], e["summary"], e["dest"]] for i, e in enumerate(EVENTS[sid])],
                  center_cols=(0,))
        r += 1
    r = section(ws, r, "画面固有の仕様")
    for i, t in enumerate(NOTES.get(sid, [])):
        r = note(ws, r, f"{i + 1}. {t}", 2, NCOL)


def screen_spec(path, f):
    doc = f"画面仕様書（{f['name']}）"
    screens = screens_of(f)
    wb = new_book()
    cover(wb, doc, f"受注管理システムの{f['name']}機能の各画面について、レイアウト・画面遷移・イベントを定義する。",
          ["対象：ASP.NET Core 版（基準版）。他の言語版も同じ画面・同じ動作で作っている（項目名の書式などの差異は docs/design.md 9 章）。",
           "全画面の一覧・画面遷移図・共通仕様・共通レイアウトは「共通設計書」を参照。",
           "画面項目の詳細は「画面項目定義書」、処理の詳細は「処理仕様書」、入力チェックは「チェックマトリクス仕様書」を参照。"],
          version=SPLIT_VERSION)
    history(wb, doc, [SPLIT_REVISION])
    toc(wb, doc, [("画面一覧", "画面 ID・URL・概要"), ("画面遷移一覧", "本機能の画面からの遷移と契機")]
        + [(s[0], f"{s[1]}：レイアウト・イベント") for s in screens])
    screen_list_sheet(wb, doc, screens)
    ws = grid_sheet(wb, "画面遷移一覧")
    r = header_block(ws, doc, "画面遷移一覧")
    transition_table(ws, r, f["screens"])
    for s in screens:
        screen_sheet(wb, doc, s)
    finish(wb, path)


ITEM_COLS = [("No", 2), ("項目名", 7), ("物理名", 8), ("種別", 4), ("I/O", 3), ("型", 2), ("桁", 2), ("必須", 2),
             ("初期値", 5), ("表示形式・編集", 7), ("編集元・設定先", 9), ("備考", 13)]


def item_sheet(wb, doc, s, title=None):
    ws = grid_sheet(wb, title or s[0])
    r = header_block(ws, doc, f"{s[0]} {s[1]}")
    r = section(ws, r, f"{s[0]} {s[1]}　画面項目定義")
    rows = [[circled(it[0]), *it[1:]] for it in ITEMS[s[0]]]
    table(ws, r, ITEM_COLS, rows, center_cols=(0, 3, 4, 5, 6, 7))


def item_spec(path, f):
    doc = f"画面項目定義書（{f['name']}）"
    screens = screens_of(f)
    wb = new_book()
    cover(wb, doc, f"受注管理システムの{f['name']}機能の各画面の項目（入力・出力・ボタン）について、型・桁・初期値・表示形式・編集元を定義する。",
          ["対象：ASP.NET Core 版（基準版）。物理名は HTML の name 属性（モデルのプロパティ名）。",
           "項目 No. は「画面仕様書」の画面レイアウトの丸数字に対応する。入力チェックの詳細は「チェックマトリクス仕様書」を参照。",
           "共通レイアウト（SCR-00）の項目は「共通設計書」を参照。"],
          version=SPLIT_VERSION)
    history(wb, doc, [SPLIT_REVISION])
    toc(wb, doc, [("凡例", "列の意味と区分値")] + [(s[0], s[1]) for s in screens])
    ws = grid_sheet(wb, "凡例")
    r = header_block(ws, doc, "凡例")
    r = section(ws, r, "凡例")
    table(ws, r, [("列", 10), ("説明", 54)], [
        ("No", "画面仕様書のレイアウトの丸数字。先頭が全角空白の項目は、直前の一覧の列。"),
        ("物理名", "HTML の name 属性（＝ ASP.NET Core のモデルバインド先プロパティ）。「―」は送信しない項目。"),
        ("種別", "テキスト／テキストエリア／数値／日付／プルダウン／hidden／ボタン／リンク／ラベル／バッジ／一覧／ボタン群"),
        ("I/O", "入力＝利用者が入力しサーバーへ送る、出力＝表示のみ、入出力＝表示した値をそのまま送り返す（hidden 等）"),
        ("型", "文字／数値／日付／日時"),
        ("桁", "最大文字数（文字）または最大桁数（数値）。"),
        ("必須", "○＝必須入力。"),
        ("編集元・設定先", "出力項目は表示する値の取得元、入力項目は保存先（テーブル.列）。"),
    ])
    for s in screens:
        item_sheet(wb, doc, s)
    finish(wb, path)
