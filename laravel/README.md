# 受注管理システム サンプル（PHP / Laravel 版）

Laravel + MySQL で作った、業務システムのサンプルです。
ASP.NET Core 版（`aspnet-core-sample`）、Spring Boot 版（`spring-sample`）、Django 版（`sample-django`）と
同じ画面・同じ動作になるように作っています。

| 項目 | 内容 |
| --- | --- |
| フレームワーク | Laravel 13（Blade テンプレート、Bootstrap 5）／ PHP 8.4 |
| データベース | MySQL 8.4（`127.0.0.1:3306`、データベース `order_management`） |
| データアクセス | Eloquent ORM（モデル + クエリビルダ） |

## 機能

- **受注**：検索（受注番号・顧客・受注日・ステータス）、登録、変更、出荷済への更新、キャンセル
- **顧客マスタ / 商品マスタ**：検索、登録、編集、削除（論理削除）
- **トップ**：当月の受注件数・金額、未出荷件数、最近の受注

| 要素 | 実装箇所 |
| --- | --- |
| 動的な検索条件（入力された条件だけ絞り込む） | `app/Http/Controllers/OrderController.php` の `index` |
| ページング | 各コントローラの `paginate()`、`resources/views/partials/pager.blade.php` |
| トランザクション（ヘッダ＋明細） | `app/Services/OrderService.php` の `DB::transaction` |
| 楽観的排他制御（version 列） | `app/Services/UpdatesWithVersion.php` |
| 採番 | `OrderService::nextOrderNo`（MySQL にシーケンスが無いため `seq_order_no` テーブルの AUTO_INCREMENT を使用） |
| 入力チェック | `app/Http/Requests/`（FormRequest） |
| テーブル定義 | `database/migrations/2026_10_04_000000_create_order_management_tables.php` |
| サンプルデータ | `database/seeders/DatabaseSeeder.php` |

## 構成（このサンプルで追加・変更したもの）

```
app/
  Enums/OrderStatus.php     受注ステータス
  Models/                   Eloquent モデル（顧客・商品・受注・受注明細）
  Http/Requests/            入力チェック
  Http/Controllers/         画面の処理
  Services/                 業務ロジック・トランザクション・排他制御
  Exceptions/               業務エラー・排他エラー
routes/web.php              URL の定義
resources/views/            画面（Blade テンプレート）
public/css, js, lib         CSS・JavaScript
database/migrations, seeders
db/                         DB 作成スクリプト（setup.ps1 で一括実行）
```

処理の流れは `routes/web.php → Controller（+ FormRequest） → Service → Model（Eloquent） → MySQL` です。

## 動かし方

前提：PHP 8.3 以上（拡張 pdo_mysql / mbstring / openssl / fileinfo）、Composer、MySQL 8

```powershell
# 1. ライブラリ
composer install

# 2. データベース・ユーザー・テーブル・サンプルデータを作成（テーブルはすべて作り直されます）
#    .env が無ければ .env.example から作成し、アプリケーションキーも生成します
powershell -ExecutionPolicy Bypass -File db\setup.ps1 -RootPassword <MySQL の root パスワード>

# 3. 起動
php artisan serve --port=8001
```

ブラウザで <http://localhost:8001> を開きます。

- データだけ初期状態に戻すとき：`php artisan migrate:fresh --seed`
- 接続先を変えるとき：`.env` の `DB_HOST` などを変更

### OneDrive 配下に置く場合の注意

OneDrive は同期フォルダに「読み取り専用」属性を付けます。PHP はこれを書き込み不可と判定するため、
`The ...\bootstrap\cache directory must be present and writable.` というエラーになります。
`db\setup.ps1` は `bootstrap\cache` と `storage` 配下の属性を外してから実行します。
あとで同じエラーが出た場合は、`db\setup.ps1` をもう一度実行してください。

## 他の 3 つとの対応

| .NET 版 / Java 版 | Django 版 | Laravel 版 |
| --- | --- | --- |
| Controller + Razor / Thymeleaf | `views.py` + テンプレート | Controller + Blade |
| DataAnnotations / Bean Validation | `forms.py` | FormRequest |
| Service（トランザクション） | `services.py`（`@transaction.atomic`） | Service（`DB::transaction`） |
| SqlMap / Mapper XML の SQL | ORM の QuerySet | Eloquent のクエリビルダ |
| DDL スクリプト | マイグレーション | マイグレーション |
| シーケンス | シーケンス | AUTO_INCREMENT の採番テーブル |

画面の URL（`/Orders`、`/Customers/Edit/1` など）と HTML・CSS・JavaScript は他と同じです。違いは次の点です。

- フォーム項目名・検索のクエリ文字列はスネークケース（`customer_code`、`page`）、明細は `details[0][product_id]` 形式。
- 入力エラー・業務エラーのときは、Laravel の標準どおり入力画面へリダイレクトして再表示します（画面の見え方は同じ）。
- CSRF 対策は Laravel 標準の仕組みで有効。
- 検索は照合順序 `utf8mb4_0900_as_ci` により、大文字小文字・全角半角・ひらがなカタカナを区別しません
  （SQL Server の既定に近い動作）。
- 単価は整数のみ受け付けます。

## サンプルとして省略していること

- ログイン認証・権限管理はありません。
- 消費税率は 10% 固定（`OrderService::TAX_RATE_PERCENT`）、円未満切り捨てです。
- 自動テストは含めていません。

## 雛形のまま残っている不要ファイル

`composer create-project` が生成したファイルのうち、このサンプルでは使っていないものが残っています。削除して構いません。

- `package.json`、`vite.config.js`、`.npmrc`、`resources/css/`、`resources/js/`（Node / Vite 用。このサンプルは `public/` の CSS・JS を直接使います）
- `resources/views/welcome.blade.php`
- `app/Models/User.php`、`database/factories/`、`config/auth.php`
- `database/migrations/0001_01_01_*.php`（users / cache / jobs テーブル。残っている間はマイグレーションで空のテーブルが作られます）
- `tests/Feature/ExampleTest.php`、`tests/Unit/ExampleTest.php`
- `AGENTS.md`、`CLAUDE.md`（Laravel 雛形に付属する AI エージェント向けの汎用手順書）
