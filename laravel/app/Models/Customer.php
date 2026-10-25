<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/** 顧客マスタ */
class Customer extends Model
{
    protected $table = 'm_customer';

    protected $primaryKey = 'customer_id';

    protected $fillable = [
        'customer_code', 'customer_name', 'customer_kana', 'postal_code', 'address', 'tel', 'email',
    ];

    protected function casts(): array
    {
        return ['is_deleted' => 'boolean'];
    }
}
