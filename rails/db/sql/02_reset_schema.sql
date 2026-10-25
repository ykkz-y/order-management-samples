-- この版のスキーマ rails を削除する（orderapp で接続して実行）。
-- スキーマとテーブルは、続けて実行する bin/rails db:migrate が db/schema.rb から作り直す
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS rails CASCADE;
