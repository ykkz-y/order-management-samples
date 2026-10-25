@extends('layouts.app')
@section('title', 'トップ')
@section('content')

<h1 class="h3 mb-3">トップ</h1>

<div class="row g-3 mb-4">
    <div class="col-sm-6 col-lg-3">
        <div class="card h-100">
            <div class="card-body">
                <div class="text-muted small">当月の受注件数</div>
                <div class="fs-3">{{ number_format($summary['monthly_order_count']) }} <span class="fs-6">件</span></div>
            </div>
        </div>
    </div>
    <div class="col-sm-6 col-lg-3">
        <div class="card h-100">
            <div class="card-body">
                <div class="text-muted small">当月の受注金額（税込）</div>
                <div class="fs-3">{{ number_format($summary['monthly_total_amount']) }} <span class="fs-6">円</span></div>
            </div>
        </div>
    </div>
    <div class="col-sm-6 col-lg-3">
        <div class="card h-100">
            <div class="card-body">
                <div class="text-muted small">未出荷の受注</div>
                <div class="fs-3">{{ number_format($summary['unshipped_count']) }} <span class="fs-6">件</span></div>
                <a href="{{ route('orders.index', ['status' => \App\Enums\OrderStatus::Received->value], false) }}" class="small">一覧を見る</a>
            </div>
        </div>
    </div>
    <div class="col-sm-6 col-lg-3">
        <div class="card h-100">
            <div class="card-body">
                <div class="text-muted small">マスタ登録数</div>
                <div>顧客 <span class="fs-5">{{ number_format($summary['customer_count']) }}</span> 件</div>
                <div>商品 <span class="fs-5">{{ number_format($summary['product_count']) }}</span> 件</div>
            </div>
        </div>
    </div>
</div>

<div class="d-flex justify-content-between align-items-center mb-2">
    <h2 class="h5 mb-0">最近の受注</h2>
    <a href="{{ route('orders.create', [], false) }}" class="btn btn-primary btn-sm">受注を登録する</a>
</div>
<div class="table-responsive">
    <table class="table table-sm table-hover align-middle">
        <thead class="table-light">
            <tr>
                <th>受注番号</th>
                <th>受注日</th>
                <th>顧客名</th>
                <th>ステータス</th>
                <th class="text-end">合計金額</th>
            </tr>
        </thead>
        <tbody>
            @foreach ($recentOrders as $order)
                <tr>
                    <td><a href="{{ route('orders.show', $order->order_id, false) }}">{{ $order->order_no }}</a></td>
                    <td>{{ $order->order_date->format('Y/m/d') }}</td>
                    <td>{{ $order->customer->customer_name }}</td>
                    <td>@include('partials.status-badge')</td>
                    <td class="text-end">{{ number_format($order->total_amount) }}</td>
                </tr>
            @endforeach
        </tbody>
    </table>
</div>

@endsection
