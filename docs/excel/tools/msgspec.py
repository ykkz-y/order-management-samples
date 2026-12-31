"""メッセージ定義一覧（共通設計書フォルダ。全メッセージの ID・文言・表示位置・使用箇所）"""
import re

from common import *
from data import FEATURES, MESSAGES, SCREENS
from docs import CHECKS
from events import EVENTS

DOC = "メッセージ定義一覧"
CREATED = (MSG_VERSION, MSG_DATE, "新規作成（共通設計書の「メッセージ一覧」シートを本書に移し、使用箇所・定義箇所を追加）")
MSG_ID = re.compile(r"(?:MSG|VAL)-[0-9A-Z]+")

# 凡例
ID_RULES = [
    ("MSG-11～19", "処理結果", "受注（F02）の処理結果。番台は機能の画面 ID の番台（SCR-1x）に合わせる"),
    ("MSG-21～29", "処理結果", "顧客マスタ（F03）の処理結果"),
    ("MSG-31～39", "処理結果", "商品マスタ（F04）の処理結果"),
    ("MSG-90～99", "業務エラー", "業務チェック・排他制御のエラー。機能をまたいで使うため、機能の番台とは分ける"),
    ("VAL-R＋連番", "入力チェック", "必須（Required）"),
    ("VAL-L＋連番", "入力チェック", "桁数（Length）"),
    ("VAL-F＋連番", "入力チェック", "文字種・形式（Format）"),
    ("VAL-N＋連番", "入力チェック", "数値範囲（Number）"),
]
KIND_DESC = [
    ("情報", "処理が正常に終わったことを知らせる。緑の枠（alert-success）"),
    ("エラー", "処理を中止し、入力の修正や再操作を促す。赤の枠（alert-danger）・赤字"),
    ("確認", "取り消せない操作の前に、続けるかどうかを利用者に確かめる。ブラウザの確認ダイアログ（confirm）"),
]
POSITIONS = [
    ("共通メッセージ領域", "共通レイアウト（SCR-00）のヘッダの下。更新系の処理の後、リダイレクト先の画面で 1 回だけ表示する（TempData）"),
    ("エラーサマリ", "入力画面の上部。項目に紐づかないエラーと、項目の下に出さない項目エラーを並べて表示する"),
    ("項目の下", "入力項目の直下に赤字で表示する。クライアント側チェック（jQuery Validation）とサーバー側チェックで同じ位置"),
    ("確認ダイアログ", "ブラウザ標準の confirm()。［OK］で処理を続け、［キャンセル］で送信しない"),
]
PARAM_RULES = [
    "{0}・{1}・{2} は置換パラメータ。実行時に値を埋めて表示する（C# の文字列補間・string.Format の書式）。",
    "入力チェック（VAL-）の {0} は項目名（モデルの Display 属性の名前）、{1}・{2} は検証属性の引数（最大文字数・下限・上限）。",
    "文言の句読点・全角半角は本書のとおりとする。数値は桁区切りを付けない（例：99999999）。",
]

# ID を付けていない表示: (種別, 表示内容, 条件, 表示位置, 画面, 定義箇所)
UNNUMBERED = [
    ("確認", "顧客「{顧客名}」を削除します。よろしいですか？", "顧客一覧で［削除］を押した", "確認ダイアログ", "SCR-21", "Views/Customers/Index.cshtml（data-confirm）"),
    ("確認", "商品「{商品名}」を削除します。よろしいですか？", "商品一覧で［削除］を押した", "確認ダイアログ", "SCR-31", "Views/Products/Index.cshtml（data-confirm）"),
    ("確認", "この受注を出荷済にします。よろしいですか？", "受注詳細で［出荷済にする］を押した", "確認ダイアログ", "SCR-12", "Views/Orders/Details.cshtml（data-confirm）"),
    ("確認", "この受注をキャンセルします。よろしいですか？", "受注詳細で［キャンセル］を押した", "確認ダイアログ", "SCR-12", "Views/Orders/Details.cshtml（data-confirm）"),
]
UNNUMBERED_TAIL = [
    ("エラー", "HTTP 404（本文なし。ブラウザ標準の表示）", "ID に該当するデータがない（マスタは削除済みも含む）", "画面全体", "SCR-12・13・22・32", "各 Controller（NotFound()）"),
    ("エラー", "Error. An error occurred while processing your request.（英語）", "上記以外の例外（DB 接続エラー等）。本番環境のみ。開発環境は例外ページ", "エラー画面（/Home/Error）", "全画面", "Views/Shared/Error.cshtml"),
]


def message_usage():
    """メッセージ ID → 表示する画面 ID（処理仕様書のイベントとチェックマトリクスから集める）"""
    used = {}
    for sid, evs in EVENTS.items():
        for e in evs:
            for _, text in e["steps"]:
                for mid in MSG_ID.findall(text):
                    used.setdefault(mid, set()).add(sid)
    for sid, checks in CHECKS.items():
        for c in checks:
            if MSG_ID.fullmatch(c[4]):
                used.setdefault(c[4], set()).add(sid)
    order = [s[0] for s in SCREENS]
    return {k: sorted(v, key=order.index) for k, v in used.items()}


