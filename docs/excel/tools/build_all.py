"""Excel 設計書を作り直す。python build_all.py [出力フォルダ]（省略時は docs/excel）"""
import os
import sys

import docs
import screens
import sqldef
import startup
import techspec

out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out, exist_ok=True)
jobs = [
    ("00_技術設計書.xlsx", techspec.tech_spec),
    ("01_処理仕様書.xlsx", docs.process_spec),
    ("02_画面仕様書.xlsx", screens.screen_spec),
    ("03_画面項目定義書.xlsx", screens.item_spec),
    ("04_SQL定義書.xlsx", sqldef.sql_spec),
    ("05_チェックマトリクス仕様書.xlsx", docs.check_spec),
    ("06_帳票仕様書.xlsx", docs.report_spec),
    ("07_オブジェクト仕様書.xlsx", docs.object_spec),
    ("08_テーブル定義書.xlsx", sqldef.table_spec),
    ("09_起動手順書.xlsx", startup.startup_spec),
]
for name, fn in jobs:
    fn(os.path.join(out, name))
    print("created", name)
