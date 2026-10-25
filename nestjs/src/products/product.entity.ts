import {
  Column,
  CreateDateColumn,
  Entity,
  PrimaryGeneratedColumn,
  UpdateDateColumn,
} from 'typeorm';
import { numeric } from '../common/numeric.js';

/** 商品マスタ */
@Entity('m_product')
export class Product {
  @PrimaryGeneratedColumn({ name: 'product_id' })
  productId: number;

  @Column({ name: 'product_code', type: 'varchar', length: 10 })
  productCode: string;

  @Column({ name: 'product_name', type: 'varchar', length: 100 })
  productName: string;

  @Column({ type: 'varchar', length: 50, nullable: true })
  category: string | null;

  @Column({
    name: 'unit_price',
    type: 'numeric',
    precision: 12,
    scale: 0,
    transformer: numeric,
  })
  unitPrice: number;

  @Column({ name: 'is_deleted', type: 'boolean', default: false })
  isDeleted: boolean;

  /** 楽観的排他制御用 */
  @Column({ type: 'integer', default: 1 })
  version: number;

  @CreateDateColumn({ name: 'created_at' })
  createdAt: Date;

  @UpdateDateColumn({ name: 'updated_at' })
  updatedAt: Date;
}
