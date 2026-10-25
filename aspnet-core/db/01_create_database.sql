-- データベース作成（master に接続して実行）
IF DB_ID(N'OrderManagement') IS NULL
BEGIN
    CREATE DATABASE OrderManagement COLLATE Japanese_CI_AS;
END
GO
