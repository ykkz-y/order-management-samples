<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        // 顧客マスタ
        Schema::create('m_customer', function (Blueprint $table) {
            $table->increments('customer_id');
            $table->string('customer_code', 10)->unique();
            $table->string('customer_name', 100);
            $table->string('customer_kana', 100)->nullable();
            $table->string('postal_code', 8)->nullable();
            $table->string('address', 200)->nullable();
            $table->string('tel', 20)->nullable();
            $table->string('email', 100)->nullable();
            $table->boolean('is_deleted')->default(false);
            $table->integer('version')->default(1); // 楽観的排他制御用
            $table->timestamps();
        });

        // 商品マスタ
        Schema::create('m_product', function (Blueprint $table) {
            $table->increments('product_id');
            $table->string('product_code', 10)->unique();
            $table->string('product_name', 100);
            $table->string('category', 50)->nullable();
            $table->decimal('unit_price', 12, 0);
            $table->boolean('is_deleted')->default(false);
            $table->integer('version')->default(1);
            $table->timestamps();
        });

        // 受注（ヘッダ） status: 0=受注, 1=出荷済, 9=キャンセル
        Schema::create('t_order', function (Blueprint $table) {
            $table->increments('order_id');
            $table->string('order_no', 20)->unique();
            $table->date('order_date')->index();
            $table->unsignedInteger('customer_id');
            $table->integer('status')->default(0);
            $table->decimal('sub_total', 14, 0);
            $table->decimal('tax_amount', 14, 0);
            $table->decimal('total_amount', 14, 0);
            $table->string('remarks', 500)->nullable();
            $table->integer('version')->default(1);
            $table->timestamps();

            $table->foreign('customer_id')->references('customer_id')->on('m_customer');
        });
        DB::statement('ALTER TABLE t_order ADD CONSTRAINT ck_t_order_status CHECK (status IN (0, 1, 9))');

        // 受注明細
        Schema::create('t_order_detail', function (Blueprint $table) {
            $table->id();
            $table->unsignedInteger('order_id');
            $table->integer('row_no');
            $table->unsignedInteger('product_id');
            $table->decimal('unit_price', 12, 0);
            $table->integer('quantity');
            $table->decimal('amount', 14, 0);

            $table->unique(['order_id', 'row_no']);
            $table->foreign('order_id')->references('order_id')->on('t_order');
            $table->foreign('product_id')->references('product_id')->on('m_product');
        });

        // 受注番号の採番用。MySQL にはシーケンスが無いため、AUTO_INCREMENT の値を連番として使う
        Schema::create('seq_order_no', function (Blueprint $table) {
            $table->id();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('seq_order_no');
        Schema::dropIfExists('t_order_detail');
        Schema::dropIfExists('t_order');
        Schema::dropIfExists('m_product');
        Schema::dropIfExists('m_customer');
    }
};
