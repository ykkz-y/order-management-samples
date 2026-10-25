-- サンプルデータ（02_create_tables.sql の直後に実行する）
SET search_path TO nestjs;

INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES
('C0001', '株式会社青葉商事', 'アオバショウジ', '100-0005', '東京都千代田区丸の内1-1-1', '03-1111-2222', 'info@aoba.example.jp'),
('C0002', '北斗システム株式会社', 'ホクトシステム', '060-0001', '北海道札幌市中央区北一条西2-2', '011-222-3333', 'sales@hokuto.example.jp'),
('C0003', '有限会社さくら文具', 'サクラブング', '530-0001', '大阪府大阪市北区梅田3-3-3', '06-3333-4444', 'order@sakura.example.jp'),
('C0004', 'みなと物流株式会社', 'ミナトブツリュウ', '231-0023', '神奈川県横浜市中区山下町4-4', '045-444-5555', NULL),
('C0005', '株式会社東海エンジニアリング', 'トウカイエンジニアリング', '450-0002', '愛知県名古屋市中村区名駅5-5-5', '052-555-6666', 'contact@tokai.example.jp'),
('C0006', '九州フーズ株式会社', 'キュウシュウフーズ', '812-0011', '福岡県福岡市博多区博多駅前6-6', '092-666-7777', NULL),
('C0007', '株式会社山手デザイン', 'ヤマノテデザイン', '150-0002', '東京都渋谷区渋谷7-7-7', '03-7777-8888', 'hello@yamanote.example.jp'),
('C0008', '瀬戸内電機株式会社', 'セトウチデンキ', '730-0011', '広島県広島市中区基町8-8', '082-888-9999', NULL),
('C0009', '株式会社みちのく建設', 'ミチノクケンセツ', '980-0021', '宮城県仙台市青葉区中央9-9-9', '022-999-0000', 'info@michinoku.example.jp'),
('C0010', '信州精密工業株式会社', 'シンシュウセイミツコウギョウ', '380-0823', '長野県長野市南千歳10-10', '026-100-1010', NULL),
('C0011', '株式会社京都和紙', 'キョウトワシ', '600-8216', '京都府京都市下京区東塩小路町11', '075-111-1111', 'shop@kyotowashi.example.jp'),
('C0012', '沖縄トレーディング合同会社', 'オキナワトレーディング', '900-0015', '沖縄県那覇市久茂地12-12', '098-121-1212', NULL);

INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES
('P0001', 'ノートPC 14型', 'パソコン', 128000),
('P0002', 'デスクトップPC', 'パソコン', 98000),
('P0003', '24型液晶モニター', '周辺機器', 24800),
('P0004', 'ワイヤレスマウス', '周辺機器', 2980),
('P0005', 'メカニカルキーボード', '周辺機器', 12800),
('P0006', 'USB-Cハブ', '周辺機器', 4980),
('P0007', 'A4コピー用紙 5000枚', '消耗品', 3200),
('P0008', 'トナーカートリッジ 黒', '消耗品', 8600),
('P0009', 'オフィスチェア', 'オフィス家具', 32000),
('P0010', 'LANケーブル 5m', '周辺機器', 980);

-- 受注ヘッダ（受注日は実行日からの相対日付。金額は明細を入れてから集計する）
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
SELECT 'ORD-' || to_char(v.order_date, 'YYYYMMDD') || '-' || lpad(v.seq::text, 5, '0'),
       v.order_date, c.customer_id, v.status, 0, 0, 0, v.remarks
FROM (VALUES
    (1, CURRENT_DATE - 40, 'C0001', 1, '新入社員用'),
    (2, CURRENT_DATE - 25, 'C0003', 1, NULL),
    (3, CURRENT_DATE - 12, 'C0002', 1, NULL),
    (4, CURRENT_DATE - 7,  'C0005', 9, 'お客様都合によりキャンセル'),
    (5, CURRENT_DATE - 3,  'C0001', 0, '月末納品希望'),
    (6, CURRENT_DATE - 1,  'C0007', 0, NULL),
    (7, CURRENT_DATE,      'C0004', 0, '分納不可')
) AS v (seq, order_date, customer_code, status, remarks)
INNER JOIN m_customer c ON c.customer_code = v.customer_code
ORDER BY v.seq;

-- シーケンスは 8 から（サンプルの受注番号 00001～00007 の続き）
ALTER SEQUENCE seq_order_no RESTART WITH 8;

-- 受注明細（単価は商品マスタの単価）
INSERT INTO t_order_detail (order_id, row_no, product_id, unit_price, quantity, amount)
SELECT o.order_id, v.row_no, p.product_id, p.unit_price, v.quantity, p.unit_price * v.quantity
FROM (VALUES
    (1, 1, 'P0001', 5), (1, 2, 'P0004', 5), (1, 3, 'P0003', 5),
    (2, 1, 'P0007', 10), (2, 2, 'P0008', 4),
    (3, 1, 'P0002', 3), (3, 2, 'P0005', 3), (3, 3, 'P0010', 10),
    (4, 1, 'P0009', 20),
    (5, 1, 'P0001', 2), (5, 2, 'P0006', 2),
    (6, 1, 'P0003', 4), (6, 2, 'P0005', 2), (6, 3, 'P0004', 2),
    (7, 1, 'P0009', 6), (7, 2, 'P0007', 5)
) AS v (seq, row_no, product_code, quantity)
INNER JOIN t_order o ON right(o.order_no, 5)::integer = v.seq
INNER JOIN m_product p ON p.product_code = v.product_code;

-- ヘッダの金額（消費税 10%、円未満切り捨て）
UPDATE t_order o
SET sub_total    = d.sub_total,
    tax_amount   = floor(d.sub_total * 10 / 100),
    total_amount = d.sub_total + floor(d.sub_total * 10 / 100)
FROM (SELECT order_id, SUM(amount) AS sub_total FROM t_order_detail GROUP BY order_id) d
WHERE d.order_id = o.order_id;
