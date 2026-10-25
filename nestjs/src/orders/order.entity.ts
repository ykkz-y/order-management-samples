import {
  Column,
  CreateDateColumn,
  Entity,
  JoinColumn,
  ManyToOne,
  OneToMany,
  PrimaryGeneratedColumn,
  UpdateDateColumn,
  type Relation,
} from 'typeorm';
import { numeric } from '../common/numeric.js';
import { Customer } from '../customers/customer.entity.js';
import { OrderDetail } from './order-detail.entity.js';
import { ORDER_STATUS_LABELS, OrderStatus } from './order-status.js';

/** 受注（ヘッダ） */
@Entity('t_order')
export class Order {
  @PrimaryGeneratedColumn({ name: 'order_id' })
  orderId: number;

  @Column({ name: 'order_no', type: 'varchar', length: 20 })
  orderNo: string;

  /** yyyy-MM-dd */
  @Column({ name: 'order_date', type: 'date' })
  orderDate: string;

  @Column({ name: 'customer_id', type: 'integer' })
  customerId: number;

  @ManyToOne(() => Customer)
  @JoinColumn({ name: 'customer_id' })
  customer: Relation<Customer>;

  @Column({ type: 'smallint' })
  status: OrderStatus;

  @Column({
    name: 'sub_total',
    type: 'numeric',
    precision: 14,
    scale: 0,
    transformer: numeric,
  })
  subTotal: number;

  @Column({
    name: 'tax_amount',
    type: 'numeric',
    precision: 14,
    scale: 0,
    transformer: numeric,
  })
  taxAmount: number;

  @Column({
    name: 'total_amount',
    type: 'numeric',
    precision: 14,
    scale: 0,
    transformer: numeric,
  })
  totalAmount: number;

  @Column({ type: 'varchar', length: 500, nullable: true })
  remarks: string | null;

  /** 楽観的排他制御用 */
  @Column({ type: 'integer', default: 1 })
  version: number;

  @CreateDateColumn({ name: 'created_at' })
  createdAt: Date;

  @UpdateDateColumn({ name: 'updated_at' })
  updatedAt: Date;

  @OneToMany(() => OrderDetail, (detail) => detail.order)
  details: Relation<OrderDetail>[];

  /** 変更・出荷・キャンセルができるのは「受注」状態のものだけ */
  get canEdit(): boolean {
    return this.status === OrderStatus.Received;
  }

  get statusLabel(): string {
    return ORDER_STATUS_LABELS[this.status];
  }
}
