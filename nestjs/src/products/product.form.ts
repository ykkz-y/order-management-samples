import {
  IsInt,
  IsNotEmpty,
  IsOptional,
  Matches,
  Max,
  MaxLength,
  Min,
} from 'class-validator';
import { INVALID_FORMAT, ToInteger, Trim } from '../common/validation.js';

/** 商品の検索条件。空文字の条件は絞り込みに使わない */
export interface ProductSearchCondition {
  productCode: string; // 前方一致
  productName: string; // 部分一致
  category: string; // 完全一致
  page: number;
}

const UNIT_PRICE_RANGE = '単価は0～99999999の範囲で入力してください。';

/**
 * 商品の登録・編集内容と入力チェック。
 * チェック内容は画面（views/products/edit.njk）の data-val-* 属性と合わせる。
 */
export class ProductForm {
  @ToInteger()
  version?: number;

  @Trim()
  @IsNotEmpty({ message: '商品コードを入力してください。' })
  @Matches(/^[0-9A-Za-z]{1,10}$/, {
    message: '商品コードは半角英数字10文字以内で入力してください。',
  })
  productCode: string;

  @Trim()
  @IsNotEmpty({ message: '商品名を入力してください。' })
  @MaxLength(100, { message: '商品名は100文字以内で入力してください。' })
  productName: string;

  @Trim()
  @IsOptional()
  @MaxLength(50, { message: 'カテゴリは50文字以内で入力してください。' })
  category?: string;

  @ToInteger()
  @IsNotEmpty({ message: '単価を入力してください。' })
  @IsInt({ message: INVALID_FORMAT })
  @Min(0, { message: UNIT_PRICE_RANGE })
  @Max(99999999, { message: UNIT_PRICE_RANGE })
  unitPrice: number;
}
