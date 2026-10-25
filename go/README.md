# 受注管理システム サンプル（Go 版）

Go + PostgreSQL で作った、業務システムのサンプルです。
ASP.NET Core 版・Spring Boot 版・Django 版・Laravel 版と同じ画面・同じ動作になるように作っています。

| 項目 | 内容 |
| --- | --- |
| フレームワーク | なし（標準ライブラリの `net/http`・`html/template`、Bootstrap 5）／ Go 1.25 以上 |
| データベース | PostgreSQL 18（`localhost:5432`、データベース `order_management` のスキーマ `go`） |
| データアクセス | [pgx](https://github.com/jackc/pgx) v5（SQL を直接書く） |

Go では Web フレームワークを使わず、標準ライブラリだけで作るのが一般的です。
外部ライブラリは PostgreSQL のドライバ（pgx）だけで、ルーティング・テンプレート・CSRF 対策はすべて標準ライブラリです。
他の版でフレームワークが自動でやっていること（入力値の変換、セッション、エラー時の画面遷移など）も、すべてコードに書いてあります。

## 機能

- **受注**：検索（受注番号・顧客・受注日・ステータス）、登録、変更、出荷済への更新、キャンセル
- **顧客マスタ / 商品マスタ**：検索、登録、編集、削除（論理削除）
- **トップ**：当月の受注件数・金額、未出荷件数、最近の受注

| 要素 | 実装箇所 |
| --- | --- |
| 動的 SQL（入力された条件だけを WHERE に追加） | `internal/repository/order.go` の `Search`（`if` で条件を追加） |
| ページング | `LIMIT ... OFFSET`、`internal/repository/db.go` の `selectPage`、`internal/model/page.go` |
| トランザクション（ヘッダ＋明細） | `internal/service/order.go` の `pgx.BeginFunc` |
| 楽観的排他制御（version 列） | 各リポジトリの `Update` / `Delete`（`WHERE version = @version`）、`internal/service/errors.go` |
| 採番（シーケンス） | `internal/repository/order.go` の `Insert`（`ORD-yyyyMMdd-00001`） |
| 入力チェック | `internal/web/forms.go` の `Validate`（`if` 文で 1 つずつチェック） |
| CSRF 対策 | `internal/web/server.go` の `http.NewCrossOriginProtection`（Go 1.25 で標準ライブラリに追加） |
| 処理結果メッセージ（flash） | `internal/web/flash.go`（標準ライブラリにセッションが無いため Cookie で受け渡す） |

## 構成

```
main.go                 起動処理（DB 接続、SQL ログ、HTTP サーバー）
internal/
  model/                テーブルの行・検索条件・ページの型
  repository/           SQL を実行する層（Spring 版の Mapper XML に相当）
  service/              業務ロジック・トランザクション・排他制御
  web/                  URL と処理の対応付け（server.go）、画面の処理、入力チェック（forms.go）
templates/              画面（html/template）
static/                 CSS・JavaScript（実行ファイルに埋め込む）
db/                     DB 作成スクリプト（setup.ps1 で一括実行）
```

処理の流れは `web（ハンドラ） → service → repository（SQL） → PostgreSQL` です。
トランザクションの中では、トランザクション（`pgx.Tx`）を渡して作ったリポジトリを使います（`service/order.go` の `Create`）。

## 動かし方

前提：Go 1.25 以上、PostgreSQL

```powershell
# 1. テーブル・サンプルデータを作成（スキーマ go のテーブルは作り直されます）
powershell -ExecutionPolicy Bypass -File db\setup.ps1

# 2. 起動（初回はライブラリをダウンロードします）
go run .
```

ブラウザで <http://localhost:8002> を開きます。実行した SQL とパラメータがコンソールに出力されます。

- ユーザー `orderapp`・データベース `order_management` は Django 版と共用です。
  まだ作っていない場合は `db\setup.ps1 -PostgresPassword <postgres のパスワード>` で一緒に作ります。
- 接続先を変えるとき：環境変数 `DATABASE_URL`（既定値は `main.go`）。待ち受けアドレスは環境変数 `ADDR`（既定 `localhost:8002`）。
- 実行ファイルを作るとき：`go build` で `ordermanagement.exe` ができます。テンプレートと CSS・JavaScript は実行ファイルに埋め込まれるので、この 1 ファイルだけで動きます。

## 他の版との対応

| Spring 版 | Laravel 版 | Go 版 |
| --- | --- | --- |
| Controller + Thymeleaf | Controller + Blade | `internal/web` のハンドラ + `html/template` |
| `@GetMapping("/Edit/{id}")` | `routes/web.php` | `mux.HandleFunc("GET /Customers/Edit/{id}", ...)`（`server.go`） |
| Bean Validation | FormRequest | `forms.go` の `Validate`（自分で書く） |
| `@Transactional` | `DB::transaction` | `pgx.BeginFunc` |
| Mapper XML の SQL | Eloquent | `internal/repository` の SQL（文字列で書く） |
| `<if>` `<where>` | `if` + `$query->where()` | `if` + `append(where, ...)` |
| `#{customerId}` | ― | `@customerId`（pgx の名前付き引数） |
| `RedirectAttributes`（flash） | `session()->flash()` | Cookie（`flash.go`） |
| DDL スクリプト | マイグレーション | DDL スクリプト（`db/02_create_tables.sql`） |

画面の URL（`/Orders`、`/Customers/Edit/1` など）と HTML・CSS・JavaScript は他の版と同じです。違いは次の点です。

- フォーム項目名・検索のクエリ文字列は Laravel 版と同じスネークケース（`customer_code`、`page`）、明細は `details[0][product_id]` 形式。
- CSRF 対策はトークンではなく、ブラウザが送る `Sec-Fetch-Site` / `Origin` ヘッダで他サイトからの POST を拒否する方式。
- 検索は `ILIKE` で大文字小文字を区別しません。全角/半角・ひらがな/カタカナの同一視は再現していません（Django 版と同じ）。
- 入力エラーのときは、Spring 版と同じくリダイレクトせずにその場で画面を再表示します。

## サンプルとして省略していること

- ログイン認証・権限管理はありません。
- 消費税率は 10% 固定（`service.TaxRatePercent`）、円未満切り捨てです。
- DB のパスワードは `main.go` に既定値として直接書いています。
- flash メッセージの Cookie は署名していません（表示する文字列を受け渡すだけのため）。
- 自動テストは含めていません。
