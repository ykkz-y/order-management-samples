"""SQL定義書（SqlMaps/*.xml をそのまま読み込む）とテーブル定義書"""
import html
import os
import re
import textwrap

from common import *
from data import FEATURES
from events import EVENTS

SQLMAP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", "..", "..", "aspnet-core", "src", "OrderManagement.Web", "SqlMaps")

# SQL ID → (SQL名, 種別, 呼出元, CRUD {テーブル: 文字})
SQL_META = {
    "Customer.SearchCondition": ("顧客検索条件（共通断片）", "断片", "Customer.Search / Count から Include", {}),
    "Customer.Search": ("顧客検索", "SELECT", "CustomerRepository.SearchAsync", {"M_Customer": "R"}),
    "Customer.Count": ("顧客検索件数", "SELECT", "CustomerRepository.CountAsync", {"M_Customer": "R"}),
    "Customer.GetAll": ("顧客全件取得（プルダウン用）", "SELECT", "CustomerRepository.GetAllAsync", {"M_Customer": "R"}),
    "Customer.GetById": ("顧客取得", "SELECT", "CustomerRepository.GetByIdAsync", {"M_Customer": "R"}),
    "Customer.CountByCode": ("顧客コード重複件数", "SELECT", "CustomerRepository.ExistsCodeAsync", {"M_Customer": "R"}),
    "Customer.Insert": ("顧客登録", "INSERT", "CustomerRepository.InsertAsync", {"M_Customer": "C"}),
    "Customer.Update": ("顧客更新", "UPDATE", "CustomerRepository.UpdateAsync", {"M_Customer": "U"}),
    "Customer.Delete": ("顧客削除（論理削除）", "UPDATE", "CustomerRepository.DeleteAsync", {"M_Customer": "D"}),
    "Product.SearchCondition": ("商品検索条件（共通断片）", "断片", "Product.Search / Count から Include", {}),
    "Product.Search": ("商品検索", "SELECT", "ProductRepository.SearchAsync", {"M_Product": "R"}),
    "Product.Count": ("商品検索件数", "SELECT", "ProductRepository.CountAsync", {"M_Product": "R"}),
    "Product.GetAll": ("商品全件取得（プルダウン用）", "SELECT", "ProductRepository.GetAllAsync", {"M_Product": "R"}),
    "Product.GetCategories": ("カテゴリ一覧取得", "SELECT", "ProductRepository.GetCategoriesAsync", {"M_Product": "R"}),
    "Product.GetById": ("商品取得", "SELECT", "ProductRepository.GetByIdAsync", {"M_Product": "R"}),
    "Product.CountByCode": ("商品コード重複件数", "SELECT", "ProductRepository.ExistsCodeAsync", {"M_Product": "R"}),
    "Product.Insert": ("商品登録", "INSERT", "ProductRepository.InsertAsync", {"M_Product": "C"}),
    "Product.Update": ("商品更新", "UPDATE", "ProductRepository.UpdateAsync", {"M_Product": "U"}),
    "Product.Delete": ("商品削除（論理削除）", "UPDATE", "ProductRepository.DeleteAsync", {"M_Product": "D"}),
    "Order.SearchCondition": ("受注検索条件（共通断片・動的 SQL）", "断片", "Order.Search / Count から Include", {}),
    "Order.Search": ("受注検索", "SELECT", "OrderRepository.SearchAsync", {"T_Order": "R", "M_Customer": "R"}),
    "Order.Count": ("受注検索件数", "SELECT", "OrderRepository.CountAsync", {"T_Order": "R"}),
    "Order.GetById": ("受注取得", "SELECT", "OrderRepository.GetByIdAsync", {"T_Order": "R", "M_Customer": "R"}),
    "Order.GetDetails": ("受注明細取得", "SELECT", "OrderRepository.GetDetailsAsync", {"T_OrderDetail": "R", "M_Product": "R"}),
    "Order.GetRecent": ("最近の受注取得", "SELECT", "OrderRepository.GetRecentAsync", {"T_Order": "R", "M_Customer": "R"}),
    "Order.GetDashboardSummary": ("トップ画面集計", "SELECT", "OrderRepository.GetDashboardSummaryAsync", {"T_Order": "R", "M_Customer": "R", "M_Product": "R"}),
    "Order.Insert": ("受注登録（受注番号採番）", "INSERT", "OrderRepository.InsertAsync", {"T_Order": "C", "Seq_OrderNo": "R"}),
    "Order.InsertDetail": ("受注明細登録", "INSERT", "OrderRepository.InsertDetailAsync", {"T_OrderDetail": "C"}),
    "Order.Update": ("受注更新", "UPDATE", "OrderRepository.UpdateAsync", {"T_Order": "U"}),
    "Order.UpdateStatus": ("受注ステータス更新", "UPDATE", "OrderRepository.UpdateStatusAsync", {"T_Order": "U"}),
    "Order.DeleteDetails": ("受注明細全件削除", "DELETE", "OrderRepository.DeleteDetailsAsync", {"T_OrderDetail": "D"}),
}

