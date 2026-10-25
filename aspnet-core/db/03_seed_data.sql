-- サンプルデータ投入（02_create_tables.sql の直後に実行する前提）
INSERT INTO dbo.M_Customer (CustomerCode, CustomerName, CustomerKana, PostalCode, Address, Tel, Email) VALUES
(N'C0001', N'株式会社青葉商事',       N'アオバショウジ',       N'100-0005', N'東京都千代田区丸の内1-1-1',   N'03-1111-2222', N'info@aoba.example.jp'),
(N'C0002', N'北斗システム株式会社',   N'ホクトシステム',       N'060-0001', N'北海道札幌市中央区北一条西2-2', N'011-222-3333', N'sales@hokuto.example.jp'),
(N'C0003', N'有限会社さくら文具',     N'サクラブング',         N'530-0001', N'大阪府大阪市北区梅田3-3-3',   N'06-3333-4444', N'order@sakura.example.jp'),
(N'C0004', N'みなと物流株式会社',     N'ミナトブツリュウ',     N'231-0023', N'神奈川県横浜市中区山下町4-4', N'045-444-5555', NULL),
(N'C0005', N'株式会社東海エンジニアリング', N'トウカイエンジニアリング', N'450-0002', N'愛知県名古屋市中村区名駅5-5-5', N'052-555-6666', N'contact@tokai.example.jp'),
(N'C0006', N'九州フーズ株式会社',     N'キュウシュウフーズ',   N'812-0011', N'福岡県福岡市博多区博多駅前6-6', N'092-666-7777', NULL),
(N'C0007', N'株式会社山手デザイン',   N'ヤマノテデザイン',     N'150-0002', N'東京都渋谷区渋谷7-7-7',       N'03-7777-8888', N'hello@yamanote.example.jp'),
(N'C0008', N'瀬戸内電機株式会社',     N'セトウチデンキ',       N'730-0011', N'広島県広島市中区基町8-8',     N'082-888-9999', NULL),
(N'C0009', N'株式会社みちのく建設',   N'ミチノクケンセツ',     N'980-0021', N'宮城県仙台市青葉区中央9-9-9', N'022-999-0000', N'info@michinoku.example.jp'),
(N'C0010', N'信州精密工業株式会社',   N'シンシュウセイミツコウギョウ', N'380-0823', N'長野県長野市南千歳10-10', N'026-100-1010', NULL),
(N'C0011', N'株式会社京都和紙',       N'キョウトワシ',         N'600-8216', N'京都府京都市下京区東塩小路町11', N'075-111-1111', N'shop@kyotowashi.example.jp'),
(N'C0012', N'沖縄トレーディング合同会社', N'オキナワトレーディング', N'900-0015', N'沖縄県那覇市久茂地12-12', N'098-121-1212', NULL);
GO

INSERT INTO dbo.M_Product (ProductCode, ProductName, Category, UnitPrice) VALUES
(N'P0001', N'ノートPC 14型',            N'パソコン',   128000),
(N'P0002', N'デスクトップPC',           N'パソコン',    98000),
(N'P0003', N'24型液晶モニター',         N'周辺機器',    24800),
(N'P0004', N'ワイヤレスマウス',         N'周辺機器',     2980),
(N'P0005', N'メカニカルキーボード',     N'周辺機器',    12800),
(N'P0006', N'USB-Cハブ',                N'周辺機器',     4980),
(N'P0007', N'A4コピー用紙 5000枚',      N'消耗品',       3200),
(N'P0008', N'トナーカートリッジ 黒',    N'消耗品',       8600),
(N'P0009', N'オフィスチェア',           N'オフィス家具', 32000),
(N'P0010', N'LANケーブル 5m',           N'周辺機器',      980);
GO

-- 受注ヘッダ（金額は明細投入後に集計して更新する）
INSERT INTO dbo.T_Order (OrderNo, OrderDate, CustomerId, Status, SubTotal, TaxAmount, TotalAmount, Remarks)
SELECT N'ORD-' + CONVERT(CHAR(8), v.OrderDate, 112) + N'-' + RIGHT('00000' + CAST(NEXT VALUE FOR dbo.Seq_OrderNo AS VARCHAR(10)), 5),
       v.OrderDate, v.CustomerId, v.Status, 0, 0, 0, v.Remarks
FROM (VALUES
    (CAST(DATEADD(DAY, -40, GETDATE()) AS DATE), 1, 1, N'新入社員用'),
    (CAST(DATEADD(DAY, -25, GETDATE()) AS DATE), 3, 1, NULL),
    (CAST(DATEADD(DAY, -12, GETDATE()) AS DATE), 2, 1, NULL),
    (CAST(DATEADD(DAY,  -7, GETDATE()) AS DATE), 5, 9, N'お客様都合によりキャンセル'),
    (CAST(DATEADD(DAY,  -3, GETDATE()) AS DATE), 1, 0, N'月末納品希望'),
    (CAST(DATEADD(DAY,  -1, GETDATE()) AS DATE), 7, 0, NULL),
    (CAST(GETDATE() AS DATE),                    4, 0, N'分納不可')
) AS v (OrderDate, CustomerId, Status, Remarks);
GO

INSERT INTO dbo.T_OrderDetail (OrderId, RowNo, ProductId, UnitPrice, Quantity, Amount)
SELECT v.OrderId, v.RowNo, p.ProductId, p.UnitPrice, v.Quantity, p.UnitPrice * v.Quantity
FROM (VALUES
    (1, 1, N'P0001', 5), (1, 2, N'P0004', 5), (1, 3, N'P0003', 5),
    (2, 1, N'P0007', 10), (2, 2, N'P0008', 4),
    (3, 1, N'P0002', 3), (3, 2, N'P0005', 3), (3, 3, N'P0010', 10),
    (4, 1, N'P0009', 20),
    (5, 1, N'P0001', 2), (5, 2, N'P0006', 2),
    (6, 1, N'P0003', 4), (6, 2, N'P0005', 2), (6, 3, N'P0004', 2),
    (7, 1, N'P0009', 6), (7, 2, N'P0007', 5)
) AS v (OrderId, RowNo, ProductCode, Quantity)
INNER JOIN dbo.M_Product p ON p.ProductCode = v.ProductCode;
GO

-- ヘッダ金額を明細から集計（消費税 10%・円未満切り捨て）
UPDATE o
SET SubTotal    = d.SubTotal,
    TaxAmount   = FLOOR(d.SubTotal * 0.10),
    TotalAmount = d.SubTotal + FLOOR(d.SubTotal * 0.10)
FROM dbo.T_Order o
INNER JOIN (SELECT OrderId, SUM(Amount) AS SubTotal FROM dbo.T_OrderDetail GROUP BY OrderId) d
    ON d.OrderId = o.OrderId;
GO
