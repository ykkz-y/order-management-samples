# Excel 設計書の生成スクリプト

`docs/excel/*.xlsx`（10 冊）を作るスクリプトです。内容を変えるときは Excel を手で直さず、ここを直して作り直します。

```powershell
python docs\excel\tools\build_all.py            # docs\excel に上書き出力
python docs\excel\tools\build_all.py 出力フォルダ  # 別の場所に出力
```

前提：Python 3.12 以上、openpyxl。SQL定義書は `aspnet-core/src/OrderManagement.Web/SqlMaps/*.xml` を読み込みます。

| ファイル | 内容 |
| --- | --- |
| `build_all.py` | 10 冊をまとめて作る入口 |
| `common.py` | 共通部品（方眼紙、表紙、改訂履歴、ヘッダ枠、表、画面モックの描画）。作成者・作成日・版数もここ |
| `data.py` | 画面一覧・画面項目・メッセージ |
| `events.py` | 画面イベントと処理手順（画面仕様書・処理仕様書で共用） |
| `screens.py` | 画面仕様書・画面項目定義書（画面モックの配置もここ） |
| `docs.py` | 処理仕様書・チェックマトリクス仕様書・帳票仕様書・オブジェクト仕様書 |
| `sqldef.py` | SQL定義書・テーブル定義書 |
| `techspec.py` | 技術設計書（版ごとの技術スタック・システム構成・実装方式比較）。バージョンはここに直接書いているので、ライブラリを上げたら更新する |
| `startup.py` | 起動手順書（DBMS の起動・停止、版ごとの初回準備・起動・停止・データ初期化、トラブル対応） |
| `render.py` / `render.ps1` | 見た目の確認用。指定シートを Excel で PDF にし、PNG に変換する（Excel と pymupdf が必要） |
