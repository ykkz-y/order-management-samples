<?php

namespace App\Exceptions;

/** 楽観的排他制御エラー（他の利用者が先に更新・削除した） */
class ConcurrencyException extends BusinessException
{
    public function __construct()
    {
        parent::__construct('他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。');
    }
}
