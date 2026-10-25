class ApplicationController < ActionController::Base
  private

  # 検索条件（クエリ文字列）。前後の空白を除く
  def search_param(key) = params[key].to_s.strip

  # LIKE 検索で % や _ を文字として扱うためのエスケープ
  def escape_like(value) = ActiveRecord::Base.sanitize_sql_like(value)
end
