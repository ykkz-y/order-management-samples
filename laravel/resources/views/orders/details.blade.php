@extends('layouts.app')
@section('title', '受注詳細')
@section('content')

<div class="d-flex justify-content-between align-items-center mb-3">
    <h1 class="h3 mb-0">受注詳細</h1>
    <div class="text-nowrap">
        @if ($order->canEdit())
            <a href="{{ route('orders.edit', $order->order_id, false) }}" class="btn btn-primary">変更</a>
            <form action="{{ route('orders.ship', $order->order_id, false) }}" method="post" class="d-inline"
                  data-confirm="この受注を出荷済にします。よろしいですか？">
                @csrf
                <input type="hidden" name="version" value="{{ $order->version }}" />
                <button type="submit" class="btn btn-success">出荷済にする</button>
            </form>
            <form action="{{ route('orders.cancel', $order->order_id, false) }}" method="post" class="d-inline"
                  data-confirm="この受注をキャンセルします。よろしいですか？">
                @csrf
                <input type="hidden" name="version" value="{{ $order->version }}" />
                <button type="submit" class="btn btn-outline-danger">キャンセル</button>
            </form>
        @endif
        <a href="{{ route('orders.index', [], false) }}" class="btn btn-outline-secondary">一覧へ戻る</a>
    </div>
</div>

<dl class="row">
    <dt class="col-sm-2">受注番号</dt>
    <dd class="col-sm-4">{{ $order->order_no }}</dd>
    <dt class="col-sm-2">ステータス</dt>
    <dd class="col-sm-4">@include('partials.status-badge')</dd>

    <dt class="col-sm-2">受注日</dt>
    <dd class="col-sm-4">{{ $order->order_date->format('Y/m/d') }}</dd>
    <dt class="col-sm-2">顧客</dt>
    <dd class="col-sm-4">{{ $order->customer->customer_code }} {{ $order->customer->customer_name }}</dd>

    <dt class="col-sm-2">備考</dt>
    <dd class="col-sm-10">{{ $order->remarks ?: '―' }}</dd>

    <dt class="col-sm-2">登録日時</dt>
    <dd class="col-sm-4">{{ $order->created_at->format('Y/m/d H:i') }}</dd>
    <dt class="col-sm-2">更新日時</dt>
    <dd class="col-sm-4">{{ $order->updated_at->format('Y/m/d H:i') }}</dd>
</dl>

<h2 class="h5">明細</h2>
<div class="table-responsive">
    <table class="table table-sm align-middle">
        <thead class="table-light">
            <tr>
                <th class="text-center" style="width: 4rem;">No.</th>
                <th>商品コード</th>
                <th>商品名</th>
                <th class="text-end">単価</th>
                <th class="text-end">数量</th>
                <th class="text-end">金額</th>
            </tr>
        </thead>
        <tbody>
            @foreach ($order->details as $detail)
                <tr>
                    <td class="text-center">{{ $detail->row_no }}</td>
                    <td>{{ $detail->product->product_code }}</td>
                    <td>{{ $detail->product->product_name }}</td>
                    <td class="text-end">{{ number_format($detail->unit_price) }}</td>
                    <td class="text-end">{{ number_format($detail->quantity) }}</td>
                    <td class="text-end">{{ number_format($detail->amount) }}</td>
                </tr>
            @endforeach
        </tbody>
        <tfoot>
            <tr>
                <td colspan="5" class="text-end">小計</td>
                <td class="text-end">{{ number_format($order->sub_total) }}</td>
            </tr>
            <tr>
                <td colspan="5" class="text-end">消費税（10%）</td>
                <td class="text-end">{{ number_format($order->tax_amount) }}</td>
            </tr>
            <tr class="fw-bold">
                <td colspan="5" class="text-end">合計金額</td>
                <td class="text-end">{{ number_format($order->total_amount) }}</td>
            </tr>
        </tfoot>
    </table>
</div>

@endsection
