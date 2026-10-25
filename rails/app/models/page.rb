# 一覧の 1 ページ分の検索結果
class Page
  SIZE = 10 # 1 ページあたりの件数

  attr_reader :items, :total, :number

  # 件数を数えてからページを確定し、そのページの行を取得する
  def initialize(relation, page)
    @total = relation.count
    @number = page.to_i.clamp(1, last_page)
    @items = relation.offset((@number - 1) * SIZE).limit(SIZE).to_a
  end

  def last_page = [(total + SIZE - 1) / SIZE, 1].max
  def prev? = number > 1
  def next? = number < last_page
  def first_item = items.empty? ? 0 : (number - 1) * SIZE + 1
  def last_item = (number - 1) * SIZE + items.size
end
