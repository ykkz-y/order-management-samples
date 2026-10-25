# 受注管理システム サンプル（Java 版）

Spring Boot + Oracle Database + MyBatis で作った、業務システムのサンプルです。
ASP.NET Core + SQL Server + SmartSql 版（`aspnet-core-sample`）と同じ画面・同じ動作になるように作っています。

| 項目 | 内容 |
| --- | --- |
| フレームワーク | Spring Boot 4.0（Spring MVC + Thymeleaf、Bootstrap 5）／ Java 21 |
| データベース | Oracle Database（Oracle AI Database 26ai Free、`localhost:1521/FREEPDB1` を想定） |
| データアクセス | MyBatis（mybatis-spring-boot-starter 4.0、Mapper XML）+ Oracle JDBC |
| ビルド | Maven（Maven Wrapper 同梱） |

## 機能

- **受注**：検索（受注番号・顧客・受注日・ステータス）、登録、変更、出荷済への更新、キャンセル
- **顧客マスタ / 商品マスタ**：検索、登録、編集、削除（論理削除）
- **トップ**：当月の受注件数・金額、未出荷件数、最近の受注

| 要素 | 実装箇所 |
| --- | --- |
| 動的 SQL（入力された条件だけを WHERE に追加） | `mapper/OrderMapper.xml` の `searchCondition`（`<where>` `<if>`） |
| SQL 断片の共用 | 各 Mapper XML の `<sql>` と `<include refid="searchCondition" />` |
| ページング | `OFFSET ... FETCH`、`model/PagingCondition.java`、`templates/fragments.html` の `pager` |
| トランザクション（ヘッダ＋明細） | `service/OrderService.java` の `@Transactional` |
| 楽観的排他制御（VERSION 列） | 各 Mapper XML の `update` / `delete`、`service/ConcurrencyException.java` |
| 採番（シーケンス・IDENTITY 列） | `mapper/OrderMapper.xml` の `insert`（`ORD-yyyyMMdd-00001`） |
| 入力チェック | `model` の Bean Validation アノテーション |

## 構成

```
db/                                   DB 作成スクリプト（setup.ps1 で一括実行）
src/main/java/com/example/ordermanagement/
  model/                              エンティティ・検索条件・画面入力モデル
  mapper/                             MyBatis の Mapper インターフェース
  service/                            業務ロジック・トランザクション・排他制御
  web/                                コントローラ
src/main/resources/
  application.properties              接続先・MyBatis の設定
  mapper/                             SQL 定義（CustomerMapper.xml / ProductMapper.xml / OrderMapper.xml）
  templates/                          画面（Thymeleaf）
  static/                             CSS・JavaScript
```

処理の流れは `Controller → Service → Mapper インターフェース → Mapper XML → Oracle` です。

## 動かし方

前提：JDK 21、Oracle Database（Free で可）、`sqlplus` に PATH が通っていること

```powershell
# 1. アプリ用ユーザー ORDERAPP・テーブル・サンプルデータを作成（既存テーブルは作り直されます）
powershell -ExecutionPolicy Bypass -File db\setup.ps1 -SystemPassword <SYSTEM のパスワード>

# 2. 起動
.\mvnw.cmd spring-boot:run
```

ブラウザで <http://localhost:8080> を開きます。

接続先が `localhost:1521/FREEPDB1` 以外の場合は、`db\setup.ps1 -Service "ホスト:ポート/サービス名"` と
`src/main/resources/application.properties` の `spring.datasource.url` を変更してください。

## .NET 版との対応

| .NET 版 | Java 版 |
| --- | --- |
| `Controllers/` + `Views/*.cshtml` | `web/` + `templates/*.html` |
| `Services/` （`ISqlMapper.BeginTransaction`） | `service/`（`@Transactional`） |
| `Repositories/` + `SqlMaps/*.xml` | `mapper/*.java` + `resources/mapper/*.xml` |
| `<IsNotEmpty>` `<IsNotNull>` `<Where>` `<Include>` | `<if>` `<where>` `<include>` |
| `@Param`（SQL Server） | `#{param}` |
| `IDENTITY` + `SCOPE_IDENTITY()` | `GENERATED AS IDENTITY` + `useGeneratedKeys` |
| `NEXT VALUE FOR Seq_OrderNo` | `seq_order_no.NEXTVAL` |
| `M_Customer.CustomerName` | `m_customer.customer_name`（`map-underscore-to-camel-case` で `customerName` に対応付け） |

画面の URL（`/Orders`、`/Customers/Edit/1` など）と HTML・CSS・JavaScript は .NET 版と同じです。
違いは次の点だけです。

- フォーム項目名・検索のクエリ文字列は Java の慣例に合わせて小文字始まり（`customerCode`、`page`）。
- .NET 版にある CSRF 対策トークンは入れていません（Spring Security を導入していないため）。
- SQL Server は既定で大文字小文字を区別せずに検索するため、Oracle 側は `UPPER()` で同じ結果になるようにしています。
  全角/半角・ひらがな/カタカナの同一視までは再現していません。

## サンプルとして省略していること

- ログイン認証・権限管理・CSRF 対策はありません。
- 消費税率は 10% 固定（`OrderService.TAX_RATE`）、円未満切り捨てです。
- DB のパスワードは `application.properties` に直接書いています。
- 自動テストは雛形の起動確認テストのみです。

> Oracle の SYS / SYSTEM のパスワードは、リポジトリのルートにある `passwords.local.md`（Git 管理外）に控えています。