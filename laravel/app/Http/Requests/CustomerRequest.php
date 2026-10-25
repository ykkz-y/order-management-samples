<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/** 顧客の登録・編集内容の入力チェック。未入力の項目は null として扱われる */
class CustomerRequest extends FormRequest
{
    public function authorize(): bool
    {
        return true;
    }

    public function rules(): array
    {
        return [
            'version' => ['nullable', 'integer'],
            'customer_code' => ['required', 'regex:/^[0-9A-Za-z]{1,10}\z/'],
            'customer_name' => ['required', 'max:100'],
            'customer_kana' => ['nullable', 'max:100'],
            'postal_code' => ['nullable', 'regex:/^\d{3}-\d{4}\z/'],
            'address' => ['nullable', 'max:200'],
            'tel' => ['nullable', 'regex:/^[0-9\-]{1,20}\z/'],
            'email' => ['nullable', 'regex:/^[^@]+@[^@]+\z/', 'max:100'],
        ];
    }

    public function messages(): array
    {
        return [
            'customer_code.required' => '顧客コードを入力してください。',
            'customer_code.regex' => '顧客コードは半角英数字10文字以内で入力してください。',
            'customer_name.required' => '顧客名を入力してください。',
            'customer_name.max' => '顧客名は100文字以内で入力してください。',
            'customer_kana.max' => '顧客名カナは100文字以内で入力してください。',
            'postal_code.regex' => '郵便番号は 123-4567 の形式で入力してください。',
            'address.max' => '住所は200文字以内で入力してください。',
            'tel.regex' => '電話番号は半角数字とハイフンで入力してください。',
            'email.regex' => 'メールアドレスの形式が正しくありません。',
            'email.max' => 'メールアドレスは100文字以内で入力してください。',
        ];
    }
}
