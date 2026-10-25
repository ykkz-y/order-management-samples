"""技術設計書（技術スタック・システム構成・実装方式の版別比較）"""
import common
from common import *

VERSIONS = ["aspnet-core", "spring", "django", "laravel", "go", "nestjs", "rails"]
LABEL_W = 8
COL = (NCOL - LABEL_W) // len(VERSIONS)  # 8

# (区分, 項目, [7 版の値])。区分が "" の行は直前の区分の続き
STACK = [
    ("言語", "プログラミング言語", ["C# 12", "Java 21", "Python 3.12", "PHP 8.4", "Go 1.25 以上\n（go.mod の指定）", "TypeScript 6.0", "Ruby 3.4"]),
    ("", "実行環境（ランタイム）", [".NET 8.0\n（SDK 8.0.425）", "OpenJDK 21.0.12\n（Eclipse Temurin）", "CPython 3.12.7\n（venv）", "PHP 8.4.25", "Go 1.27.0", "Node.js 24.22.1", "Ruby 3.4.11\n（RubyInstaller）"]),
    ("フレームワーク", "Web フレームワーク", ["ASP.NET Core 8 MVC", "Spring Boot 4.0.8\n（Spring MVC）", "Django 6.1.1", "Laravel 13.34.0", "なし\n（標準ライブラリ net/http）", "NestJS 12.2.0", "Ruby on Rails 8.1.4"]),
    ("", "画面テンプレート", ["Razor", "Thymeleaf", "Django テンプレート", "Blade", "html/template\n（標準）", "Nunjucks 3.2.4", "ERB"]),
    ("", "入力チェック", ["DataAnnotations", "Bean Validation\n（Hibernate Validator）", "Django Forms", "FormRequest", "自作\n（forms.go）", "class-validator 0.15.1", "Active Model\nValidations"]),
    ("", "データアクセス", ["SmartSql 4.2.0\n（XML に SQL）", "MyBatis 3.5.19\n（XML に SQL）", "Django ORM", "Eloquent ORM", "pgx 5.11.0\n（SQL 直書き）", "TypeORM 1.1.2", "Active Record 8.1.4"]),
    ("", "DB ドライバ", ["Microsoft.Data.\nSqlClient 7.1.1", "Oracle JDBC\nojdbc17 23.9", "psycopg 3.3.6", "PDO\n（pdo_mysql）", "pgx 5.11.0", "pg（node-postgres）\n8.23.1", "pg gem 1.7.0"]),
    ("サーバー", "Web／AP サーバー\n（本サンプルの起動方法）", ["Kestrel\n（ASP.NET Core 内蔵）", "組込み Tomcat\n11.0.24", "Django 開発サーバー\n（runserver）", "PHP 組込み Web サーバー\n（artisan serve）", "net/http\n（標準ライブラリ）", "Express 5.3.0\n（Node.js 上）", "Puma 8.0.2"]),
    ("", "本番運用時の一般的な構成\n（参考・本サンプルでは未構築）", ["IIS（ASP.NET Core Module）\nまたは Kestrel＋リバースプロキシ", "実行可能 JAR\n（組込み Tomcat）\n＋リバースプロキシ", "Gunicorn 等の\nWSGI サーバー＋nginx", "nginx／Apache\n＋PHP-FPM", "単一実行ファイル\n＋リバースプロキシ", "Node.js（PM2 等）\n＋リバースプロキシ", "Puma＋nginx\n（Thruster／Kamal）"]),
    ("", "ポート", ["5099", "8080", "8000", "8001", "8002", "3000", "3001"]),
    ("", "起動コマンド", ["dotnet run --project src\\OrderManagement.Web --launch-profile http", ".\\mvnw.cmd spring-boot:run", ".\\.venv\\Scripts\\python manage.py runserver 8000", "php artisan serve --port=8001", "go run .", "npm run start:dev", "ruby bin\\rails server -p 3001"]),
    ("データベース", "DBMS", ["SQL Server 2025\nExpress（17.0）", "Oracle AI Database\n26ai Free（23.26）", "PostgreSQL 18.6", "MySQL 8.4.9", "PostgreSQL 18.6", "PostgreSQL 18.6", "PostgreSQL 18.6"]),
    ("", "接続先", ["localhost\\SQLEXPRESS", "localhost:1521\n/FREEPDB1", "localhost:5432", "127.0.0.1:3306", "localhost:5432", "localhost:5432", "localhost:5432"]),
    ("", "データベース／スキーマ", ["OrderManagement\n／dbo", "（PDB）FREEPDB1\n／ORDERAPP", "order_management\n／public", "order_management", "order_management\n／go", "order_management\n／nestjs", "order_management\n／rails"]),
    ("", "Windows サービス名", ["MSSQL$SQLEXPRESS", "OracleServiceFREE", "postgresql-x64-18", "MySQL84", "postgresql-x64-18", "postgresql-x64-18", "postgresql-x64-18"]),
    ("", "コネクションプール", ["SqlClient 標準のプール", "HikariCP\n（Spring Boot 既定）", "なし\n（要求ごとに接続）", "なし\n（要求ごとに接続）", "pgxpool", "pg.Pool\n（TypeORM 経由）", "Active Record の\n接続プール"]),
    ("", "テーブル定義の管理", ["DDL スクリプト", "DDL スクリプト", "マイグレーション", "マイグレーション", "DDL スクリプト", "DDL スクリプト", "マイグレーション\n＋schema.rb"]),
    ("", "受注番号の採番", ["シーケンス", "シーケンス", "シーケンス", "採番テーブル\n（AUTO_INCREMENT）", "シーケンス", "シーケンス", "採番テーブル"]),
    ("画面", "CSS／JavaScript", ["Bootstrap 5.1.0\njQuery 3.6.0", "同左", "同左", "同左", "同左", "同左", "同左"]),
    ("ビルド", "ビルド・パッケージ管理", ["dotnet CLI\n＋NuGet", "Maven\n（Maven Wrapper）", "pip＋venv", "Composer", "Go Modules", "npm＋Nest CLI", "Bundler"]),
    ("", "ライブラリ定義ファイル", ["OrderManagement.Web\n.csproj", "pom.xml", "requirements.txt", "composer.json", "go.mod", "package.json", "Gemfile"]),
]

