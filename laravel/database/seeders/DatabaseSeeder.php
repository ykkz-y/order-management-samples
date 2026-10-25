<?php

namespace Database\Seeders;

use App\Enums\OrderStatus;
use App\Models\Customer;
use App\Models\Order;
use App\Models\Product;
use App\Services\OrderService;
use Illuminate\Database\Seeder;

/** サンプルデータ。php artisan migrate:fresh --seed で初期状態に戻せる */
class DatabaseSeeder extends Seeder
{
    private const CUSTOMERS = [
        ['C0001', '株式会社青葉商事', 'アオバショウジ', '100-0005', '東京都千代田区丸の内1-1-1', '03-1111-2222', 'info@aoba.example.jp'],
        ['C0002', '北斗システム株式会社', 'ホクトシステム', '060-0001', '北海道札幌市中央区北一条西2-2', '011-222-3333', 'sales@hokuto.example.jp'],
        ['C0003', '有限会社さくら文具', 'サクラブング', '530-0001', '大阪府大阪市北区梅田3-3-3', '06-3333-4444', 'order@sakura.example.jp'],
        ['C0004', 'みなと物流株式会社', 'ミナトブツリュウ', '231-0023', '神奈川県横浜市中区山下町4-4', '045-444-5555', null],
        ['C0005', '株式会社東海エンジニアリング', 'トウカイエンジニアリング', '450-0002', '愛知県名古屋市中村区名駅5-5-5', '052-555-6666', 'contact@tokai.example.jp'],
        ['C0006', '九州フーズ株式会社', 'キュウシュウフーズ', '812-0011', '福岡県福岡市博多区博多駅前6-6', '092-666-7777', null],
        ['C0007', '株式会社山手デザイン', 'ヤマノテデザイン', '150-0002', '東京都渋谷区渋谷7-7-7', '03-7777-8888', 'hello@yamanote.example.jp'],
        ['C0008', '瀬戸内電機株式会社', 'セトウチデンキ', '730-0011', '広島県広島市中区基町8-8', '082-888-9999', null],
        ['C0009', '株式会社みちのく建設', 'ミチノクケンセツ', '980-0021', '宮城県仙台市青葉区中央9-9-9', '022-999-0000', 'info@michinoku.example.jp'],
        ['C0010', '信州精密工業株式会社', 'シンシュウセイミツコウギョウ', '380-0823', '長野県長野市南千歳10-10', '026-100-1010', null],
        ['C0011', '株式会社京都和紙', 'キョウトワシ', '600-8216', '京都府京都市下京区東塩小路町11', '075-111-1111', 'shop@kyotowashi.example.jp'],
        ['C0012', '沖縄トレーディング合同会社', 'オキナワトレーディング', '900-0015', '沖縄県那覇市久茂地12-12', '098-121-1212', null],
    ];

    private const PRODUCTS = [
        ['P0001', 'ノートPC 14型', 'パソコン', 128000],
        ['P0002', 'デスクトップPC', 'パソコン', 98000],
        ['P0003', '24型液晶モニター', '周辺機器', 24800],
        ['P0004', 'ワイヤレスマウス', '周辺機器', 2980],
        ['P0005', 'メカニカルキーボード', '周辺機器', 12800],
        ['P0006', 'USB-Cハブ', '周辺機器', 4980],
        ['P0007', 'A4コピー用紙 5000枚', '消耗品', 3200],
        ['P0008', 'トナーカートリッジ 黒', '消耗品', 8600],
        ['P0009', 'オフィスチェア', 'オフィス家具', 32000],
        ['P0010', 'LANケーブル 5m', '周辺機器', 980],
    ];

    /** [何日前の受注か, 顧客コード, ステータス, 備考, [[商品コード, 数量], ...]] */
    private const ORDERS = [
        [40, 'C0001', OrderStatus::Shipped, '新入社員用', [['P0001', 5], ['P0004', 5], ['P0003', 5]]],
        [25, 'C0003', OrderStatus::Shipped, null, [['P0007', 10], ['P0008', 4]]],
        [12, 'C0002', OrderStatus::Shipped, null, [['P0002', 3], ['P0005', 3], ['P0010', 10]]],
        [7, 'C0005', OrderStatus::Cancelled, 'お客様都合によりキャンセル', [['P0009', 20]]],
        [3, 'C0001', OrderStatus::Received, '月末納品希望', [['P0001', 2], ['P0006', 2]]],
        [1, 'C0007', OrderStatus::Received, null, [['P0003', 4], ['P0005', 2], ['P0004', 2]]],
        [0, 'C0004', OrderStatus::Received, '分納不可', [['P0009', 6], ['P0007', 5]]],
    ];

    public function run(OrderService $orderService): void
    {
        $customers = [];
        foreach (self::CUSTOMERS as [$code, $name, $kana, $postalCode, $address, $tel, $email]) {
            $customers[$code] = Customer::create([
                'customer_code' => $code, 'customer_name' => $name, 'customer_kana' => $kana,
                'postal_code' => $postalCode, 'address' => $address, 'tel' => $tel, 'email' => $email,
            ]);
        }

        $products = [];
        foreach (self::PRODUCTS as [$code, $name, $category, $unitPrice]) {
            $products[$code] = Product::create([
                'product_code' => $code, 'product_name' => $name, 'category' => $category, 'unit_price' => $unitPrice,
            ]);
        }

        foreach (self::ORDERS as [$daysAgo, $customerCode, $status, $remarks, $lines]) {
            $rows = [];
            foreach ($lines as [$productCode, $quantity]) {
                $product = $products[$productCode];
                $rows[] = ['product_id' => $product->product_id, 'unit_price' => $product->unit_price, 'quantity' => $quantity];
            }

            $order = $orderService->create([
                'order_date' => today()->subDays($daysAgo)->format('Y-m-d'),
                'customer_id' => $customers[$customerCode]->customer_id,
                'remarks' => $remarks,
            ], $rows);
            Order::where('order_id', $order->order_id)->update(['status' => $status]);
        }
    }
}
