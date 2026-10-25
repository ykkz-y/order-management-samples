---
title: 受注管理システム 設計書
target: d:\git\sample\ 配下の 7 版（aspnet-core / spring / django / laravel / go / nestjs / rails）
baseline: aspnet-core（最初に作った版。他の版はこれと同じ画面・同じ動作になるように作っている）
excluded: sakura-memocalc（サクラエディタ用マクロ。受注管理とは無関係）
updated: 2026-10-25
---

# 受注管理システム 設計書

## 0. この文書の読み方

- 1 章〜8 章は **全版共通の仕様**。基準版（aspnet-core）のソースから起こしている。
- 9 章は **版ごとの実装の対応表と差分**。共通仕様と違う点はすべて 9 章に書く。
- 仕様の各項目には ID を付けている（`SCR-` 画面、`URL-` エンドポイント、`TBL-` テーブル、`VAL-` 入力チェック、`BR-` 業務ルール、`MSG-` メッセージ）。
  修正依頼や新しい版の追加では、この ID で指して参照する。
- 名前の表記：論理名（日本語）／基準版の物理名（PascalCase）を併記する。他の版の物理名は 9 章。
- 「必ず」「しない」と書いたものは全版で守る仕様。新しい版を足すときも同じ動作にする。

---

## 1. システム概要

| 項目 | 内容 |
| --- | --- |
| 目的 | 同じ業務アプリを複数の言語・フレームワークで作り、書き方の違いを見比べる |
| 業務 | 受注（ヘッダ＋明細）の登録・変更・出荷・キャンセル、顧客マスタ・商品マスタの保守 |
| 利用者 | 1 種類（ログイン・権限なし） |
| 画面方式 | サーバーサイドで HTML を生成する MPA。Bootstrap 5 + 少量の素の JavaScript |
| 文字コード | UTF-8、画面は日本語のみ |
| 通貨 | 円、整数（小数なし） |

### 1.1 機能一覧

| 機能 | 内容 |
| --- | --- |
| トップ | 当月の受注件数・受注金額、未出荷件数、マスタ件数、最近の受注 5 件 |
| 受注 | 検索、詳細表示、登録、変更、出荷済にする、キャンセル |
| 顧客マスタ | 検索、登録、編集、削除（論理削除） |
| 商品マスタ | 検索、登録、編集、削除（論理削除） |

### 1.2 サンプルとして意図的に作らないもの

- ログイン認証・権限管理
- 消費税率の設定（10% 固定、円未満切り捨て）
- 自動テスト（spring に雛形の起動テストがあるのみ）
- 監査ログ・操作履歴、帳票出力、CSV 入出力
- 物理削除（マスタは論理削除のみ。受注は削除機能なし）

---

## 2. アーキテクチャ

### 2.1 レイヤー構成（基準版）

```
ブラウザ
  │ HTTP（GET＝表示・検索、POST＝更新系）
  ▼
Controller      URL の受付、入力チェック結果の判定、画面遷移、flash メッセージ
  ▼
Service         業務ルール、金額計算、トランザクション、排他エラーの判定
  ▼
Repository      SQL の実行（SqlMap XML の Statement を呼ぶ）
  ▼
DB
```

- 版によって層の名前と数が違う（例：rails は Service 層を作らずモデルに書く）。9 章を参照。
- **Controller は DB を直接触らない。トランザクションは Service（rails はモデル）で張る。**

### 2.2 共通の設計方針

| ID | 方針 |
| --- | --- |
| ARC-01 | 更新系はすべて POST。成功したら一覧または詳細へリダイレクトする（PRG パターン） |
| ARC-02 | 処理結果メッセージはリダイレクト先で 1 回だけ表示する（flash / TempData） |
| ARC-03 | 入力チェックエラー・業務エラーは入力画面を再表示し、入力値を残す |
| ARC-04 | 更新・削除・状態変更は楽観的排他制御（version 列）を必ず行う |
| ARC-05 | 受注ヘッダと明細は 1 トランザクションで更新する |
| ARC-06 | 金額はサーバー側で再計算した値を保存する。画面の JavaScript の計算結果は表示用のみ |
| ARC-07 | 検索条件は GET のクエリ文字列で渡す（URL を共有・再読込できる） |
| ARC-08 | URL・HTML 構造・CSS・JavaScript は全版で同じにする（項目名の書式だけ版の慣例に合わせる） |

---

## 3. データ設計

### 3.1 ER 図

```mermaid
erDiagram
    M_Customer ||--o{ T_Order : "1 顧客 : n 受注"
    T_Order ||--|{ T_OrderDetail : "1 受注 : 1..n 明細"
    M_Product ||--o{ T_OrderDetail : "1 商品 : n 明細"
```

### 3.2 共通の列規約

| 列 | 型 | 意味 |
| --- | --- | --- |
| IsDeleted | BIT, 既定 0 | 論理削除フラグ（マスタのみ） |
| Version | INT, 既定 1 | 楽観的排他制御用。更新のたびに +1 |
| CreatedAt | DATETIME2(0), 既定 現在日時 | 登録日時 |
| UpdatedAt | DATETIME2(0), 既定 現在日時 | 更新日時。UPDATE 時に現在日時を設定 |

### 3.3 TBL-01 顧客マスタ M_Customer

