"""起動手順書（各版の初回準備・起動・停止・データ初期化・トラブル対応）"""
import common
from common import *

CMD_FONT = "Consolas"

# DBMS: (名前, サービス名(起動順), 使う版)
DBMS = [
    ("SQL Server 2025 Express", ["MSSQL$SQLEXPRESS"], "aspnet-core"),
    ("Oracle AI Database 26ai Free", ["OracleOraDB23Home1TNSListener", "OracleServiceFREE"], "spring"),
    ("PostgreSQL 18", ["postgresql-x64-18"], "django／go／nestjs／rails"),
    ("MySQL 8.4", ["MySQL84"], "laravel"),
]


def svc_cmd(verb, names):
    return f"{verb}-Service " + ", ".join(f"'{n}'" for n in names)


# 版ごとの手順。各フェーズは [(作業, コマンド・操作, 確認・期待結果, 備考)]
APPS = [
    dict(
        key="aspnet-core", name="ASP.NET Core 版", dbms=0, port=5099,
        pre="・.NET 8 SDK\n・SQL Server Express（インスタンス名 SQLEXPRESS）",
        first=[
            ("ライブラリの取得", "（不要。初回の dotnet run で NuGet パッケージを自動取得する）", "", ""),
            ("DB・テーブル・サンプルデータの作成", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "エラーなく終了する", "Windows 認証で接続する。インスタンスが違うときは -Server \"サーバー名\""),
        ],
        start=[
            ("アプリの起動", "dotnet run --project src\\OrderManagement.Web --launch-profile http", "「Now listening on: http://localhost:5099」と表示される", "ブラウザが自動で開く（launchBrowser）"),
        ],
        reset=[("サンプルデータに戻す", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "テーブルが作り直される", "アプリを止めてから実行する")],
    ),
    dict(
        key="spring", name="Spring Boot 版", dbms=1, port=8080,
        pre="・JDK 21\n・Oracle Database Free（sqlplus が PATH にあること）\n・Maven は不要（Maven Wrapper 同梱）",
        first=[
            ("ライブラリの取得", "（不要。初回の mvnw 実行で Maven 本体とライブラリを自動取得する）", "", "初回は数分かかる"),
            ("ユーザー・テーブル・サンプルデータの作成", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1 -SystemPassword <SYSTEM のパスワード>", "エラーなく終了する", "SYSTEM のパスワードは Oracle のインストール時に決めたもの"),
        ],
        start=[
            ("アプリの起動", ".\\mvnw.cmd spring-boot:run", "「Tomcat started on port 8080」と表示される", ""),
        ],
        reset=[("サンプルデータに戻す", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1 -SystemPassword <SYSTEM のパスワード>", "テーブルが作り直される", "")],
    ),
    dict(
        key="django", name="Django 版", dbms=2, port=8000,
        pre="・Python 3.12 以上\n・PostgreSQL 18",
        first=[
            ("仮想環境の作成", "python -m venv .venv", ".venv フォルダができる", "作成済みなら不要"),
            ("ライブラリの取得", ".\\.venv\\Scripts\\pip install -r requirements.txt", "Successfully installed …", "作成済みなら不要"),
            ("DB ユーザー・DB・テーブル・サンプルデータの作成", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1 -PostgresPassword <postgres のパスワード>", "エラーなく終了する", "ユーザー orderapp・DB order_management が既にあれば不要（他の PostgreSQL 版と共用）"),
        ],
        start=[
            ("アプリの起動", ".\\.venv\\Scripts\\python manage.py runserver 8000", "「Starting development server at http://127.0.0.1:8000/」と表示される", ""),
        ],
        reset=[
            ("テーブルを最新にする", ".\\.venv\\Scripts\\python manage.py migrate", "No migrations to apply. など", "postgres のパスワード不要"),
            ("サンプルデータに戻す", ".\\.venv\\Scripts\\python manage.py seed_data", "エラーなく終了する", "postgres のパスワード不要"),
        ],
    ),
    dict(
        key="laravel", name="Laravel 版", dbms=3, port=8001,
        pre="・PHP 8.3 以上（拡張 pdo_mysql／mbstring／openssl／fileinfo）\n・Composer\n・MySQL 8",
        first=[
            ("ライブラリの取得", "composer install", "vendor フォルダができる", "取得済みなら不要"),
            ("DB・ユーザー・テーブル・サンプルデータの作成", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1 -RootPassword <MySQL の root パスワード>", "エラーなく終了する", ".env が無ければ作成し、アプリケーションキーも生成する"),
        ],
        start=[
            ("アプリの起動", "php artisan serve --port=8001", "「Server running on [http://127.0.0.1:8001]」と表示される", ""),
        ],
        reset=[("サンプルデータに戻す", "php artisan migrate:fresh --seed", "テーブルが作り直される", "root のパスワード不要（.env の orderapp で接続）")],
    ),
    dict(
        key="go", name="Go 版", dbms=2, port=8002,
        pre="・Go 1.25 以上（go.mod の指定）\n・PostgreSQL 18",
        first=[
            ("ライブラリの取得", "（不要。初回の go run で自動取得する）", "", ""),
            ("テーブル・サンプルデータの作成", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "エラーなく終了する", "orderapp・order_management が無いときだけ -PostgresPassword <postgres のパスワード> を付ける"),
        ],
        start=[
            ("アプリの起動", "go run .", "「http://localhost:8002 で待ち受けています」と表示される", "実行した SQL がコンソールに出る"),
        ],
        reset=[("サンプルデータに戻す", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "スキーマ go のテーブルが作り直される", "")],
    ),
    dict(
        key="nestjs", name="NestJS 版", dbms=2, port=3000,
        pre="・Node.js 22 以上\n・PostgreSQL 18",
        first=[
            ("ライブラリの取得", "npm install", "node_modules フォルダができる", "取得済みなら不要"),
            ("テーブル・サンプルデータの作成", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "エラーなく終了する", "orderapp・order_management が無いときだけ -PostgresPassword を付ける"),
        ],
        start=[
            ("アプリの起動", "npm run start:dev", "「Nest application successfully started」と表示される", "ソースを変更すると自動で再起動する"),
        ],
        reset=[("サンプルデータに戻す", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "スキーマ nestjs のテーブルが作り直される", "")],
    ),
    dict(
        key="rails", name="Rails 版", dbms=2, port=3001,
        pre="・Ruby 3.4（RubyInstaller の Devkit 付き）\n・PostgreSQL 18",
        first=[
            ("ライブラリの取得", "bundle install", "Bundle complete! と表示される", "取得済みなら不要"),
            ("テーブル・サンプルデータの作成", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "エラーなく終了する", "orderapp・order_management が無いときだけ -PostgresPassword を付ける"),
        ],
        start=[
            ("アプリの起動", "ruby bin\\rails server -p 3001", "「Listening on http://127.0.0.1:3001」と表示される", "SQL はコンソールと log\\development.log に出る"),
        ],
        reset=[("サンプルデータに戻す", "powershell -ExecutionPolicy Bypass -File db\\setup.ps1", "スキーマ rails が作り直される", "bin/rails db:drop・db:reset・db:setup は使わない（共用 DB ごと消える）")],
    ),
]

REVISION = ("1.1", "2026/12/31", "表紙・版ごとの手順", "フォルダの書き方をリポジトリ直下からの相対パスに変更")

TROUBLE = [
    ("go・node・ruby・php などが「見つからない」と出る", "ソフトを入れる前から開いていたターミナル（VS Code を含む）は、新しい PATH を読み込んでいない。",
     "ターミナルを開き直す。VS Code のターミナルなら VS Code ごと再起動する。"),
    ("DB に接続できない（接続拒否・タイムアウト）", "DBMS のサービスが止まっている（全サービスが手動起動）。",
     "「DBMS の起動・停止」シートの手順でサービスを起動する。Get-Service で Running を確認する。"),
    ("Start-Service で「アクセスが拒否されました」と出る", "サービスの起動には管理者権限が必要。",
     "PowerShell を「管理者として実行」で開き直して実行する。または services.msc から起動する。"),
    ("Oracle に接続できない（ORA-12541 など）", "リスナーが止まっている、またはデータベースの起動が終わっていない。",
     "OracleOraDB23Home1TNSListener と OracleServiceFREE の両方を起動し、1〜2 分待ってから再実行する。"),
    ("ポートが使用中で起動できない", "同じ版を二重に起動している、または他のソフトがポートを使っている。",
     "netstat -ano | findstr :<ポート番号> で使っているプロセス ID を調べ、不要なら止める。"),
    ("Laravel で「bootstrap\\cache directory must be present and writable」", "OneDrive などが読み取り専用属性を付けている。",
     "laravel\\db\\setup.ps1 をもう一度実行する（属性を外してから処理する）。"),
    ("setup.ps1 が「スクリプトの実行が無効」で動かない", "PowerShell の実行ポリシー。",
     "手順どおり powershell -ExecutionPolicy Bypass -File … の形で実行する。"),
    ("postgres のパスワードが分からない", "ユーザー orderapp・DB order_management が既にあれば postgres のパスワードは不要。",
     "go・nestjs・rails の setup.ps1 は -PostgresPassword なしで実行する。django は manage.py migrate と seed_data で初期化する。"),
]


def _steps(ws, r, title, rows, start_no=1):
    r = section(ws, r, title, 2)
    cols = [("No", 2), ("作業", 9), ("コマンド・操作", 27), ("確認・期待結果", 13), ("備考", 13)]
    c = 1
    for n, w in cols:
        put(ws, r, c, c + w - 1, n, bold=True, fill=FILL_HEAD, align="center")
        c += w
    r += 1
    for i, (work, cmd, check, memo) in enumerate(rows):
        vals = [str(start_no + i), work, cmd, check, memo]
        c = 1
        for j, ((n, w), v) in enumerate(zip(cols, vals)):
            cell = put(ws, r, c, c + w - 1, v, valign="top", align="center" if j == 0 else "left")
            if j == 2 and v[:1].isascii():
                cell.font = Font(name=CMD_FONT, size=9, color="1F3864")
            c += w
        fit_row(ws, r, [(v, w) for (n, w), v in zip(cols, vals)])
        r += 1
    return r + 1


def startup_spec(path):
    saved = common.SUBSYSTEM
    common.SUBSYSTEM = "受注管理（全 7 版）"
    try:
        _startup_spec(path)
    finally:
        common.SUBSYSTEM = saved


def _startup_spec(path):
    doc = "起動手順書"
    wb = new_book()
    cover(wb, doc, "受注管理システムの各版（7 版）を開発 PC で起動するための手順（初回準備・起動・動作確認・停止・データ初期化）を記載する。",
          ["コマンドは PowerShell で、各版のフォルダ（リポジトリ直下の <版>）に移動してから実行する。",
           "使う技術・バージョン・ポートの一覧は「技術設計書」を参照。"], version=REVISION[0])
    history(wb, doc, [REVISION])
    toc(wb, doc, [("起動一覧", "全版の起動方法の早見表"), ("DBMS の起動・停止", "4 つの DBMS のサービス操作")]
        + [(a["key"], a["name"] + "の手順") for a in APPS] + [("トラブル対応", "よくあるエラーと対処")])

    ws = grid_sheet(wb, "起動一覧")
    r = header_block(ws, doc, "起動一覧")
    r = section(ws, r, "起動一覧（早見表）")
    rows = [[a["key"], DBMS[a["dbms"]][0], "\n".join(DBMS[a["dbms"]][1]), a["start"][0][1], f"http://localhost:{a['port']}"] for a in APPS]
    r = table(ws, r, [("版", 6), ("DBMS", 11), ("起動する Windows サービス", 13), ("起動コマンド（版のフォルダで実行）", 22), ("URL", 12)], rows)
    for rr in range(r - len(rows), r):
        ws.cell(row=rr, column=31).font = Font(name=CMD_FONT, size=9, color="1F3864")
    r += 1
    r = section(ws, r, "基本の流れ")
    for t in ["1. 使う版の DBMS のサービスを起動する（管理者権限。「DBMS の起動・停止」シート）。",
              "2. 初めて動かす版は、版ごとのシートの「初回のみ」の手順を行う。",
              "3. 版のフォルダで起動コマンドを実行し、ブラウザで URL を開く。",
              "4. 使い終わったら、起動したターミナルで Ctrl＋C を押してアプリを止める。必要なら DBMS のサービスも止める。",
              "※ ポートが重ならないので、7 版を同時に起動できる。PostgreSQL を使う 4 版は、PostgreSQL のサービスを 1 回起動すればよい。"]:
        r = note(ws, r, t, 2)

    ws = grid_sheet(wb, "DBMS の起動・停止")
    r = header_block(ws, doc, "DBMS の起動・停止")
    r = section(ws, r, "DBMS の起動・停止（PowerShell を「管理者として実行」で開いて行う）")
    rows = []
    for name, svcs, users in DBMS:
        rows.append([name, users, svc_cmd("Start", svcs), svc_cmd("Stop", list(reversed(svcs))), "Get-Service " + ", ".join(f"'{s}'" for s in svcs)])
    r = table(ws, r, [("DBMS", 10), ("使う版", 8), ("起動", 17), ("停止", 17), ("状態確認（Running なら起動中）", 12)], rows)
    for rr in range(r - len(rows), r):
        for c in (19, 36, 53):
            ws.cell(row=rr, column=c).font = Font(name=CMD_FONT, size=9, color="1F3864")
    r += 1
    r = section(ws, r, "補足")
    for t in ["・4 つとも「手動」起動のサービス。PC を再起動したら、使う DBMS をもう一度起動する。",
              "・Oracle はリスナー（OracleOraDB23Home1TNSListener）とデータベース（OracleServiceFREE）の 2 つを起動する。起動後、接続できるまで 1〜2 分かかることがある。",
              "・SQL Server の名前に $ が入っているので、PowerShell では '…' で囲む。",
              "・GUI で操作する場合は services.msc（サービス）を開き、該当のサービスを右クリックして「開始」「停止」。"]:
        r = note(ws, r, t, 2)

    for a in APPS:
        ws = grid_sheet(wb, a["key"])
        r = header_block(ws, doc, f"{a['key']} {a['name']}")
        r = section(ws, r, f"{a['name']}　概要")
        r = table(ws, r, [("フォルダ", 10), ("DBMS", 11), ("URL", 10), ("前提ソフト", 33)],
                  [[a["key"], DBMS[a["dbms"]][0], f"http://localhost:{a['port']}", a["pre"]]])
        r += 1
        r = section(ws, r, "手順")
        r = _steps(ws, r, "0. 準備（毎回）", [
            ("DBMS の起動", svc_cmd("Start", DBMS[a["dbms"]][1]), "Get-Service で Running", "管理者 PowerShell。起動済みなら不要"),
            ("フォルダへ移動", f"cd {a['key']}", "", "リポジトリのフォルダから移動する。以降のコマンドは移動先で実行"),
        ])
        r = _steps(ws, r, "1. 初回のみ", a["first"])
        r = _steps(ws, r, "2. 起動", a["start"])
        r = _steps(ws, r, "3. 動作確認", [
            ("トップ画面を開く", f"ブラウザで http://localhost:{a['port']} を開く", "「受注管理システム」のトップ画面が表示される", ""),
            ("一覧の確認", "メニューの「受注」「顧客マスタ」「商品マスタ」を開く", "サンプルデータ（受注 7 件・顧客 12 件・商品 10 件）が表示される", "データを変更していない場合"),
        ])
        r = _steps(ws, r, "4. 停止", [
            ("アプリの停止", "起動したターミナルで Ctrl＋C", "コマンド待ちに戻る", "「バッチ ジョブを終了しますか」と出たら Y"),
            ("DBMS の停止（任意）", svc_cmd("Stop", list(reversed(DBMS[a["dbms"]][1]))), "Get-Service で Stopped",
             "django・go・nestjs・rails が使っていないか確認してから" if a["dbms"] == 2 else ""),
        ])
        r = _steps(ws, r, "5. データを初期状態に戻す（必要なとき）", a["reset"])

    ws = grid_sheet(wb, "トラブル対応")
    r = header_block(ws, doc, "トラブル対応")
    r = section(ws, r, "トラブル対応")
    table(ws, r, [("No", 2), ("現象", 16), ("原因", 20), ("対処", 26)],
          [[str(i + 1), *t] for i, t in enumerate(TROUBLE)], center_cols=(0,))
    finish(wb, path)
