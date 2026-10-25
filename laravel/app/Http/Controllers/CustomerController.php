<?php

namespace App\Http\Controllers;

use App\Exceptions\BusinessException;
use App\Http\Requests\CustomerRequest;
use App\Models\Customer;
use App\Services\CustomerService;
use Illuminate\Http\Request;

class CustomerController extends Controller
{
    public function __construct(private readonly CustomerService $customerService)
    {
    }

    public function index(Request $request)
    {
        $cond = [
            'customer_code' => $this->stringCondition($request, 'customer_code'),
            'customer_name' => $this->stringCondition($request, 'customer_name'),
        ];

        // 入力された条件だけを絞り込みに追加する
        $query = Customer::where('is_deleted', false)->orderBy('customer_code');
        if ($cond['customer_code'] !== null) {
            $query->where('customer_code', 'like', $this->escapeLike($cond['customer_code']).'%');
        }
        if ($cond['customer_name'] !== null) {
            $keyword = '%'.$this->escapeLike($cond['customer_name']).'%';
            $query->where(function ($q) use ($keyword) {
                $q->where('customer_name', 'like', $keyword)->orWhere('customer_kana', 'like', $keyword);
            });
        }

        return view('customers.index', ['cond' => $cond, 'customers' => $query->paginate(self::PAGE_SIZE)]);
    }

    public function create()
    {
        return view('customers.edit', ['customer' => new Customer()]);
    }

    public function store(CustomerRequest $request)
    {
        try {
            $customer = $this->customerService->create($request->validated());
        } catch (BusinessException $e) {
            return back()->withInput()->withErrors(['business' => $e->getMessage()]);
        }

        return redirect()->route('customers.index')
            ->with('flashMessage', "顧客「{$customer->customer_name}」を登録しました。");
    }

    public function edit(int $id)
    {
        $customer = Customer::where('is_deleted', false)->findOrFail($id);

        return view('customers.edit', ['customer' => $customer]);
    }

    public function update(CustomerRequest $request, int $id)
    {
        try {
            $this->customerService->update($id, $request->validated());
        } catch (BusinessException $e) {
            return back()->withInput()->withErrors(['business' => $e->getMessage()]);
        }

        return redirect()->route('customers.index')
            ->with('flashMessage', "顧客「{$request->input('customer_name')}」を更新しました。");
    }

    public function destroy(Request $request, int $id)
    {
        try {
            $this->customerService->delete($id, $request->integer('version'));
        } catch (BusinessException $e) {
            return redirect()->route('customers.index')->with('flashError', $e->getMessage());
        }

        return redirect()->route('customers.index')->with('flashMessage', '顧客を削除しました。');
    }
}
