# order-management-samples

同じ受注管理システム（受注、顧客・商品マスタ）を、7 つの言語・フレームワークで作った比較用のサンプルと設計書。
どの版も同じ画面・同じ動作になるように作っている。

| フォルダー | 言語 / フレームワーク | データベース | ポート |
| --- | --- | --- | --- |
| [aspnet-core/](aspnet-core/README.md) | C# / ASP.NET Core 8 | SQL Server | 5099 |
| [spring/](spring/README.md) | Java / Spring Boot 4.0 | Oracle | 8080 |
| [django/](django/README.md) | Python / Django 6.1 | PostgreSQL | 8000 |
| [laravel/](laravel/README.md) | PHP / Laravel 13 | MySQL | 8001 |
| [go/](go/README.md) | Go / 標準ライブラリ | PostgreSQL | 8002 |
| [nestjs/](nestjs/README.md) | TypeScript / NestJS 12 | PostgreSQL | 3000 |
| [rails/](rails/README.md) | Ruby / Rails 8.1 | PostgreSQL | 3001 |

## 起動

- 初回準備（DB の作成など）: `docs/excel/09_起動手順書.xlsx` と各フォルダーの README
- まとめて起動・停止（Windows）: `portal\start-portal.cmd`。詳しくは [portal/](portal/README.md)

## 設計書

- [docs/design.md](docs/design.md)
- `docs/excel/`: 処理仕様書、画面仕様書、テーブル定義書などの Excel 設計書（[生成ツール](docs/excel/tools/README.md)）