LIBS = {
    "aspnet-core": [("Microsoft.AspNetCore.App", "8.0", "Web フレームワーク（共有フレームワーク）"), ("SmartSql", "4.2.0", "XML SQL マッパー"),
                    ("SmartSql.DIExtension", "4.2.0", "SmartSql の DI 登録"), ("Microsoft.Data.SqlClient", "7.1.1", "SQL Server ドライバ")],
    "spring": [("spring-boot-starter-parent", "4.0.8", "依存関係のバージョン管理"), ("spring-boot-starter-webmvc", "4.0.8", "Spring MVC＋組込み Tomcat 11.0.24"),
               ("spring-boot-starter-thymeleaf", "4.0.8", "テンプレート"), ("spring-boot-starter-validation", "4.0.8", "Bean Validation"),
               ("mybatis-spring-boot-starter", "4.0.1", "MyBatis 3.5.19 の自動設定"), ("ojdbc17", "23.9.0.25.07", "Oracle JDBC ドライバ"),
               ("lombok", "（parent 管理）", "getter/setter の自動生成")],
    "django": [("Django", "6.1.1", "Web フレームワーク"), ("psycopg[binary]", "3.3.6", "PostgreSQL ドライバ")],
    "laravel": [("laravel/framework", "13.34.0", "Web フレームワーク"), ("laravel/tinker", "^3.0", "対話シェル（雛形付属）")],
    "go": [("github.com/jackc/pgx/v5", "5.11.0", "PostgreSQL ドライバ・接続プール（pgxpool）・SQL ログ（tracelog）")],
    "nestjs": [("@nestjs/core・common", "12.2.0", "Web フレームワーク"), ("@nestjs/platform-express", "12.x", "Express 5.3.0 で動かす"),
               ("@nestjs/typeorm・typeorm", "12.x・1.1.2", "ORM"), ("pg", "8.23.1", "PostgreSQL ドライバ"), ("nunjucks", "3.2.4", "テンプレート"),
               ("class-validator・class-transformer", "0.15.1・0.5.1", "入力チェック・型変換"), ("express-session", "1.19", "セッション（flash 用）"),
               ("typescript", "6.0.3", "コンパイラ（開発時）")],
    "rails": [("rails", "8.1.4", "Web フレームワーク"), ("pg", "1.7.0", "PostgreSQL ドライバ"), ("puma", "8.0.2", "AP サーバー"),
              ("tzinfo-data", "", "Windows 用タイムゾーンデータ")],
}

