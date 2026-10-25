@extends('layouts.app')
@php
    $isNew = ! $product->exists;
    $title = $isNew ? '商品登録' : '商品編集';
    // 入力エラーで戻ってきた場合は直前の入力内容を、それ以外は登録済みの値を表示する
    $val = fn (string $field) => session()->hasOldInput() ? old($field) : $product->getAttribute($field);
    $inputClass = fn (string $field) => $errors->has($field) ? 'form-control input-validation-error' : 'form-control';
@endphp
@section('title', $title)
@section('content')

<h1 class="h3 mb-3">{{ $title }}</h1>

{{-- data-val-* 属性は jQuery Validation 用。チェック内容は ProductRequest と合わせる --}}
<form action="{{ $isNew ? route('products.store', [], false) : route('products.update', $product->product_id, false) }}" method="post">
    @csrf
    @include('partials.business-errors')
    <input type="hidden" id="version" name="version" value="{{ $val('version') ?? 0 }}" />

    <div class="row g-3">
        <div class="col-md-3">
            <label class="form-label" for="product_code">商品コード</label>
            <input class="{{ $inputClass('product_code') }}" maxlength="10" type="text"
                   id="product_code" name="product_code" value="{{ $val('product_code') }}"
                   data-val="true" data-val-required="商品コードを入力してください。"
                   data-val-regex="商品コードは半角英数字10文字以内で入力してください。" data-val-regex-pattern="^[0-9A-Za-z]{1,10}$" />
            @include('partials.field-error', ['field' => 'product_code'])
        </div>
        <div class="col-md-9">
            <label class="form-label" for="product_name">商品名</label>
            <input class="{{ $inputClass('product_name') }}" type="text" maxlength="100"
                   id="product_name" name="product_name" value="{{ $val('product_name') }}"
                   data-val="true" data-val-required="商品名を入力してください。"
                   data-val-length="商品名は100文字以内で入力してください。" data-val-length-max="100" />
            @include('partials.field-error', ['field' => 'product_name'])
        </div>
        <div class="col-md-6">
            <label class="form-label" for="category">カテゴリ</label>
            <input class="{{ $inputClass('category') }}" type="text" maxlength="50"
                   id="category" name="category" value="{{ $val('category') }}"
                   data-val="true" data-val-length="カテゴリは50文字以内で入力してください。" data-val-length-max="50" />
            @include('partials.field-error', ['field' => 'category'])
        </div>
        <div class="col-md-3">
            <label class="form-label" for="unit_price">単価</label>
            <div class="input-group">
                <input type="number" min="0" step="1" class="{{ $inputClass('unit_price') }} text-end"
                       id="unit_price" name="unit_price" value="{{ $val('unit_price') }}"
                       data-val="true" data-val-required="単価を入力してください。" data-val-number="単価は数値で入力してください。"
                       data-val-range="単価は0～99999999の範囲で入力してください。" data-val-range-min="0" data-val-range-max="99999999" />
                <span class="input-group-text">円</span>
            </div>
            @include('partials.field-error', ['field' => 'unit_price'])
        </div>
    </div>

    <div class="mt-4">
        <button type="submit" class="btn btn-primary">{{ $isNew ? '登録' : '更新' }}</button>
        <a href="{{ route('products.index', [], false) }}" class="btn btn-outline-secondary">一覧へ戻る</a>
    </div>
</form>

@endsection
@push('scripts')
    @include('partials.validation-scripts')
@endpush