NOTES = {
    "Customer.SearchCondition": "入力された条件だけを WHERE に追加する（<IsNotEmpty>）。削除済みは常に除外。",
    "Customer.CountByCode": "削除済みも含めて数える（コードは削除後も再利用しない）。自分自身（CustomerId）は除く。登録時は CustomerId=0。",
    "Customer.Insert": "Version・IsDeleted・CreatedAt・UpdatedAt は既定値。採番された CustomerId を SCOPE_IDENTITY() で返す。",
    "Customer.Update": "楽観的排他制御。更新件数 0 なら呼出元で排他エラー（MSG-90）。",
    "Customer.Delete": "論理削除。更新件数 0 なら排他エラー（MSG-90）。",
    "Product.CountByCode": "Customer.CountByCode と同じ方針。",
    "Product.Update": "楽観的排他制御。更新件数 0 なら排他エラー（MSG-90）。",
    "Product.Delete": "論理削除。更新件数 0 なら排他エラー（MSG-90）。",
    "Order.SearchCondition": "<Where> は中の条件が 1 つでもあれば WHERE を付け、先頭の AND を取り除く。<IsNotEmpty> は空文字・NULL 以外、<IsNotNull> は NULL 以外のとき出力する。",
    "Order.Count": "顧客マスタとは結合しない（条件は T_Order の列のみ）。",
    "Order.GetDashboardSummary": "MonthStart＝当月 1 日、NextMonthStart＝翌月 1 日。キャンセル（Status=9）は当月実績から除く。",
    "Order.Insert": "受注番号＝'ORD-' ＋ 受注日(yyyyMMdd) ＋ '-' ＋ シーケンス値 5 桁ゼロ埋め。採番された OrderId を返す。",
    "Order.Update": "Status=0（受注）のときだけ更新できる。更新件数 0 なら排他エラー（MSG-90）として扱い、トランザクションをロールバックする。",
    "Order.UpdateStatus": "@Status に 1（出荷済）または 9（キャンセル）を渡す。Status=0 のときだけ更新できる。",
    "Order.DeleteDetails": "受注変更時、明細を入れ替えるために全件削除する（直後に InsertDetail で入れ直す）。",
}

