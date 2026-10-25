<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;

abstract class Controller
{
    /** 一覧画面の 1 ページあたりの件数 */
    protected const PAGE_SIZE = 10;

    /** 検索条件（文字列）。未入力や不正な値は null */
    protected function stringCondition(Request $request, string $key): ?string
    {
        $value = $request->query($key);

        return is_string($value) && $value !== '' ? $value : null;
    }

    /** 検索条件（整数）。未入力や不正な値は null */
    protected function intCondition(Request $request, string $key): ?int
    {
        $value = filter_var($request->query($key), FILTER_VALIDATE_INT);

        return $value === false ? null : $value;
    }

    /** 検索条件（yyyy-MM-dd 形式の日付）。未入力や不正な値は null */
    protected function dateCondition(Request $request, string $key): ?string
    {
        $value = $this->stringCondition($request, $key);
        $date = $value === null ? false : \DateTimeImmutable::createFromFormat('!Y-m-d', $value);

        return $date !== false && $date->format('Y-m-d') === $value ? $value : null;
    }

    /** LIKE 検索で % や _ を文字として扱うためのエスケープ */
    protected function escapeLike(string $value): string
    {
        return addcslashes($value, '%_\\');
    }
}
