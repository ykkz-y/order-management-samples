"""処理仕様書・チェックマトリクス仕様書・帳票仕様書・オブジェクト仕様書"""
import re

from common import *
from data import COMMON, FEATURES, MESSAGES, SCREENS, screens_of
from events import EVENTS
from sqldef import SQL_META, feature_of_sql, sql_ids

TABLE_ORDER = ["M_Customer", "M_Product", "T_Order", "T_OrderDetail", "Seq_OrderNo"]


def crud_of(ids):
    agg = {}
    for i in ids:
        for t, c in SQL_META[i][3].items():
            agg.setdefault(t, set()).add(c)
    return {t: "".join(x for x in "CRUD" if x in cs) for t, cs in agg.items()}


def message_sheet(wb, doc):
    ws = grid_sheet(wb, "メッセージ一覧")
    r = header_block(ws, doc, "メッセージ一覧")
    r = section(ws, r, "メッセージ一覧")
    table(ws, r, [("メッセージID", 5), ("種別", 3), ("メッセージ", 24), ("表示位置", 14), ("出力契機", 18)],
          [list(m) for m in MESSAGES], center_cols=(0, 1))


# ---------------------------------------------------------------- 処理仕様書

COMMON_PROCESS = [
    ("トランザクション", "受注の登録・変更（ヘッダ＋明細）は 1 トランザクションで行う。Service の InTransactionAsync で ISqlMapper.BeginTransaction／CommitTransaction／RollbackTransaction を呼ぶ。例外が発生したらロールバックして例外を再送出する。\nマスタの登録・更新・削除、受注のステータス更新は SQL 1 本のため、明示的なトランザクションは張らない（自動コミット）。"),
    ("楽観的排他制御", "更新系 SQL の WHERE 句に「Version = 画面表示時のバージョン」を付け、SET 句で Version = Version + 1 とする。更新件数が 0 件なら ConcurrencyException（MSG-90）を送出する。"),
    ("業務エラー", "Service は BusinessException（メッセージ付き）を送出する。Controller は受け取って、入力画面ならエラーサマリ（ModelState の全体エラー）に、一覧・詳細からの操作なら TempData[\"Error\"] に設定する。"),
    ("処理結果メッセージ", "更新系の処理が成功したら TempData[\"Message\"] にメッセージを設定してリダイレクトする。リダイレクト先の画面（共通レイアウト）で 1 回だけ表示する。"),
    ("受注番号の採番", "INSERT 文の中でシーケンス Seq_OrderNo の次の値を取り、'ORD-' ＋ 受注日(yyyyMMdd) ＋ '-' ＋ 5 桁ゼロ埋め とする。日付は登録日ではなく入力された受注日。"),
    ("金額計算", "明細金額＝単価×数量、小計＝明細金額の合計、消費税＝floor(小計×0.10)（円未満切り捨て）、合計金額＝小計＋消費税。消費税率は OrderService.TaxRate（10% 固定）。画面の JavaScript も同じ式で表示するが、保存値はサーバーで計算した値。"),
    ("ページング", "1 ページ 10 件。件数取得（Count）と 1 ページ分の取得（Search）で同じ検索条件の SQL 断片（SearchCondition）を使う。OFFSET (Page−1)×10 ROWS FETCH NEXT 10 ROWS ONLY。"),
    ("存在しないデータ", "ID 指定の取得で該当がないときは HTTP 404（NotFound）を返す。マスタは削除済みも該当なしとする。"),
    ("例外", "上記以外の例外（DB 接続エラー等）は捕捉しない。開発環境では例外ページ、本番環境ではエラー画面（/Home/Error）を表示する。"),
]


def event_sheets(wb, doc, scr):
    """イベント一覧と CRUD図（共通設計書は全画面、処理仕様書は機能の画面）"""
    ws = grid_sheet(wb, "イベント一覧")
    r = header_block(ws, doc, "イベント一覧")
    r = section(ws, r, "イベント一覧")
    rows, crud_rows = [], []
    for s in scr:
        for i, e in enumerate(EVENTS[s[0]]):
            eid = f"{s[0]}-{i + 1:02d}"
            ids = sql_ids(e["steps"])
            rows.append([eid, s[1], e["name"], e["req"], e["summary"], "\n".join(ids) or "―"])
            if ids:
                cr = crud_of(ids)
                crud_rows.append([eid, s[1], e["name"]] + [cr.get(t, "") for t in TABLE_ORDER])
    table(ws, r, [("イベントID", 5), ("画面", 7), ("イベント", 8), ("リクエスト", 12), ("概要", 17), ("使用SQL", 15)], rows, center_cols=(0,))

    ws = grid_sheet(wb, "CRUD図")
    r = header_block(ws, doc, "CRUD図")
    r = section(ws, r, "CRUD図")
    r = note(ws, r, "C＝登録、R＝参照、U＝更新、D＝削除（マスタは論理削除＝UPDATE 文だが D と表記）。Seq_OrderNo の R は採番（NEXT VALUE FOR）。")
    table(ws, r, [("イベントID", 5), ("画面", 8), ("イベント", 11)] + [(t, 8) for t in TABLE_ORDER], crud_rows,
          center_cols=(0, 3, 4, 5, 6, 7))


def common_process_sheet(wb, doc):
    ws = grid_sheet(wb, "共通処理")
    r = header_block(ws, doc, "共通処理")
    r = section(ws, r, "共通処理")
    table(ws, r, [("項目", 9), ("内容", 55)], COMMON_PROCESS)