| 列 | 論理名 | 型 | NULL | 制約・備考 |
| --- | --- | --- | --- | --- |
| CustomerId | 顧客ID | INT IDENTITY | × | PK |
| CustomerCode | 顧客コード | NVARCHAR(10) | × | UNIQUE（削除済みも含めて一意） |
| CustomerName | 顧客名 | NVARCHAR(100) | × | |
| CustomerKana | 顧客名カナ | NVARCHAR(100) | ○ | |
| PostalCode | 郵便番号 | NVARCHAR(8) | ○ | `123-4567` 形式 |
| Address | 住所 | NVARCHAR(200) | ○ | |
| Tel | 電話番号 | NVARCHAR(20) | ○ | |
| Email | メールアドレス | NVARCHAR(100) | ○ | |
| IsDeleted / Version / CreatedAt / UpdatedAt | | | × | 3.2 参照 |

### 3.4 TBL-02 商品マスタ M_Product

| 列 | 論理名 | 型 | NULL | 制約・備考 |
| --- | --- | --- | --- | --- |
| ProductId | 商品ID | INT IDENTITY | × | PK |
| ProductCode | 商品コード | NVARCHAR(10) | × | UNIQUE（削除済みも含めて一意） |
| ProductName | 商品名 | NVARCHAR(100) | × | |
| Category | カテゴリ | NVARCHAR(50) | ○ | 自由入力。検索のプルダウンは登録済みの値から作る |
| UnitPrice | 単価 | DECIMAL(12,0) | × | 受注明細の単価の初期値 |
| IsDeleted / Version / CreatedAt / UpdatedAt | | | × | 3.2 参照 |

### 3.5 TBL-03 受注 T_Order（ヘッダ）

| 列 | 論理名 | 型 | NULL | 制約・備考 |
| --- | --- | --- | --- | --- |
| OrderId | 受注ID | INT IDENTITY | × | PK |
| OrderNo | 受注番号 | NVARCHAR(20) | × | UNIQUE。採番は BR-11 |
| OrderDate | 受注日 | DATE | × | INDEX |
| CustomerId | 顧客ID | INT | × | FK → M_Customer。INDEX |
| Status | ステータス | INT, 既定 0 | × | CHECK (0, 1, 9)。3.8 参照 |
| SubTotal | 小計 | DECIMAL(14,0) | × | 明細金額の合計 |
| TaxAmount | 消費税 | DECIMAL(14,0) | × | BR-13 |
| TotalAmount | 合計金額 | DECIMAL(14,0) | × | SubTotal + TaxAmount |
| Remarks | 備考 | NVARCHAR(500) | ○ | |
| Version / CreatedAt / UpdatedAt | | | × | 3.2 参照（IsDeleted は無い） |

### 3.6 TBL-04 受注明細 T_OrderDetail

| 列 | 論理名 | 型 | NULL | 制約・備考 |
| --- | --- | --- | --- | --- |
| OrderId | 受注ID | INT | × | PK(1)、FK → T_Order |
| RowNo | 行番号 | INT | × | PK(2)。1 から連番 |
| ProductId | 商品ID | INT | × | FK → M_Product |
| UnitPrice | 単価 | DECIMAL(12,0) | × | 受注時点の単価（商品マスタの単価を変えても変わらない） |
| Quantity | 数量 | INT | × | |
| Amount | 金額 | DECIMAL(14,0) | × | UnitPrice × Quantity |

- Version・日時列は持たない。明細はヘッダの Version で排他し、変更時は全件削除して入れ直す（BR-15）。

### 3.7 SEQ-01 受注番号シーケンス Seq_OrderNo

- `START WITH 1 INCREMENT BY 1`。日付が変わってもリセットしない。
- シーケンスが無い DB・FW では採番用テーブルの自動採番値で代用する（9.3）。

### 3.8 区分値：受注ステータス

| 値 | 名称 | バッジの色（Bootstrap） | 変更可否 |
| --- | --- | --- | --- |
| 0 | 受注 | `text-bg-primary` | 変更・出荷・キャンセルできる |
| 1 | 出荷済 | `text-bg-success` | 何もできない |
| 9 | キャンセル | `text-bg-secondary` | 何もできない |
| 上記以外 | 不明 | `text-bg-secondary` | ― |

```mermaid
stateDiagram-v2
    [*] --> 受注 : 登録
    受注 --> 受注 : 変更
    受注 --> 出荷済 : 出荷済にする
    受注 --> キャンセル : キャンセル
    出荷済 --> [*]
    キャンセル --> [*]
```

### 3.9 サンプルデータ

`db/03_seed_data.sql`（版によってはシーダー）で次を投入する。セットアップのたびに作り直す。

- 顧客 12 件（C0001〜C0012）、商品 10 件（P0001〜P0010、カテゴリ：パソコン／周辺機器／消耗品／オフィス家具）
- 受注 7 件。受注日は **セットアップ実行日からの相対日**（-40, -25, -12, -7, -3, -1, 0 日）。ステータスは 出荷済 3、キャンセル 1、受注 3。
- 受注の金額は明細から集計して設定（BR-13 と同じ計算）。

---

## 4. 画面設計

### 4.1 画面一覧と遷移