def unnumbered_rows():
    rows = list(UNNUMBERED)
    for sid, checks in CHECKS.items():
        for c in checks:
            if c[4] == "―":
                rows.append(("エラー", c[5], f"{c[0]}：{c[3]}", c[7], sid, c[6]))
    return rows + UNNUMBERED_TAIL


def roomy(ws, r0, r1):
    """行数の多い行は、方眼の行高の見積り（1 行 13.5pt）では最終行が枠に掛かるので少し広げる"""
    for r in range(r0, r1):
        h = ws.row_dimensions[r].height
        if h and h > 50:
            ws.row_dimensions[r].height = h * 1.1


def message_def_spec(path):
    wb = new_book()
    cover(wb, DOC, "受注管理システムの画面に表示するメッセージ（処理結果・業務エラー・入力チェック・確認）について、ID・文言・表示位置・出力契機・使用箇所を定義する。",
          ["対象：ASP.NET Core 版（基準版）。「定義箇所」は基準版のソース上の場所。",
           "メッセージを追加・変更するときは、先に本書で ID を採番・文言を決めてから実装する。",
           "画面ごとのチェック条件は各機能の「チェックマトリクス仕様書」、メッセージを出す処理は「処理仕様書」を参照。"],
          version=MSG_VERSION, date=MSG_DATE)
    history(wb, DOC, created=CREATED, date=MSG_DATE)
    toc(wb, DOC, [("凡例", "メッセージ ID の体系・種別・表示位置・置換パラメータ"), ("メッセージ定義一覧", "全メッセージの ID・文言・表示位置・出力契機・定義箇所"),
                  ("使用箇所", "メッセージ × 機能・画面"), ("IDなしの表示", "確認ダイアログ・フレームワーク標準のメッセージなど")], date=MSG_DATE)

    def sheet(title):
        ws = grid_sheet(wb, title)
        return ws, header_block(ws, DOC, title, MSG_DATE)

    ws, r = sheet("凡例")
    r = section(ws, r, "メッセージ ID の体系")
    r = table(ws, r, [("ID", 9), ("区分", 9), ("内容", 46)], ID_RULES, center_cols=(0, 1))
    r += 1
    r = section(ws, r, "種別")
    r = table(ws, r, [("種別", 9), ("内容", 55)], KIND_DESC, center_cols=(0,))
    r += 1
    r = section(ws, r, "表示位置")
    r = table(ws, r, [("表示位置", 12), ("内容", 52)], POSITIONS)
    r += 1
    r = section(ws, r, "置換パラメータと表記")
    for t in PARAM_RULES:
        r = note(ws, r, "・" + t, 2)

    ws, r = sheet("メッセージ定義一覧")
    r = section(ws, r, "メッセージ定義一覧")
    end = table(ws, r, [("No", 2), ("メッセージID", 5), ("種別", 3), ("区分", 5), ("メッセージ", 14), ("パラメータ", 7),
                        ("表示位置", 9), ("出力契機", 8), ("定義箇所", 11)],
          [[str(i + 1), m["id"], m["kind"], m["cat"], m["text"], m["params"] or "―", m["pos"], m["trigger"], m["src"]]
           for i, m in enumerate(MESSAGES)], center_cols=(0, 1, 2, 3))
    roomy(ws, r, end)

    ws, r = sheet("使用箇所")
    r = section(ws, r, "メッセージ × 機能・画面")
    r = note(ws, r, "○＝その機能の画面で表示する。処理仕様書の処理詳細とチェックマトリクス仕様書のメッセージ ID から集計している。")
    used = message_usage()
    names = {s[0]: s[1] for s in SCREENS}
    feature_of = {sid: f["id"] for f in FEATURES for sid in f["screens"]}
    rows = []
    for m in MESSAGES:
        sids = used.get(m["id"], [])
        fids = {feature_of.get(s) for s in sids}
        rows.append([m["id"], m["text"]] + ["○" if f["id"] in fids else "" for f in FEATURES]
                    + ["\n".join(f"{s} {names[s]}" for s in sids) or "（未使用）"])
    end = table(ws, r, [("メッセージID", 5), ("メッセージ", 21)] + [(f"{f['id']} {f['name']}", 5) for f in FEATURES] + [("使用画面", 18)],
                rows, center_cols=(0, 2, 3, 4, 5))
    roomy(ws, r, end)

    ws, r = sheet("IDなしの表示")
    r = section(ws, r, "ID を付けていない表示")
    r = note(ws, r, "確認ダイアログの文言は View に、フレームワーク標準のメッセージは ASP.NET Core に組み込まれている。ID は付けず、文言を変えるときは定義箇所を直接直す。")
    table(ws, r, [("種別", 3), ("表示内容", 16), ("条件", 16), ("表示位置", 9), ("画面", 7), ("定義箇所", 13)],
          [list(x) for x in unnumbered_rows()], center_cols=(0,))
    finish(wb, path)
