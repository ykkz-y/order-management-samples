<?php

namespace App\Http\Controllers;

use App\Enums\OrderStatus;
use App\Exceptions\BusinessException;
use App\Http\Requests\OrderRequest;
use App\Models\Customer;
use App\Models\Order;
use App\Models\Product;
use App\Services\OrderService;
use Illuminate\Http\Request;

class OrderController extends Controller
{
    public function __construct(private readonly OrderService $orderService)
    {
    }

    public function index(Request $request)
    {
        $cond = [
            'order_no' => $this->stringCondition($request, 'order_no'),
            'customer_id' => $this->intCondition($request, 'customer_id'),
            'order_date_from' => $this->dateCondition($request, 'order_date_from'),
            'order_date_to' => $this->dateCondition($request, 'order_date_to'),
            'status' => $this->intCondition($request, 'status'),
        ];

        // 入力された条件だけを絞り込みに追加する
        $query = Order::with('customer')->orderByDesc('order_date')->orderByDesc('order_id');
        if ($cond['order_no'] !== null) {
            $query->where('order_no', 'like', '%'.$this->escapeLike($cond['order_no']).'%');
        }
        if ($cond['customer_id'] !== null) {
            $query->where('customer_id', $cond['customer_id']);
        }
        if ($cond['order_date_from'] !== null) {
            $query->where('order_date', '>=', $cond['order_date_from']);
        }
        if ($cond['order_date_to'] !== null) {
            $query->where('order_date', '<=', $cond['order_date_to']);
        }
        if ($cond['status'] !== null) {
            $query->where('status', $cond['status']);
        }

        return view('orders.index', [
            'cond' => $cond,
            'customers' => $this->customers(),
            'statuses' => OrderStatus::cases(),
            'orders' => $query->paginate(self::PAGE_SIZE),
        ]);
    }

    public function show(int $id)
    {
        return view('orders.details', ['order' => Order::with(['customer', 'details.product'])->findOrFail($id)]);
    }

    public function create()
    {
        return $this->editView(null, [
            'version' => 0,
            'order_date' => today()->format('Y-m-d'),
            'customer_id' => null,
            'remarks' => null,
            'details' => [],
        ]);
    }

    public function store(OrderRequest $request)
    {
        try {
            $order = $this->orderService->create($request->validated(), $request->validated('details') ?? []);
        } catch (BusinessException $e) {
            return back()->withInput()->withErrors(['business' => $e->getMessage()]);
        }

        return redirect()->route('orders.show', $order->order_id)->with('flashMessage', '受注を登録しました。');
    }

    public function edit(int $id)
    {
        $order = Order::with('details')->findOrFail($id);
        if (! $order->canEdit()) {
            return redirect()->route('orders.show', $id)
                ->with('flashError', "{$order->status->label()}の受注は変更できません。");
        }

        return $this->editView($order, [
            'version' => $order->version,
            'order_date' => $order->order_date->format('Y-m-d'),
            'customer_id' => $order->customer_id,
            'remarks' => $order->remarks,
            'details' => $order->details->map->only(['product_id', 'unit_price', 'quantity'])->all(),
        ]);
    }

    public function update(OrderRequest $request, int $id)
    {
        try {
            $this->orderService->update($id, $request->validated(), $request->validated('details') ?? []);
        } catch (BusinessException $e) {
            return back()->withInput()->withErrors(['business' => $e->getMessage()]);
        }

        return redirect()->route('orders.show', $id)->with('flashMessage', '受注を更新しました。');
    }

    public function ship(Request $request, int $id)
    {
        return $this->changeStatus($id, fn () => $this->orderService->ship($id, $request->integer('version')), '出荷済にしました。');
    }

    public function cancel(Request $request, int $id)
    {
        return $this->changeStatus($id, fn () => $this->orderService->cancel($id, $request->integer('version')), '受注をキャンセルしました。');
    }

    private function changeStatus(int $id, callable $change, string $message)
    {
        try {
            $change();
        } catch (BusinessException $e) {
            return redirect()->route('orders.show', $id)->with('flashError', $e->getMessage());
        }

        return redirect()->route('orders.show', $id)->with('flashMessage', $message);
    }

    /**
     * 受注の登録（$order が null）と変更で共通の入力画面。
     * 入力エラーで戻ってきた場合は、直前の入力内容（old）を優先して表示する。
     */
    private function editView(?Order $order, array $form)
    {
        if (session()->hasOldInput()) {
            $form = [
                'version' => old('version'),
                'order_date' => old('order_date'),
                'customer_id' => old('customer_id'),
                'remarks' => old('remarks'),
                'details' => array_values((array) old('details')),
            ];
        }
        if ($form['details'] === []) {
            $form['details'] = [['product_id' => null, 'unit_price' => 0, 'quantity' => 1]];
        }

        return view('orders.edit', [
            'order' => $order,
            'form' => $form,
            'errorMessages' => $this->errorMessages(count($form['details'])),
            'customers' => $this->customers(),
            'products' => Product::where('is_deleted', false)->orderBy('product_code')->get(),
        ]);
    }

    /** 入力エラーを画面の項目順（明細は行番号順）に並べ、最後に業務エラーを付ける */
    private function errorMessages(int $detailCount): array
    {
        $errors = session('errors')?->getBag('default');
        if ($errors === null) {
            return [];
        }

        $keys = ['order_date', 'customer_id', 'remarks', 'details'];
        for ($i = 0; $i < $detailCount; $i++) {
            array_push($keys, "details.$i.product_id", "details.$i.unit_price", "details.$i.quantity");
        }
        $keys[] = 'business';

        $messages = [];
        foreach ($keys as $key) {
            array_push($messages, ...$errors->get($key));
        }

        return $messages;
    }

    private function customers()
    {
        return Customer::where('is_deleted', false)->orderBy('customer_code')->get();
    }
}
