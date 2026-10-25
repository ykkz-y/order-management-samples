import { Type } from 'class-transformer';
import {
  IsInt,
  IsISO8601,
  IsNotEmpty,
  IsOptional,
  Matches,
  Max,
  MaxLength,
  Min,
  ValidateNested,
} from 'class-validator';
import { INVALID_FORMAT, ToInteger, Trim } from '../common/validation.js';
import type { OrderStatus } from './order-status.js';

/** 受注の検索条件。undefined・空文字の条件は絞り込みに使わない */
export interface OrderSearchCondition {
  orderNo: string; // 部分一致
  customerId?: number;
  orderDateFrom: string; // yyyy-MM-dd
  orderDateTo: string; // yyyy-MM-dd
  status?: OrderStatus;
  page: number;
}

const UNIT_PRICE_RANGE = '単価は0～99999999の範囲で入力してください。';
const QUANTITY_RANGE = '数量は1～9999の範囲で入力してください。';

/** 受注明細の入力行。商品が未選択の行は登録時に無視する */
export class OrderDetailForm {
  @ToInteger()
  @IsOptional()
  @IsInt({ message: INVALID_FORMAT })
  productId?: number;

  @ToInteger()
  @IsNotEmpty({ message: UNIT_PRICE_RANGE })
  @IsInt({ message: INVALID_FORMAT })
  @Min(0, { message: UNIT_PRICE_RANGE })
  @Max(99999999, { message: UNIT_PRICE_RANGE })
  unitPrice: number;

  @ToInteger()
  @IsNotEmpty({ message: QUANTITY_RANGE })
  @IsInt({ message: INVALID_FORMAT })
  @Min(1, { message: QUANTITY_RANGE })
  @Max(9999, { message: QUANTITY_RANGE })
  quantity: number;
}

/**
 * 受注登録・変更内容と入力チェック。
 * 明細は details[0][productId] の形で送信され、配列として受け取る。
 */
export class OrderForm {
  @ToInteger()
  version?: number;

  @Trim()
  @IsNotEmpty({ message: '受注日を入力してください。' })
  @Matches(/^\d{4}-\d{2}-\d{2}$/, { message: INVALID_FORMAT })
  @IsISO8601({ strict: true }, { message: INVALID_FORMAT })
  orderDate: string;

  @ToInteger()
  @IsNotEmpty({ message: '顧客を選択してください。' })
  @IsInt({ message: INVALID_FORMAT })
  customerId: number;

  @Trim()
  @IsOptional()
  @MaxLength(500, { message: '備考は500文字以内で入力してください。' })
  remarks?: string;

  @ValidateNested({ each: true })
  @Type(() => OrderDetailForm)
  details: OrderDetailForm[] = [];
}
