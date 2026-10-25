<?php

namespace App\Services;

use App\Exceptions\BusinessException;
use App\Models\Customer;
use Illuminate\Support\Facades\DB;

class CustomerService
{
    use UpdatesWithVersion;

    private const FIELDS = ['customer_code', 'customer_name', 'customer_kana', 'postal_code', 'address', 'tel', 'email'];

    public function create(array $data): Customer
    {
        return DB::transaction(function () use ($data) {
            $this->ensureCodeIsUnique($data['customer_code'], 0);

            return Customer::create($this->values($data));
        });
    }

    public function update(int $customerId, array $data): void
    {
        DB::transaction(function () use ($customerId, $data) {
            $this->ensureCodeIsUnique($data['customer_code'], $customerId);
            $this->updateWithVersion($this->active($customerId), (int) $data['version'], $this->values($data));
        });
    }

    /** 論理削除 */
    public function delete(int $customerId, int $version): void
    {
        $this->updateWithVersion($this->active($customerId), $version, ['is_deleted' => true]);
    }

    private function active(int $customerId)
    {
        return Customer::where('customer_id', $customerId)->where('is_deleted', false);
    }

    private function values(array $data): array
    {
        $values = [];
        foreach (self::FIELDS as $field) {
            $values[$field] = $data[$field] ?? null;
        }

        return $values;
    }

    private function ensureCodeIsUnique(string $customerCode, int $excludeCustomerId): void
    {
        $duplicated = Customer::where('customer_code', $customerCode)
            ->where('customer_id', '<>', $excludeCustomerId)
            ->exists();

        if ($duplicated) {
            throw new BusinessException("顧客コード「{$customerCode}」は既に使用されています。");
        }
    }
}
