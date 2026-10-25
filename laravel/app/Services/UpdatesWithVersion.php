<?php

namespace App\Services;

use App\Exceptions\ConcurrencyException;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Support\Facades\DB;

trait UpdatesWithVersion
{
    /**
     * version が一致する行だけを更新し、version を 1 進める（楽観的排他制御）。
     * 更新件数が 0 なら他の利用者が先に更新しているので ConcurrencyException にする。
     */
    protected function updateWithVersion(Builder $query, int $version, array $values): void
    {
        $updated = $query->where('version', $version)
            ->update($values + ['version' => DB::raw('version + 1')]);

        if ($updated === 0) {
            throw new ConcurrencyException();
        }
    }
}
