/** 受注ステータス */
export enum OrderStatus {
  Received = 0,
  Shipped = 1,
  Cancelled = 9,
}

export const ORDER_STATUS_LABELS: Record<OrderStatus, string> = {
  [OrderStatus.Received]: '受注',
  [OrderStatus.Shipped]: '出荷済',
  [OrderStatus.Cancelled]: 'キャンセル',
};

/** 画面の選択肢に並べる順のステータス一覧 */
export const ORDER_STATUSES = [
  OrderStatus.Received,
  OrderStatus.Shipped,
  OrderStatus.Cancelled,
].map((value) => ({ value, label: ORDER_STATUS_LABELS[value] }));

export function isOrderStatus(value: number): value is OrderStatus {
  return value in ORDER_STATUS_LABELS;
}
