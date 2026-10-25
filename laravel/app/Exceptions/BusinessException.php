<?php

namespace App\Exceptions;

use RuntimeException;

/** 画面にメッセージを表示して利用者に再操作を促す業務エラー */
class BusinessException extends RuntimeException
{
}
