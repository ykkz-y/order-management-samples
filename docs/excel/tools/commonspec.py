"""共通設計書（機能一覧など、機能に拠らない内容）"""
from common import *
from data import FEATURES, SCREENS, folder_of
from docs import OBJECTS, common_class_sheet, common_process_sheet, event_sheets, object_list_sheet, structure_sheet
from events import EVENTS
from screens import common_spec_sheet, item_sheet, screen_list_sheet, screen_sheet, transition_sheet
from sqldef import load_statements, sql_list_sheet


def feature_list_sheet(wb, doc):
    ws = grid_sheet(wb, "機能一覧")
    r = header_block(ws, doc, "機能一覧")
    r = section(ws, r, "機能一覧")
    r = note(ws, r, "機能ごとの設計書（処理仕様書～オブジェクト仕様書の 7 冊）は「設計書フォルダ」にある。イベント単位の一覧は「イベント一覧」シートを参照。")
    names = {s[0]: s[1] for s in SCREENS}
    rows = [[f["id"], f["name"], f["summary"], "\n".join(f"{sid} {names[sid]}" for sid in f["screens"]), folder_of(f)] for f in FEATURES]
    rows.append(["―", "共通", "全画面共通のヘッダ（メニュー）・メッセージ領域・フッタ、エラー画面", f"SCR-00 {names['SCR-00']}", "（本書）"])
    table(ws, r, [("機能ID", 5), ("機能名", 9), ("概要", 26), ("画面", 13), ("設計書フォルダ", 11)], rows, center_cols=(0,))


def common_spec(path):
    doc = "共通設計書"
    stmts = load_statements()
    wb = new_book()
    cover(wb, doc, "受注管理システムの機能一覧と、機能に拠らない仕様（画面遷移・共通仕様・共通処理・全体の一覧）を定義する。",
          ["対象：ASP.NET Core 版（基準版）。他の言語版も同じ画面・同じ動作で作っている（差異は docs/design.md 9 章）。",
           "機能ごとの設計書は、機能ごとのフォルダ（F01_トップ など）にある。メッセージは「メッセージ定義一覧」、技術スタックは「技術設計書」、テーブルは「テーブル定義書」を参照。"],
          version=MSG_VERSION)
    history(wb, doc, [SPLIT_REVISION, (MSG_VERSION, MSG_DATE, "メッセージ一覧", "「メッセージ定義一覧」（共通設計書フォルダ 02）に移動し、本書から削除")])
    toc(wb, doc, [("機能一覧", "機能と画面・設計書フォルダの対応"), ("イベント一覧", "全画面のイベントと使用 SQL"), ("CRUD図", "イベント × テーブル"),
                  ("画面一覧", "全画面の画面 ID・URL・概要"), ("画面遷移図", "画面間の遷移と契機"), ("共通仕様", "全画面共通の方針"),
                  ("SCR-00", "共通レイアウト：レイアウト"), ("SCR-00項目", "共通レイアウト：画面項目定義"), ("共通処理", "全機能共通の処理方針"),
                  ("SQL一覧", "全 SQL の一覧"), ("オブジェクト一覧", "全クラス・ファイル"),
                  ("構成図", "レイヤー構成と依存関係"), ("共通クラス", "機能に属さないクラスのメソッド・プロパティ")])

    feature_list_sheet(wb, doc)
    event_sheets(wb, doc, [s for s in SCREENS if s[0] in EVENTS])
    screen_list_sheet(wb, doc, SCREENS)
    transition_sheet(wb, doc)
    common_spec_sheet(wb, doc)
    layout = SCREENS[0]
    screen_sheet(wb, doc, layout, item_ref="「SCR-00項目」シートの項目 No.")
    item_sheet(wb, doc, layout, "SCR-00項目")
    common_process_sheet(wb, doc)
    sql_list_sheet(wb, doc, stmts)
    object_list_sheet(wb, doc, OBJECTS)
    structure_sheet(wb, doc)
    common_class_sheet(wb, doc)
    finish(wb, path)
