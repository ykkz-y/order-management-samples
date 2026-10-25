<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/** 商品マスタ */
class Product extends Model
{
    protected $table = 'm_product';

    protected $primaryKey = 'product_id';

    protected $fillable = ['product_code', 'product_name', 'category', 'unit_price'];

    protected function casts(): array
    {
        return ['unit_price' => 'integer', 'is_deleted' => 'boolean'];
    }
}
