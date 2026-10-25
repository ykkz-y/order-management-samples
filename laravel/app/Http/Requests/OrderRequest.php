<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/**
 * 受注登録・変更内容の入力チェック。
 * 明細は details[0][product_id] の形で送信され、商品が未選択の行は登録時に無視する。
 */
class OrderRequest extends FormRequest
{
    private const INVALID_FORMAT = '入力値の形式が正しくありません。';
    private const UNIT_PRICE_RANGE = '単価は0～99999999の範囲で入力してください。';
    private const QUANTITY_RANGE = '数量は1～9999の範囲で入力してください。';

    public function authorize(): bool
    {
        return true;
    }

    public function rules(): array
    {
        return [
            'version' => ['nullable', 'integer'],
            'order_date' => ['bail', 'required', 'date_format:Y-m-d'],
            'customer_id' => ['bail', 'required', 'integer'],
            'remarks' => ['nullable', 'max:500'],
            'details' => ['nullable', 'array'],
            'details.*.product_id' => ['nullable', 'integer'],
            'details.*.unit_price' => ['bail', 'required', 'integer', 'between:0,99999999'],
            'details.*.quantity' => ['bail', 'required', 'integer', 'between:1,9999'],
        ];
    }

    public function messages(): array
    {
        return [
            'order_date.required' => '受注日を入力してください。',
            'order_date.date_format' => self::INVALID_FORMAT,
            'customer_id.required' => '顧客を選択してください。',
            'customer_id.integer' => self::INVALID_FORMAT,
            'remarks.max' => '備考は500文字以内で入力してください。',
            'details.array' => self::INVALID_FORMAT,
            'details.*.product_id.integer' => self::INVALID_FORMAT,
            'details.*.unit_price.required' => self::UNIT_PRICE_RANGE,
            'details.*.unit_price.integer' => self::INVALID_FORMAT,
            'details.*.unit_price.between' => self::UNIT_PRICE_RANGE,
            'details.*.quantity.required' => self::QUANTITY_RANGE,
            'details.*.quantity.integer' => self::INVALID_FORMAT,
            'details.*.quantity.between' => self::QUANTITY_RANGE,
        ];
    }
}
