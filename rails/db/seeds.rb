# サンプルデータ。db\setup.ps1 でテーブルを作り直したあとに bin/rails db:seed で投入する

CUSTOMERS = [
  ["C0001", "株式会社青葉商事", "アオバショウジ", "100-0005", "東京都千代田区丸の内1-1-1", "03-1111-2222", "info@aoba.example.jp"],
  ["C0002", "北斗システム株式会社", "ホクトシステム", "060-0001", "北海道札幌市中央区北一条西2-2", "011-222-3333", "sales@hokuto.example.jp"],
  ["C0003", "有限会社さくら文具", "サクラブング", "530-0001", "大阪府大阪市北区梅田3-3-3", "06-3333-4444", "order@sakura.example.jp"],
  ["C0004", "みなと物流株式会社", "ミナトブツリュウ", "231-0023", "神奈川県横浜市中区山下町4-4", "045-444-5555", nil],
  ["C0005", "株式会社東海エンジニアリング", "トウカイエンジニアリング", "450-0002", "愛知県名古屋市中村区名駅5-5-5", "052-555-6666", "contact@tokai.example.jp"],
  ["C0006", "九州フーズ株式会社", "キュウシュウフーズ", "812-0011", "福岡県福岡市博多区博多駅前6-6", "092-666-7777", nil],
  ["C0007", "株式会社山手デザイン", "ヤマノテデザイン", "150-0002", "東京都渋谷区渋谷7-7-7", "03-7777-8888", "hello@yamanote.example.jp"],
  ["C0008", "瀬戸内電機株式会社", "セトウチデンキ", "730-0011", "広島県広島市中区基町8-8", "082-888-9999", nil],
  ["C0009", "株式会社みちのく建設", "ミチノクケンセツ", "980-0021", "宮城県仙台市青葉区中央9-9-9", "022-999-0000", "info@michinoku.example.jp"],
  ["C0010", "信州精密工業株式会社", "シンシュウセイミツコウギョウ", "380-0823", "長野県長野市南千歳10-10", "026-100-1010", nil],
  ["C0011", "株式会社京都和紙", "キョウトワシ", "600-8216", "京都府京都市下京区東塩小路町11", "075-111-1111", "shop@kyotowashi.example.jp"],
  ["C0012", "沖縄トレーディング合同会社", "オキナワトレーディング", "900-0015", "沖縄県那覇市久茂地12-12", "098-121-1212", nil]
].freeze

PRODUCTS = [
  ["P0001", "ノートPC 14型", "パソコン", 128_000],
  ["P0002", "デスクトップPC", "パソコン", 98_000],
  ["P0003", "24型液晶モニター", "周辺機器", 24_800],
  ["P0004", "ワイヤレスマウス", "周辺機器", 2_980],
  ["P0005", "メカニカルキーボード", "周辺機器", 12_800],
  ["P0006", "USB-Cハブ", "周辺機器", 4_980],
  ["P0007", "A4コピー用紙 5000枚", "消耗品", 3_200],
  ["P0008", "トナーカートリッジ 黒", "消耗品", 8_600],
  ["P0009", "オフィスチェア", "オフィス家具", 32_000],
  ["P0010", "LANケーブル 5m", "周辺機器", 980]
].freeze

# [何日前の受注か, 顧客コード, ステータス, 備考, [[商品コード, 数量], ...]]
ORDERS = [
  [40, "C0001", :shipped, "新入社員用", [["P0001", 5], ["P0004", 5], ["P0003", 5]]],
  [25, "C0003", :shipped, nil, [["P0007", 10], ["P0008", 4]]],
  [12, "C0002", :shipped, nil, [["P0002", 3], ["P0005", 3], ["P0010", 10]]],
  [7, "C0005", :cancelled, "お客様都合によりキャンセル", [["P0009", 20]]],
  [3, "C0001", :received, "月末納品希望", [["P0001", 2], ["P0006", 2]]],
  [1, "C0007", :received, nil, [["P0003", 4], ["P0005", 2], ["P0004", 2]]],
  [0, "C0004", :received, "分納不可", [["P0009", 6], ["P0007", 5]]]
].freeze

customers = CUSTOMERS.to_h do |code, name, kana, postal_code, address, tel, email|
  [code, Customer.create!(customer_code: code, customer_name: name, customer_kana: kana,
                          postal_code:, address:, tel:, email:)]
end

products = PRODUCTS.to_h do |code, name, category, unit_price|
  [code, Product.create!(product_code: code, product_name: name, category:, unit_price:)]
end

ORDERS.each do |days_ago, customer_code, status, remarks, lines|
  order = Order.new(order_date: Date.current - days_ago, customer: customers[customer_code], remarks:)
  order.replace_details(lines.map do |product_code, quantity|
    { product_id: products[product_code].id, unit_price: products[product_code].unit_price, quantity: }
  end)
  order.save!
  order.update_column(:status, Order.statuses[status]) # 出荷済・キャンセルのサンプル
end
