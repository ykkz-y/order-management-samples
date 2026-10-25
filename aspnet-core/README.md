# 受注管理システム サンプル

ASP.NET Core MVC + SQL Server + SmartSql（iBATIS / MyBatis 形式の XML SQL マッパー）で作った、業務システムのサンプルです。

| 項目 | 内容 |
| --- | --- |
| フレームワーク | ASP.NET Core 8 MVC（Razor ビュー、Bootstrap 5） |
| データベース | SQL Server（Express / `localhost\SQLEXPRESS` を想定） |
| データアクセス | [SmartSql](https://github.com/dotnetcore/SmartSql) 4.2 + Microsoft.Data.SqlClient |

> 本家の iBATIS.NET / MyBatis.NET は .NET Framework 専用で開発が終了しているため、
> 同じ「SQL を XML に書き、動的 SQL タグで組み立てる」方式で .NET 8 に対応した SmartSql を使っています。

## 機能

- **受注**：検索（受注番号・顧客・受注日・ステータス）、登録、変更、出荷済への更新、キャンセル
- **顧客マスタ / 商品マスタ**：検索、登録、編集、削除（論理削除）
- **トップ**：当月の受注件数・金額、未出荷件数、最近の受注

業務システムでよく使う要素を一通り含めています。

| 要素 | 実装箇所 |
| --- | --- |
| 動的 SQL（入力された条件だけを WHERE に追加） | `SqlMaps/Order.xml` の `SearchCondition`（`<Where>` `<IsNotEmpty>` `<IsNotNull>`） |
| SQL 断片の共用 | 各 SqlMap の `<Include RefId="SearchCondition" />` |
| ページング | `OFFSET ... FETCH`、`Models/SearchModels.cs`、`Views/Shared/_Pager.cshtml` |
| トランザクション（ヘッダ＋明細） | `Services/OrderService.cs` の `InTransactionAsync` |
| 楽観的排他制御（Version 列） | 各 SqlMap の `Update` / `Delete`、`Services/BusinessException.cs` |
| 採番（シーケンス） | `SqlMaps/Order.xml` の `Insert`（`ORD-yyyyMMdd-00001`） |
| 入力チェック | `Models` の DataAnnotations 属性 |

## 構成

```
db/                          DB 作成スクリプト（setup.ps1 で一括実行）
src/OrderManagement.Web/
  SmartSqlMapConfig.xml      SmartSql の設定（iBATIS の SqlMap.config に相当）
  SqlMaps/                   SQL 定義（Customer.xml / Product.xml / Order.xml）
  Models/                    エンティティ・検索条件・画面入力モデル
  Repositories/              SqlMap の Statement を呼び出すデータアクセス層
  Services/                  業務ロジック・トランザクション・排他制御
  Controllers/ , Views/      画面
```

処理の流れは `Controller → Service → Repository → SqlMap(XML) → SQL Server` です。
Repository は `Scope`（XML の `Scope` 属性）と `SqlId`（`Statement` の `Id`）を指定して SQL を実行します。

## 動かし方

前提：.NET 8 SDK、SQL Server（Express で可）

```powershell
# 1. データベース・テーブル・サンプルデータを作成（既存テーブルは作り直されます）
powershell -ExecutionPolicy Bypass -File db\setup.ps1

# 2. 起動
dotnet run --project src\OrderManagement.Web --launch-profile http
```

ブラウザで <http://localhost:5099> を開きます。

SQL Server のインスタンスが `localhost\SQLEXPRESS` 以外の場合は、
`db\setup.ps1 -Server "サーバー名"` と `src/OrderManagement.Web/appsettings.json` の接続文字列を変更してください。

## サンプルとして省略していること

- ログイン認証・権限管理はありません。
- 消費税率は 10% 固定（`OrderService.TaxRate`）、円未満切り捨てです。
- 自動テストは含めていません。
