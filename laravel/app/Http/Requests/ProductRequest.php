<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/** 商品の登録・編集内容の入力チェック */
class ProductRequest extends FormRequest
{
    public function authorize(): bool
    {
        return true;
    }

    public function rules(): array
    {
        return [
            'version' => ['nullable', 'integer'],
            'product_code' => ['required', 'regex:/^[0-9A-Za-z]{1,10}\z/'],
            'product_name' => ['required', 'max:100'],
            'category' => ['nullable', 'max:50'],
            'unit_price' => ['bail', 'required', 'integer', 'between:0,99999999'],
        ];
    }

    public function messages(): array
    {
        return [
            'product_code.required' => '商品コードを入力してください。',
            'product_code.regex' => '商品コードは半角英数字10文字以内で入力してください。',
            'product_name.required' => '商品名を入力してください。',
            'product_name.max' => '商品名は100文字以内で入力してください。',
            'category.max' => 'カテゴリは50文字以内で入力してください。',
            'unit_price.required' => '単価を入力してください。',
            'unit_price.integer' => '入力値の形式が正しくありません。',
            'unit_price.between' => '単価は0～99999999の範囲で入力してください。',
        ];
    }
}
