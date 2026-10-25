# 受注管理システム サンプル（TypeScript / NestJS 版）

NestJS + TypeORM + PostgreSQL で作った、業務システムのサンプルです。
ASP.NET Core 版・Spring Boot 版・Django 版・Laravel 版と同じ画面・同じ動作になるように作っています。

| 項目 | 内容 |
| --- | --- |
| フレームワーク | NestJS 12（Express、Nunjucks テンプレート、Bootstrap 5）／ TypeScript 6・Node.js 24 |
| データベース | PostgreSQL 18（`localhost:5432`、データベース `order_management` のスキーマ `nestjs`） |
| データアクセス | TypeORM 1.1（エンティティ + リポジトリ + クエリビルダ）、ドライバは pg |
| 入力チェック | class-validator（デコレータで書く） |

NestJS は、DI（依存性の注入）・デコレータ・モジュール構成など、Spring Boot によく似た作りの Node.js 向けフレームワークです。
Spring 版と見比べると、`@Controller` `@Injectable` `@InjectRepository` などの書き方がほぼ対応しています。

## 機能

- **受注**：検索（受注番号・顧客・受注日・ステータス）、登録、変更、出荷済への更新、キャンセル
- **顧客マスタ / 商品マスタ**：検索、登録、編集、削除（論理削除）
- **トップ**：当月の受注件数・金額、未出荷件数、最近の受注

| 要素 | 実装箇所 |
| --- | --- |
| 動的な検索条件（入力された条件だけ絞り込む） | `src/orders/orders.service.ts` の `search`（クエリビルダに `andWhere` を追加） |
| ページング | `src/common/paging.ts` の `paginate`、`views/_macros.njk` の `pager` |
| トランザクション（ヘッダ＋明細） | `src/orders/orders.service.ts` の `dataSource.transaction` |
| 楽観的排他制御（version 列） | `src/common/optimistic-lock.ts` の `updateWithVersion` |
| 採番（シーケンス） | `src/orders/orders.service.ts` の `nextOrderNo`（`ORD-yyyyMMdd-00001`） |
| 入力チェック | `src/*/*.form.ts`（class-validator のデコレータ）、`src/common/validation.ts` |
| テーブル定義 | `db/02_create_tables.sql`（エンティティは `src/*/*.entity.ts`） |

## 構成

```
src/
  main.ts                 起動処理（テンプレート、セッション、CSRF 対策の設定）
  app.module.ts           DB 接続の設定と、各機能モジュールの登録
  home.controller.ts      トップ画面
  customers/ products/ orders/
    *.module.ts           機能ごとのモジュール（コントローラ・サービス・エンティティをまとめる）
    *.controller.ts       画面の処理
    *.service.ts          業務ロジック・トランザクション・排他制御
    *.entity.ts           テーブルとの対応付け（TypeORM）
    *.form.ts             検索条件・入力内容と入力チェック
  common/                 共通部品（ページング、入力チェック、flash、排他制御など）
views/                    画面（Nunjucks）
public/                   CSS・JavaScript
db/                       DB 作成スクリプト（setup.ps1 で一括実行）
```

処理の流れは `Controller → Service → Repository（TypeORM） → PostgreSQL` です。

## 動かし方

前提：Node.js 22 以上、PostgreSQL

```powershell
# 1. ライブラリ
npm install

# 2. テーブル・サンプルデータを作成（スキーマ nestjs のテーブルは作り直されます）
powershell -ExecutionPolicy Bypass -File db\setup.ps1

# 3. 起動（ソースを変更すると自動で再起動します）
npm run start:dev
```

ブラウザで <http://localhost:3000> を開きます。実行した SQL がコンソールに出力されます。

- ユーザー `orderapp`・データベース `order_management` は Django 版と共用です。
  まだ作っていない場合は `db\setup.ps1 -PostgresPassword <postgres のパスワード>` で一緒に作ります。
- 接続先を変えるとき：環境変数 `DB_HOST` `DB_PORT` `DB_NAME` `DB_USER` `DB_PASSWORD`（既定値は `src/app.module.ts`）。ポートは環境変数 `PORT`。

## 他の版との対応

| Spring 版 | NestJS 版 |
| --- | --- |
| `@Controller` + `@GetMapping("/Edit/{id}")` | `@Controller('Customers')` + `@Get('Edit/:id')` |
| `@Service` + コンストラクタインジェクション | `@Injectable()` + コンストラクタインジェクション |
| Thymeleaf | Nunjucks（`@Render('customers/index')`） |
| Bean Validation（`@NotBlank` `@Pattern`） | class-validator（`@IsNotEmpty` `@Matches`） |
| `@Transactional` | `dataSource.transaction(async (manager) => ...)` |
| Mapper XML の SQL | TypeORM のクエリビルダ・リポジトリ（SQL は TypeORM が生成） |
| `<if>` `<where>` | `if` + `query.andWhere(...)` |
| `RedirectAttributes`（flash） | express-session（`src/common/flash.ts`） |
| DDL スクリプト | DDL スクリプト（`db/02_create_tables.sql`） |

画面の URL（`/Orders`、`/Customers/Edit/1` など）と HTML・CSS・JavaScript は他の版と同じです。違いは次の点です。

- フォーム項目名・検索のクエリ文字列は Spring 版と同じキャメルケース（`customerCode`、`page`）、明細は `details[0][productId]` 形式。
- CSRF 対策：NestJS には標準の仕組みが無いため、Go 版と同じく、ブラウザが送る `Sec-Fetch-Site` / `Origin` ヘッダで他サイトからの POST を拒否しています（`src/main.ts`）。
- 検索は `ILIKE` で大文字小文字を区別しません。全角/半角・ひらがな/カタカナの同一視は再現していません（Django 版と同じ）。
- 入力エラーのときは、Spring 版と同じくリダイレクトせずにその場で画面を再表示します。

### class-validator の注意点

class-validator は、1 つの項目に付けた複数のデコレータを**ソース上の下から順に**評価します。
このサンプルでは「必須エラーのときは形式エラーを出さない」ようにするため、エラーになったチェックのうち
ソース上でいちばん上に書いたもののメッセージを表示しています（`src/common/validation.ts`）。

## サンプルとして省略していること

- ログイン認証・権限管理はありません。
- 消費税率は 10% 固定（`orders.service.ts` の `TAX_RATE_PERCENT`）、円未満切り捨てです。
- DB のパスワードとセッションの秘密鍵はソースに直接書いています。セッションはメモリに保存します（再起動で消えます）。
- エラー画面（404・500）は NestJS 標準の JSON のままです。
- 自動テストは含めていません。
