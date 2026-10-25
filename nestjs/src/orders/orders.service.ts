import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import {
  And,
  DataSource,
  EntityManager,
  LessThan,
  MoreThanOrEqual,
  Not,
  Repository,
} from 'typeorm';
import { formatDate } from '../common/dates.js';
import { BusinessException } from '../common/exceptions.js';
import { updateWithVersion } from '../common/optimistic-lock.js';
import { Page, paginate } from '../common/paging.js';
import { escapeLike } from '../common/query.js';
import { Customer } from '../customers/customer.entity.js';
import { Product } from '../products/product.entity.js';
import { OrderDetail } from './order-detail.entity.js';
import { OrderStatus } from './order-status.js';
import { Order } from './order.entity.js';
import type {
  OrderDetailForm,
  OrderForm,
  OrderSearchCondition,
} from './order.form.js';

/** 消費税率（%） */
const TAX_RATE_PERCENT = 10;

type DetailValues = Pick<
  OrderDetail,
  'rowNo' | 'productId' | 'unitPrice' | 'quantity' | 'amount'
>;

@Injectable()
export class OrdersService {
  constructor(
    @InjectRepository(Order)
    private readonly orders: Repository<Order>,
    private readonly dataSource: DataSource,
  ) {}

  /** 入力された条件だけを WHERE 句に追加して検索する */
  search(cond: OrderSearchCondition): Promise<Page<Order>> {
    const query = this.orders
      .createQueryBuilder('o')
      .innerJoinAndSelect('o.customer', 'c')
      .orderBy('o.orderDate', 'DESC')
      .addOrderBy('o.orderId', 'DESC');
    if (cond.orderNo) {
      query.andWhere('o.orderNo ILIKE :orderNo', {
        orderNo: `%${escapeLike(cond.orderNo)}%`,
      });
    }
    if (cond.customerId !== undefined) {
      query.andWhere('o.customerId = :customerId', {
        customerId: cond.customerId,
      });
    }
    if (cond.orderDateFrom) {
      query.andWhere('o.orderDate >= :from', { from: cond.orderDateFrom });
    }
    if (cond.orderDateTo) {
      query.andWhere('o.orderDate <= :to', { to: cond.orderDateTo });
    }
    if (cond.status !== undefined) {
      query.andWhere('o.status = :status', { status: cond.status });
    }
    return paginate(query, cond.page);
  }

  /** 受注を顧客・明細（商品）付きで取得する */
  findById(orderId: number): Promise<Order | null> {
    return this.orders.findOne({
      where: { orderId },
      relations: { customer: true, details: { product: true } },
      order: { details: { rowNo: 'ASC' } },
    });
  }

  /** 最近登録された受注 5 件 */
  findRecent(): Promise<Order[]> {
    return this.orders.find({
      relations: { customer: true },
      order: { orderId: 'DESC' },
      take: 5,
    });
  }

  /** トップ画面の集計（キャンセル分は当月実績から除外） */
  async dashboardSummary() {
    const today = new Date();
    const monthStart = formatDate(
      new Date(today.getFullYear(), today.getMonth(), 1),
    );
    const nextMonthStart = formatDate(
      new Date(today.getFullYear(), today.getMonth() + 1, 1),
    );
    const monthly = {
      status: Not(OrderStatus.Cancelled),
      orderDate: And(MoreThanOrEqual(monthStart), LessThan(nextMonthStart)),
    };

    const manager = this.dataSource.manager;
    return {
      monthlyOrderCount: await this.orders.countBy(monthly),
      monthlyTotalAmount: Number(
        (await this.orders.sum('totalAmount', monthly)) ?? 0,
      ),
      unshippedCount: await this.orders.countBy({
        status: OrderStatus.Received,
      }),
      customerCount: await manager.countBy(Customer, { isDeleted: false }),
      productCount: await manager.countBy(Product, { isDeleted: false }),
    };
  }

  /**
   * 受注を登録し、採番された受注 ID を返す。ヘッダと明細を 1 トランザクションで登録し、
   * 途中で例外が発生した場合はすべてロールバックされる。
   */
  async create(form: OrderForm): Promise<number> {
    const details = this.buildDetails(form.details);

    return this.dataSource.transaction(async (manager) => {
      const result = await manager.insert(Order, {
        orderNo: await this.nextOrderNo(manager, form.orderDate),
        orderDate: form.orderDate,
        customerId: form.customerId,
        status: OrderStatus.Received,
        remarks: form.remarks ?? null,
        ...this.amounts(details),
      });
      const orderId = (result.identifiers[0] as { orderId: number }).orderId;

      await manager.insert(
        OrderDetail,
        details.map((detail) => ({ ...detail, orderId })),
      );
      return orderId;
    });
  }

  /** 受注を変更する（明細は全件入れ替え）。変更できるのは「受注」状態のものだけ */
  async update(orderId: number, form: OrderForm): Promise<void> {
    const details = this.buildDetails(form.details);

    await this.dataSource.transaction(async (manager) => {
      await updateWithVersion(
        manager,
        Order,
        { orderId, status: OrderStatus.Received },
        form.version ?? 0,
        {
          orderDate: form.orderDate,
          customerId: form.customerId,
          remarks: form.remarks ?? null,
          ...this.amounts(details),
        },
      );

      await manager.delete(OrderDetail, { orderId });
      await manager.insert(
        OrderDetail,
        details.map((detail) => ({ ...detail, orderId })),
      );
    });
  }

  async ship(orderId: number, version: number): Promise<void> {
    await this.changeStatus(orderId, version, OrderStatus.Shipped);
  }

  async cancel(orderId: number, version: number): Promise<void> {
    await this.changeStatus(orderId, version, OrderStatus.Cancelled);
  }

  private async changeStatus(
    orderId: number,
    version: number,
    status: OrderStatus,
  ): Promise<void> {
    await updateWithVersion(
      this.dataSource.manager,
      Order,
      { orderId, status: OrderStatus.Received },
      version,
      { status },
    );
  }

  /** 受注番号を採番する（ORD-yyyyMMdd-00001）。連番はシーケンス seq_order_no から取る */
  private async nextOrderNo(
    manager: EntityManager,
    orderDate: string,
  ): Promise<string> {
    const [{ seq }] = await manager.query<{ seq: string }[]>(
      `SELECT nextval('seq_order_no') AS seq`,
    );
    const serial = String(Number(seq) % 100000).padStart(5, '0');
    return `ORD-${orderDate.replaceAll('-', '')}-${serial}`;
  }

  /** 入力された明細行（商品が選択された行のみ）から明細を組み立て、金額を計算する */
  private buildDetails(rows: OrderDetailForm[]): DetailValues[] {
    const details = rows
      .filter((row) => row.productId !== undefined)
      .map((row, index) => ({
        rowNo: index + 1,
        productId: row.productId!,
        unitPrice: row.unitPrice,
        quantity: row.quantity,
        amount: row.unitPrice * row.quantity,
      }));

    if (details.length === 0) {
      throw new BusinessException('明細を1行以上入力してください。');
    }
    return details;
  }

  /** 消費税は円未満切り捨て */
  private amounts(details: DetailValues[]) {
    const subTotal = details.reduce((sum, detail) => sum + detail.amount, 0);
    const taxAmount = Math.floor((subTotal * TAX_RATE_PERCENT) / 100);
    return { subTotal, taxAmount, totalAmount: subTotal + taxAmount };
  }
}
