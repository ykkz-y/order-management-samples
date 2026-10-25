@extends('layouts.app')
@section('title', '商品マスタ')
@section('content')

<div class="d-flex justify-content-between align-items-center mb-3">
    <h1 class="h3 mb-0">商品マスタ</h1>
    <a href="{{ route('products.create', [], false) }}" class="btn btn-primary">新規登録</a>
</div>

<form action="{{ route('products.index', [], false) }}" method="get">
    <div class="card mb-3">
        <div class="card-body">
            <div class="row g-2 align-items-end">
                <div class="col-sm-2">
                    <label for="product_code" class="form-label">商品コード</label>
                    <input type="text" id="product_code" name="product_code" value="{{ $cond['product_code'] }}" class="form-control" placeholder="前方一致" />
                </div>
                <div class="col-sm-4">
                    <label for="product_name" class="form-label">商品名</label>
                    <input type="text" id="product_name" name="product_name" value="{{ $cond['product_name'] }}" class="form-control" placeholder="部分一致" />
                </div>
                <div class="col-sm-3">
                    <label for="category" class="form-label">カテゴリ</label>
                    <select id="category" name="category" class="form-select">
                        <option value="">（すべて）</option>
                        @foreach ($categories as $category)
                            <option value="{{ $category }}" @selected($category === $cond['category'])>{{ $category }}</option>
                        @endforeach
                    </select>
                </div>
                <div class="col-sm-3">
                    <button type="submit" class="btn btn-primary">検索</button>
                    <a href="{{ route('products.index', [], false) }}" class="btn btn-outline-secondary">クリア</a>
                </div>
            </div>
        </div>
    </div>

    @include('partials.pager', ['paginator' => $products])
</form>

<div class="table-responsive">
    <table class="table table-sm table-hover align-middle">
        <thead class="table-light">
            <tr>
                <th>商品コード</th>
                <th>商品名</th>
                <th>カテゴリ</th>
                <th class="text-end">単価</th>
                <th>更新日時</th>
                <th></th>
            </tr>
        </thead>
        <tbody>
            @foreach ($products as $product)
                <tr>
                    <td>{{ $product->product_code }}</td>
                    <td>{{ $product->product_name }}</td>
                    <td>{{ $product->category }}</td>
                    <td class="text-end">{{ number_format($product->unit_price) }}</td>
                    <td>{{ $product->updated_at->format('Y/m/d H:i') }}</td>
                    <td class="text-end text-nowrap">
                        <a href="{{ route('products.edit', $product->product_id, false) }}" class="btn btn-outline-primary btn-sm">編集</a>
                        <form action="{{ route('products.destroy', $product->product_id, false) }}" method="post" class="d-inline"
                              data-confirm="商品「{{ $product->product_name }}」を削除します。よろしいですか？">
                            @csrf
                            <input type="hidden" name="version" value="{{ $product->version }}" />
                            <button type="submit" class="btn btn-outline-danger btn-sm">削除</button>
                        </form>
                    </td>
                </tr>
            @endforeach
        </tbody>
    </table>
</div>

@endsection
