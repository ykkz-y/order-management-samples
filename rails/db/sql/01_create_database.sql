-- アプリ用ユーザーとデータベースの作成。postgres ユーザーで psql から実行する
-- （Django 版と共用。Django 版のセットアップ済みなら不要）
SELECT 'CREATE ROLE orderapp LOGIN PASSWORD ''orderapp'''
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'orderapp')\gexec

SELECT 'CREATE DATABASE order_management OWNER orderapp ENCODING ''UTF8'''
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'order_management')\gexec
