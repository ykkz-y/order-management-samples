-- テーブル作成（OrderManagement に接続して実行。既存テーブルは作り直す）
IF OBJECT_ID(N'dbo.T_OrderDetail', N'U') IS NOT NULL DROP TABLE dbo.T_OrderDetail;
IF OBJECT_ID(N'dbo.T_Order', N'U') IS NOT NULL DROP TABLE dbo.T_Order;
IF OBJECT_ID(N'dbo.M_Product', N'U') IS NOT NULL DROP TABLE dbo.M_Product;
IF OBJECT_ID(N'dbo.M_Customer', N'U') IS NOT NULL DROP TABLE dbo.M_Customer;
IF OBJECT_ID(N'dbo.Seq_OrderNo', N'SO') IS NOT NULL DROP SEQUENCE dbo.Seq_OrderNo;
GO

-- 顧客マスタ
CREATE TABLE dbo.M_Customer
(
    CustomerId   INT IDENTITY(1,1) NOT NULL,
    CustomerCode NVARCHAR(10)  NOT NULL,
    CustomerName NVARCHAR(100) NOT NULL,
    CustomerKana NVARCHAR(100) NULL,
    PostalCode   NVARCHAR(8)   NULL,
    Address      NVARCHAR(200) NULL,
    Tel          NVARCHAR(20)  NULL,
    Email        NVARCHAR(100) NULL,
    IsDeleted    BIT           NOT NULL CONSTRAINT DF_M_Customer_IsDeleted DEFAULT (0),
    Version      INT           NOT NULL CONSTRAINT DF_M_Customer_Version DEFAULT (1),
    CreatedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_M_Customer_CreatedAt DEFAULT (SYSDATETIME()),
    UpdatedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_M_Customer_UpdatedAt DEFAULT (SYSDATETIME()),
    CONSTRAINT PK_M_Customer PRIMARY KEY (CustomerId),
    CONSTRAINT UQ_M_Customer_Code UNIQUE (CustomerCode)
);
GO

-- 商品マスタ
CREATE TABLE dbo.M_Product
(
    ProductId    INT IDENTITY(1,1) NOT NULL,
    ProductCode  NVARCHAR(10)  NOT NULL,
    ProductName  NVARCHAR(100) NOT NULL,
    Category     NVARCHAR(50)  NULL,
    UnitPrice    DECIMAL(12,0) NOT NULL,
    IsDeleted    BIT           NOT NULL CONSTRAINT DF_M_Product_IsDeleted DEFAULT (0),
    Version      INT           NOT NULL CONSTRAINT DF_M_Product_Version DEFAULT (1),
    CreatedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_M_Product_CreatedAt DEFAULT (SYSDATETIME()),
    UpdatedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_M_Product_UpdatedAt DEFAULT (SYSDATETIME()),
    CONSTRAINT PK_M_Product PRIMARY KEY (ProductId),
    CONSTRAINT UQ_M_Product_Code UNIQUE (ProductCode)
);
GO

-- 受注番号の採番用シーケンス
CREATE SEQUENCE dbo.Seq_OrderNo AS INT START WITH 1 INCREMENT BY 1;
GO

-- 受注（ヘッダ） Status: 0=受注, 1=出荷済, 9=キャンセル
CREATE TABLE dbo.T_Order
(
    OrderId      INT IDENTITY(1,1) NOT NULL,
    OrderNo      NVARCHAR(20)  NOT NULL,
    OrderDate    DATE          NOT NULL,
    CustomerId   INT           NOT NULL,
    Status       INT           NOT NULL CONSTRAINT DF_T_Order_Status DEFAULT (0),
    SubTotal     DECIMAL(14,0) NOT NULL,
    TaxAmount    DECIMAL(14,0) NOT NULL,
    TotalAmount  DECIMAL(14,0) NOT NULL,
    Remarks      NVARCHAR(500) NULL,
    Version      INT           NOT NULL CONSTRAINT DF_T_Order_Version DEFAULT (1),
    CreatedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_T_Order_CreatedAt DEFAULT (SYSDATETIME()),
    UpdatedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_T_Order_UpdatedAt DEFAULT (SYSDATETIME()),
    CONSTRAINT PK_T_Order PRIMARY KEY (OrderId),
    CONSTRAINT UQ_T_Order_OrderNo UNIQUE (OrderNo),
    CONSTRAINT FK_T_Order_Customer FOREIGN KEY (CustomerId) REFERENCES dbo.M_Customer (CustomerId),
    CONSTRAINT CK_T_Order_Status CHECK (Status IN (0, 1, 9))
);
GO

CREATE INDEX IX_T_Order_OrderDate ON dbo.T_Order (OrderDate);
CREATE INDEX IX_T_Order_CustomerId ON dbo.T_Order (CustomerId);
GO

-- 受注明細
CREATE TABLE dbo.T_OrderDetail
(
    OrderId      INT           NOT NULL,
    RowNo        INT           NOT NULL,
    ProductId    INT           NOT NULL,
    UnitPrice    DECIMAL(12,0) NOT NULL,
    Quantity     INT           NOT NULL,
    Amount       DECIMAL(14,0) NOT NULL,
    CONSTRAINT PK_T_OrderDetail PRIMARY KEY (OrderId, RowNo),
    CONSTRAINT FK_T_OrderDetail_Order FOREIGN KEY (OrderId) REFERENCES dbo.T_Order (OrderId),
    CONSTRAINT FK_T_OrderDetail_Product FOREIGN KEY (ProductId) REFERENCES dbo.M_Product (ProductId)
);
GO
