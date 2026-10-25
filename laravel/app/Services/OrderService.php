<?php

namespace App\Services;

use App\Enums\OrderStatus;
use App\Exceptions\BusinessException;
use App\Models\Customer;
use App\Models\Order;
use App\Models\OrderDetail;
use App\Models\Product;
use Carbon\CarbonImmutable;
use Illuminate\Support\Facades\DB;

class OrderService
{
    use UpdatesWithVersion;

    /** 消費税率（%） */
    private const TAX_RATE_PERCENT = 10;

    /**
     * 受注を登録する。ヘッダと明細を 1 トランザクションで登録し、
     * 途中で例外が発生した場合はすべてロールバックされる。
     */
    public function create(array $header, array $rows): Order
    {
        $details = $this->buildDetails($rows);

        return DB::transaction(function () use ($header, $details) {
            $order = Order::create([
                'order_no' => $this->nextOrderNo($header['order_date']),
                'order_date' => $header['order_date'],
                'customer_id' => $header['customer_id'],
                'status' => OrderStatus::Received,
                'remarks' => $header['remarks'] ?? null,
            ] + $this->amounts($details));

            $this->insertDetails($order->order_id, $details);

            return $order;
        });
    }

    /** 受注を変更する（明細は全件入れ替え）。変更できるのは「受注」状態のものだけ */
    public function update(int $orderId, array $header, array $rows): void
    {
        $details = $this->buildDetails($rows);

        DB::transaction(function () use ($orderId, $header, $details) {
            $this->updateWithVersion($this->received($orderId), (int) $header['version'], [
                'order_date' => $header['order_date'],
                'customer_id' => $header['customer_id'],
                'remarks' => $header['remarks'] ?? null,
            ] + $this->amounts($details));

            OrderDetail::where('order_id', $orderId)->delete();
            $this->insertDetails($orderId, $details);
        });
    }

    public function ship(int $orderId, int $version): void
    {
        $this->updateWithVersion($this->received($orderId), $version, ['status' => OrderStatus::Shipped]);
    }

    public function cancel(int $orderId, int $version): void
    {
        $this->updateWithVersion($this->received($orderId), $version, ['status' => OrderStatus::Cancelled]);
    }

    /** トップ画面の集計（キャンセル分は当月実績から除外） */
    public function dashboardSummary(): array
    {
        $monthStart = CarbonImmutable::today()->startOfMonth();
        $monthly = Order::where('status', '<>', OrderStatus::Cancelled)
            ->where('order_date', '>=', $monthStart)
            ->where('order_date', '<', $monthStart->addMonth());

        return [
            'monthly_order_count' => (clone $monthly)->count(),
            'monthly_total_amount' => (int) (clone $monthly)->sum('total_amount'),
            'unshipped_count' => Order::where('status', OrderStatus::Received)->count(),
            'customer_count' => Customer::where('is_deleted', false)->count(),
            'product_count' => Product::where('is_deleted', false)->count(),
        ];
    }

    private function received(int $orderId)
    {
        return Order::where('order_id', $orderId)->where('status', OrderStatus::Received);
    }

    /** 受注番号を採番する（ORD-yyyyMMdd-00001）。連番は seq_order_no の AUTO_INCREMENT から取る */
    private function nextOrderNo(string $orderDate): string
    {
        DB::insert('INSERT INTO seq_order_no () VALUES ()');
        $sequence = (int) DB::getPdo()->lastInsertId();

        return sprintf('ORD-%s-%05d', CarbonImmutable::parse($orderDate)->format('Ymd'), $sequence % 100000);
    }

    /** 入力された明細行（商品が選択された行のみ）から明細を組み立て、金額を計算する */
    private function buildDetails(array $rows): array
    {
        $details = [];
        foreach ($rows as $row) {
            if (empty($row['product_id'])) {
                continue;
            }
            $details[] = [
                'row_no' => count($details) + 1,
                'product_id' => (int) $row['product_id'],
                'unit_price' => (int) $row['unit_price'],
                'quantity' => (int) $row['quantity'],
                'amount' => (int) $row['unit_price'] * (int) $row['quantity'],
            ];
        }

        if ($details === []) {
            throw new BusinessException('明細を1行以上入力してください。');
        }

        return $details;
    }

    /** 消費税は円未満切り捨て */
    private function amounts(array $details): array
    {
        $subTotal = array_sum(array_column($details, 'amount'));
        $taxAmount = intdiv($subTotal * self::TAX_RATE_PERCENT, 100);

        return ['sub_total' => $subTotal, 'tax_amount' => $taxAmount, 'total_amount' => $subTotal + $taxAmount];
    }

    private function insertDetails(int $orderId, array $details): void
    {
        foreach ($details as $detail) {
            OrderDetail::insert(['order_id' => $orderId] + $detail);
        }
    }
}
