<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

/** 受注明細 */
class OrderDetail extends Model
{
    protected $table = 't_order_detail';

    public $timestamps = false;

    protected $fillable = ['row_no', 'product_id', 'unit_price', 'quantity', 'amount'];

    protected function casts(): array
    {
        return ['unit_price' => 'integer', 'quantity' => 'integer', 'amount' => 'integer'];
    }

    public function product(): BelongsTo
    {
        return $this->belongsTo(Product::class, 'product_id');
    }
}