METHODS = [
    ("層構成", ["Controller→Service\n→Repository→SqlMap", "Controller→Service\n→Mapper→Mapper XML", "views→services\n→models（ORM）", "Controller→Service\n→Model（Eloquent）", "web→service\n→repository（SQL）", "Controller→Service\n→Repository（TypeORM）", "Controller→Model\n（Service 層なし）"]),
    ("ルーティング", ["規約ルート\n{controller}/{action}/{id?}", "@GetMapping\n@PostMapping", "urls.py", "routes/web.php", "server.go\n（mux.HandleFunc）", "@Get／@Post", "config/routes.rb"]),
    ("トランザクション", ["ISqlMapper.\nBeginTransaction", "@Transactional", "@transaction.atomic", "DB::transaction", "pgx.BeginFunc", "dataSource.\ntransaction", "save が自動で\nトランザクション"]),
    ("楽観的排他制御", ["WHERE Version=\n（SqlMap に記述）", "WHERE version=\n（Mapper XML）", "_update_with_version\n（自作）", "UpdatesWithVersion\n（自作）", "WHERE version=\n（SQL に記述）", "updateWithVersion\n（自作）", "lock_version 列\n（Rails 標準）"]),
    ("動的な検索条件", ["<IsNotEmpty>\n<IsNotNull>", "<if> <where>", "if＋filter()", "if＋where()", "if＋append", "if＋andWhere()", "if＋where()"]),
    ("ページング", ["OFFSET…FETCH", "OFFSET…FETCH", "Paginator", "paginate()", "LIMIT…OFFSET", "offset()／limit()", "自作（Page）"]),
    ("処理結果メッセージ\n（flash）", ["TempData", "RedirectAttributes", "messages\n（Cookie 保存）", "session()->flash()\n（ファイルセッション）", "Cookie（自作）", "express-session\n（メモリ）", "flash"]),
    ("CSRF 対策", ["トークン\n（標準）", "なし", "トークン\n（標準）", "トークン\n（標準）", "Origin／Sec-Fetch-Site\nヘッダで判定", "Origin／Sec-Fetch-Site\nヘッダで判定", "トークン\n（標準）"]),
    ("入力エラー時の画面", ["その場で再表示", "その場で再表示", "その場で再表示", "リダイレクトして\n再表示", "その場で再表示", "その場で再表示", "その場で再表示"]),
    ("検索の大文字小文字等", ["照合順序で\n大小・全半角・かな\nを区別しない", "UPPER() で\n大小のみ同一視", "icontains で\n大小のみ同一視", "照合順序で\n大小・全半角・かな\nを区別しない", "ILIKE で\n大小のみ同一視", "ILIKE で\n大小のみ同一視", "ILIKE で\n大小のみ同一視"]),
    ("日時の保存", ["ローカル時刻", "ローカル時刻", "タイムゾーン付き\n（USE_TZ=True）", "ローカル時刻\n（Asia/Tokyo）", "ローカル時刻", "ローカル時刻", "UTC で保存\n画面は日本時間"]),
    ("SQL ログ", ["―", "Mapper の\nDEBUG ログ", "―", "―", "コンソール\n（tracelog）", "コンソール\n（logging）", "コンソール\n＋development.log"]),
]

ENV = [
    ("OS", "Windows 11 Home（全版を同じ PC で開発・実行）"),
    ("DBMS の起動", "4 つの DBMS はすべて Windows サービス（手動起動）。起動には管理者権限が必要。使う版の DBMS だけ起動する。"),
    ("DB の作成", "各版の db\\setup.ps1 で、ユーザー・データベース（またはスキーマ）・テーブル・サンプルデータを作る。既存のテーブルは作り直す。"),
    ("PostgreSQL の共用", "django・go・nestjs・rails は同じデータベース order_management（所有者 orderapp）を使い、スキーマで分ける（django は public）。postgres ユーザーのパスワードがなくても setup.ps1 が動くようにしている。"),
    ("同時起動", "ポートが重ならないので 7 版を同時に起動できる。"),
    ("注意（Rails）", "bin/rails db:drop・db:reset・db:setup は使わない（共用のデータベースごと消える）。初期化は db\\setup.ps1 で行う。"),
]

