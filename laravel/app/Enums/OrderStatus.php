<?php

namespace App\Enums;

/** 受注ステータス */
enum OrderStatus: int
{
    case Received = 0;
    case Shipped = 1;
    case Cancelled = 9;

    public function label(): string
    {
        return match ($this) {
            self::Received => '受注',
            self::Shipped => '出荷済',
            self::Cancelled => 'キャンセル',
        };
    }
}
