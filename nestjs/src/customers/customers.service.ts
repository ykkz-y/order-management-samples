import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { DataSource, EntityManager, Not, Repository } from 'typeorm';
import { BusinessException } from '../common/exceptions.js';
import { updateWithVersion } from '../common/optimistic-lock.js';
import { Page, paginate } from '../common/paging.js';
import { escapeLike } from '../common/query.js';
import { Customer } from './customer.entity.js';
import type { CustomerForm, CustomerSearchCondition } from './customer.form.js';

@Injectable()
export class CustomersService {
  constructor(
    @InjectRepository(Customer)
    private readonly customers: Repository<Customer>,
    private readonly dataSource: DataSource,
  ) {}

  /** 入力された条件だけを WHERE 句に追加して検索する */
  search(cond: CustomerSearchCondition): Promise<Page<Customer>> {
    const query = this.customers
      .createQueryBuilder('c')
      .where('c.isDeleted = false')
      .orderBy('c.customerCode');
    if (cond.customerCode) {
      query.andWhere('c.customerCode ILIKE :code', {
        code: `${escapeLike(cond.customerCode)}%`,
      });
    }
    if (cond.customerName) {
      query.andWhere(
        '(c.customerName ILIKE :name OR c.customerKana ILIKE :name)',
        {
          name: `%${escapeLike(cond.customerName)}%`,
        },
      );
    }
    return paginate(query, cond.page);
  }

  /** 削除されていない全顧客（選択肢用） */
  findAll(): Promise<Customer[]> {
    return this.customers.find({
      where: { isDeleted: false },
      order: { customerCode: 'ASC' },
    });
  }

  findById(customerId: number): Promise<Customer | null> {
    return this.customers.findOneBy({ customerId, isDeleted: false });
  }

  async create(form: CustomerForm): Promise<void> {
    await this.dataSource.transaction(async (manager) => {
      await this.ensureCodeIsUnique(manager, form.customerCode, 0);
      await manager.insert(Customer, this.values(form));
    });
  }

  async update(customerId: number, form: CustomerForm): Promise<void> {
    await this.dataSource.transaction(async (manager) => {
      await this.ensureCodeIsUnique(manager, form.customerCode, customerId);
      await updateWithVersion(
        manager,
        Customer,
        { customerId, isDeleted: false },
        form.version ?? 0,
        this.values(form),
      );
    });
  }

  /** 論理削除 */
  async delete(customerId: number, version: number): Promise<void> {
    await updateWithVersion(
      this.dataSource.manager,
      Customer,
      { customerId, isDeleted: false },
      version,
      { isDeleted: true },
    );
  }

  private values(form: CustomerForm) {
    return {
      customerCode: form.customerCode,
      customerName: form.customerName,
      customerKana: form.customerKana ?? null,
      postalCode: form.postalCode ?? null,
      address: form.address ?? null,
      tel: form.tel ?? null,
      email: form.email ?? null,
    };
  }

  /** 顧客コードが他の顧客（削除済みを含む）で使われていないか */
  private async ensureCodeIsUnique(
    manager: EntityManager,
    customerCode: string,
    excludeCustomerId: number,
  ): Promise<void> {
    const duplicated = await manager.existsBy(Customer, {
      customerCode,
      customerId: Not(excludeCustomerId),
    });
    if (duplicated) {
      throw new BusinessException(
        `顧客コード「${customerCode}」は既に使用されています。`,
      );
    }
  }
}
