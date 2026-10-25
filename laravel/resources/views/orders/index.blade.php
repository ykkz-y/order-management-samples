@extends('layouts.app')
@section('title', '受注一覧')
@section('content')

<div class="d-flex justify-content-between align-items-center mb-3">
    <h1 class="h3 mb-0">受注一覧</h1>
    <a href="{{ route('orders.create', [], false) }}" class="btn btn-primary">新規登録</a>
</div>

<form action="{{ route('orders.index', [], false) }}" method="get">
    <div class="card mb-3">
        <div class="card-body">
            <div class="row g-2 align-items-end">
                <div class="col-md-3">
                    <label for="order_no" class="form-label">受注番号</label>
                    <input type="text" id="order_no" name="order_no" value="{{ $cond['order_no'] }}" class="form-control" placeholder="部分一致" />
                </div>
                <div class="col-md-5">
                    <label for="customer_id" class="form-label">顧客</label>
                    <select id="customer_id" name="customer_id" class="form-select">
                        <option value="">（すべて）</option>
                        @foreach ($customers as $customer)
                            <option value="{{ $customer->customer_id }}" @selected($customer->customer_id === $cond['customer_id'])>{{ $customer->customer_code }} {{ $customer->customer_name }}</option>
                        @endforeach
                    </select>
                </div>
                <div class="col-md-4">
                    <label for="status" class="form-label">ステータス</label>
                    <select id="status" name="status" class="form-select">
                        <option value="">（すべて）</option>
                        @foreach ($statuses as $status)
                            <option value="{{ $status->value }}" @selected($status->value === $cond['status'])>{{ $status->label() }}</option>
                        @endforeach
                    </select>
                </div>
                <div class="col-md-3">
                    <label for="order_date_from" class="form-label">受注日（開始）</label>
                    <input type="date" id="order_date_from" name="order_date_from" value="{{ $cond['order_date_from'] }}" class="form-control" />
                </div>
                <div class="col-md-3">
                    <label for="order_date_to" class="form-label">受注日（終了）</label>
                    <input type="date" id="order_date_to" name="order_date_to" value="{{ $cond['order_date_to'] }}" class="form-control" />
                </div>
                <div class="col-md-6">
                    <button type="submit" class="btn btn-primary">検索</button>
                    <a href="{{ route('orders.index', [], false) }}" class="btn btn-outline-secondary">クリア</a>
                </div>
            </div>
        </div>
    </div>

    @include('partials.pager', ['paginator' => $orders])
</form>

<div class="table-responsive">
    <table class="table table-sm table-hover align-middle">
        <thead class="table-light">
            <tr>
                <th>受注番号</th>
                <th>受注日</th>
                <th>顧客</th>
                <th>ステータス</th>
                <th class="text-end">合計金額（税込）</th>
                <th></th>
            </tr>
        </thead>
        <tbody>
            @foreach ($orders as $order)
                <tr>
                    <td><a href="{{ route('orders.show', $order->order_id, false) }}">{{ $order->order_no }}</a></td>
                    <td>{{ $order->order_date->format('Y/m/d') }}</td>
                    <td>{{ $order->customer->customer_code }} {{ $order->customer->customer_name }}</td>
                    <td>@include('partials.status-badge')</td>
                    <td class="text-end">{{ number_format($order->total_amount) }}</td>
                    <td class="text-end text-nowrap">
                        @if ($order->canEdit())
                            <a href="{{ route('orders.edit', $order->order_id, false) }}" class="btn btn-outline-primary btn-sm">変更</a>
                        @endif
                    </td>
                </tr>
            @endforeach
        </tbody>
    </table>
</div>

@endsection