def process_spec(path, f):
    doc = f"処理仕様書（{f['name']}）"
    wb = new_book()
    cover(wb, doc, f"受注管理システムの{f['name']}機能の各画面のイベントについて、サーバー・クライアントの処理内容を定義する。",
          ["対象：ASP.NET Core 版（基準版）。処理の流れは Controller → Service → Repository → SqlMap(XML) → SQL Server。",
           "【SQL】の ID は「SQL定義書」、入力チェックは「チェックマトリクス仕様書」を参照。",
           "全機能共通の処理方針（共通処理）とメッセージ ID（メッセージ一覧）は「共通設計書」を参照。"],
          version=SPLIT_VERSION)
    history(wb, doc, [SPLIT_REVISION])
    scr = screens_of(f)
    toc(wb, doc, [("イベント一覧", "イベント単位の一覧と使用 SQL"), ("CRUD図", "イベント × テーブル")]
        + [(s[0], f"{s[1]}の処理") for s in scr])
    event_sheets(wb, doc, scr)

    for s in scr:
        sid = s[0]
        ws = grid_sheet(wb, sid)
        r = header_block(ws, doc, f"{sid} {s[1]}")
        r = section(ws, r, "機能概要")
        r = table(ws, r, [("画面ID", 5), ("画面名", 9), ("概要", 22), ("Controller.Action", 14), ("View", 14)],
                  [[sid, s[1], s[3], s[4], s[5]]])
        r += 1
        r = section(ws, r, "イベント一覧")
        r = table(ws, r, [("イベントID", 5), ("イベント", 9), ("契機", 18), ("リクエスト", 13), ("遷移先", 19)],
                  [[f"{sid}-{i + 1:02d}", e["name"], e["trigger"], e["req"], e["dest"]] for i, e in enumerate(EVENTS[sid])],
                  center_cols=(0,))
        r += 1
        r = section(ws, r, "処理詳細")
        for i, e in enumerate(EVENTS[sid]):
            put(ws, r, 1, NCOL, f"{sid}-{i + 1:02d}　{e['name']}　" + (e['req'] if e['req'].startswith("（") else f"（{e['req']}）"), bold=True, fill=FILL_HEAD)
            r += 1
            if not e["steps"]:
                r = note(ws, r, f"画面遷移のみ。遷移先：{e['dest']}", 3)
            for no, text in e["steps"]:
                depth = no.count(".")
                c = 2 + depth * 3
                put(ws, r, c, c + 2, no, border=False, valign="top")
                put(ws, r, c + 3, NCOL, text, border=False, valign="top")
                fit_row(ws, r, [(text, NCOL - c - 2)])
                r += 1
            r += 1
    finish(wb, path)


# ---------------------------------------------------------------- チェックマトリクス仕様書

KINDS = ["必須", "桁数", "文字種・形式", "数値範囲", "型", "重複", "状態", "排他"]