| ID | 画面名 | タイトル（`<title>` は「タイトル - 受注管理システム」） |
| --- | --- | --- |
| SCR-01 | トップ | トップ |
| SCR-11 | 受注一覧 | 受注一覧 |
| SCR-12 | 受注詳細 | 受注詳細 |
| SCR-13 | 受注登録・変更 | 受注登録 ／ 受注変更 |
| SCR-21 | 顧客一覧 | 顧客マスタ |
| SCR-22 | 顧客登録・編集 | 顧客登録 ／ 顧客編集 |
| SCR-31 | 商品一覧 | 商品マスタ |
| SCR-32 | 商品登録・編集 | 商品登録 ／ 商品編集 |

```mermaid
flowchart LR
    TOP[SCR-01 トップ] --> OL[SCR-11 受注一覧]
    TOP --> OD[SCR-12 受注詳細]
    TOP --> OE[SCR-13 受注登録・変更]
    OL --> OD
    OL --> OE
    OD --> OE
    OE -- 登録・更新成功 --> OD
    OD -- 出荷・キャンセル --> OD
    CL[SCR-21 顧客一覧] <--> CE[SCR-22 顧客登録・編集]
    PL[SCR-31 商品一覧] <--> PE[SCR-32 商品登録・編集]
```

### 4.2 共通レイアウト

- ヘッダ：ナビバー（青、`bg-primary`）。左にシステム名「受注管理システム」（トップへのリンク）、メニュー「受注」「顧客マスタ」「商品マスタ」。
- メッセージ領域：本文の先頭に、成功メッセージ（`alert-success`）とエラーメッセージ（`alert-danger`）を flash で表示。
- フッタ：「受注管理システム（<FW 名> サンプル）」。版ごとに FW 名だけ変える。
- 削除・出荷・キャンセルのフォームには `data-confirm` 属性を付け、`site.js` が送信前に `confirm()` を出す。
- 日付は `yyyy/MM/dd`、日時は `yyyy/MM/dd HH:mm`、金額・件数は 3 桁区切り（`#,0`）で表示。

### 4.3 一覧画面の共通仕様（SCR-11 / 21 / 31）

- 検索フォームは GET。「検索」ボタンと「クリア」リンク（条件なしの一覧 URL）。
- **ページング**：1 ページ 10 件固定。ページャは検索フォームの中に置き、ボタンで条件ごとページ番号を送信する。
  - 件数表示：0 件なら「該当するデータがありません。」、それ以外は「全 N 件中 a ～ b 件を表示」。
  - 総ページ数が 2 以上のときだけ「前へ」「1」「2」…「次へ」を出す（全ページ番号を並べる。省略表示なし）。
  - ページ番号が 1 未満・数値でないときは 1 とする。
- 初期表示は条件なしで検索した結果（全件の 1 ページ目）。
- 文字列条件は、前後の空白を除いて空なら「条件なし」とする。

### 4.4 SCR-01 トップ

| 表示項目 | 内容 |
| --- | --- |
| 当月の受注件数 | 受注日が当月 かつ ステータス ≠ 9 の件数 |
| 当月の受注金額（税込） | 同じ条件の TotalAmount 合計（0 件なら 0） |
| 未出荷の受注 | ステータス = 0 の件数（期間条件なし）。「一覧を見る」→ `/Orders?Status=0` |
| マスタ登録数 | 削除されていない顧客数・商品数 |
| 最近の受注 | OrderId の降順 5 件。列：受注番号（詳細へのリンク）・受注日・顧客名・ステータス・合計金額 |
| ボタン | 「受注を登録する」→ SCR-13（登録） |

### 4.5 SCR-11 受注一覧

検索条件：

| 項目 | 入力 | 条件 |
| --- | --- | --- |
| 受注番号 | テキスト（placeholder「部分一致」） | 部分一致 |
| 顧客 | プルダウン「（すべて）」＋削除されていない顧客（`コード 名前`、コード順） | 一致 |
| ステータス | プルダウン「（すべて）」＋ 受注／出荷済／キャンセル | 一致 |
| 受注日（開始） | date | 受注日 ≧ 値 |
| 受注日（終了） | date | 受注日 ≦ 値 |

- 並び順：受注日の降順、同じ日は OrderId の降順。
- 一覧の列：受注番号（詳細へのリンク）・受注日・顧客（`コード 名前`）・ステータス（バッジ）・合計金額（税込）・操作（ステータスが受注のときだけ「変更」ボタン）。
- 削除済み顧客の受注も一覧に出る（顧客名は結合して表示）。
- 右上に「新規登録」ボタン。

### 4.6 SCR-12 受注詳細

- 表示項目：受注番号、ステータス（バッジ）、受注日、顧客（`コード 名前`）、備考（空なら「―」）、登録日時、更新日時。
- 明細表：No.・商品コード・商品名・単価・数量・金額。表の下に 小計／消費税（10%）／合計金額（太字）。
- ボタン：
  - ステータスが受注のときだけ「変更」（→ SCR-13）、「出荷済にする」（POST、確認「この受注を出荷済にします。よろしいですか？」）、「キャンセル」（POST、確認「この受注をキャンセルします。よろしいですか？」）。
  - 常に「一覧へ戻る」。
- 出荷・キャンセルのフォームは hidden で `version` を送る。

### 4.7 SCR-13 受注登録・変更

ヘッダ部：

