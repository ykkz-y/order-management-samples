import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { DataSource, EntityManager, Not, Repository } from 'typeorm';
import { BusinessException } from '../common/exceptions.js';
import { updateWithVersion } from '../common/optimistic-lock.js';
import { Page, paginate } from '../common/paging.js';
import { escapeLike } from '../common/query.js';
import { Product } from './product.entity.js';
import type { ProductForm, ProductSearchCondition } from './product.form.js';

@Injectable()
export class ProductsService {
  constructor(
    @InjectRepository(Product)
    private readonly products: Repository<Product>,
    private readonly dataSource: DataSource,
  ) {}

  /** 入力された条件だけを WHERE 句に追加して検索する */
  search(cond: ProductSearchCondition): Promise<Page<Product>> {
    const query = this.products
      .createQueryBuilder('p')
      .where('p.isDeleted = false')
      .orderBy('p.productCode');
    if (cond.productCode) {
      query.andWhere('p.productCode ILIKE :code', {
        code: `${escapeLike(cond.productCode)}%`,
      });
    }
    if (cond.productName) {
      query.andWhere('p.productName ILIKE :name', {
        name: `%${escapeLike(cond.productName)}%`,
      });
    }
    if (cond.category) {
      query.andWhere('p.category = :category', { category: cond.category });
    }
    return paginate(query, cond.page);
  }

  /** 削除されていない全商品（選択肢用） */
  findAll(): Promise<Product[]> {
    return this.products.find({
      where: { isDeleted: false },
      order: { productCode: 'ASC' },
    });
  }

  /** 登録されているカテゴリの一覧（検索条件の選択肢用） */
  async categories(): Promise<string[]> {
    const rows = await this.products
      .createQueryBuilder('p')
      .select('DISTINCT p.category', 'category')
      .where('p.isDeleted = false AND p.category IS NOT NULL')
      .orderBy('category')
      .getRawMany<{ category: string }>();
    return rows.map((row) => row.category);
  }

  findById(productId: number): Promise<Product | null> {
    return this.products.findOneBy({ productId, isDeleted: false });
  }

  async create(form: ProductForm): Promise<void> {
    await this.dataSource.transaction(async (manager) => {
      await this.ensureCodeIsUnique(manager, form.productCode, 0);
      await manager.insert(Product, this.values(form));
    });
  }

  async update(productId: number, form: ProductForm): Promise<void> {
    await this.dataSource.transaction(async (manager) => {
      await this.ensureCodeIsUnique(manager, form.productCode, productId);
      await updateWithVersion(
        manager,
        Product,
        { productId, isDeleted: false },
        form.version ?? 0,
        this.values(form),
      );
    });
  }

  /** 論理削除 */
  async delete(productId: number, version: number): Promise<void> {
    await updateWithVersion(
      this.dataSource.manager,
      Product,
      { productId, isDeleted: false },
      version,
      { isDeleted: true },
    );
  }

  private values(form: ProductForm) {
    return {
      productCode: form.productCode,
      productName: form.productName,
      category: form.category ?? null,
      unitPrice: form.unitPrice,
    };
  }

  /** 商品コードが他の商品（削除済みを含む）で使われていないか */
  private async ensureCodeIsUnique(
    manager: EntityManager,
    productCode: string,
    excludeProductId: number,
  ): Promise<void> {
    const duplicated = await manager.existsBy(Product, {
      productCode,
      productId: Not(excludeProductId),
    });
    if (duplicated) {
      throw new BusinessException(
        `商品コード「${productCode}」は既に使用されています。`,
      );
    }
  }
}