PARAMS = {
    "CustomerId": ("INT", "顧客ID"), "CustomerCode": ("NVARCHAR(10)", "顧客コード"),
    "CustomerName": ("NVARCHAR(100)", "顧客名（検索時は顧客名・カナの条件）"), "CustomerKana": ("NVARCHAR(100)", "顧客名カナ"),
    "PostalCode": ("NVARCHAR(8)", "郵便番号"), "Address": ("NVARCHAR(200)", "住所"), "Tel": ("NVARCHAR(20)", "電話番号"),
    "Email": ("NVARCHAR(100)", "メールアドレス"), "Version": ("INT", "画面表示時のバージョン"),
    "Offset": ("INT", "読み飛ばし件数＝(Page−1)×PageSize"), "PageSize": ("INT", "1 ページの件数（10 固定）"),
    "ProductId": ("INT", "商品ID"), "ProductCode": ("NVARCHAR(10)", "商品コード"), "ProductName": ("NVARCHAR(100)", "商品名"),
    "Category": ("NVARCHAR(50)", "カテゴリ"), "UnitPrice": ("DECIMAL(12,0)", "単価"),
    "OrderId": ("INT", "受注ID"), "OrderNo": ("NVARCHAR(20)", "受注番号（検索時は部分一致の文字列）"),
    "OrderDate": ("DATE", "受注日"), "OrderDateFrom": ("DATE", "受注日（開始）"), "OrderDateTo": ("DATE", "受注日（終了）"),
    "Status": ("INT", "ステータス（0=受注／1=出荷済／9=キャンセル）"), "SubTotal": ("DECIMAL(14,0)", "小計"),
    "TaxAmount": ("DECIMAL(14,0)", "消費税"), "TotalAmount": ("DECIMAL(14,0)", "合計金額"), "Remarks": ("NVARCHAR(500)", "備考"),
    "RowNo": ("INT", "行番号"), "Quantity": ("INT", "数量"), "Amount": ("DECIMAL(14,0)", "金額"),
    "MonthStart": ("DATE", "当月 1 日"), "NextMonthStart": ("DATE", "翌月 1 日"),
}

SQL_FONT = "Consolas"


def load_statements():
    """[(scope, id, 本文行リスト, 説明コメント)]"""
    out = []
    for scope in ("Customer", "Product", "Order"):
        text = open(os.path.join(SQLMAP_DIR, f"{scope}.xml"), encoding="utf-8").read()
        for m in re.finditer(r'(?:<!--\s*(.*?)\s*-->\s*)?<Statement Id="(\w+)">(.*?)</Statement>', text, re.S):
            comment, sid, body = m.group(1), m.group(2), m.group(3)
            body = html.unescape(textwrap.dedent(body.strip("\n"))).rstrip()
            out.append((scope, sid, body.split("\n"), comment))
    return out


def params_of(lines, scope, sid, all_stmts):
    text = "\n".join(lines)
    if "<Include" in text:
        frag = next(l for s, i, l, _ in all_stmts if s == scope and i == "SearchCondition")
        text += "\n".join(frag)
    seen = []
    for p in re.findall(r"@(\w+)", text):
        if p not in seen:
            seen.append(p)
    return [p for p in seen if p not in ("Offset", "PageSize")] + [p for p in seen if p in ("Offset", "PageSize")]


def sql_ids(steps):
    ids = []
    for _, t in steps:
        for m in re.findall(r"(?:Customer|Product|Order)\.\w+", t):
            if m in SQL_META and m not in ids:
                ids.append(m)
    return ids


def feature_sql_ids(f):
    """機能のイベントが使う SQL ID。検索条件の共通断片は Search に付いていく"""
    ids = [i for sid in f["screens"] for e in EVENTS[sid] for i in sql_ids(e["steps"])]
    ids += [i.replace(".Search", ".SearchCondition") for i in ids if i.endswith(".Search")]
    return set(ids)


def feature_of_sql(key):
    return next(f["name"] for f in FEATURES if key in feature_sql_ids(f))