| 項目 | 入力 | 備考 |
| --- | --- | --- |
| 受注番号 | 読み取り専用テキスト | 変更時のみ表示 |
| 受注日 | date | 登録時の初期値は今日 |
| 顧客 | プルダウン「（選択してください）」＋削除されていない顧客 | |
| 備考 | textarea 2 行 | |
| （hidden） | OrderId, OrderNo, Version | 登録時は OrderId = 0 |

明細部（`#detailTable`、`wwwroot/js/order-edit.js` が制御）：

| 列 | 入力 | 備考 |
| --- | --- | --- |
| No. | 表示のみ | 行の並び順で 1 から振り直す |
| 商品 | プルダウン「（選択してください）」＋削除されていない商品（`コード 名前`）。option に `data-price`（商品単価） | |
| 単価 | number（min 0, step 1） | 商品を選ぶと商品マスタの単価を設定する。手で変えてよい |
| 数量 | number（min 1, max 9999, step 1） | 新しい行の初期値 1 |
| 金額 | 表示のみ | 商品が選ばれている行だけ 単価 × 数量 |
| 操作 | 「削除」ボタン | 行が 1 つだけのときは削除せず内容をクリアする |

- 「行を追加」ボタン：1 行目を複製し、商品＝未選択・単価 0・数量 1 にして末尾に追加。
- 行の追加・削除のたびに、項目名の添字（例：`Details[n].ProductId`）を 0 から振り直す。
- 表の下に 小計／消費税（10%）／合計金額 を JavaScript で即時計算して表示（BR-13 と同じ式）。
- 登録時の初期表示は空の明細 1 行。明細が 0 行で再表示するときも空の 1 行を足す。
- ボタン：「登録」または「更新」、登録時は「一覧へ戻る」、変更時は「詳細へ戻る」。
- 入力エラーは画面上部にまとめて表示する（validation summary）。

### 4.8 SCR-21 顧客一覧

- 検索条件：顧客コード（前方一致）、顧客名・カナ（顧客名 **または** 顧客名カナの部分一致）。
- 対象：削除されていない顧客。並び順：顧客コード昇順。
- 列：顧客コード、顧客名（下に小さくカナ）、住所、電話番号、更新日時、操作（「編集」「削除」）。
- 削除：POST、hidden `version`、確認「顧客「{顧客名}」を削除します。よろしいですか？」。

### 4.9 SCR-22 顧客登録・編集

- 項目：顧客コード（maxlength 10）、顧客名、顧客名カナ、郵便番号（placeholder `123-4567`）、住所、電話番号、メールアドレス。hidden：CustomerId、Version。
- 編集時も顧客コードは変更できる（重複チェックあり）。
- ボタン：「登録」または「更新」、「一覧へ戻る」。

### 4.10 SCR-31 商品一覧

- 検索条件：商品コード（前方一致）、商品名（部分一致）、カテゴリ（プルダウン「（すべて）」＋削除されていない商品の Category の重複なし一覧、昇順、一致）。
- 対象：削除されていない商品。並び順：商品コード昇順。
- 列：商品コード、商品名、カテゴリ、単価（右寄せ）、更新日時、操作（「編集」「削除」）。
- 削除：POST、hidden `version`、確認「商品「{商品名}」を削除します。よろしいですか？」。

### 4.11 SCR-32 商品登録・編集

- 項目：商品コード（maxlength 10）、商品名、カテゴリ、単価（number, min 0, step 1, 右寄せ）。hidden：ProductId、Version。
- ボタン：「登録」または「更新」、「一覧へ戻る」。

---

## 5. URL（エンドポイント）設計

パスの大文字小文字は全版共通（`/Orders`、`/Customers/Edit/1`）。クエリ・フォームの項目名の書式は 9.2 参照。

| ID | メソッド | パス | 処理 | 成功時 | 失敗時 |
| --- | --- | --- | --- | --- | --- |
| URL-01 | GET | `/` | SCR-01 表示 | | |
| URL-11 | GET | `/Orders` | SCR-11 検索・表示 | | |
| URL-12 | GET | `/Orders/Details/{id}` | SCR-12 表示 | | 無い → 404 |
| URL-13 | GET | `/Orders/Create` | SCR-13 表示（登録） | | |
| URL-14 | POST | `/Orders/Create` | 受注登録 | 詳細へ（MSG-11） | SCR-13 再表示 |
| URL-15 | GET | `/Orders/Edit/{id}` | SCR-13 表示（変更） | | 無い → 404。受注以外 → 詳細へ（MSG-91） |
| URL-16 | POST | `/Orders/Edit` | 受注変更 | 詳細へ（MSG-12） | SCR-13 再表示 |
| URL-17 | POST | `/Orders/Ship/{id}` | 出荷済にする（form: version） | 詳細へ（MSG-13） | 詳細へ（エラー flash） |
| URL-18 | POST | `/Orders/Cancel/{id}` | キャンセル（form: version） | 詳細へ（MSG-14） | 詳細へ（エラー flash） |
| URL-21 | GET | `/Customers` | SCR-21 検索・表示 | | |
| URL-22 | GET | `/Customers/Create` | SCR-22 表示（登録） | | |
| URL-23 | POST | `/Customers/Create` | 顧客登録 | 一覧へ（MSG-21） | SCR-22 再表示 |
| URL-24 | GET | `/Customers/Edit/{id}` | SCR-22 表示（編集） | | 無い・削除済み → 404 |
| URL-25 | POST | `/Customers/Edit` | 顧客更新 | 一覧へ（MSG-22） | SCR-22 再表示 |
| URL-26 | POST | `/Customers/Delete/{id}` | 顧客削除（form: version） | 一覧へ（MSG-23） | 一覧へ（エラー flash） |
| URL-31 | GET | `/Products` | SCR-31 検索・表示 | | |
| URL-32 | GET | `/Products/Create` | SCR-32 表示（登録） | | |
| URL-33 | POST | `/Products/Create` | 商品登録 | 一覧へ（MSG-31） | SCR-32 再表示 |
| URL-34 | GET | `/Products/Edit/{id}` | SCR-32 表示（編集） | | 無い・削除済み → 404 |
| URL-35 | POST | `/Products/Edit` | 商品更新 | 一覧へ（MSG-32） | SCR-32 再表示 |
| URL-36 | POST | `/Products/Delete/{id}` | 商品削除（form: version） | 一覧へ（MSG-33） | 一覧へ（エラー flash） |

