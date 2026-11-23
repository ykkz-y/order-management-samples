"""Excel 設計書を作り直す。python build_all.py [出力フォルダ]（省略時は docs/excel）"""
import os
import sys

import commonspec
import docs
import msgspec
import screens
import sqldef
import startup
import techspec
from data import FEATURES, folder_of

out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out, exist_ok=True)

# 機能に拠らない設計書
common_dir = os.path.join(out, "共通設計書")
os.makedirs(common_dir, exist_ok=True)
jobs = [
    ("01_共通設計書.xlsx", commonspec.common_spec),
    ("02_メッセージ定義一覧.xlsx", msgspec.message_def_spec),
    ("03_技術設計書.xlsx", techspec.tech_spec),
    ("04_テーブル定義書.xlsx", sqldef.table_spec),
    ("05_起動手順書.xlsx", startup.startup_spec),
]
for name, fn in jobs:
    fn(os.path.join(common_dir, name))
    print("created 共通設計書", name)

# 機能ごとのフォルダ。ファイル名は「機能ID_機能名_項番_設計書名」（Excel は同名のブックを同時に開けない）
feature_jobs = [
    ("01_処理仕様書", docs.process_spec),
    ("02_画面仕様書", screens.screen_spec),
    ("03_画面項目定義書", screens.item_spec),
    ("04_SQL定義書", sqldef.sql_spec),
    ("05_チェックマトリクス仕様書", docs.check_spec),
    ("06_帳票仕様書", docs.report_spec),
    ("07_オブジェクト仕様書", docs.object_spec),
]
for f in FEATURES:
    folder = os.path.join(out, folder_of(f))
    os.makedirs(folder, exist_ok=True)
    for name, fn in feature_jobs:
        fn(os.path.join(folder, f"{folder_of(f)}_{name}.xlsx"), f)
        print("created", folder_of(f), name)