def sql_list_sheet(wb, doc, stmts):
    ws = grid_sheet(wb, "SQL一覧")
    r = header_block(ws, doc, "SQL一覧")
    r = section(ws, r, "SQL一覧")
    rows = []
    for i, (scope, sid, _, _) in enumerate(stmts):
        key = f"{scope}.{sid}"
        name, kind, caller, crud = SQL_META[key]
        rows.append([str(i + 1), key, name, kind, ", ".join(f"{t}({c})" for t, c in crud.items()), caller, feature_of_sql(key)])
    table(ws, r, [("No", 2), ("SQL ID", 12), ("SQL名", 13), ("種別", 4), ("対象テーブル（CRUD）", 13), ("呼出元", 15), ("機能", 5)], rows,
          center_cols=(0, 3))


SCOPES = {"Customer": "顧客マスタ", "Product": "商品マスタ", "Order": "受注"}


def sql_spec(path, f):
    doc = f"SQL定義書（{f['name']}）"
    all_stmts = load_statements()
    keys = feature_sql_ids(f)
    stmts = [st for st in all_stmts if f"{st[0]}.{st[1]}" in keys]
    scopes = [sc for sc in SCOPES if any(st[0] == sc for st in stmts)]
    wb = new_book()
    cover(wb, doc, f"受注管理システムの{f['name']}機能で実行する SQL（SmartSql の SqlMap に定義した Statement）の一覧と内容を定義する。",
          ["対象：ASP.NET Core 版（基準版、SQL Server）。SQL 本文は SqlMaps/*.xml から転記している。",
           "本機能で使う Statement のみ記載する。全 SQL の一覧は「共通設計書」の「SQL一覧」を参照。",
           "SQL ID は「Scope.Statement Id」。Repository は Scope と Id を指定して SQL を実行する。",
           "<Where> <IsNotEmpty> <IsNotNull> <Include> は SmartSql の動的 SQL タグ（iBATIS / MyBatis と同じ考え方）。"],
          version=SPLIT_VERSION)
    history(wb, doc, [SPLIT_REVISION])
    toc(wb, doc, [("SQL一覧", f"{f['name']}機能の SQL の一覧")] + [(sc, f"{SCOPES[sc]}（SqlMaps/{sc}.xml）") for sc in scopes])
    sql_list_sheet(wb, doc, stmts)

    for scope in scopes:
        ws = grid_sheet(wb, scope)
        r = header_block(ws, doc, f"{scope}（SqlMaps/{scope}.xml）")
        for s, sid, lines, comment in stmts:
            if s != scope:
                continue
            key = f"{scope}.{sid}"
            name, kind, caller, crud = SQL_META[key]
            r = section(ws, r, f"{key}　{name}")
            r = table(ws, r, [("SQL ID", 10), ("SQL名", 14), ("種別", 4), ("対象テーブル（CRUD）", 14), ("呼出元", 22)],
                      [[key, name, kind, ", ".join(f"{t}({c})" for t, c in crud.items()) or "―", caller]], center_cols=(2,))
            ps = params_of(lines, scope, sid, all_stmts)
            if ps:
                r = section(ws, r, "パラメータ", 2)
                r = table(ws, r, [("No", 2), ("パラメータ", 10), ("型", 8), ("説明", 44)],
                          [[str(i + 1), "@" + p, *PARAMS.get(p, ("", ""))] for i, p in enumerate(ps)], center_cols=(0,))
            r = section(ws, r, "SQL", 2)
            start = r
            for ln in lines:
                c = ws.cell(row=r, column=2, value=ln if ln.strip() else None)
                c.font = Font(name=SQL_FONT, size=9, color="1F3864" if ln.strip().startswith("<") else "000000")
                c.alignment = Alignment(wrap_text=False, vertical="center")
                r += 1
            for rr in range(start, r):
                for cc in range(2, NCOL + 1):
                    ws.cell(row=rr, column=cc).fill = PatternFill("solid", fgColor="F7F7F7")
                    ws.cell(row=rr, column=cc).border = Border(
                        left=THIN if cc == 2 else None, right=THIN if cc == NCOL else None,
                        top=THIN if rr == start else None, bottom=THIN if rr == r - 1 else None)
            note_text = NOTES.get(key) or comment
            if note_text:
                r = section(ws, r, "備考", 2)
                r = note(ws, r, note_text, 2, NCOL)
            r += 1
    finish(wb, path)
    return stmts