- 一覧の検索クエリ（基準版）：`/Orders?OrderNo=&CustomerId=&Status=&OrderDateFrom=&OrderDateTo=&Page=`、`/Customers?CustomerCode=&CustomerName=&Page=`、`/Products?ProductCode=&ProductName=&Category=&Page=`。
  基準版のページャはフォーム内で `Condition.Page` を送る。
- 静的ファイル：`/css/site.css`、`/js/site.js`、`/js/order-edit.js`、`/lib/bootstrap/...`、`/lib/jquery/...`（django のみ `/static/` 配下）。

---

## 6. 入力チェック

### 6.1 共通

- メッセージの `{0}` は項目の論理名、`{1}` `{2}` は上限・下限。
- 1 項目で複数のチェックに違反した場合は、表の上にあるチェックのメッセージを 1 つだけ出す（例：未入力なら形式エラーは出さない）。
- 任意項目は空なら形式チェックをしない。

### 6.2 顧客（SCR-22）

| ID | 項目 | 必須 | チェック | メッセージ |
| --- | --- | --- | --- | --- |
| VAL-21 | 顧客コード | ○ | `^[0-9A-Za-z]{1,10}$` | 顧客コードを入力してください。／顧客コードは半角英数字10文字以内で入力してください。 |
| VAL-22 | 顧客名 | ○ | 100 文字以内 | 顧客名を入力してください。／顧客名は100文字以内で入力してください。 |
| VAL-23 | 顧客名カナ | | 100 文字以内 | 顧客名カナは100文字以内で入力してください。 |
| VAL-24 | 郵便番号 | | `^\d{3}-\d{4}$` | 郵便番号は 123-4567 の形式で入力してください。 |
| VAL-25 | 住所 | | 200 文字以内 | 住所は200文字以内で入力してください。 |
| VAL-26 | 電話番号 | | `^[0-9\-]{1,20}$` | 電話番号は半角数字とハイフンで入力してください。 |
| VAL-27 | メールアドレス | | メール形式、100 文字以内 | メールアドレスの形式が正しくありません。／メールアドレスは100文字以内で入力してください。 |

### 6.3 商品（SCR-32）

| ID | 項目 | 必須 | チェック | メッセージ |
| --- | --- | --- | --- | --- |
| VAL-31 | 商品コード | ○ | `^[0-9A-Za-z]{1,10}$` | 商品コードを入力してください。／商品コードは半角英数字10文字以内で入力してください。 |
| VAL-32 | 商品名 | ○ | 100 文字以内 | 商品名を入力してください。／商品名は100文字以内で入力してください。 |
| VAL-33 | カテゴリ | | 50 文字以内 | カテゴリは50文字以内で入力してください。 |
| VAL-34 | 単価 | ○ | 0 ～ 99999999 | 単価を入力してください。／単価は0～99999999の範囲で入力してください。 |

### 6.4 受注（SCR-13）

| ID | 項目 | 必須 | チェック | メッセージ |
| --- | --- | --- | --- | --- |
| VAL-11 | 受注日 | ○ | 日付 | 受注日を入力してください。 |
| VAL-12 | 顧客 | ○ | | 顧客を選択してください。 |
| VAL-13 | 備考 | | 500 文字以内 | 備考は500文字以内で入力してください。 |
| VAL-14 | 明細.単価 | | 0 ～ 99999999 | 単価は0～99999999の範囲で入力してください。 |
| VAL-15 | 明細.数量 | | 1 ～ 9999 | 数量は1～9999の範囲で入力してください。 |
| VAL-16 | 明細 | ○ | 商品が選ばれた行が 1 行以上 | 明細を1行以上入力してください。（MSG-92。業務エラーとして判定。BR-12） |

---

## 7. 業務ルール

### 7.1 マスタ

| ID | ルール |
| --- | --- |
| BR-01 | 顧客コード・商品コードは **削除済みのレコードも含めて** 一意。登録・更新の前に、自分自身（同じ ID）を除いて同じコードがあるか調べ、あれば業務エラー（MSG-93 / MSG-94）。 |
| BR-02 | 削除は論理削除（`IsDeleted = 1`、`Version + 1`、`UpdatedAt` 更新）。 |
| BR-03 | 削除済みのマスタは、一覧・編集画面・プルダウン・トップの件数に出さない。編集画面を開こうとしたら 404。 |
| BR-04 | 削除済みのマスタを参照している既存の受注はそのまま残り、詳細・一覧で名前も表示される。 |
| BR-05 | 削除前に、受注で使われているかのチェックはしない（論理削除なので外部キーに影響しない）。 |

