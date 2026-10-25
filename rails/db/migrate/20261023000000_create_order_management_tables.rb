# テーブル定義。Rails の規約どおり、主キーは id、楽観的排他制御の列は lock_version、
# 登録・更新日時は created_at / updated_at（t.timestamps）にしている
class CreateOrderManagementTables < ActiveRecord::Migration[8.1]
  def change
    # 顧客マスタ
    create_table :customers do |t|
      t.string :customer_code, limit: 10, null: false, index: { unique: true }
      t.string :customer_name, limit: 100, null: false
      t.string :customer_kana, limit: 100
      t.string :postal_code, limit: 8
      t.string :address, limit: 200
      t.string :tel, limit: 20
      t.string :email, limit: 100
      t.boolean :is_deleted, null: false, default: false
      t.integer :lock_version, null: false, default: 0
      t.timestamps
    end

    # 商品マスタ
    create_table :products do |t|
      t.string :product_code, limit: 10, null: false, index: { unique: true }
      t.string :product_name, limit: 100, null: false
      t.string :category, limit: 50
      t.decimal :unit_price, precision: 12, scale: 0, null: false
      t.boolean :is_deleted, null: false, default: false
      t.integer :lock_version, null: false, default: 0
      t.timestamps
    end

    # 受注（ヘッダ） status: 0=受注, 1=出荷済, 9=キャンセル
    create_table :orders do |t|
      t.string :order_no, limit: 20, null: false, index: { unique: true }
      t.date :order_date, null: false, index: true
      t.references :customer, null: false, foreign_key: true
      t.integer :status, limit: 2, null: false, default: 0
      t.decimal :sub_total, precision: 14, scale: 0, null: false
      t.decimal :tax_amount, precision: 14, scale: 0, null: false
      t.decimal :total_amount, precision: 14, scale: 0, null: false
      t.string :remarks, limit: 500
      t.integer :lock_version, null: false, default: 0
      t.timestamps
      t.check_constraint "status IN (0, 1, 9)", name: "ck_orders_status"
    end

    # 受注明細
    create_table :order_details do |t|
      t.references :order, null: false, foreign_key: true, index: false
      t.integer :row_no, limit: 2, null: false
      t.references :product, null: false, foreign_key: true
      t.decimal :unit_price, precision: 12, scale: 0, null: false
      t.integer :quantity, null: false
      t.decimal :amount, precision: 14, scale: 0, null: false
      t.index [:order_id, :row_no], unique: true
    end

    # 受注番号の採番用。行を追加して、自動採番された id を連番として使う
    # （単独のシーケンスは db/schema.rb に出力されないため、テーブルにしている）
    create_table :order_no_sequences
  end
end
