<?php

namespace App\Models;

use App\Enums\OrderStatus;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;

/** 受注（ヘッダ） */
class Order extends Model
{
    protected $table = 't_order';

    protected $primaryKey = 'order_id';

    protected $fillable = [
        'order_no', 'order_date', 'customer_id', 'status', 'sub_total', 'tax_amount', 'total_amount', 'remarks',
    ];

    protected function casts(): array
    {
        return [
            'order_date' => 'date',
            'status' => OrderStatus::class,
            'sub_total' => 'integer',
            'tax_amount' => 'integer',
            'total_amount' => 'integer',
        ];
    }

    public function customer(): BelongsTo
    {
        return $this->belongsTo(Customer::class, 'customer_id');
    }

    public function details(): HasMany
    {
        return $this->hasMany(OrderDetail::class, 'order_id')->orderBy('row_no');
    }

    /** 変更・出荷・キャンセルができるのは「受注」状態のものだけ */
    public function canEdit(): bool
    {
        return $this->status === OrderStatus::Received;
    }
}