### 7.2 受注

| ID | ルール |
| --- | --- |
| BR-11 | **受注番号の採番**：`ORD-{受注日 yyyyMMdd}-{シーケンス値 5 桁ゼロ埋め}`（例 `ORD-20261025-00008`）。日付は登録日ではなく **入力された受注日**。シーケンスは全体で 1 本、日ごとにリセットしない。変更しても受注番号は変わらない。 |
| BR-12 | **明細の取り込み**：商品が選ばれていない行は無視する。残った行に画面の並び順で RowNo = 1, 2, … を振る。1 行も残らなければ業務エラー（MSG-92）。 |
| BR-13 | **金額計算**：明細金額 = 単価 × 数量。小計 = 明細金額の合計。消費税 = floor(小計 × 10%)。合計 = 小計 + 消費税。**サーバー側で計算し直した値を保存する**（画面から送られた金額は使わない）。 |
| BR-14 | **単価**：明細の単価は画面で入力された値（初期値は商品マスタの単価）。商品マスタの単価を後で変えても既存の明細は変わらない。 |
| BR-15 | **登録・変更のトランザクション**：登録はヘッダ INSERT → 明細 INSERT。変更はヘッダ UPDATE → 明細を全件 DELETE → 明細 INSERT。どこかで失敗したら全部ロールバック。 |
| BR-16 | **変更できる状態**：ステータスが 受注(0) のときだけ。ヘッダの UPDATE 文の条件に `Status = 0` を必ず入れる。変更できるのは 受注日・顧客・備考・明細（受注番号・ステータスは変えない）。 |
| BR-17 | **変更画面のガード**：受注以外の受注で変更画面を開いたら、詳細へリダイレクトして MSG-91 を出す。 |
| BR-18 | **出荷済にする・キャンセル**：`Status = 0` かつ Version 一致のときだけ Status を 1 / 9 に変える。更新件数 0 なら排他エラー（MSG-90）。出荷済→キャンセルなど、受注以外からの遷移は無い。 |
| BR-19 | 受注の削除機能は無い（取り消しはキャンセルで行う）。 |

### 7.3 楽観的排他制御

| ID | ルール |
| --- | --- |
| BR-21 | 編集画面・一覧の削除ボタン・詳細の出荷/キャンセルボタンは、表示した時点の Version を hidden で持つ。 |
| BR-22 | UPDATE（論理削除・状態変更を含む）は `WHERE <PK> = @Id AND Version = @Version`（マスタは `AND IsDeleted = 0`、受注は `AND Status = 0` も）で行い、`Version = Version + 1` にする。 |
| BR-23 | 更新件数が 0 なら排他エラー（MSG-90）。入力画面からの更新なら入力画面を再表示、一覧・詳細のボタンからならリダイレクト先でエラー flash。 |

### 7.4 検索

| ID | ルール |
| --- | --- |
| BR-31 | 検索条件は入力された項目だけ AND でつなぐ（動的 SQL）。件数取得と一覧取得で同じ条件を使う。 |
| BR-32 | 前方一致・部分一致は LIKE。基準版（SQL Server の既定照合順序）は大文字小文字・全角半角・ひらがなカタカナを区別しない。他の版の再現度は 9.4。 |
| BR-33 | ページングは DB 側で行う（`OFFSET (Page-1)*10 ROWS FETCH NEXT 10 ROWS ONLY` など）。 |

---

## 8. メッセージ一覧

| ID | 種別 | 文言 | 出す場面 |
| --- | --- | --- | --- |
| MSG-11 | 成功 | 受注を登録しました。 | URL-14 |
| MSG-12 | 成功 | 受注を更新しました。 | URL-16 |
| MSG-13 | 成功 | 出荷済にしました。 | URL-17 |
| MSG-14 | 成功 | 受注をキャンセルしました。 | URL-18 |
| MSG-21 | 成功 | 顧客「{顧客名}」を登録しました。 | URL-23 |
| MSG-22 | 成功 | 顧客「{顧客名}」を更新しました。 | URL-25 |
| MSG-23 | 成功 | 顧客を削除しました。 | URL-26 |
| MSG-31 | 成功 | 商品「{商品名}」を登録しました。 | URL-33 |
| MSG-32 | 成功 | 商品「{商品名}」を更新しました。 | URL-35 |
| MSG-33 | 成功 | 商品を削除しました。 | URL-36 |
| MSG-90 | エラー | 他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。 | 排他エラー（BR-23） |
| MSG-91 | エラー | {ステータス名}の受注は変更できません。 | BR-17 |
| MSG-92 | エラー | 明細を1行以上入力してください。 | BR-12 |
| MSG-93 | エラー | 顧客コード「{コード}」は既に使用されています。 | BR-01 |
| MSG-94 | エラー | 商品コード「{コード}」は既に使用されています。 | BR-01 |

入力チェックのメッセージは 6 章。

---

## 9. 版ごとの実装