OMIT = [
    ("認証・認可", "なし（全版）"),
    ("通信の暗号化", "HTTP のみ（HTTPS は設定していない）"),
    ("秘密情報", "DB のパスワード・セッションの秘密鍵などを設定ファイルやソースに直接書いている"),
    ("CSRF 対策", "spring 版のみなし（Spring Security を入れていない）"),
    ("エラー画面", "nestjs 版の 404・500 は NestJS 標準の JSON のまま"),
    ("自動テスト", "なし（spring に雛形の起動テストがあるのみ）"),
    ("監視・運用", "ログのローテーション、監視、バックアップなどは考慮していない（開発用サンプルのため）"),
]


def matrix(ws, r, rows, with_group=True):
    """行＝項目、列＝7 版の比較表"""
    head = [("区分", 3), ("項目", 5)] if with_group else [("項目", LABEL_W)]
    c = 1
    for name, w in head + [(v, COL) for v in VERSIONS]:
        put(ws, r, c, c + w - 1, name, bold=True, fill=FILL_HEAD, align="center")
        c += w
    r += 1
    for row in rows:
        if with_group:
            g, label, vals = row
        else:
            label, vals = row
        c = 1
        if with_group:
            put(ws, r, 1, 3, g, bold=True, fill=FILL_LABEL if g else None, valign="top")
            put(ws, r, 4, 8, label, fill=FILL_LABEL, valign="top")
        else:
            put(ws, r, 1, LABEL_W, label, fill=FILL_LABEL, valign="top")
        c = LABEL_W + 1
        for v in vals:
            put(ws, r, c, c + COL - 1, v, valign="top", size=8)
            c += COL
        fit_row(ws, r, [(label, 5)] + [(v, COL * 0.9) for v in vals])
        r += 1
    return r


def tech_spec(path):
    saved = common.SUBSYSTEM
    common.SUBSYSTEM = "受注管理（全 7 版）"
    try:
        _tech_spec(path)
    finally:
        common.SUBSYSTEM = saved


