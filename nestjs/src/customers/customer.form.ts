import { IsNotEmpty, IsOptional, Matches, MaxLength } from 'class-validator';
import { ToInteger, Trim } from '../common/validation.js';

/** 顧客の検索条件。空文字の条件は絞り込みに使わない */
export interface CustomerSearchCondition {
  customerCode: string; // 前方一致
  customerName: string; // 顧客名・カナの部分一致
  page: number;
}

/**
 * 顧客の登録・編集内容と入力チェック。
 * チェック内容は画面（views/customers/edit.njk）の data-val-* 属性と合わせる。
 */
export class CustomerForm {
  @ToInteger()
  version?: number;

  @Trim()
  @IsNotEmpty({ message: '顧客コードを入力してください。' })
  @Matches(/^[0-9A-Za-z]{1,10}$/, {
    message: '顧客コードは半角英数字10文字以内で入力してください。',
  })
  customerCode: string;

  @Trim()
  @IsNotEmpty({ message: '顧客名を入力してください。' })
  @MaxLength(100, { message: '顧客名は100文字以内で入力してください。' })
  customerName: string;

  @Trim()
  @IsOptional()
  @MaxLength(100, { message: '顧客名カナは100文字以内で入力してください。' })
  customerKana?: string;

  @Trim()
  @IsOptional()
  @Matches(/^\d{3}-\d{4}$/, {
    message: '郵便番号は 123-4567 の形式で入力してください。',
  })
  postalCode?: string;

  @Trim()
  @IsOptional()
  @MaxLength(200, { message: '住所は200文字以内で入力してください。' })
  address?: string;

  @Trim()
  @IsOptional()
  @Matches(/^[0-9-]{1,20}$/, {
    message: '電話番号は半角数字とハイフンで入力してください。',
  })
  tel?: string;

  @Trim()
  @IsOptional()
  @Matches(/^[^@]+@[^@]+$/, {
    message: 'メールアドレスの形式が正しくありません。',
  })
  @MaxLength(100, {
    message: 'メールアドレスは100文字以内で入力してください。',
  })
  email?: string;
}
