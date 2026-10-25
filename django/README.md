# 受注管理システム サンプル（Python / Django 版）

Django + PostgreSQL で作った、業務システムのサンプルです。
ASP.NET Core 版（`aspnet-core-sample`）、Spring Boot 版（`spring-sample`）と同じ画面・同じ動作になるように作っています。

| 項目 | 内容 |
| --- | --- |
| フレームワーク | Django 6.1（Django テンプレート、Bootstrap 5）／ Python 3.12 |
| データベース | PostgreSQL 18（`localhost:5432`、データベース `order_management`） |
| データアクセス | Django ORM（モデル + QuerySet）、ドライバは psycopg 3 |

## 機能

- **受注**：検索（受注番号・顧客・受注日・ステータス）、登録、変更、出荷済への更新、キャンセル
- **顧客マスタ / 商品マスタ**：検索、登録、編集、削除（論理削除）
- **トップ**：当月の受注件数・金額、未出荷件数、最近の受注

| 要素 | 実装箇所 |
| --- | --- |
| 動的な検索条件（入力された条件だけ絞り込む） | `sales/views.py` の `order_index`（QuerySet に `filter` を追加していく） |
| ページング | `sales/views.py` の `_paginate`（`Paginator`）、`templates/_pager.html` |
| トランザクション（ヘッダ＋明細） | `sales/services.py` の `@transaction.atomic` |
| 楽観的排他制御（version 列） | `sales/services.py` の `_update_with_version` |
| 採番（シーケンス） | `sales/services.py` の `_next_order_no`、`sales/migrations/0002_seq_order_no.py` |
| 入力チェック | `sales/forms.py`（明細行はフォームセット） |
| テーブル定義 | `sales/models.py` と `sales/migrations/`（マイグレーション） |

## 構成

```
config/                 プロジェクト設定（settings.py、urls.py）
sales/
  models.py             テーブル定義（顧客・商品・受注・受注明細）
  forms.py              検索条件と入力内容の検証
  services.py           業務ロジック・トランザクション・排他制御
  views.py , urls.py    画面の処理と URL
  migrations/           テーブル作成用のマイグレーション
  management/commands/  サンプルデータ投入コマンド（seed_data）
templates/              画面（Django テンプレート）
static/                 CSS・JavaScript
db/                     DB 作成スクリプト（setup.ps1 で一括実行）
```

処理の流れは `urls.py → views.py → services.py → models.py（ORM） → PostgreSQL` です。

## 動かし方

前提：Python 3.12 以上、PostgreSQL

```powershell
# 1. 仮想環境とライブラリ
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# 2. ユーザー orderapp・データベース・テーブル・サンプルデータを作成（既存のサンプルデータは入れ直されます）
powershell -ExecutionPolicy Bypass -File db\setup.ps1 -PostgresPassword <postgres のパスワード>

# 3. 起動
.\.venv\Scripts\python manage.py runserver 8000
```

ブラウザで <http://localhost:8000> を開きます。

- データだけ初期状態に戻すとき：`.\.venv\Scripts\python manage.py seed_data`
- 接続先を変えるとき：環境変数 `DB_HOST` `DB_PORT` `DB_NAME` `DB_USER` `DB_PASSWORD`（既定値は `config/settings.py`）

## 他の 2 つとの対応

| .NET 版 / Java 版 | Django 版 |
| --- | --- |
| Controller + Razor / Thymeleaf | `views.py` + `templates/` |
| Service（`BeginTransaction` / `@Transactional`） | `services.py`（`@transaction.atomic`） |
| Repository + SqlMap XML / Mapper XML の SQL | ORM の QuerySet（SQL は Django が生成） |
| 動的 SQL タグ（`<IsNotEmpty>` / `<if>`） | `if` 文で `queryset.filter(...)` を追加 |
| `UPDATE ... WHERE Version = @Version` | `filter(version=...).update(version=F('version') + 1)` |
| DDL スクリプト | `models.py` + マイグレーション |
| DataAnnotations / Bean Validation | `forms.py` |

画面の URL（`/Orders`、`/Customers/Edit/1` など）と HTML・CSS は他の 2 つと同じです。違いは次の点です。

- フォーム項目名・検索のクエリ文字列は Python の慣例に合わせてスネークケース（`customer_code`、`page`）。
- 静的ファイルの URL は `/static/` 配下。
- 受注明細の項目名は Django のフォームセット形式（`details-0-product_id`）。
- CSRF 対策は Django 標準の仕組みで有効（.NET 版と同じ、Java 版は未対応）。
- 検索は `icontains` / `istartswith` で大文字小文字を区別しません。全角/半角・ひらがな/カタカナの同一視は再現していません。

## サンプルとして省略していること

- ログイン認証・権限管理はありません（`django.contrib.auth` と管理サイトは無効にしています）。
- 消費税率は 10% 固定（`services.TAX_RATE`）、円未満切り捨てです。
- `SECRET_KEY` と DB のパスワードは設定ファイルに直接書いています。`DEBUG = True` のままです。
- 自動テストは含めていません。