# (項目名, 物理名, 種別, チェック内容, メッセージID, メッセージ, 実施箇所, 表示位置)
CHECKS = {
    "SCR-22": [
        ("顧客コード", "CustomerCode", "必須", "未入力（空白のみを含む）", "VAL-R1", "顧客コードを入力してください。", "クライアント／サーバー", "項目の下"),
        ("顧客コード", "CustomerCode", "文字種・形式", "^[0-9A-Za-z]{1,10}$ に一致しない", "VAL-F1", "顧客コードは半角英数字10文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("顧客コード", "CustomerCode", "重複", "同じ顧客コードが存在する（自分以外、削除済み含む）【SQL】Customer.CountByCode", "MSG-93", "顧客コード「{入力値}」は既に使用されています。", "サーバー（Service）", "エラーサマリ"),
        ("顧客名", "CustomerName", "必須", "未入力", "VAL-R1", "顧客名を入力してください。", "クライアント／サーバー", "項目の下"),
        ("顧客名", "CustomerName", "桁数", "100 文字を超える", "VAL-L1", "顧客名は100文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("顧客名カナ", "CustomerKana", "桁数", "100 文字を超える", "VAL-L1", "顧客名カナは100文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("郵便番号", "PostalCode", "文字種・形式", "^\\d{3}-\\d{4}$ に一致しない（入力時のみ）", "VAL-F2", "郵便番号は 123-4567 の形式で入力してください。", "クライアント／サーバー", "項目の下"),
        ("住所", "Address", "桁数", "200 文字を超える", "VAL-L1", "住所は200文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("電話番号", "Tel", "文字種・形式", "^[0-9\\-]{1,20}$ に一致しない（入力時のみ）", "VAL-F3", "電話番号は半角数字とハイフンで入力してください。", "クライアント／サーバー", "項目の下"),
        ("メールアドレス", "Email", "文字種・形式", "メールアドレスの形式でない（入力時のみ。EmailAddress 属性）", "VAL-F4", "メールアドレスの形式が正しくありません。", "クライアント／サーバー", "項目の下"),
        ("メールアドレス", "Email", "桁数", "100 文字を超える", "VAL-L1", "メールアドレスは100文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("（レコード）", "Version", "排他", "更新時、バージョン不一致または削除済み（更新件数 0）【SQL】Customer.Update", "MSG-90", "他の利用者によってデータが更新または削除されています。…", "サーバー（Service）", "エラーサマリ"),
    ],
    "SCR-32": [
        ("商品コード", "ProductCode", "必須", "未入力", "VAL-R1", "商品コードを入力してください。", "クライアント／サーバー", "項目の下"),
        ("商品コード", "ProductCode", "文字種・形式", "^[0-9A-Za-z]{1,10}$ に一致しない", "VAL-F1", "商品コードは半角英数字10文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("商品コード", "ProductCode", "重複", "同じ商品コードが存在する（自分以外、削除済み含む）【SQL】Product.CountByCode", "MSG-94", "商品コード「{入力値}」は既に使用されています。", "サーバー（Service）", "エラーサマリ"),
        ("商品名", "ProductName", "必須", "未入力", "VAL-R1", "商品名を入力してください。", "クライアント／サーバー", "項目の下"),
        ("商品名", "ProductName", "桁数", "100 文字を超える", "VAL-L1", "商品名は100文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("カテゴリ", "Category", "桁数", "50 文字を超える", "VAL-L1", "カテゴリは50文字以内で入力してください。", "クライアント／サーバー", "項目の下"),
        ("単価", "UnitPrice", "必須", "未入力", "VAL-R1", "単価を入力してください。", "クライアント", "項目の下"),
        ("単価", "UnitPrice", "型", "数値に変換できない（空のまま送信された場合を含む）", "―", "フレームワーク標準メッセージ（英語）", "サーバー（モデルバインド）", "項目の下"),
        ("単価", "UnitPrice", "数値範囲", "0～99999999 の範囲外", "VAL-N1", "単価は0～99999999の範囲で入力してください。", "クライアント／サーバー", "項目の下"),
        ("（レコード）", "Version", "排他", "更新時、バージョン不一致または削除済み【SQL】Product.Update", "MSG-90", "他の利用者によってデータが更新または削除されています。…", "サーバー（Service）", "エラーサマリ"),
    ],
    "SCR-13": [
        ("受注日", "OrderDate", "必須", "未入力", "VAL-R1", "受注日を入力してください。", "サーバー", "エラーサマリ"),
        ("受注日", "OrderDate", "型", "日付に変換できない", "―", "フレームワーク標準メッセージ（英語）", "サーバー（モデルバインド）", "エラーサマリ"),
        ("顧客", "CustomerId", "必須", "未選択", "VAL-R2", "顧客を選択してください。", "サーバー", "エラーサマリ"),
        ("備考", "Remarks", "桁数", "500 文字を超える", "VAL-L1", "備考は500文字以内で入力してください。", "サーバー", "エラーサマリ"),
        ("明細.単価", "Details[n].UnitPrice", "数値範囲", "0～99999999 の範囲外（商品未選択の行も対象）", "VAL-N1", "単価は0～99999999の範囲で入力してください。", "サーバー", "エラーサマリ"),
        ("明細.数量", "Details[n].Quantity", "数値範囲", "1～9999 の範囲外（商品未選択の行も対象）", "VAL-N1", "数量は1～9999の範囲で入力してください。", "サーバー", "エラーサマリ"),
        ("明細", "Details", "必須", "商品を選んだ行が 0 行（入力チェック通過後に判定）", "MSG-92", "明細を1行以上入力してください。", "サーバー（Service）", "エラーサマリ"),
        ("（レコード）", "Status", "状態", "変更画面を開いたとき、ステータスが受注（0）以外", "MSG-91", "{ステータス名}の受注は変更できません。", "サーバー（Controller）", "受注詳細画面の共通メッセージ領域"),
        ("（レコード）", "Version", "排他", "更新時、バージョン不一致またはステータスが受注以外（更新件数 0）【SQL】Order.Update", "MSG-90", "他の利用者によってデータが更新または削除されています。…", "サーバー（Service）", "エラーサマリ"),
    ],
}

SEARCH_CHECKS = [
    ("SCR-11", "受注番号・顧客・ステータス・受注日（開始・終了）", "入力チェックなし。変換できない値（数値・日付でない値）は条件なしとして扱う（モデルバインドで null）。受注日の開始＞終了でもエラーにしない（0 件になる）。"),
    ("SCR-21", "顧客コード・顧客名・カナ", "入力チェックなし。"),
    ("SCR-31", "商品コード・商品名・カテゴリ", "入力チェックなし。"),
    ("共通", "ページ番号（Page）", "1 未満は 1 に補正する（PagingCondition.Page）。数値でない値は 1。総ページ数を超えるページは 0 件として表示する。"),
]

BIZ_CHECKS = [
    ("BC-01", "顧客コード重複", "SCR-22 登録・更新", "自分以外に同じ顧客コードがある（削除済み含む）", "MSG-93", "Customer.CountByCode", "CustomerService.EnsureCodeIsUniqueAsync"),
    ("BC-02", "商品コード重複", "SCR-32 登録・更新", "自分以外に同じ商品コードがある（削除済み含む）", "MSG-94", "Product.CountByCode", "ProductService.EnsureCodeIsUniqueAsync"),
    ("BC-03", "明細必須", "SCR-13 登録・更新", "商品を選んだ明細行が 0 行", "MSG-92", "―", "OrderService.BuildOrder"),
    ("BC-04", "受注変更可否", "SCR-13 変更画面表示", "ステータスが受注（0）以外", "MSG-91", "Order.GetById", "OrdersController.Edit(int)"),
    ("BC-05", "排他（顧客）", "SCR-22 更新、SCR-21 削除", "更新件数 0（バージョン不一致・削除済み）", "MSG-90", "Customer.Update / Delete", "CustomerService.UpdateAsync / DeleteAsync"),
    ("BC-06", "排他（商品）", "SCR-32 更新、SCR-31 削除", "更新件数 0（バージョン不一致・削除済み）", "MSG-90", "Product.Update / Delete", "ProductService.UpdateAsync / DeleteAsync"),
    ("BC-07", "排他（受注変更）", "SCR-13 更新", "更新件数 0（バージョン不一致・ステータスが受注以外）", "MSG-90", "Order.Update", "OrderService.UpdateAsync"),
    ("BC-08", "排他（ステータス変更）", "SCR-12 出荷済・キャンセル", "更新件数 0（バージョン不一致・ステータスが受注以外）", "MSG-90", "Order.UpdateStatus", "OrderService.ShipAsync / CancelAsync"),
    ("BC-09", "存在チェック", "SCR-12 表示、SCR-13・22・32 編集画面表示", "ID に該当するデータがない（マスタは削除済みも含む）", "HTTP 404", "各 GetById", "各 Controller"),
]


# 業務チェックの No. → 対象機能
BIZ_CHECK_FEATURES = {"BC-01": ["F03"], "BC-02": ["F04"], "BC-03": ["F02"], "BC-04": ["F02"], "BC-05": ["F03"],
                      "BC-06": ["F04"], "BC-07": ["F02"], "BC-08": ["F02"], "BC-09": ["F02", "F03", "F04"]}


def check_spec(path, f):
    doc = f"チェックマトリクス仕様書（{f['name']}）"
    wb = new_book()
    cover(wb, doc, f"受注管理システムの{f['name']}機能の入力チェック・業務チェックについて、項目ごとのチェック種別・条件・メッセージを定義する。",
          ["対象：ASP.NET Core 版（基準版）。項目チェックはモデルの DataAnnotations 属性、業務チェックは Service で行う。",
           f["check_note"],
           "メッセージ ID の一覧は「共通設計書」の「メッセージ一覧」を参照。"],
          version=SPLIT_VERSION)
    history(wb, doc, [SPLIT_REVISION])
    names = {s[0]: s[1] for s in SCREENS}
    checks_of = {k: v for k, v in CHECKS.items() if k in f["screens"]}
    search = [x for x in SEARCH_CHECKS if x[0] in f["screens"]]
    if search:
        search += [x for x in SEARCH_CHECKS if x[0] == "共通"]
    biz = [x for x in BIZ_CHECKS if f["id"] in BIZ_CHECK_FEATURES[x[0]]]
    toc(wb, doc, [("凡例", "チェック種別とチェック順")] + [(k, names[k]) for k in checks_of]
        + [("検索条件", "一覧画面の検索条件"), ("業務チェック", "業務ルールによるチェック")])

    ws = grid_sheet(wb, "凡例")
    r = header_block(ws, doc, "凡例")
    r = section(ws, r, "チェック種別")
    r = table(ws, r, [("種別", 8), ("内容", 56)], [
        ("必須", "未入力・未選択でないこと"), ("桁数", "最大文字数以内であること"), ("文字種・形式", "正規表現・メールアドレス形式に一致すること"),
        ("数値範囲", "下限～上限の範囲内であること"), ("型", "数値・日付に変換できること（ASP.NET Core のモデルバインドで判定）"),
        ("重複", "同じキーのデータが存在しないこと（DB を参照）"), ("状態", "対象データが操作できる状態であること"),
        ("排他", "画面表示後に他の利用者が更新・削除していないこと（楽観的排他制御）")])
    r += 1
    r = section(ws, r, "チェック順と表示")
    for t in ["1. 項目チェック（必須・桁数・形式・範囲・型）を全項目について行い、エラーをすべて表示する。1 項目に複数のエラーがある場合、クライアント側は最初の 1 件を表示する。",
              "2. 項目チェックがすべて正常のときだけ、業務チェック（重複・明細必須・排他）を行う。業務チェックは最初のエラーで処理を止める。",
              "3. 任意項目は、未入力のとき形式チェックを行わない。",
              "4. マトリクスの記号：○＝チェックあり（詳細は下表の No.）。"]:
        r = note(ws, r, t, 2)

    for sid, checks in checks_of.items():
        ws = grid_sheet(wb, sid)
        r = header_block(ws, doc, f"{sid} {names[sid]}")
        r = section(ws, r, f"{sid} {names[sid]}　チェックマトリクス")
        items = []
        for c in checks:
            if (c[0], c[1]) not in items:
                items.append((c[0], c[1]))
        rows = []
        for i, (n, p) in enumerate(items):
            marks = []
            for k in KINDS:
                nos = [str(j + 1) for j, c in enumerate(checks) if (c[0], c[1]) == (n, p) and c[2] == k]
                marks.append("○ " + ",".join(nos) if nos else "")
            rows.append([str(i + 1), n, p] + marks)
        r = table(ws, r, [("No", 2), ("項目名", 10), ("物理名", 12)] + [(k, 5) for k in KINDS], rows,
                  center_cols=(0,) + tuple(range(3, 3 + len(KINDS))))
        r += 1
        r = section(ws, r, "チェック詳細")
        table(ws, r, [("No", 2), ("項目名", 6), ("種別", 5), ("チェック内容（エラーとなる条件）", 15), ("メッセージID", 4),
                      ("メッセージ", 15), ("実施箇所", 8), ("表示位置", 9)],
              [[str(j + 1), c[0], c[2], c[3], c[4], c[5], c[6], c[7]] for j, c in enumerate(checks)], center_cols=(0, 4))

    ws = grid_sheet(wb, "検索条件")
    r = header_block(ws, doc, "検索条件")
    r = section(ws, r, "一覧画面の検索条件")
    table(ws, r, [("画面", 5), ("項目", 15), ("チェック・補正", 44)], [list(x) for x in search] or [["―", "（該当なし）", ""]], center_cols=())

    ws = grid_sheet(wb, "業務チェック")
    r = header_block(ws, doc, "業務チェック")
    r = section(ws, r, "業務チェック一覧")
    table(ws, r, [("No", 3), ("チェック名", 7), ("対象画面・処理", 10), ("エラーとなる条件", 14), ("メッセージ", 5), ("使用SQL", 9), ("実装箇所", 16)],
          [list(x) for x in biz] or [["―", "（該当なし）", "", "", "", "", ""]], center_cols=(0, 4))
    finish(wb, path)


# ---------------------------------------------------------------- 帳票仕様書

def report_spec(path, f):
    doc = f"帳票仕様書（{f['name']}）"
    wb = new_book()
    cover(wb, doc, f"受注管理システムの{f['name']}機能の帳票（印刷物・PDF・CSV 等の出力）について、レイアウトと出力項目を定義する。",
          ["本機能には帳票はない（システム全体でも帳票機能はない）。帳票一覧に「該当なし」と記載する。",
           "帳票を追加する場合は、「帳票レイアウト（様式）」「帳票項目定義（様式）」シートを複写して記入する。"],
          version=SPLIT_VERSION)
    history(wb, doc, [SPLIT_REVISION])
    ws = grid_sheet(wb, "帳票一覧")
    r = header_block(ws, doc, "帳票一覧")
    r = section(ws, r, "帳票一覧")
    r = table(ws, r, [("No", 2), ("帳票ID", 5), ("帳票名", 10), ("出力形式", 6), ("出力契機", 12), ("用紙・向き", 7), ("概要", 22)],
              [["1", "―", "（該当なし）", "―", "―", "―", "本機能には帳票の出力機能はない。"]] + [[str(i), "", "", "", "", "", ""] for i in range(2, 8)],
              center_cols=(0,))
    if "SCR-12" in f["screens"]:
        r += 1
        r = section(ws, r, "補足")
        note(ws, r, "受注詳細画面（SCR-12）はブラウザの印刷機能で印刷できるが、印刷用のレイアウトは用意していない。将来、納品書・受注一覧表（CSV）等を追加する場合は本書に追記する。", 2)

    ws = grid_sheet(wb, "帳票レイアウト（様式）")
    r = header_block(ws, doc, "帳票レイアウト（様式）")
    r = section(ws, r, "帳票概要")
    r = table(ws, r, [("帳票ID", 6), ("帳票名", 12), ("出力形式", 8), ("用紙・向き", 8), ("出力契機", 30)], [["", "", "", "", ""]])
    r += 1
    r = section(ws, r, "帳票レイアウト")
    put(ws, r, 3, 62, "（ここに帳票のレイアウトを描く。項目に丸数字を付け、帳票項目定義の No. と対応させる）",
        r2=r + 25, align="center", color="808080")
    ws = grid_sheet(wb, "帳票項目定義（様式）")
    r = header_block(ws, doc, "帳票項目定義（様式）")
    r = section(ws, r, "帳票項目定義")
    table(ws, r, [("No", 2), ("項目名", 8), ("区分", 5), ("型", 4), ("桁", 3), ("編集形式", 8), ("編集元（テーブル.列／計算式）", 16), ("備考", 18)],
          [["①", "（例）受注番号", "明細", "文字", "20", "", "T_Order.OrderNo", ""]] + [[circled(i), "", "", "", "", "", "", ""] for i in range(2, 16)],
          center_cols=(0,))
    finish(wb, path)


# ---------------------------------------------------------------- オブジェクト仕様書

# (区分, ファイル, クラス名, 継承・実装, 概要, DI)
OBJECTS = [
    ("起動", "Program.cs", "（トップレベル文）", "", "DI 登録（SmartSql・Repository・Service）、ミドルウェア、ルーティングの設定", "―"),
    ("Controller", "Controllers/HomeController.cs", "HomeController", "Controller", "トップ画面、エラー画面", "要求ごと"),
    ("Controller", "Controllers/OrdersController.cs", "OrdersController", "Controller", "受注の一覧・詳細・登録・変更・出荷済・キャンセル", "要求ごと"),
    ("Controller", "Controllers/CustomersController.cs", "CustomersController", "Controller", "顧客の一覧・登録・編集・削除", "要求ごと"),
    ("Controller", "Controllers/ProductsController.cs", "ProductsController", "Controller", "商品の一覧・登録・編集・削除", "要求ごと"),
    ("Service", "Services/OrderService.cs", "OrderService", "", "受注の業務ロジック・金額計算・トランザクション", "Scoped"),
    ("Service", "Services/CustomerService.cs", "CustomerService", "", "顧客の業務ロジック（重複・排他チェック）", "Scoped"),
    ("Service", "Services/ProductService.cs", "ProductService", "", "商品の業務ロジック（重複・排他チェック）", "Scoped"),
    ("Service", "Services/BusinessException.cs", "BusinessException", "Exception", "画面にメッセージを出して再操作を促す業務エラー", "―"),
    ("Service", "Services/BusinessException.cs", "ConcurrencyException", "BusinessException", "楽観的排他エラー（MSG-90）", "―"),
    ("Repository", "Repositories/RepositoryBase.cs", "RepositoryBase", "（抽象クラス）", "SmartSql の RequestContext（Scope・SqlId）を組み立てる基底クラス", "―"),
    ("Repository", "Repositories/OrderRepository.cs", "OrderRepository", "RepositoryBase", "受注の SQL 実行（Scope=Order）", "Scoped"),
    ("Repository", "Repositories/CustomerRepository.cs", "CustomerRepository", "RepositoryBase", "顧客の SQL 実行（Scope=Customer）", "Scoped"),
    ("Repository", "Repositories/ProductRepository.cs", "ProductRepository", "RepositoryBase", "商品の SQL 実行（Scope=Product）", "Scoped"),
    ("Model", "Models/Customer.cs", "Customer", "", "顧客マスタのエンティティ兼入力モデル（検証属性付き）", "―"),
    ("Model", "Models/Product.cs", "Product", "", "商品マスタのエンティティ兼入力モデル（検証属性付き）", "―"),
    ("Model", "Models/Order.cs", "Order／OrderDetail", "", "受注ヘッダ・明細のエンティティ（顧客名・商品名は結合結果）", "―"),
    ("Model", "Models/Order.cs", "OrderStatus", "（静的クラス）", "受注ステータスの定数と名称", "―"),
    ("Model", "Models/Order.cs", "DashboardSummary", "", "トップ画面の集計値", "―"),
    ("Model", "Models/OrderFormModel.cs", "OrderFormModel／OrderDetailFormModel", "", "受注登録・変更画面の入力モデル", "―"),
    ("Model", "Models/SearchModels.cs", "PagingCondition", "（抽象クラス）", "ページ番号・件数・読み飛ばし件数", "―"),
    ("Model", "Models/SearchModels.cs", "Customer/Product/OrderSearchCondition", "PagingCondition", "各一覧の検索条件", "―"),
    ("Model", "Models/SearchModels.cs", "PagedResult<T>／IPagedResult", "", "1 ページ分の検索結果と件数", "―"),
    ("Model", "Models/SearchModels.cs", "SearchViewModel<TCondition,TItem>", "", "一覧画面のビューモデル（条件＋結果）", "―"),
    ("Model", "Models/SearchModels.cs", "DashboardViewModel", "", "トップ画面のビューモデル", "―"),
    ("SqlMap", "SqlMaps/Customer.xml ほか", "（XML）", "", "SQL 定義（SQL定義書参照）", "―"),
    ("設定", "SmartSqlMapConfig.xml", "（XML）", "", "SmartSql の設定（接続文字列・SqlMap の読込）", "―"),
    ("設定", "appsettings.json", "（JSON）", "", "接続文字列 OrderManagement", "―"),
    ("View", "Views/**/*.cshtml", "（Razor）", "", "画面（画面仕様書参照）", "―"),
    ("JavaScript", "wwwroot/js/site.js", "（スクリプト）", "", "data-confirm 属性のフォームで送信前に確認ダイアログを出す", "―"),
    ("JavaScript", "wwwroot/js/order-edit.js", "（スクリプト）", "", "受注入力画面の明細行操作と金額計算", "―"),
]

# クラス（クラス名がないものはファイル）→ 機能名。ここにないものは共通
OBJECT_FEATURE = {
    "HomeController": "トップ", "DashboardSummary": "トップ", "DashboardViewModel": "トップ",
    "OrdersController": "受注", "OrderService": "受注", "OrderRepository": "受注", "Order／OrderDetail": "受注",
    "OrderStatus": "受注", "OrderFormModel／OrderDetailFormModel": "受注", "wwwroot/js/order-edit.js": "受注",
    "CustomersController": "顧客マスタ", "CustomerService": "顧客マスタ", "CustomerRepository": "顧客マスタ", "Customer": "顧客マスタ",
    "ProductsController": "商品マスタ", "ProductService": "商品マスタ", "ProductRepository": "商品マスタ", "Product": "商品マスタ",
}
# クラスの持ち主と違う機能で使うメソッド
METHOD_FEATURE = {("HomeController", "Error"): COMMON, ("OrderService", "GetDashboardAsync"): "トップ",
                  ("CustomerService", "GetAllAsync"): "受注", ("ProductService", "GetAllAsync"): "受注"}
PROPS_FEATURE = {"Customer": "顧客マスタ", "Product": "商品マスタ", "Order": "受注", "OrderDetail": "受注", "OrderFormModel": "受注",
                 "OrderDetailFormModel": "受注", "OrderStatus": "受注", "PagingCondition": COMMON,
                 "DashboardSummary": "トップ", "DashboardViewModel": "トップ"}

# クラス → [(メソッド, 引数, 戻り値, HTTP, 処理概要)]
METHODS = {
    "HomeController": [
        ("Index", "なし", "IActionResult", "GET /", "OrderService.GetDashboardAsync の結果を Home/Index に渡す"),
        ("Error", "なし", "IActionResult", "GET /Home/Error", "エラー画面を表示（キャッシュ無効）"),
    ],
    "OrdersController": [
        ("Index", "OrderSearchCondition condition", "IActionResult", "GET /Orders", "顧客一覧（プルダウン用）と検索結果を表示"),
        ("Details", "int id", "IActionResult", "GET /Orders/Details/{id}", "受注を取得して表示。無ければ 404"),
        ("Create", "なし", "IActionResult", "GET /Orders/Create", "受注日＝当日、空明細 1 行の入力画面を表示"),
        ("Create", "OrderFormModel form", "IActionResult", "POST /Orders/Create", "入力チェック → OrderService.CreateAsync → 詳細へリダイレクト（MSG-11）。BusinessException は再表示"),
        ("Edit", "int id", "IActionResult", "GET /Orders/Edit/{id}", "受注を取得して入力画面に設定。無ければ 404、受注以外は詳細へ（MSG-91）"),
        ("Edit", "OrderFormModel form", "IActionResult", "POST /Orders/Edit", "入力チェック → OrderService.UpdateAsync → 詳細へリダイレクト（MSG-12）"),
        ("Ship", "int id, int version", "IActionResult", "POST /Orders/Ship/{id}", "OrderService.ShipAsync → 詳細へリダイレクト（MSG-13／エラー）"),
        ("Cancel", "int id, int version", "IActionResult", "POST /Orders/Cancel/{id}", "OrderService.CancelAsync → 詳細へリダイレクト（MSG-14／エラー）"),
        ("ChangeStatusAsync（private）", "int id, Func<Task> change, string message", "IActionResult", "", "ステータス変更の共通処理。成功・失敗のメッセージを TempData に設定して詳細へ"),
        ("EditViewAsync（private）", "OrderFormModel form", "IActionResult", "", "明細 0 行なら空行を足し、顧客・商品のプルダウンを設定して Edit ビューを返す"),
    ],
    "CustomersController": [
        ("Index", "CustomerSearchCondition condition", "IActionResult", "GET /Customers", "検索結果を表示"),
        ("Create", "なし", "IActionResult", "GET /Customers/Create", "空の Customer で Edit ビューを表示"),
        ("Create", "Customer customer", "IActionResult", "POST /Customers/Create", "入力チェック → CustomerService.CreateAsync → 一覧へ（MSG-21）"),
        ("Edit", "int id", "IActionResult", "GET /Customers/Edit/{id}", "顧客を取得して表示。無ければ 404"),
        ("Edit", "Customer customer", "IActionResult", "POST /Customers/Edit", "入力チェック → CustomerService.UpdateAsync → 一覧へ（MSG-22）"),
        ("Delete", "int id, int version", "IActionResult", "POST /Customers/Delete/{id}", "CustomerService.DeleteAsync → 一覧へ（MSG-23／エラー）"),
    ],
    "ProductsController": [
        ("Index", "ProductSearchCondition condition", "IActionResult", "GET /Products", "カテゴリ一覧と検索結果を表示"),
        ("Create", "なし", "IActionResult", "GET /Products/Create", "空の Product で Edit ビューを表示"),
        ("Create", "Product product", "IActionResult", "POST /Products/Create", "入力チェック → ProductService.CreateAsync → 一覧へ（MSG-31）"),
        ("Edit", "int id", "IActionResult", "GET /Products/Edit/{id}", "商品を取得して表示。無ければ 404"),
        ("Edit", "Product product", "IActionResult", "POST /Products/Edit", "入力チェック → ProductService.UpdateAsync → 一覧へ（MSG-32）"),
        ("Delete", "int id, int version", "IActionResult", "POST /Products/Delete/{id}", "ProductService.DeleteAsync → 一覧へ（MSG-33／エラー）"),
    ],
    "OrderService": [
        ("SearchAsync", "OrderSearchCondition condition", "PagedResult<Order>", "", "Search と Count を呼んで 1 ページ分の結果を返す"),
        ("GetByIdAsync", "int orderId", "Order?", "", "ヘッダを取得し、あれば明細を設定して返す"),
        ("GetDashboardAsync", "なし", "DashboardViewModel", "", "当月 1 日を求めて集計値と最近の受注を取得"),
        ("CreateAsync", "OrderFormModel form", "int（受注ID）", "", "BuildOrder → トランザクション内でヘッダ・明細を登録"),
        ("UpdateAsync", "OrderFormModel form", "Task", "", "BuildOrder → トランザクション内でヘッダ更新（0 件なら ConcurrencyException）、明細の全削除・再登録"),
        ("ShipAsync", "int orderId, int version", "Task", "", "ステータスを 1 に更新（0 件なら ConcurrencyException）"),
        ("CancelAsync", "int orderId, int version", "Task", "", "ステータスを 9 に更新（0 件なら ConcurrencyException）"),
        ("BuildOrder（private static）", "OrderFormModel form", "Order", "", "商品未選択の行を除いて行番号を振り、金額を計算。明細 0 行なら BusinessException（MSG-92）"),
        ("InTransactionAsync（private）", "Func<Task> action", "Task", "", "BeginTransaction → action → Commit。例外時は Rollback して再送出"),
    ],
    "CustomerService": [
        ("SearchAsync", "CustomerSearchCondition condition", "PagedResult<Customer>", "", "Search と Count を呼ぶ"),
        ("GetAllAsync", "なし", "IList<Customer>", "", "プルダウン用の全件"),
        ("GetByIdAsync", "int customerId", "Customer?", "", "1 件取得"),
        ("CreateAsync", "Customer customer", "Task", "", "重複チェック → 登録。採番された ID を設定"),
        ("UpdateAsync", "Customer customer", "Task", "", "重複チェック → 更新（0 件なら ConcurrencyException）"),
        ("DeleteAsync", "int customerId, int version", "Task", "", "論理削除（0 件なら ConcurrencyException）"),
        ("EnsureCodeIsUniqueAsync（private）", "Customer customer", "Task", "", "コード重複なら BusinessException（MSG-93）"),
    ],
    "ProductService": [
        ("SearchAsync", "ProductSearchCondition condition", "PagedResult<Product>", "", "Search と Count を呼ぶ"),
        ("GetAllAsync", "なし", "IList<Product>", "", "プルダウン用の全件"),
        ("GetCategoriesAsync", "なし", "IList<string>", "", "カテゴリの重複なし一覧"),
        ("GetByIdAsync", "int productId", "Product?", "", "1 件取得"),
        ("CreateAsync", "Product product", "Task", "", "重複チェック → 登録"),
        ("UpdateAsync", "Product product", "Task", "", "重複チェック → 更新（0 件なら ConcurrencyException）"),
        ("DeleteAsync", "int productId, int version", "Task", "", "論理削除（0 件なら ConcurrencyException）"),
        ("EnsureCodeIsUniqueAsync（private）", "Product product", "Task", "", "コード重複なら BusinessException（MSG-94）"),
    ],
    "RepositoryBase": [
        ("Statement（protected）", "string sqlId, object? request", "RequestContext", "", "Scope（派生クラスで定義）・SqlId・パラメータから SmartSql の要求を作る"),
    ],
}
for repo, scope in [("OrderRepository", "Order"), ("CustomerRepository", "Customer"), ("ProductRepository", "Product")]:
    METHODS[repo] = [
        (caller.split(".")[1], "（SQL定義書のパラメータ参照）", "", "", f"{key}（{name}）を実行")
        for key, (name, kind, caller, _) in SQL_META.items() if caller.startswith(repo)
    ]
METHODS["order-edit.js"] = [
    ("refresh", "なし", "なし", "", "行番号と name 属性の添字を振り直し、金額・小計・消費税・合計を再計算して表示"),
    ("（行を追加 click）", "", "", "", "1 行目を複製して初期化し末尾に追加 → refresh"),
    ("（削除 click）", "", "", "", "2 行以上なら行削除、1 行なら内容クリア → refresh"),
    ("（商品 change）", "", "", "", "選んだ商品の data-price を単価に設定 → refresh"),
    ("（input）", "", "", "", "単価・数量の入力ごとに refresh"),
]
METHODS["site.js"] = [("（submit）", "", "", "", "フォームに data-confirm があれば confirm() を出し、キャンセルなら送信を止める")]

PROPS = {
    "Customer": [("CustomerId", "int", "顧客ID", ""), ("CustomerCode", "string", "顧客コード", "Required, RegularExpression ^[0-9A-Za-z]{1,10}$"),
                 ("CustomerName", "string", "顧客名", "Required, StringLength(100)"), ("CustomerKana", "string?", "顧客名カナ", "StringLength(100)"),
                 ("PostalCode", "string?", "郵便番号", "RegularExpression ^\\d{3}-\\d{4}$"), ("Address", "string?", "住所", "StringLength(200)"),
                 ("Tel", "string?", "電話番号", "RegularExpression ^[0-9\\-]{1,20}$"), ("Email", "string?", "メールアドレス", "EmailAddress, StringLength(100)"),
                 ("Version", "int", "バージョン", ""), ("CreatedAt", "DateTime", "登録日時", ""), ("UpdatedAt", "DateTime", "更新日時", "")],
    "Product": [("ProductId", "int", "商品ID", ""), ("ProductCode", "string", "商品コード", "Required, RegularExpression ^[0-9A-Za-z]{1,10}$"),
                ("ProductName", "string", "商品名", "Required, StringLength(100)"), ("Category", "string?", "カテゴリ", "StringLength(50)"),
                ("UnitPrice", "decimal", "単価", "Required, Range(0, 99999999)"), ("Version", "int", "バージョン", ""),
                ("CreatedAt", "DateTime", "登録日時", ""), ("UpdatedAt", "DateTime", "更新日時", "")],
    "Order": [("OrderId", "int", "受注ID", ""), ("OrderNo", "string", "受注番号", ""), ("OrderDate", "DateTime", "受注日", ""),
              ("CustomerId", "int", "顧客ID", ""), ("CustomerCode", "string", "顧客コード", "結合結果"), ("CustomerName", "string", "顧客名", "結合結果"),
              ("Status", "int", "ステータス", ""), ("SubTotal", "decimal", "小計", ""), ("TaxAmount", "decimal", "消費税", ""),
              ("TotalAmount", "decimal", "合計金額", ""), ("Remarks", "string?", "備考", ""), ("Version", "int", "バージョン", ""),
              ("CreatedAt / UpdatedAt", "DateTime", "登録日時／更新日時", ""), ("Details", "List<OrderDetail>", "明細", ""),
              ("StatusName", "string（読取専用）", "ステータス名", "OrderStatus.GetName(Status)"), ("CanEdit", "bool（読取専用）", "変更可否", "Status == 0")],
    "OrderDetail": [("OrderId", "int", "受注ID", ""), ("RowNo", "int", "行番号", ""), ("ProductId", "int", "商品ID", ""),
                    ("ProductCode", "string", "商品コード", "結合結果"), ("ProductName", "string", "商品名", "結合結果"),
                    ("UnitPrice", "decimal", "単価", ""), ("Quantity", "int", "数量", ""), ("Amount", "decimal", "金額", "")],
    "OrderFormModel": [("OrderId", "int", "受注ID", "0 なら新規（IsNew）"), ("OrderNo", "string?", "受注番号", ""), ("Version", "int", "バージョン", ""),
                       ("OrderDate", "DateTime?", "受注日", "Required"), ("CustomerId", "int?", "顧客", "Required（を選択してください）"),
                       ("Remarks", "string?", "備考", "StringLength(500)"), ("Details", "List<OrderDetailFormModel>", "明細", "")],
    "OrderDetailFormModel": [("ProductId", "int?", "商品", "null なら取り込まない"), ("UnitPrice", "decimal", "単価", "Range(0, 99999999)"),
                             ("Quantity", "int", "数量", "Range(1, 9999)、初期値 1")],
    "PagingCondition": [("Page", "int", "ページ番号", "1 未満は 1 に補正"), ("PageSize", "int（読取専用）", "1 ページの件数", "10"),
                        ("Offset", "int（読取専用）", "読み飛ばし件数", "(Page−1)×PageSize")],
    "OrderStatus": [("Received", "const int", "受注", "0"), ("Shipped", "const int", "出荷済", "1"), ("Cancelled", "const int", "キャンセル", "9"),
                    ("Names", "IReadOnlyDictionary<int,string>", "名称", ""), ("GetName(int)", "string", "名称取得", "未定義は「不明」")],
    "DashboardSummary": [("MonthlyOrderCount", "int", "当月の受注件数", "キャンセルを除く"), ("MonthlyTotalAmount", "decimal", "当月の受注金額（税込）", "キャンセルを除く"),
                         ("UnshippedCount", "int", "未出荷の受注件数", ""), ("CustomerCount", "int", "顧客マスタ件数", "削除済みを除く"),
                         ("ProductCount", "int", "商品マスタ件数", "削除済みを除く")],
    "DashboardViewModel": [("Summary", "DashboardSummary", "集計値", ""), ("RecentOrders", "IList<Order>", "最近の受注", "Order は受注機能のオブジェクト仕様書を参照")],
}


def owner_of(o):
    return OBJECT_FEATURE.get(o[2]) or OBJECT_FEATURE.get(o[1]) or COMMON


METHOD_GROUPS = {"Controller": ["HomeController", "OrdersController", "CustomersController", "ProductsController"],
                 "Service": ["OrderService", "CustomerService", "ProductService"],
                 "Repository": ["RepositoryBase", "OrderRepository", "CustomerRepository", "ProductRepository"],
                 "JavaScript": ["site.js", "order-edit.js"]}
OBJECT_INFO = {o[2]: o for o in OBJECTS}
OBJECT_INFO["site.js"] = next(o for o in OBJECTS if o[1].endswith("site.js"))
OBJECT_INFO["order-edit.js"] = next(o for o in OBJECTS if o[1].endswith("order-edit.js"))


def methods_of(cname, feature):
    """クラスのメソッドのうち、その機能で使うもの"""
    out = []
    for m in METHODS[cname]:
        if cname.endswith("Repository") and cname != "RepositoryBase":
            mf = feature_of_sql(m[4].split("（")[0])  # Repository は SQL の使用元で分ける
        else:
            mf = METHOD_FEATURE.get((cname, m[0]), owner_of(OBJECT_INFO[cname]))
        if mf == feature:
            out.append(m)
    return out


def object_list_sheet(wb, doc, objs):
    ws = grid_sheet(wb, "オブジェクト一覧")
    r = header_block(ws, doc, "オブジェクト一覧")
    r = section(ws, r, "オブジェクト一覧")
    table(ws, r, [("No", 2), ("区分", 5), ("ファイル", 13), ("クラス名", 14), ("継承・実装", 6), ("概要", 15), ("DI", 4), ("機能", 5)],
          [[str(i + 1), *o, owner_of(o)] for i, o in enumerate(objs)], center_cols=(0, 1, 6))


def structure_sheet(wb, doc):
    ws = grid_sheet(wb, "構成図")
    r = header_block(ws, doc, "構成図")
    r = section(ws, r, "レイヤー構成") + 1
    layers = [("ブラウザ", "Razor ビュー（HTML）＋ site.js／order-edit.js", "FFF2CC"),
              ("Controller", "HomeController／OrdersController／CustomersController／ProductsController\nURL の受付・入力チェック結果の判定・画面遷移・TempData", "DDEBF7"),
              ("Service", "OrderService／CustomerService／ProductService\n業務ルール・金額計算・トランザクション・排他エラー判定（BusinessException／ConcurrencyException）", "E2EFDA"),
              ("Repository", "OrderRepository／CustomerRepository／ProductRepository（RepositoryBase）\nScope と SqlId を指定して ISqlMapper で SQL を実行", "FCE4D6"),
              ("SqlMap", "SqlMaps/Order.xml／Customer.xml／Product.xml（SmartSql）", "EDEDED"),
              ("DB", "SQL Server：M_Customer／M_Product／T_Order／T_OrderDetail／Seq_OrderNo", "D9E1F2")]
    for i, (n, d, col) in enumerate(layers):
        fl = PatternFill("solid", fgColor=col)
        put(ws, r, 6, 15, n, r2=r + 1, fill=fl, bold=True, align="center")
        put(ws, r, 16, 58, d, r2=r + 1, fill=fl)
        r += 2
        if i < len(layers) - 1:
            put(ws, r, 6, 15, "▼", border=False, align="center")
            r += 1
    r += 1
    note(ws, r, "依存の向きは上から下のみ。Controller は Repository・SqlMap を直接呼ばない。Service・Repository は DI コンテナ（Scoped＝1 リクエストに 1 つ）で生成し、コンストラクタで受け取る。", 6, 58)


def class_section(ws, r, cname, methods):
    o = OBJECT_INFO[cname]
    r = section(ws, r, cname)
    r = table(ws, r, [("ファイル", 16), ("継承・実装", 10), ("概要", 30), ("DI", 8)], [[o[1], o[3] or "―", o[4], o[5]]])
    r = section(ws, r, "メソッド", 2)
    r = table(ws, r, [("No", 2), ("メソッド", 12), ("引数", 14), ("戻り値", 8), ("HTTP", 10), ("処理概要", 18)],
              [[str(i + 1), *m] for i, m in enumerate(methods)], center_cols=(0,))
    return r + 1


def props_section(ws, r, cname):
    r = section(ws, r, cname)
    r = table(ws, r, [("No", 2), ("プロパティ", 12), ("型", 12), ("論理名", 10), ("検証属性・備考", 28)],
              [[str(i + 1), *p] for i, p in enumerate(PROPS[cname])], center_cols=(0,))
    return r + 1


def common_class_sheet(wb, doc):
    ws = grid_sheet(wb, "共通クラス")
    r = header_block(ws, doc, "共通クラス")
    for classes in METHOD_GROUPS.values():
        for cname in classes:
            methods = methods_of(cname, COMMON)
            if methods:
                r = class_section(ws, r, cname, methods)
    for cname, owner in PROPS_FEATURE.items():
        if owner == COMMON:
            r = props_section(ws, r, cname)


def object_spec(path, f):
    feature = f["name"]
    doc = f"オブジェクト仕様書（{feature}）"
    groups = {g: {c: methods_of(c, feature) for c in cs} for g, cs in METHOD_GROUPS.items()}
    groups = {g: {c: ms for c, ms in cs.items() if ms} for g, cs in groups.items()}
    groups = {g: cs for g, cs in groups.items() if cs}
    used = {OBJECT_INFO[c][2] + OBJECT_INFO[c][1] for cs in groups.values() for c in cs}
    objs = [o for o in OBJECTS if owner_of(o) == feature or o[2] + o[1] in used]
    models = [c for c, owner in PROPS_FEATURE.items() if owner == feature]
    wb = new_book()
    cover(wb, doc, f"受注管理システムの{feature}機能を構成するクラス・ファイルについて、責務・メソッド・プロパティを定義する。",
          ["対象：ASP.NET Core 版（基準版、名前空間 OrderManagement.Web）。",
           "クラスは機能をまたいで使うことがあるため、本書には本機能で使うメソッドのみ記載する。",
           "全オブジェクトの一覧・構成図・共通クラスは「共通設計書」を参照。他の言語版のレイヤー対応は docs/design.md 9.3 を参照。"],
          version=SPLIT_VERSION)
    history(wb, doc, [SPLIT_REVISION])
    labels = {"Controller": "Controller クラス", "Service": "Service クラス", "Repository": "Repository クラス", "JavaScript": "クライアントスクリプト"}
    toc(wb, doc, [("オブジェクト一覧", f"{feature}機能のクラス・ファイル")] + [(g, labels[g]) for g in groups] + [("Model", "Model クラス")])
    object_list_sheet(wb, doc, objs)
    for g, classes in groups.items():
        ws = grid_sheet(wb, g)
        r = header_block(ws, doc, g)
        for cname, methods in classes.items():
            r = class_section(ws, r, cname, methods)
    ws = grid_sheet(wb, "Model")
    r = header_block(ws, doc, "Model")
    for cname in models:
        r = props_section(ws, r, cname)
    finish(wb, path)
