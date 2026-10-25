@extends('layouts.app')
@section('title', '顧客マスタ')
@section('content')

<div class="d-flex justify-content-between align-items-center mb-3">
    <h1 class="h3 mb-0">顧客マスタ</h1>
    <a href="{{ route('customers.create', [], false) }}" class="btn btn-primary">新規登録</a>
</div>

<form action="{{ route('customers.index', [], false) }}" method="get">
    <div class="card mb-3">
        <div class="card-body">
            <div class="row g-2 align-items-end">
                <div class="col-sm-3">
                    <label for="customer_code" class="form-label">顧客コード</label>
                    <input type="text" id="customer_code" name="customer_code" value="{{ $cond['customer_code'] }}" class="form-control" placeholder="前方一致" />
                </div>
                <div class="col-sm-5">
                    <label for="customer_name" class="form-label">顧客名・カナ</label>
                    <input type="text" id="customer_name" name="customer_name" value="{{ $cond['customer_name'] }}" class="form-control" placeholder="部分一致" />
                </div>
                <div class="col-sm-4">
                    <button type="submit" class="btn btn-primary">検索</button>
                    <a href="{{ route('customers.index', [], false) }}" class="btn btn-outline-secondary">クリア</a>
                </div>
            </div>
        </div>
    </div>

    @include('partials.pager', ['paginator' => $customers])
</form>

<div class="table-responsive">
    <table class="table table-sm table-hover align-middle">
        <thead class="table-light">
            <tr>
                <th>顧客コード</th>
                <th>顧客名</th>
                <th>住所</th>
                <th>電話番号</th>
                <th>更新日時</th>
                <th></th>
            </tr>
        </thead>
        <tbody>
            @foreach ($customers as $customer)
                <tr>
                    <td>{{ $customer->customer_code }}</td>
                    <td>
                        <div>{{ $customer->customer_name }}</div>
                        <div class="text-muted small">{{ $customer->customer_kana }}</div>
                    </td>
                    <td>{{ $customer->address }}</td>
                    <td>{{ $customer->tel }}</td>
                    <td>{{ $customer->updated_at->format('Y/m/d H:i') }}</td>
                    <td class="text-end text-nowrap">
                        <a href="{{ route('customers.edit', $customer->customer_id, false) }}" class="btn btn-outline-primary btn-sm">編集</a>
                        <form action="{{ route('customers.destroy', $customer->customer_id, false) }}" method="post" class="d-inline"
                              data-confirm="顧客「{{ $customer->customer_name }}」を削除します。よろしいですか？">
                            @csrf
                            <input type="hidden" name="version" value="{{ $customer->version }}" />
                            <button type="submit" class="btn btn-outline-danger btn-sm">削除</button>
                        </form>
                    </td>
                </tr>
            @endforeach
        </tbody>
    </table>
</div>

@endsection
