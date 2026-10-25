<?php

namespace App\Services;

use App\Exceptions\BusinessException;
use App\Models\Product;
use Illuminate\Support\Facades\DB;

class ProductService
{
    use UpdatesWithVersion;

    private const FIELDS = ['product_code', 'product_name', 'category', 'unit_price'];

    public function create(array $data): Product
    {
        return DB::transaction(function () use ($data) {
            $this->ensureCodeIsUnique($data['product_code'], 0);

            return Product::create($this->values($data));
        });
    }

    public function update(int $productId, array $data): void
    {
        DB::transaction(function () use ($productId, $data) {
            $this->ensureCodeIsUnique($data['product_code'], $productId);
            $this->updateWithVersion($this->active($productId), (int) $data['version'], $this->values($data));
        });
    }

    /** 論理削除 */
    public function delete(int $productId, int $version): void
    {
        $this->updateWithVersion($this->active($productId), $version, ['is_deleted' => true]);
    }

    private function active(int $productId)
    {
        return Product::where('product_id', $productId)->where('is_deleted', false);
    }

    private function values(array $data): array
    {
        $values = [];
        foreach (self::FIELDS as $field) {
            $values[$field] = $data[$field] ?? null;
        }

        return $values;
    }

    private function ensureCodeIsUnique(string $productCode, int $excludeProductId): void
    {
        $duplicated = Product::where('product_code', $productCode)
            ->where('product_id', '<>', $excludeProductId)
            ->exists();

        if ($duplicated) {
            throw new BusinessException("商品コード「{$productCode}」は既に使用されています。");
        }
    }
}
