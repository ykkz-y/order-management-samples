@extends('layouts.app')
@php
    $title = $order ? '受注変更' : '受注登録';
@endphp
@section('title', $title)
@section('content')

<h1 class="h3 mb-3">{{ $title }}</h1>

<form action="{{ $order ? route('orders.update', $order->order_id, false) : route('orders.store', [], false) }}" method="post" id="orderForm">
    @csrf
    @if ($errorMessages)
        <div class="alert alert-danger validation-summary-errors">
            <ul>
                @foreach ($errorMessages as $message)
                    <li>{{ $message }}</li>
                @endforeach
            </ul>
        </div>
    @endif
    <input type="hidden" id="version" name="version" value="{{ $form['version'] ?? 0 }}" />

    <div class="row g-3 mb-4">
        @if ($order)
            <div class="col-md-3">
                <label class="form-label">受注番号</label>
                <input class="form-control" value="{{ $order->order_no }}" readonly />
            </div>
        @endif
        <div class="col-md-3">
            <label for="order_date" class="form-label">受注日</label>
            <input type="date" id="order_date" name="order_date" value="{{ $form['order_date'] }}" class="form-control" />
        </div>
        <div class="col-md-6">
            <label for="customer_id" class="form-label">顧客</label>
            <select id="customer_id" name="customer_id" class="form-select">
                <option value="">（選択してください）</option>
                @foreach ($customers as $customer)
                    <option value="{{ $customer->customer_id }}" @selected((string) $customer->customer_id === (string) $form['customer_id'])>{{ $customer->customer_code }} {{ $customer->customer_name }}</option>
                @endforeach
            </select>
        </div>
        <div class="col-12">
            <label for="remarks" class="form-label">備考</label>
            <textarea id="remarks" name="remarks" class="form-control" rows="2" maxlength="500">{{ $form['remarks'] }}</textarea>
        </div>
    </div>

    <div class="d-flex justify-content-between align-items-center mb-2">
        <h2 class="h5 mb-0">明細</h2>
        <button type="button" class="btn btn-outline-primary btn-sm" id="addRow">行を追加</button>
    </div>
    <div class="table-responsive">
        <table class="table table-sm align-middle" id="detailTable">
            <thead class="table-light">
                <tr>
                    <th class="text-center" style="width: 4rem;">No.</th>
                    <th>商品</th>
                    <th style="width: 10rem;">単価</th>
                    <th style="width: 8rem;">数量</th>
                    <th class="text-end" style="width: 10rem;">金額</th>
                    <th style="width: 5rem;"></th>
                </tr>
            </thead>
            <tbody>
                {{-- name の添字（details[n]）は order-edit.js が行の追加・削除のたびに振り直す --}}
                @foreach ($form['details'] as $i => $detail)
                    <tr class="detail-row">
                        <td class="text-center row-no"></td>
                        <td>
                            <select name="details[{{ $i }}][product_id]" class="form-select form-select-sm product-select" aria-label="商品">
                                <option value="">（選択してください）</option>
                                @foreach ($products as $product)
                                    <option value="{{ $product->product_id }}" data-price="{{ $product->unit_price }}" @selected((string) $product->product_id === (string) ($detail['product_id'] ?? ''))>{{ $product->product_code }} {{ $product->product_name }}</option>
                                @endforeach
                            </select>
                        </td>
                        <td>
                            <input name="details[{{ $i }}][unit_price]" type="number" min="0" step="1"
                                   value="{{ $detail['unit_price'] ?? '' }}"
                                   class="form-control form-control-sm text-end unit-price" aria-label="単価" />
                        </td>
                        <td>
                            <input name="details[{{ $i }}][quantity]" type="number" min="1" max="9999" step="1"
                                   value="{{ $detail['quantity'] ?? '' }}"
                                   class="form-control form-control-sm text-end quantity" aria-label="数量" />
                        </td>
                        <td class="text-end amount"></td>
                        <td class="text-end">
                            <button type="button" class="btn btn-outline-danger btn-sm remove-row">削除</button>
                        </td>
                    </tr>
                @endforeach
            </tbody>
            <tfoot>
                <tr>
                    <td colspan="4" class="text-end">小計</td>
                    <td class="text-end" id="subTotal"></td>
                    <td></td>
                </tr>
                <tr>
                    <td colspan="4" class="text-end">消費税（10%）</td>
                    <td class="text-end" id="taxAmount"></td>
                    <td></td>
                </tr>
                <tr class="fw-bold">
                    <td colspan="4" class="text-end">合計金額</td>
                    <td class="text-end" id="totalAmount"></td>
                    <td></td>
                </tr>
            </tfoot>
        </table>
    </div>

    <div class="mt-3">
        <button type="submit" class="btn btn-primary">{{ $order ? '更新' : '登録' }}</button>
        @if ($order)
            <a href="{{ route('orders.show', $order->order_id, false) }}" class="btn btn-outline-secondary">詳細へ戻る</a>
        @else
            <a href="{{ route('orders.index', [], false) }}" class="btn btn-outline-secondary">一覧へ戻る</a>
        @endif
    </div>
</form>

@endsection
@push('scripts')
    <script src="/js/order-edit.js"></script>
@endpush
