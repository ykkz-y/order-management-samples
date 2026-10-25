"""画面イベントと処理手順（画面仕様書のイベント一覧・処理仕様書で共用）

steps の各要素は (段落番号, 内容)。段落番号の "." の数で字下げする。
"""


def _search_steps(cond_cls, sql_scope, extra_init=None, sort=""):
    s = [
        ("1", f"リクエストのクエリ文字列を検索条件（{cond_cls}）に変換する。"),
        ("1.1", "ページ番号（Page）が未指定・1 未満・数値以外のときは 1 とする。"),
        ("1.2", "文字列の条件は前後の空白を除き、空なら条件なしとする。"),
    ]
    s += extra_init or []
    s += [
        ("2", f"件数を取得する。【SQL】{sql_scope}.Count"),
        ("3", f"1 ページ分（10 件）を取得する。【SQL】{sql_scope}.Search（OFFSET＝(Page−1)×10）{sort}"),
        ("4", "検索条件と検索結果を画面に設定して表示する。"),
        ("4.1", "件数が 0 件のときは「該当するデータがありません。」、それ以外は「全 N 件中 a ～ b 件を表示」を表示する。"),
        ("4.2", "総ページ数（＝件数÷10 の切り上げ）が 2 以上のときだけページャを表示する。"),
    ]
    return s


def _master(name, key, cls, scope, scr_list, scr_edit, msg_c, msg_u, msg_d, msg_dup, code):
    return {
        scr_list: [
            dict(name="初期表示・検索", trigger=f"メニュー「{name}マスタ」押下／検索ボタン押下／ページャ押下／クリア押下",
                 req=f"GET /{key}", summary=f"条件に合う{name}を検索し一覧表示する", dest="自画面",
                 steps=_search_steps(f"{cls}SearchCondition", scope,
                                     extra_init=[("1.3", "カテゴリのプルダウン用に、カテゴリの一覧を取得する。【SQL】Product.GetCategories")] if cls == "Product" else None,
                                     sort=f"並び順：{name}コード昇順。削除済みは除く。")),
            dict(name="新規登録", trigger="「新規登録」ボタン押下", req=f"GET /{key}/Create",
                 summary=f"{name}登録画面を表示する", dest=f"{scr_edit}（登録）", steps=[]),
            dict(name="編集", trigger="一覧の「編集」ボタン押下", req=f"GET /{key}/Edit/{{id}}",
                 summary=f"{name}編集画面を表示する", dest=f"{scr_edit}（編集）", steps=[]),
            dict(name="削除", trigger="一覧の「削除」ボタン押下 → 確認ダイアログで OK",
                 req=f"POST /{key}/Delete/{{id}}", summary=f"{name}を論理削除する", dest="自画面（一覧の再表示）",
                 steps=[
                     ("1", f"確認ダイアログ「{name}「{{{name}名}}」を削除します。よろしいですか？」を表示する（クライアント）。キャンセルなら何もしない。"),
                     ("2", f"{name}を論理削除する。【SQL】{scope}.Delete（条件：{name}ID・バージョン一致・未削除）"),
                     ("2.1", "更新件数が 0 件のときは排他エラーとする。エラーメッセージ MSG-90 を設定して 4 へ。"),
                     ("3", f"成功メッセージ {msg_d} を設定する。"),
                     ("4", f"{name}一覧（条件なし）へリダイレクトする。"),
                 ]),
        ],
        scr_edit: [
            dict(name="初期表示（登録）", trigger=f"{scr_list}「新規登録」押下", req=f"GET /{key}/Create",
                 summary="空の入力画面を表示する", dest="自画面",
                 steps=[("1", f"{name}ID＝0、各項目を空（単価は 0）にして表示する。タイトルは「{name}登録」、ボタンは「登録」。")]),
            dict(name="初期表示（編集）", trigger=f"{scr_list}「編集」押下", req=f"GET /{key}/Edit/{{id}}",
                 summary=f"{name}を取得して入力画面に表示する", dest="自画面",
                 steps=[
                     ("1", f"{name}を取得する。【SQL】{scope}.GetById（削除済みは対象外）"),
                     ("1.1", "取得できないときは HTTP 404 を返す。"),
                     ("2", f"取得した内容を表示する。バージョンは hidden に保持する。タイトルは「{name}編集」、ボタンは「更新」。"),
                 ]),
            dict(name="登録", trigger="「登録」ボタン押下", req=f"POST /{key}/Create",
                 summary=f"{name}を登録する", dest=f"{scr_list}（成功時）／自画面（エラー時）",
                 steps=[
                     ("1", "入力チェックを行う（チェックマトリクス仕様書 参照）。クライアント側（jQuery Validation）とサーバー側の両方で行う。"),
                     ("1.1", "エラーがあれば、入力内容を保持したまま本画面を再表示し、各項目の下にメッセージを表示する。"),
                     ("2", f"{name}コードの重複を確認する。【SQL】{scope}.CountByCode（自分以外。削除済みも含む）"),
                     ("2.1", f"1 件以上あれば {msg_dup} をエラーサマリに表示して本画面を再表示する。"),
                     ("3", f"{name}を登録する。【SQL】{scope}.Insert（バージョン＝1、登録日時・更新日時＝現在日時）"),
                     ("4", f"成功メッセージ {msg_c} を設定し、{name}一覧へリダイレクトする。"),
                 ]),
            dict(name="更新", trigger="「更新」ボタン押下", req=f"POST /{key}/Edit",
                 summary=f"{name}を更新する", dest=f"{scr_list}（成功時）／自画面（エラー時）",
                 steps=[
                     ("1", "入力チェックを行う（登録と同じ）。"),
                     ("2", f"{name}コードの重複を確認する（登録と同じ。自分自身は除く）。"),
                     ("3", f"{name}を更新する。【SQL】{scope}.Update（条件：{name}ID・バージョン一致・未削除。バージョン＋1、更新日時＝現在日時）"),
                     ("3.1", "更新件数が 0 件のときは MSG-90 をエラーサマリに表示して本画面を再表示する。"),
                     ("4", f"成功メッセージ {msg_u} を設定し、{name}一覧へリダイレクトする。"),
                 ]),
            dict(name="一覧へ戻る", trigger="「一覧へ戻る」ボタン押下", req=f"GET /{key}",
                 summary="入力内容を破棄して一覧へ戻る", dest=scr_list, steps=[]),
        ],
    }