# ---------------------------------------------------------------- テーブル定義書

# (No, 論理名, 物理名, 型, 桁, NULL, PK, 既定値, 備考)
TABLES = [
    ("M_Customer", "顧客マスタ", "顧客の基本情報。論理削除。", [
        ("顧客ID", "CustomerId", "INT", "", "×", "1", "IDENTITY(1,1)", "自動採番"),
        ("顧客コード", "CustomerCode", "NVARCHAR", "10", "×", "", "", "一意（削除済み含む）。半角英数字"),
        ("顧客名", "CustomerName", "NVARCHAR", "100", "×", "", "", ""),
        ("顧客名カナ", "CustomerKana", "NVARCHAR", "100", "○", "", "", ""),
        ("郵便番号", "PostalCode", "NVARCHAR", "8", "○", "", "", "123-4567 形式"),
        ("住所", "Address", "NVARCHAR", "200", "○", "", "", ""),
        ("電話番号", "Tel", "NVARCHAR", "20", "○", "", "", "半角数字とハイフン"),
        ("メールアドレス", "Email", "NVARCHAR", "100", "○", "", "", ""),
        ("削除フラグ", "IsDeleted", "BIT", "", "×", "", "0", "0=有効、1=削除"),
        ("バージョン", "Version", "INT", "", "×", "", "1", "楽観的排他制御。更新のたびに +1"),
        ("登録日時", "CreatedAt", "DATETIME2", "0", "×", "", "SYSDATETIME()", ""),
        ("更新日時", "UpdatedAt", "DATETIME2", "0", "×", "", "SYSDATETIME()", "更新時に SYSDATETIME() を設定"),
    ], [("PK_M_Customer", "主キー", "CustomerId"), ("UQ_M_Customer_Code", "一意制約", "CustomerCode")]),
    ("M_Product", "商品マスタ", "商品の基本情報と標準単価。論理削除。", [
        ("商品ID", "ProductId", "INT", "", "×", "1", "IDENTITY(1,1)", "自動採番"),
        ("商品コード", "ProductCode", "NVARCHAR", "10", "×", "", "", "一意（削除済み含む）。半角英数字"),
        ("商品名", "ProductName", "NVARCHAR", "100", "×", "", "", ""),
        ("カテゴリ", "Category", "NVARCHAR", "50", "○", "", "", "自由入力"),
        ("単価", "UnitPrice", "DECIMAL", "12,0", "×", "", "", "受注明細の単価の初期値"),
        ("削除フラグ", "IsDeleted", "BIT", "", "×", "", "0", "0=有効、1=削除"),
        ("バージョン", "Version", "INT", "", "×", "", "1", "楽観的排他制御"),
        ("登録日時", "CreatedAt", "DATETIME2", "0", "×", "", "SYSDATETIME()", ""),
        ("更新日時", "UpdatedAt", "DATETIME2", "0", "×", "", "SYSDATETIME()", ""),
    ], [("PK_M_Product", "主キー", "ProductId"), ("UQ_M_Product_Code", "一意制約", "ProductCode")]),
    ("T_Order", "受注", "受注ヘッダ。削除しない（取消はステータス＝キャンセル）。", [
        ("受注ID", "OrderId", "INT", "", "×", "1", "IDENTITY(1,1)", "自動採番"),
        ("受注番号", "OrderNo", "NVARCHAR", "20", "×", "", "", "ORD-yyyyMMdd-nnnnn（Seq_OrderNo で採番）"),
        ("受注日", "OrderDate", "DATE", "", "×", "", "", ""),
        ("顧客ID", "CustomerId", "INT", "", "×", "", "", "FK → M_Customer"),
        ("ステータス", "Status", "INT", "", "×", "", "0", "0=受注、1=出荷済、9=キャンセル"),
        ("小計", "SubTotal", "DECIMAL", "14,0", "×", "", "", "明細金額の合計"),
        ("消費税", "TaxAmount", "DECIMAL", "14,0", "×", "", "", "floor(小計×10%)"),
        ("合計金額", "TotalAmount", "DECIMAL", "14,0", "×", "", "", "小計＋消費税"),
        ("備考", "Remarks", "NVARCHAR", "500", "○", "", "", ""),
        ("バージョン", "Version", "INT", "", "×", "", "1", "楽観的排他制御"),
        ("登録日時", "CreatedAt", "DATETIME2", "0", "×", "", "SYSDATETIME()", ""),
        ("更新日時", "UpdatedAt", "DATETIME2", "0", "×", "", "SYSDATETIME()", ""),
    ], [("PK_T_Order", "主キー", "OrderId"), ("UQ_T_Order_OrderNo", "一意制約", "OrderNo"),
        ("FK_T_Order_Customer", "外部キー", "CustomerId → M_Customer(CustomerId)"),
        ("CK_T_Order_Status", "チェック制約", "Status IN (0, 1, 9)"),
        ("IX_T_Order_OrderDate", "インデックス", "OrderDate"), ("IX_T_Order_CustomerId", "インデックス", "CustomerId")]),
    ("T_OrderDetail", "受注明細", "受注の明細行。受注変更時は全件削除して入れ直す。", [
        ("受注ID", "OrderId", "INT", "", "×", "1", "", "FK → T_Order"),
        ("行番号", "RowNo", "INT", "", "×", "2", "", "1 から連番"),
        ("商品ID", "ProductId", "INT", "", "×", "", "", "FK → M_Product"),
        ("単価", "UnitPrice", "DECIMAL", "12,0", "×", "", "", "受注時点の単価"),
        ("数量", "Quantity", "INT", "", "×", "", "", "1～9999"),
        ("金額", "Amount", "DECIMAL", "14,0", "×", "", "", "単価×数量"),
    ], [("PK_T_OrderDetail", "主キー", "OrderId, RowNo"),
        ("FK_T_OrderDetail_Order", "外部キー", "OrderId → T_Order(OrderId)"),
        ("FK_T_OrderDetail_Product", "外部キー", "ProductId → M_Product(ProductId)")]),
]