### 9.1 一覧

| 版 | 言語 / FW | テンプレート | DB | データアクセス | ポート | 起動 |
| --- | --- | --- | --- | --- | --- | --- |
| aspnet-core | C# / ASP.NET Core 8 MVC | Razor | SQL Server Express（`localhost\SQLEXPRESS`、DB `OrderManagement`） | SmartSql 4.2（XML SQL マッパー） | 5099 | `dotnet run --project src\OrderManagement.Web --launch-profile http` |
| spring | Java 21 / Spring Boot 4.0 | Thymeleaf | Oracle 26ai Free（`localhost:1521/FREEPDB1`、ユーザー `orderapp`） | MyBatis（Mapper XML） | 8080 | `.\mvnw.cmd spring-boot:run` |
| django | Python 3.12 / Django 6.1 | Django テンプレート | PostgreSQL 18（DB `order_management`、スキーマ public） | Django ORM | 8000 | `.\.venv\Scripts\python manage.py runserver 8000` |
| laravel | PHP 8.4 / Laravel 13 | Blade | MySQL 8.4（DB `order_management`） | Eloquent | 8001 | `php artisan serve --port=8001` |
| go | Go 1.25 / 標準ライブラリのみ | html/template | PostgreSQL 18（DB `order_management`、スキーマ `go`） | pgx v5（SQL 直書き） | 8002 | `go run .` |
| nestjs | TypeScript 6 / NestJS 12（Node.js 24） | Nunjucks | PostgreSQL 18（DB `order_management`、スキーマ `nestjs`） | TypeORM 1.1 | 3000 | `npm run start:dev` |
| rails | Ruby 3.4 / Rails 8.1 | ERB | PostgreSQL 18（DB `order_management`、スキーマ `rails`） | Active Record | 3001 | `ruby bin\rails server -p 3001` |

- DB の作成・初期化は各版の `db\setup.ps1`（既存テーブルは作り直す）。
- PostgreSQL を使う 4 版は、django 版の DB `order_management`（所有者 `orderapp` / パスワード `orderapp`）を共用し、go / nestjs / rails は **スキーマで分ける**。
  postgres ユーザーのパスワードが無くても `setup.ps1` が動くようにしている。新しい版を足すときも同じ方式にする。
- rails 版で `bin/rails db:drop` `db:reset` `db:setup` を使ってはいけない（共用 DB ごと消える）。

### 9.2 命名・項目名の対応

| 版 | テーブル名 | 列名 | Version 列 | フォーム・クエリの項目名 | 明細の項目名 |
| --- | --- | --- | --- | --- | --- |
| aspnet-core | `M_Customer` `M_Product` `T_Order` `T_OrderDetail` | PascalCase | `Version`（1 始まり） | `CustomerCode`、ページは `Condition.Page` | `Details[0].ProductId` |
| spring | `m_customer` `m_product` `t_order` `t_order_detail` | snake_case | `version`（1 始まり） | camelCase（`customerCode`、`page`） | `details[0].productId` |
| django | 同上 | snake_case | `version`（1 始まり） | snake_case（`customer_code`、`page`） | フォームセット形式 `details-0-product_id` |
| laravel | 同上 | snake_case | `version`（1 始まり） | snake_case | `details[0][product_id]` |
| go | 同上（スキーマ `go`） | snake_case | `version`（1 始まり） | snake_case | `details[0][product_id]` |
| nestjs | 同上（スキーマ `nestjs`） | snake_case | `version`（1 始まり） | camelCase | `details[0][productId]` |
| rails | `customers` `products` `orders` `order_details`（Rails 規約、主キー `id`） | snake_case | `lock_version`（**0 始まり**） | 編集画面は `customer[customer_code]`、検索は snake_case | `details[0][product_id]` |

- 明細の主キー：基準版・spring・go・nestjs は (order_id, row_no) の複合 PK。django・laravel・rails はサロゲートキー `id` を持ち、(order_id, row_no) は UNIQUE 制約。

### 9.3 レイヤーと実装箇所の対応

