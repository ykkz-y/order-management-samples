class ApplicationRecord < ActiveRecord::Base
  primary_abstract_class

  INVALID_FORMAT = "入力値の形式が正しくありません。"

  # 楽観的排他制御エラー（ActiveRecord::StaleObjectError）のときに表示するメッセージ
  CONCURRENCY_ERROR = "他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。"
end