EVENTS = {
    "SCR-01": [
        dict(name="初期表示", trigger="システム名・URL 直接入力", req="GET /", summary="集計値と最近の受注を表示する", dest="自画面",
             steps=[
                 ("1", "当月の初日（月初）と翌月の初日を求める（サーバーの日付）。"),
                 ("2", "集計値を取得する。【SQL】Order.GetDashboardSummary"),
                 ("2.1", "当月の受注件数・受注金額：受注日が 月初 以上 翌月初 未満、かつ ステータス≠9（キャンセル）。"),
                 ("2.2", "未出荷の受注：ステータス＝0（受注）の件数。期間条件なし。"),
                 ("2.3", "マスタ登録数：削除されていない顧客・商品の件数。"),
                 ("3", "最近の受注を 5 件取得する。【SQL】Order.GetRecent（受注ID の降順）"),
                 ("4", "画面に表示する。"),
             ]),
        dict(name="一覧を見る", trigger="「一覧を見る」リンク押下", req="GET /Orders?Status=0", summary="ステータス＝受注で受注一覧を検索する", dest="SCR-11", steps=[]),
        dict(name="受注を登録する", trigger="「受注を登録する」ボタン押下", req="GET /Orders/Create", summary="受注登録画面を表示する", dest="SCR-13（登録）", steps=[]),
        dict(name="受注番号リンク", trigger="最近の受注の受注番号押下", req="GET /Orders/Details/{id}", summary="受注詳細画面を表示する", dest="SCR-12", steps=[]),
    ],
    "SCR-11": [
        dict(name="初期表示・検索", trigger="メニュー「受注」押下／検索ボタン押下／ページャ押下／クリア押下",
             req="GET /Orders", summary="条件に合う受注を検索し一覧表示する", dest="自画面",
             steps=_search_steps("OrderSearchCondition", "Order",
                                 extra_init=[("1.3", "顧客のプルダウン用に、削除されていない顧客を取得する。【SQL】Customer.GetAll"),
                                             ("1.4", "動的条件：受注番号（部分一致）・顧客（一致）・受注日の開始（以上）・終了（以下）・ステータス（一致）のうち、入力された条件だけを AND で結合する。")],
                                 sort="並び順：受注日 降順、受注ID 降順。") + [
                 ("4.3", "ステータスが受注（0）の行だけ「変更」ボタンを表示する。"),
             ]),
        dict(name="新規登録", trigger="「新規登録」ボタン押下", req="GET /Orders/Create", summary="受注登録画面を表示する", dest="SCR-13（登録）", steps=[]),
        dict(name="受注番号リンク", trigger="一覧の受注番号押下", req="GET /Orders/Details/{id}", summary="受注詳細画面を表示する", dest="SCR-12", steps=[]),
        dict(name="変更", trigger="一覧の「変更」ボタン押下", req="GET /Orders/Edit/{id}", summary="受注変更画面を表示する", dest="SCR-13（変更）", steps=[]),
    ],
    "SCR-12": [
        dict(name="初期表示", trigger="受注番号リンク押下／登録・変更・出荷・キャンセル後のリダイレクト",
             req="GET /Orders/Details/{id}", summary="受注ヘッダと明細を表示する", dest="自画面",
             steps=[
                 ("1", "受注ヘッダを取得する。【SQL】Order.GetById（顧客マスタと結合）"),
                 ("1.1", "取得できないときは HTTP 404 を返す。"),
                 ("2", "受注明細を取得する。【SQL】Order.GetDetails（商品マスタと結合、行番号順）"),
                 ("3", "画面に表示する。ステータスが受注（0）のときだけ「変更」「出荷済にする」「キャンセル」ボタンを表示する。"),
             ]),
        dict(name="変更", trigger="「変更」ボタン押下", req="GET /Orders/Edit/{id}", summary="受注変更画面を表示する", dest="SCR-13（変更）", steps=[]),
        dict(name="出荷済にする", trigger="「出荷済にする」ボタン押下 → 確認ダイアログで OK", req="POST /Orders/Ship/{id}",
             summary="ステータスを出荷済（1）にする", dest="自画面（再表示）",
             steps=[
                 ("1", "確認ダイアログ「この受注を出荷済にします。よろしいですか？」を表示する（クライアント）。キャンセルなら何もしない。"),
                 ("2", "ステータスを更新する。【SQL】Order.UpdateStatus（Status＝1。条件：受注ID・バージョン一致・ステータス＝0）"),
                 ("2.1", "更新件数が 0 件のときは MSG-90 をエラーメッセージに設定して 4 へ（他の利用者が先に更新した、または既に受注以外のステータス）。"),
                 ("3", "成功メッセージ MSG-13 を設定する。"),
                 ("4", "受注詳細画面へリダイレクトする。"),
             ]),
        dict(name="キャンセル", trigger="「キャンセル」ボタン押下 → 確認ダイアログで OK", req="POST /Orders/Cancel/{id}",
             summary="ステータスをキャンセル（9）にする", dest="自画面（再表示）",
             steps=[
                 ("1", "確認ダイアログ「この受注をキャンセルします。よろしいですか？」を表示する（クライアント）。"),
                 ("2", "ステータスを更新する。【SQL】Order.UpdateStatus（Status＝9。条件は出荷済にすると同じ）"),
                 ("2.1", "更新件数が 0 件のときは MSG-90 をエラーメッセージに設定して 4 へ。"),
                 ("3", "成功メッセージ MSG-14 を設定する。"),
                 ("4", "受注詳細画面へリダイレクトする。"),
             ]),
        dict(name="一覧へ戻る", trigger="「一覧へ戻る」ボタン押下", req="GET /Orders", summary="受注一覧（条件なし）を表示する", dest="SCR-11", steps=[]),
    ],
    "SCR-13": [
        dict(name="初期表示（登録）", trigger="「新規登録」「受注を登録する」押下", req="GET /Orders/Create",
             summary="空の受注入力画面を表示する", dest="自画面",
             steps=[
                 ("1", "受注ID＝0、受注日＝当日、明細＝空の 1 行（商品未選択・単価 0・数量 1）とする。"),
                 ("2", "プルダウン用に、削除されていない顧客・商品を取得する。【SQL】Customer.GetAll、Product.GetAll"),
                 ("3", "タイトル「受注登録」、ボタン「登録」「一覧へ戻る」で表示する。"),
             ]),
        dict(name="初期表示（変更）", trigger="「変更」ボタン押下", req="GET /Orders/Edit/{id}",
             summary="受注を取得して入力画面に表示する", dest="自画面／SCR-12",
             steps=[
                 ("1", "受注ヘッダ・明細を取得する。【SQL】Order.GetById、Order.GetDetails"),
                 ("1.1", "取得できないときは HTTP 404 を返す。"),
                 ("1.2", "ステータスが受注（0）以外のときは、MSG-91 をエラーメッセージに設定して受注詳細画面へリダイレクトする。"),
                 ("2", "取得した内容を入力欄に設定する。受注番号は読み取り専用で表示し、受注ID・受注番号・バージョンは hidden に保持する。"),
                 ("3", "プルダウン用に顧客・商品を取得する（登録と同じ）。"),
                 ("4", "タイトル「受注変更」、ボタン「更新」「詳細へ戻る」で表示する。"),
             ]),
        dict(name="商品選択", trigger="明細の商品プルダウン変更", req="（クライアント）", summary="商品マスタの単価を単価欄に設定する", dest="―",
             steps=[("1", "選んだ商品の単価（option の data-price）を、その行の単価欄に設定する。未選択に戻したときは 0。"),
                    ("2", "金額を再計算する（「金額再計算」参照）。")]),
        dict(name="行を追加", trigger="「行を追加」ボタン押下", req="（クライアント）", summary="明細行を末尾に追加する", dest="―",
             steps=[("1", "1 行目を複製し、商品＝未選択・単価＝0・数量＝1 にして末尾に追加する。"),
                    ("2", "行番号と項目名の添字（Details[n].xxx）を 0 から振り直し、金額を再計算する。")]),
        dict(name="行削除", trigger="明細の「削除」ボタン押下", req="（クライアント）", summary="明細行を削除する", dest="―",
             steps=[("1", "明細が 2 行以上のときはその行を削除する。1 行だけのときは削除せず、商品＝未選択・単価＝0・数量＝1 に戻す。"),
                    ("2", "行番号と添字を振り直し、金額を再計算する。")]),
        dict(name="金額再計算", trigger="単価・数量の入力、商品選択、行の追加・削除", req="（クライアント）",
             summary="明細金額と合計を表示する", dest="―",
             steps=[("1", "商品が選ばれている行の金額＝単価×数量を表示する（未選択の行は空欄、合計にも含めない）。"),
                    ("2", "小計＝金額の合計、消費税＝floor(小計×0.10)、合計金額＝小計＋消費税 を 3 桁区切りで表示する。"),
                    ("3", "※ 表示用。保存する金額はサーバーで計算し直す。")]),
        dict(name="登録", trigger="「登録」ボタン押下", req="POST /Orders/Create",
             summary="受注ヘッダと明細を登録する", dest="SCR-12（成功時）／自画面（エラー時）",
             steps=[
                 ("1", "入力チェックを行う（チェックマトリクス仕様書 参照）。サーバー側のみ。"),
                 ("1.1", "エラーがあれば入力内容を保持したまま本画面を再表示し、エラーサマリに全エラーを表示する。明細が 0 行なら空の 1 行を足して表示する。"),
                 ("2", "明細を取り込む。"),
                 ("2.1", "商品が選ばれていない行を除き、残った行に画面の並び順で行番号 1, 2, … を振る。"),
                 ("2.2", "1 行も残らないときは MSG-92 をエラーサマリに表示して本画面を再表示する。"),
                 ("3", "金額を計算する。明細金額＝単価×数量、小計＝明細金額の合計、消費税＝floor(小計×10%)、合計金額＝小計＋消費税。"),
                 ("4", "トランザクションを開始する。"),
                 ("4.1", "受注ヘッダを登録する。【SQL】Order.Insert（ステータス＝0。受注番号は ORD-受注日(yyyyMMdd)-シーケンス 5 桁 で採番）"),
                 ("4.2", "採番された受注ID を各明細に設定し、明細を 1 行ずつ登録する。【SQL】Order.InsertDetail"),
                 ("4.3", "コミットする。途中で例外が発生したらロールバックして例外を上位へ送る。"),
                 ("5", "成功メッセージ MSG-11 を設定し、登録した受注の詳細画面へリダイレクトする。"),
             ]),
        dict(name="更新", trigger="「更新」ボタン押下", req="POST /Orders/Edit",
             summary="受注ヘッダを更新し、明細を入れ替える", dest="SCR-12（成功時）／自画面（エラー時）",
             steps=[
                 ("1", "入力チェック・明細の取り込み・金額計算を行う（登録の 1〜3 と同じ）。"),
                 ("2", "トランザクションを開始する。"),
                 ("2.1", "受注ヘッダを更新する。【SQL】Order.Update（条件：受注ID・バージョン一致・ステータス＝0。バージョン＋1）"),
                 ("2.2", "更新件数が 0 件のときはロールバックし、MSG-90 をエラーサマリに表示して本画面を再表示する。"),
                 ("2.3", "明細を全件削除する。【SQL】Order.DeleteDetails"),
                 ("2.4", "明細を 1 行ずつ登録する。【SQL】Order.InsertDetail"),
                 ("2.5", "コミットする。"),
                 ("3", "成功メッセージ MSG-12 を設定し、受注詳細画面へリダイレクトする。"),
             ]),
        dict(name="戻る", trigger="「一覧へ戻る」／「詳細へ戻る」押下", req="GET /Orders ／ GET /Orders/Details/{id}",
             summary="入力内容を破棄して戻る", dest="SCR-11（登録時）／SCR-12（変更時）", steps=[]),
    ],
}
EVENTS.update(_master("顧客", "Customers", "Customer", "Customer", "SCR-21", "SCR-22", "MSG-21", "MSG-22", "MSG-23", "MSG-93", "CustomerCode"))
EVENTS.update(_master("商品", "Products", "Product", "Product", "SCR-31", "SCR-32", "MSG-31", "MSG-32", "MSG-33", "MSG-94", "ProductCode"))
