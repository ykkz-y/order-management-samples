import {
  Column,
  Entity,
  JoinColumn,
  ManyToOne,
  PrimaryColumn,
  type Relation,
} from 'typeorm';
import { numeric } from '../common/numeric.js';
import { Product } from '../products/product.entity.js';
import { Order } from './order.entity.js';

/** 受注明細 */
@Entity('t_order_detail')
export class OrderDetail {
  @PrimaryColumn({ name: 'order_id', type: 'integer' })
  orderId: number;

  @PrimaryColumn({ name: 'row_no', type: 'smallint' })
  rowNo: number;

  @ManyToOne(() => Order, (order) => order.details)
  @JoinColumn({ name: 'order_id' })
  order: Relation<Order>;

  @Column({ name: 'product_id', type: 'integer' })
  productId: number;

  @ManyToOne(() => Product)
  @JoinColumn({ name: 'product_id' })
  product: Relation<Product>;

  @Column({
    name: 'unit_price',
    type: 'numeric',
    precision: 12,
    scale: 0,
    transformer: numeric,
  })
  unitPrice: number;

  @Column({ type: 'integer' })
  quantity: number;

  @Column({ type: 'numeric', precision: 14, scale: 0, transformer: numeric })
  amount: number;
}
