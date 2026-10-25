-- アプリ用データベースとユーザーの作成。root ユーザーで mysql から実行する
-- （テーブルは Laravel のマイグレーションで作成する）
-- 照合順序 utf8mb4_0900_as_ci：大文字小文字・全角半角・ひらがなカタカナを区別せず、濁点などは区別する
CREATE DATABASE IF NOT EXISTS order_management CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci;

CREATE USER IF NOT EXISTS 'orderapp'@'localhost' IDENTIFIED BY 'orderapp';
GRANT ALL PRIVILEGES ON order_management.* TO 'orderapp'@'localhost';
