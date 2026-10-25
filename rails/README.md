# 受注管理システム サンプル（Ruby on Rails 版）

Ruby on Rails + PostgreSQL で作った、業務システムのサンプルです。
ASP.NET Core 版・Spring Boot 版・Django 版・Laravel 版と同じ画面・同じ動作になるように作っています。

| 項目 | 内容 |
| --- | --- |
| フレームワーク | Ruby on Rails 8.1（ERB テンプレート、Bootstrap 5）／ Ruby 3.4 |
| データベース | PostgreSQL 18（`localhost:5432`、データベース `order_management` のスキーマ `rails`） |
| データアクセス | Active Record（モデル + マイグレーション） |

Rails は「設定より規約（Convention over Configuration）」の考え方を広めたフレームワークで、Laravel や Django もその影響を受けています。
このサンプルでは、規約に従うことでどこまでコードを書かずに済むかが見えるように、他の版と次の点を変えています。

- **テーブル・列の名前を Rails の規約に合わせる**（`customers`、主キー `id`、`created_at` / `updated_at`）。
  モデルにテーブル名や主キーの設定を書く必要がありません。
- **楽観的排他制御の列名を `lock_version` にする**。この名前の列があるだけで、Rails が更新時に
  `WHERE lock_version = ?` を付け、更新件数が 0 なら `ActiveRecord::StaleObjectError` を発生させます。
- **サービス層を作らない**。Rails の慣例どおり、入力チェック・金額計算・採番はモデルに書きます。

アプリケーションのコード量（空行を除く。画面テンプレート・静的ファイル・サンプルデータを除く）は、
Go 版 約 1,800 行、NestJS 版 約 1,700 行、Laravel 版 約 1,000 行に対して、Rails 版は約 500 行です。

## 機能

- **受注**：検索（受注番号・顧客・受注日・ステータス）、登録、変更、出荷済への更新、キャンセル
- **顧客マスタ / 商品マスタ**：検索、登録、編集、削除（論理削除）
- **トップ**：当月の受注件数・金額、未出荷件数、最近の受注

| 要素 | 実装箇所 |
| --- | --- |
| 動的な検索条件（入力された条件だけ絞り込む） | `app/controllers/orders_controller.rb` の `index`（`orders.where(...)` を追加していく） |
| ページング | `app/models/page.rb`、`app/views/shared/_pager.html.erb` |
| トランザクション（ヘッダ＋明細） | `Order#save`（`has_many :details, autosave: true` で明細も同じトランザクションで保存される） |
| 楽観的排他制御（lock_version 列） | Rails が自動で行う。エラー時の処理は各コントローラの `rescue ActiveRecord::StaleObjectError` |
| 採番 | `app/models/order.rb` の `assign_order_no`（`before_create` コールバック） |
| 金額計算 | `app/models/order.rb` の `calculate_amounts`（`before_save` コールバック） |
| 入力チェック | 各モデルの `validates`（コード重複は `uniqueness`） |
| テーブル定義 | `db/migrate/`（マイグレーション）、`db/schema.rb`（マイグレーションの結果から自動生成） |
| サンプルデータ | `db/seeds.rb` |

## 構成

```
app/
  models/                 モデル（入力チェック・業務ロジック）
  controllers/            画面の処理
  views/                  画面（ERB）。shared/ は共通部品
  helpers/                画面で使う関数（金額の表示、エラー表示など）
config/routes.rb          URL の定義
config/database.yml       DB 接続の設定
db/migrate/               テーブル定義（マイグレーション）
db/seeds.rb               サンプルデータ
db/setup.ps1, db/sql/     DB 作成スクリプト
public/css, js, lib       CSS・JavaScript
```

処理の流れは `config/routes.rb → Controller → Model（Active Record） → PostgreSQL` です。

## 動かし方

前提：Ruby 3.4（Windows は RubyInstaller の Devkit 付き）、PostgreSQL

```powershell
# 1. ライブラリ
bundle install

# 2. テーブル・サンプルデータを作成（スキーマ rails は作り直されます）
powershell -ExecutionPolicy Bypass -File db\setup.ps1

# 3. 起動
ruby bin\rails server -p 3001
```

ブラウザで <http://localhost:3001> を開きます。実行した SQL はコンソールと `log/development.log` に出力されます。

- ユーザー `orderapp`・データベース `order_management` は Django 版と共用です。
  まだ作っていない場合は `db\setup.ps1 -PostgresPassword <postgres のパスワード>` で一緒に作ります。
- 接続先を変えるとき：環境変数 `DB_HOST` `DB_PORT` `DB_NAME` `DB_USER` `DB_PASSWORD`（既定値は `config/database.yml`）。

> **注意**：データベースを他の版と共用しているため、`bin/rails db:drop` `db:reset` `db:setup` は使わないでください
> （データベースごと削除・作り直しされ、他の版のテーブルも消えます）。初期状態に戻すときは `db\setup.ps1` を使います。
> `db\setup.ps1` はスキーマ `rails` だけを削除し、`bin/rails db:migrate`（空のデータベースでは `db/schema.rb` を読み込む）と `db:seed` を実行します。

## 他の版との対応

| Laravel 版 | Django 版 | Rails 版 |
| --- | --- | --- |
| Controller + Blade | `views.py` + テンプレート | Controller + ERB |
| FormRequest | `forms.py` | モデルの `validates` |
| Service（`DB::transaction`） | `services.py`（`@transaction.atomic`） | モデル（`save` が自動でトランザクション） |
| `UpdatesWithVersion`（自作） | `_update_with_version`（自作） | `lock_version` 列（Rails 標準） |
| Eloquent | Django ORM | Active Record |
| マイグレーション + Seeder | マイグレーション + `seed_data` | マイグレーション + `db/seeds.rb` |
| 採番テーブル（AUTO_INCREMENT） | シーケンス | 採番テーブル（`order_no_sequences`） |

画面の URL（`/Orders`、`/Customers/Edit/1` など）と HTML・CSS・JavaScript は他の版と同じです。違いは次の点です。

- 編集画面の項目名は Rails のフォームヘルパー（`form_with`）の形式（`customer[customer_code]`、id は `customer_customer_code`）。
  検索のクエリ文字列はスネークケース（`customer_code`、`page`）、明細は `details[0][product_id]` 形式。
- 排他制御用の値は `lock_version`（0 始まり）。他の版の `version` は 1 始まり。
- コード重複のエラーは、画面の先頭ではなく顧客コード・商品コードの欄の下に表示します（`uniqueness` による入力チェックのため）。
- 受注で必須項目と明細の両方が未入力のときは、「明細を1行以上入力してください。」も同時に表示します（明細の有無もモデルの入力チェックで行うため）。
- 採番は、Rails の `db/schema.rb` が単独のシーケンスを出力できないため、Laravel 版と同じく採番用テーブルの id を使います。
- 日時は UTC で保存し、画面では日本時間（`config.time_zone = "Tokyo"`）で表示します（Rails の標準）。
- CSRF 対策は Rails 標準の仕組み（フォームごとのトークン）で有効。
- 検索は `ILIKE` で大文字小文字を区別しません。全角/半角・ひらがな/カタカナの同一視は再現していません（Django 版と同じ）。

## サンプルとして省略していること

- ログイン認証・権限管理はありません。
- 消費税率は 10% 固定（`Order::TAX_RATE_PERCENT`）、円未満切り捨てです。
- DB のパスワードは `config/database.yml` に既定値として直接書いています。
- 自動テストは含めていません。
