@extends('layouts.app')
@php
    $isNew = ! $customer->exists;
    $title = $isNew ? '顧客登録' : '顧客編集';
    // 入力エラーで戻ってきた場合は直前の入力内容を、それ以外は登録済みの値を表示する
    $val = fn (string $field) => session()->hasOldInput() ? old($field) : $customer->getAttribute($field);
    $inputClass = fn (string $field) => $errors->has($field) ? 'form-control input-validation-error' : 'form-control';
@endphp
@section('title', $title)
@section('content')

<h1 class="h3 mb-3">{{ $title }}</h1>

{{-- data-val-* 属性は jQuery Validation 用。チェック内容は CustomerRequest と合わせる --}}
<form action="{{ $isNew ? route('customers.store', [], false) : route('customers.update', $customer->customer_id, false) }}" method="post">
    @csrf
    @include('partials.business-errors')
    <input type="hidden" id="version" name="version" value="{{ $val('version') ?? 0 }}" />

    <div class="row g-3">
        <div class="col-md-3">
            <label class="form-label" for="customer_code">顧客コード</label>
            <input class="{{ $inputClass('customer_code') }}" maxlength="10" type="text"
                   id="customer_code" name="customer_code" value="{{ $val('customer_code') }}"
                   data-val="true" data-val-required="顧客コードを入力してください。"
                   data-val-regex="顧客コードは半角英数字10文字以内で入力してください。" data-val-regex-pattern="^[0-9A-Za-z]{1,10}$" />
            @include('partials.field-error', ['field' => 'customer_code'])
        </div>
        <div class="col-md-9"></div>
        <div class="col-md-6">
            <label class="form-label" for="customer_name">顧客名</label>
            <input class="{{ $inputClass('customer_name') }}" type="text" maxlength="100"
                   id="customer_name" name="customer_name" value="{{ $val('customer_name') }}"
                   data-val="true" data-val-required="顧客名を入力してください。"
                   data-val-length="顧客名は100文字以内で入力してください。" data-val-length-max="100" />
            @include('partials.field-error', ['field' => 'customer_name'])
        </div>
        <div class="col-md-6">
            <label class="form-label" for="customer_kana">顧客名カナ</label>
            <input class="{{ $inputClass('customer_kana') }}" type="text" maxlength="100"
                   id="customer_kana" name="customer_kana" value="{{ $val('customer_kana') }}"
                   data-val="true" data-val-length="顧客名カナは100文字以内で入力してください。" data-val-length-max="100" />
            @include('partials.field-error', ['field' => 'customer_kana'])
        </div>
        <div class="col-md-3">
            <label class="form-label" for="postal_code">郵便番号</label>
            <input class="{{ $inputClass('postal_code') }}" placeholder="123-4567" type="text"
                   id="postal_code" name="postal_code" value="{{ $val('postal_code') }}"
                   data-val="true" data-val-regex="郵便番号は 123-4567 の形式で入力してください。" data-val-regex-pattern="^\d{3}-\d{4}$" />
            @include('partials.field-error', ['field' => 'postal_code'])
        </div>
        <div class="col-md-9">
            <label class="form-label" for="address">住所</label>
            <input class="{{ $inputClass('address') }}" type="text" maxlength="200"
                   id="address" name="address" value="{{ $val('address') }}"
                   data-val="true" data-val-length="住所は200文字以内で入力してください。" data-val-length-max="200" />
            @include('partials.field-error', ['field' => 'address'])
        </div>
        <div class="col-md-4">
            <label class="form-label" for="tel">電話番号</label>
            <input class="{{ $inputClass('tel') }}" type="text"
                   id="tel" name="tel" value="{{ $val('tel') }}"
                   data-val="true" data-val-regex="電話番号は半角数字とハイフンで入力してください。" data-val-regex-pattern="^[0-9\-]{1,20}$" />
            @include('partials.field-error', ['field' => 'tel'])
        </div>
        <div class="col-md-8">
            <label class="form-label" for="email">メールアドレス</label>
            <input class="{{ $inputClass('email') }}" type="email" maxlength="100"
                   id="email" name="email" value="{{ $val('email') }}"
                   data-val="true" data-val-email="メールアドレスの形式が正しくありません。"
                   data-val-length="メールアドレスは100文字以内で入力してください。" data-val-length-max="100" />
            @include('partials.field-error', ['field' => 'email'])
        </div>
    </div>

    <div class="mt-4">
        <button type="submit" class="btn btn-primary">{{ $isNew ? '登録' : '更新' }}</button>
        <a href="{{ route('customers.index', [], false) }}" class="btn btn-outline-secondary">一覧へ戻る</a>
    </div>
</form>

@endsection
@push('scripts')
    @include('partials.validation-scripts')
@endpush