def _tech_spec(path):
    doc = "技術設計書"
    wb = new_book()
    cover(wb, doc, "受注管理システムの各版（言語・フレームワーク別）について、使用している技術（言語・フレームワーク・サーバー・DBMS・ライブラリ）と実装方式を定義する。",
          ["7 版は同じ業務仕様（画面・URL・動作）を、言語・フレームワーク別に実装した比較用サンプル。業務仕様は他の設計書（ASP.NET Core 版基準）を参照。",
           "バージョンは 2026/10/25 時点のライブラリ定義ファイル・ロックファイル・インストール済みソフトから確認した値。"])
    history(wb, doc)
    toc(wb, doc, [("技術スタック一覧", "版ごとの言語・FW・サーバー・DBMS"), ("システム構成図", "ブラウザ・AP・DB の配置"),
                  ("主要ライブラリ", "版ごとの依存ライブラリとバージョン"), ("実装方式比較", "トランザクション・排他・CSRF などの実装方式"),
                  ("開発環境", "前提・運用上の注意"), ("省略事項", "サンプルとして実装していない非機能")])

    ws = grid_sheet(wb, "技術スタック一覧")
    r = header_block(ws, doc, "技術スタック一覧")
    r = section(ws, r, "技術スタック一覧")
    r = matrix(ws, r, STACK)
    note(ws, r + 1, "※ 「本番運用時の一般的な構成」は各技術でよく使われる構成の参考情報。本サンプルは開発用の起動方法（上の行）でのみ動かしている。", size=8, color="595959")

    # システム構成図
    ws = grid_sheet(wb, "システム構成図")
    r = header_block(ws, doc, "システム構成図")
    r = section(ws, r, "システム構成図（開発 PC 1 台に全版を配置）") + 1
    pc_top = r
    put(ws, r, 2, 63, "開発 PC（Windows 11）", bold=True, border=False, fill=PatternFill("solid", fgColor="EDEDED"))
    r += 2
    br = PatternFill("solid", fgColor="FFF2CC")
    ap = PatternFill("solid", fgColor="DDEBF7")
    dbf = PatternFill("solid", fgColor="E2EFDA")
    put(ws, r, 3, 11, "ブラウザ\n（Edge／Chrome）", r2=r + 13, fill=br, bold=True, align="center")
    apps = [("aspnet-core", "Kestrel", "5099", 0), ("spring", "組込み Tomcat", "8080", 1), ("laravel", "PHP 組込みサーバー", "8001", 3),
            ("django", "runserver", "8000", 2), ("go", "net/http", "8002", 2), ("nestjs", "Express（Node.js）", "3000", 2), ("rails", "Puma", "3001", 2)]
    dbs = [("SQL Server 2025 Express\nOrderManagement", 1), ("Oracle 26ai Free\nFREEPDB1 / ORDERAPP", 1), ("PostgreSQL 18\norder_management\n（public／go／nestjs／rails）", 4), ("MySQL 8.4\norder_management", 1)]
    for i, (name, srv, port, _) in enumerate(apps):
        rr = r + i * 2
        put(ws, rr, 12, 17, "HTTP →", border=False, align="center", size=8)
        put(ws, rr, 18, 33, f"{name}（:{port}）\n{srv}", fill=ap, r2=rr + 1 if False else rr, size=8)
        ws.row_dimensions[rr].height = 26
        put(ws, rr, 34, 39, "SQL →", border=False, align="center", size=8)
    order = [0, 1, 3, 2]  # 行の並び：SQL Server, Oracle, MySQL, PostgreSQL
    rows_for = {0: (0, 0), 1: (1, 1), 3: (2, 2), 2: (3, 6)}
    for di in order:
        a, b = rows_for[di]
        put(ws, r + a * 2, 40, 58, dbs[di][0], r2=r + b * 2, fill=dbf, bold=True, align="center", size=8)
    r += 15
    for c in range(2, 64):
        ws.cell(row=r, column=c).border = Border(top=THIN)
    r += 1
    r = note(ws, r, "・ブラウザから各版のポートへ HTTP でアクセスする。各版は 1 プロセスで動き、Web サーバーと AP サーバーを兼ねる（前段のリバースプロキシなし）。", 2)
    r = note(ws, r, "・django・go・nestjs・rails は同じ PostgreSQL のデータベースをスキーマで分けて使う。aspnet-core・spring・laravel はそれぞれ専用の DBMS を使う。", 2)

    ws = grid_sheet(wb, "主要ライブラリ")
    r = header_block(ws, doc, "主要ライブラリ")
    r = section(ws, r, "主要ライブラリ（実行時に使うもの）")
    rows = []
    for v in VERSIONS:
        for i, (n, ver, d) in enumerate(LIBS[v]):
            rows.append([v if i == 0 else "", n, ver, d])
    table(ws, r, [("版", 7), ("ライブラリ", 18), ("バージョン", 9), ("用途", 30)], rows)

    ws = grid_sheet(wb, "実装方式比較")
    r = header_block(ws, doc, "実装方式比較")
    r = section(ws, r, "実装方式比較")
    r = matrix(ws, r, METHODS, with_group=False)
    note(ws, r + 1, "※ 業務仕様（画面・URL・入力チェックの内容・業務ルール）は全版共通。違いは実装方式と、上表の「入力エラー時の画面」「検索」「日時」など一部の動作のみ。", size=8, color="595959")

    ws = grid_sheet(wb, "開発環境")
    r = header_block(ws, doc, "開発環境")
    r = section(ws, r, "開発環境・運用上の注意")
    table(ws, r, [("項目", 10), ("内容", 54)], ENV)

    ws = grid_sheet(wb, "省略事項")
    r = header_block(ws, doc, "省略事項")
    r = section(ws, r, "サンプルとして実装していない非機能")
    table(ws, r, [("項目", 10), ("内容", 54)], OMIT)
    finish(wb, path)