def table_spec(path):
    doc = "テーブル定義書"
    wb = new_book()
    cover(wb, doc, "受注管理システムのデータベース（テーブル・シーケンス）の定義を記載する。",
          ["対象：ASP.NET Core 版（SQL Server、データベース OrderManagement、スキーマ dbo）。DDL は db/02_create_tables.sql。",
           "他の版の物理名の違い（snake_case、Rails の規約名など）は docs/design.md 9.2 を参照。"])
    history(wb, doc)
    toc(wb, doc, [("テーブル一覧", "テーブル・シーケンスの一覧"), ("ER図", "テーブル間の関連")]
        + [(t[0], t[1]) for t in TABLES] + [("Seq_OrderNo", "受注番号シーケンス"), ("区分値", "コード値の定義")])
    ws = grid_sheet(wb, "テーブル一覧")
    r = header_block(ws, doc, "テーブル一覧")
    r = section(ws, r, "テーブル一覧")
    table(ws, r, [("No", 2), ("種別", 5), ("物理名", 10), ("論理名", 10), ("概要", 37)],
          [[str(i + 1), "テーブル", t[0], t[1], t[2]] for i, t in enumerate(TABLES)]
          + [["5", "シーケンス", "Seq_OrderNo", "受注番号シーケンス", "受注番号の連番部分を採番する"]], center_cols=(0, 1))

    ws = grid_sheet(wb, "ER図")
    r = header_block(ws, doc, "ER図")
    r = section(ws, r, "ER図（IE 記法の簡易表記）") + 1
    ent = PatternFill("solid", fgColor="E2EFDA")

    def entity(rr, c, name, cols):
        put(ws, rr, c, c + 13, name, fill=ent, bold=True, align="center")
        for i, t in enumerate(cols):
            put(ws, rr + 1 + i, c, c + 13, t, size=8)
    entity(r, 2, "M_Customer 顧客マスタ", ["PK CustomerId", "    CustomerCode (UQ)", "    CustomerName", "    …"])
    entity(r, 25, "T_Order 受注", ["PK OrderId", "    OrderNo (UQ)", "FK CustomerId", "    Status", "    …"])
    entity(r, 48, "T_OrderDetail 受注明細", ["PK OrderId (FK)", "PK RowNo", "FK ProductId", "    …"])
    entity(r + 8, 48, "M_Product 商品マスタ", ["PK ProductId", "    ProductCode (UQ)", "    …"])
    put(ws, r + 1, 16, 24, "1 ─────< 0..n", border=False, align="center")
    put(ws, r + 1, 39, 47, "1 ─────< 1..n", border=False, align="center")
    put(ws, r + 6, 52, 58, "0..n", border=False, align="center")
    put(ws, r + 7, 52, 58, "│ 1", border=False, align="center")
    r += 13
    r = note(ws, r, "顧客 1 件に対して受注は 0 件以上。受注 1 件に対して明細は 1 件以上（アプリで保証）。商品 1 件に対して明細は 0 件以上。", 2)

    cols = [("No", 2), ("論理名", 8), ("物理名", 9), ("データ型", 6), ("桁", 3), ("NULL", 3), ("PK", 2), ("既定値", 8), ("備考", 23)]
    for name, lname, desc, columns, cons in TABLES:
        ws = grid_sheet(wb, name)
        r = header_block(ws, doc, f"{name} {lname}")
        r = section(ws, r, "テーブル情報")
        r = table(ws, r, [("物理名", 10), ("論理名", 10), ("スキーマ", 6), ("概要", 38)], [[name, lname, "dbo", desc]])
        r += 1
        r = section(ws, r, "列定義")
        r = table(ws, r, cols, [[str(i + 1), *c] for i, c in enumerate(columns)], center_cols=(0, 4, 5, 6))
        r += 1
        r = section(ws, r, "制約・インデックス")
        table(ws, r, [("No", 2), ("名前", 14), ("種類", 8), ("対象列・内容", 40)],
              [[str(i + 1), *c] for i, c in enumerate(cons)], center_cols=(0,))
    ws = grid_sheet(wb, "Seq_OrderNo")
    r = header_block(ws, doc, "Seq_OrderNo 受注番号シーケンス")
    r = section(ws, r, "シーケンス定義")
    r = table(ws, r, [("物理名", 10), ("型", 5), ("開始値", 5), ("増分", 5), ("備考", 39)],
              [["Seq_OrderNo", "INT", "1", "1", "日付が変わってもリセットしない。受注番号＝'ORD-' ＋ 受注日(yyyyMMdd) ＋ '-' ＋ 値の 5 桁ゼロ埋め"]])
    ws = grid_sheet(wb, "区分値")
    r = header_block(ws, doc, "区分値")
    r = section(ws, r, "区分値")
    table(ws, r, [("区分", 10), ("テーブル.列", 12), ("値", 4), ("名称", 8), ("備考", 30)], [
        ["受注ステータス", "T_Order.Status", "0", "受注", "変更・出荷済・キャンセルが可能"],
        ["", "", "1", "出荷済", "以後変更不可"],
        ["", "", "9", "キャンセル", "以後変更不可。当月実績から除外"],
        ["削除フラグ", "M_Customer.IsDeleted\nM_Product.IsDeleted", "0", "有効", ""],
        ["", "", "1", "削除", "論理削除。画面に表示しない"],
    ], center_cols=(2,))
    finish(wb, path)
