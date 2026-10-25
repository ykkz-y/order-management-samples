-- サンプルデータ投入（02_create_tables.sql の直後に実行する前提）
WHENEVER SQLERROR EXIT SQL.SQLCODE
SET FEEDBACK OFF
SET DEFINE OFF

INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0001', '株式会社青葉商事', 'アオバショウジ', '100-0005', '東京都千代田区丸の内1-1-1', '03-1111-2222', 'info@aoba.example.jp');
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0002', '北斗システム株式会社', 'ホクトシステム', '060-0001', '北海道札幌市中央区北一条西2-2', '011-222-3333', 'sales@hokuto.example.jp');
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0003', '有限会社さくら文具', 'サクラブング', '530-0001', '大阪府大阪市北区梅田3-3-3', '06-3333-4444', 'order@sakura.example.jp');
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0004', 'みなと物流株式会社', 'ミナトブツリュウ', '231-0023', '神奈川県横浜市中区山下町4-4', '045-444-5555', NULL);
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0005', '株式会社東海エンジニアリング', 'トウカイエンジニアリング', '450-0002', '愛知県名古屋市中村区名駅5-5-5', '052-555-6666', 'contact@tokai.example.jp');
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0006', '九州フーズ株式会社', 'キュウシュウフーズ', '812-0011', '福岡県福岡市博多区博多駅前6-6', '092-666-7777', NULL);
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0007', '株式会社山手デザイン', 'ヤマノテデザイン', '150-0002', '東京都渋谷区渋谷7-7-7', '03-7777-8888', 'hello@yamanote.example.jp');
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0008', '瀬戸内電機株式会社', 'セトウチデンキ', '730-0011', '広島県広島市中区基町8-8', '082-888-9999', NULL);
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0009', '株式会社みちのく建設', 'ミチノクケンセツ', '980-0021', '宮城県仙台市青葉区中央9-9-9', '022-999-0000', 'info@michinoku.example.jp');
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0010', '信州精密工業株式会社', 'シンシュウセイミツコウギョウ', '380-0823', '長野県長野市南千歳10-10', '026-100-1010', NULL);
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0011', '株式会社京都和紙', 'キョウトワシ', '600-8216', '京都府京都市下京区東塩小路町11', '075-111-1111', 'shop@kyotowashi.example.jp');
INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email) VALUES ('C0012', '沖縄トレーディング合同会社', 'オキナワトレーディング', '900-0015', '沖縄県那覇市久茂地12-12', '098-121-1212', NULL);

INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0001', 'ノートPC 14型', 'パソコン', 128000);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0002', 'デスクトップPC', 'パソコン', 98000);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0003', '24型液晶モニター', '周辺機器', 24800);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0004', 'ワイヤレスマウス', '周辺機器', 2980);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0005', 'メカニカルキーボード', '周辺機器', 12800);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0006', 'USB-Cハブ', '周辺機器', 4980);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0007', 'A4コピー用紙 5000枚', '消耗品', 3200);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0008', 'トナーカートリッジ 黒', '消耗品', 8600);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0009', 'オフィスチェア', 'オフィス家具', 32000);
INSERT INTO m_product (product_code, product_name, category, unit_price) VALUES ('P0010', 'LANケーブル 5m', '周辺機器', 980);

-- 受注ヘッダ（金額は明細投入後に集計して更新する。order_id は 1 から順に採番される）
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
VALUES ('ORD-' || TO_CHAR(SYSDATE - 40, 'YYYYMMDD') || '-' || LPAD(seq_order_no.NEXTVAL, 5, '0'), TRUNC(SYSDATE) - 40, 1, 1, 0, 0, 0, '新入社員用');
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
VALUES ('ORD-' || TO_CHAR(SYSDATE - 25, 'YYYYMMDD') || '-' || LPAD(seq_order_no.NEXTVAL, 5, '0'), TRUNC(SYSDATE) - 25, 3, 1, 0, 0, 0, NULL);
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
VALUES ('ORD-' || TO_CHAR(SYSDATE - 12, 'YYYYMMDD') || '-' || LPAD(seq_order_no.NEXTVAL, 5, '0'), TRUNC(SYSDATE) - 12, 2, 1, 0, 0, 0, NULL);
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
VALUES ('ORD-' || TO_CHAR(SYSDATE - 7, 'YYYYMMDD') || '-' || LPAD(seq_order_no.NEXTVAL, 5, '0'), TRUNC(SYSDATE) - 7, 5, 9, 0, 0, 0, 'お客様都合によりキャンセル');
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
VALUES ('ORD-' || TO_CHAR(SYSDATE - 3, 'YYYYMMDD') || '-' || LPAD(seq_order_no.NEXTVAL, 5, '0'), TRUNC(SYSDATE) - 3, 1, 0, 0, 0, 0, '月末納品希望');
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
VALUES ('ORD-' || TO_CHAR(SYSDATE - 1, 'YYYYMMDD') || '-' || LPAD(seq_order_no.NEXTVAL, 5, '0'), TRUNC(SYSDATE) - 1, 7, 0, 0, 0, 0, NULL);
INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
VALUES ('ORD-' || TO_CHAR(SYSDATE, 'YYYYMMDD') || '-' || LPAD(seq_order_no.NEXTVAL, 5, '0'), TRUNC(SYSDATE), 4, 0, 0, 0, 0, '分納不可');

INSERT INTO t_order_detail (order_id, row_no, product_id, unit_price, quantity, amount)
SELECT v.order_id, v.row_no, p.product_id, p.unit_price, v.quantity, p.unit_price * v.quantity
FROM (
    SELECT 1 AS order_id, 1 AS row_no, 'P0001' AS product_code, 5 AS quantity FROM dual UNION ALL
    SELECT 1, 2, 'P0004', 5 FROM dual UNION ALL
    SELECT 1, 3, 'P0003', 5 FROM dual UNION ALL
    SELECT 2, 1, 'P0007', 10 FROM dual UNION ALL
    SELECT 2, 2, 'P0008', 4 FROM dual UNION ALL
    SELECT 3, 1, 'P0002', 3 FROM dual UNION ALL
    SELECT 3, 2, 'P0005', 3 FROM dual UNION ALL
    SELECT 3, 3, 'P0010', 10 FROM dual UNION ALL
    SELECT 4, 1, 'P0009', 20 FROM dual UNION ALL
    SELECT 5, 1, 'P0001', 2 FROM dual UNION ALL
    SELECT 5, 2, 'P0006', 2 FROM dual UNION ALL
    SELECT 6, 1, 'P0003', 4 FROM dual UNION ALL
    SELECT 6, 2, 'P0005', 2 FROM dual UNION ALL
    SELECT 6, 3, 'P0004', 2 FROM dual UNION ALL
    SELECT 7, 1, 'P0009', 6 FROM dual UNION ALL
    SELECT 7, 2, 'P0007', 5 FROM dual
) v
INNER JOIN m_product p ON p.product_code = v.product_code;

-- ヘッダ金額を明細から集計（消費税 10%・円未満切り捨て）
UPDATE t_order o
SET (sub_total, tax_amount, total_amount) = (
    SELECT SUM(d.amount), FLOOR(SUM(d.amount) * 0.10), SUM(d.amount) + FLOOR(SUM(d.amount) * 0.10)
    FROM t_order_detail d
    WHERE d.order_id = o.order_id
);

COMMIT;

EXIT