| 要素 | aspnet-core | spring | django | laravel | go | nestjs | rails |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ルーティング | 規約ルート `{controller}/{action}/{id?}` | `@GetMapping` / `@PostMapping` | `sales/urls.py` | `routes/web.php` | `internal/web/server.go` | `@Get` / `@Post` | `config/routes.rb` |
| 画面処理 | `Controllers/` | `web/` | `sales/views.py` | `app/Http/Controllers/` | `internal/web/` | `src/*/*.controller.ts` | `app/controllers/` |
| 入力チェック | DataAnnotations（`Models/`） | Bean Validation（`model/`） | `sales/forms.py` | FormRequest（`app/Http/Requests/`） | `internal/web/forms.go`（手書き） | class-validator（`src/*/*.form.ts`） | モデルの `validates` |
| 業務ロジック・Tx | `Services/`（`BeginTransaction`） | `service/`（`@Transactional`） | `sales/services.py`（`@transaction.atomic`） | `app/Services/`（`DB::transaction`） | `internal/service/`（`pgx.BeginFunc`） | `src/*/*.service.ts`（`dataSource.transaction`） | モデル（`save` が自動で Tx、`autosave: true`） |
| SQL / データアクセス | `Repositories/` + `SqlMaps/*.xml` | `mapper/*.java` + `resources/mapper/*.xml` | ORM（`sales/models.py`） | Eloquent（`app/Models/`） | `internal/repository/`（SQL 文字列） | TypeORM（`src/*/*.entity.ts`） | Active Record（`app/models/`） |
| 動的検索条件 | `<Where>` `<IsNotEmpty>` `<IsNotNull>` | `<where>` `<if>` | `if` + `filter()` | `if` + `where()` | `if` + `append(where, …)` | `if` + `andWhere()` | `if` + `where()` |
| 楽観的排他 | SqlMap の `WHERE Version = @Version` | Mapper XML | `_update_with_version` | `app/Services/UpdatesWithVersion.php` | 各リポジトリの `Update` / `Delete` | `src/common/optimistic-lock.ts` | Rails 標準（`lock_version`、`StaleObjectError`） |
| 採番 | シーケンス `Seq_OrderNo` | シーケンス `seq_order_no` | シーケンス `seq_order_no`（マイグレーション 0002） | 採番テーブル `seq_order_no`（AUTO_INCREMENT） | シーケンス `seq_order_no` | シーケンス `seq_order_no` | 採番テーブル `order_no_sequences`（`before_create`） |
| テーブル定義 | `db/02_create_tables.sql` | `db/02_create_tables.sql` | `sales/models.py` + マイグレーション | マイグレーション | `db/02_create_tables.sql` | `db/02_create_tables.sql` | `db/migrate/`、`db/schema.rb` |
| サンプルデータ | `db/03_seed_data.sql` | `db/03_seed_data.sql` | `manage.py seed_data` | `DatabaseSeeder.php` | `db/03_seed_data.sql` | `db/03_seed_data.sql` | `db/seeds.rb` |
| flash | `TempData` | `RedirectAttributes` | messages | `session()->flash()` | Cookie（`internal/web/flash.go`、署名なし） | express-session（`src/common/flash.ts`） | `flash` |
| 金額計算 | `OrderService.BuildOrder` | `OrderService` | `services.py` | `OrderService` | `internal/service/order.go` | `orders.service.ts` | `Order#calculate_amounts`（`before_save`） |

### 9.4 動作の差分（共通仕様と違う点）

| 項目 | 差分 |
| --- | --- |
| CSRF 対策 | aspnet-core・django・laravel・rails：FW 標準のトークン。go・nestjs：`Sec-Fetch-Site` / `Origin` ヘッダで他サイトからの POST を拒否（go は `http.NewCrossOriginProtection`）。**spring：なし**（Spring Security 未導入）。 |
| 入力エラー時の画面 | laravel のみ、入力画面へリダイレクトして再表示（Laravel 標準）。他は同じリクエストで再表示。見た目は同じ。 |
| 検索の大文字小文字等 | aspnet-core：照合順序で大小・全半角・かなカナを区別しない。laravel：`utf8mb4_0900_as_ci` で同等。spring：`UPPER()` で大小のみ同一視。django：`icontains` / `istartswith`。go・nestjs・rails：`ILIKE`（大小のみ同一視）。 |
| 単価の入力 | laravel は整数のみ受け付ける。 |
| コード重複エラーの表示位置 | rails は `uniqueness` 検証のため、画面上部ではなく顧客コード・商品コードの欄の下に出す。 |
| 明細なしエラー | rails は必須項目エラーと同時に MSG-92 も出す（モデルの検証で判定するため）。他の版は入力チェックが通ってから業務エラーとして判定する。 |
| 日時 | rails は UTC で保存し、日本時間で表示（`config.time_zone = "Tokyo"`）。django は `USE_TZ = True` のためタイムゾーン付き（`timestamp with time zone`）で保存し、日本時間で表示（`TIME_ZONE = 'Asia/Tokyo'`）。他はタイムゾーンなしのローカル時刻で保存。 |
| エラー画面 | nestjs の 404・500 は NestJS 標準の JSON のまま。 |
| 静的ファイル | django のみ `/static/` 配下。go は実行ファイルに埋め込み（`go build` で 1 ファイル）。 |
| SQL ログ | go・nestjs はコンソール、rails はコンソールと `log/development.log` に出力。 |
| 秘密情報 | DB パスワード・セッション鍵などは各版の設定ファイル／ソースに直書き（サンプルのため）。 |

---

## 10. 新しい版を追加するときのチェックリスト

1. 1〜8 章の仕様どおりに作る。違いが出る点は 9.4 に追記する。
2. URL・HTML 構造・CSS・`site.js`・`order-edit.js` は既存の版からコピーし、項目名の書式だけ合わせる（`order-edit.js` の添字置換の正規表現も合わせる）。
3. DB は PostgreSQL なら `order_management` に新しいスキーマを作る。`db\setup.ps1` は postgres のパスワードなしで動くようにする。
4. ポートは既存（5099, 8080, 8000, 8001, 8002, 3000, 3001）と重ならないものにする。
5. 受注番号の採番（BR-11）、金額計算（BR-13）、`Status = 0` 条件（BR-16 / BR-18）、Version 条件（BR-22）を必ず入れる。
6. README に「機能／要素と実装箇所の表／構成／動かし方／他の版との対応／省略していること」を書く（既存の README と同じ見出し）。
7. 9.1〜9.3 の表に列・行を追加する。
