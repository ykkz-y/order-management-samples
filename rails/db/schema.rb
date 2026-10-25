# This file is auto-generated from the current state of the database. Instead
# of editing this file, please use the migrations feature of Active Record to
# incrementally modify your database, and then regenerate this schema definition.
#
# This file is the source Rails uses to define your schema when running `bin/rails
# db:schema:load`. When creating a new database, `bin/rails db:schema:load` tends to
# be faster and is potentially less error prone than running all of your
# migrations from scratch. Old migrations may fail to apply correctly if those
# migrations use external dependencies or application code.
#
# It's strongly recommended that you check this file into your version control system.

ActiveRecord::Schema[8.1].define(version: 2026_10_23_000000) do
  create_schema "rails"

  # These are extensions that must be enabled in order to support this database
  enable_extension "pg_catalog.plpgsql"

  create_table "customers", force: :cascade do |t|
    t.string "customer_code", limit: 10, null: false
    t.string "customer_name", limit: 100, null: false
    t.string "customer_kana", limit: 100
    t.string "postal_code", limit: 8
    t.string "address", limit: 200
    t.string "tel", limit: 20
    t.string "email", limit: 100
    t.boolean "is_deleted", default: false, null: false
    t.integer "lock_version", default: 0, null: false
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["customer_code"], name: "index_customers_on_customer_code", unique: true
  end

  create_table "order_details", force: :cascade do |t|
    t.bigint "order_id", null: false
    t.integer "row_no", limit: 2, null: false
    t.bigint "product_id", null: false
    t.decimal "unit_price", precision: 12, null: false
    t.integer "quantity", null: false
    t.decimal "amount", precision: 14, null: false
    t.index ["order_id", "row_no"], name: "index_order_details_on_order_id_and_row_no", unique: true
    t.index ["product_id"], name: "index_order_details_on_product_id"
  end

  create_table "order_no_sequences", force: :cascade do |t|
  end

  create_table "orders", force: :cascade do |t|
    t.string "order_no", limit: 20, null: false
    t.date "order_date", null: false
    t.bigint "customer_id", null: false
    t.integer "status", limit: 2, default: 0, null: false
    t.decimal "sub_total", precision: 14, null: false
    t.decimal "tax_amount", precision: 14, null: false
    t.decimal "total_amount", precision: 14, null: false
    t.string "remarks", limit: 500
    t.integer "lock_version", default: 0, null: false
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["customer_id"], name: "index_orders_on_customer_id"
    t.index ["order_date"], name: "index_orders_on_order_date"
    t.index ["order_no"], name: "index_orders_on_order_no", unique: true
    t.check_constraint "status = ANY (ARRAY[0, 1, 9])", name: "ck_orders_status"
  end

  create_table "products", force: :cascade do |t|
    t.string "product_code", limit: 10, null: false
    t.string "product_name", limit: 100, null: false
    t.string "category", limit: 50
    t.decimal "unit_price", precision: 12, null: false
    t.boolean "is_deleted", default: false, null: false
    t.integer "lock_version", default: 0, null: false
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["product_code"], name: "index_products_on_product_code", unique: true
  end

  add_foreign_key "order_details", "orders"
  add_foreign_key "order_details", "products"
  add_foreign_key "orders", "customers"
end
