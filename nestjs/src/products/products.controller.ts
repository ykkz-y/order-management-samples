import {
  Body,
  Controller,
  Get,
  HttpCode,
  HttpStatus,
  NotFoundException,
  Param,
  ParseIntPipe,
  Post,
  Query,
  Render,
  Req,
  Res,
} from '@nestjs/common';
import type { Request, Response } from 'express';
import { BusinessException } from '../common/exceptions.js';
import { redirectWithFlash } from '../common/flash.js';
import { queryInt, queryString } from '../common/query.js';
import { validateForm, type FieldErrors } from '../common/validation.js';
import { ProductForm } from './product.form.js';
import { ProductsService } from './products.service.js';

/** URL の id。数字でなければ 404 */
const idPipe = new ParseIntPipe({ errorHttpStatusCode: HttpStatus.NOT_FOUND });

@Controller('Products')
export class ProductsController {
  constructor(private readonly productsService: ProductsService) {}

  @Get()
  @Render('products/index')
  async index(@Query() query: Record<string, unknown>) {
    const cond = {
      productCode: queryString(query.productCode),
      productName: queryString(query.productName),
      category: queryString(query.category),
      page: queryInt(query.page) ?? 1,
    };
    return {
      cond,
      categories: await this.productsService.categories(),
      result: await this.productsService.search(cond),
    };
  }

  @Get('Create')
  @Render('products/edit')
  create() {
    return this.editView(undefined, { version: 0, unitPrice: 0 });
  }

  @Post('Create')
  @HttpCode(HttpStatus.OK) // 入力エラーで再表示するときのステータス（POST の既定は 201）
  async store(
    @Body() body: Record<string, unknown>,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    const { form, errors } = await validateForm(ProductForm, body);
    if (Object.keys(errors).length > 0) {
      return res.render(
        'products/edit',
        this.editView(undefined, body, errors),
      );
    }

    try {
      await this.productsService.create(form);
    } catch (e) {
      if (e instanceof BusinessException) {
        return res.render(
          'products/edit',
          this.editView(undefined, body, errors, [e.message]),
        );
      }
      throw e;
    }
    redirectWithFlash(req, res, '/Products', {
      message: `商品「${form.productName}」を登録しました。`,
    });
  }

  @Get('Edit/:id')
  @Render('products/edit')
  async edit(@Param('id', idPipe) id: number) {
    const product = await this.productsService.findById(id);
    if (!product) {
      throw new NotFoundException();
    }
    return this.editView(id, product);
  }

  @Post('Edit/:id')
  @HttpCode(HttpStatus.OK)
  async update(
    @Param('id', idPipe) id: number,
    @Body() body: Record<string, unknown>,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    const { form, errors } = await validateForm(ProductForm, body);
    if (Object.keys(errors).length > 0) {
      return res.render('products/edit', this.editView(id, body, errors));
    }

    try {
      await this.productsService.update(id, form);
    } catch (e) {
      if (e instanceof BusinessException) {
        return res.render(
          'products/edit',
          this.editView(id, body, errors, [e.message]),
        );
      }
      throw e;
    }
    redirectWithFlash(req, res, '/Products', {
      message: `商品「${form.productName}」を更新しました。`,
    });
  }

  @Post('Delete/:id')
  async destroy(
    @Param('id', idPipe) id: number,
    @Body('version') version: string,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    try {
      await this.productsService.delete(id, Number(version));
    } catch (e) {
      if (e instanceof BusinessException) {
        return redirectWithFlash(req, res, '/Products', { error: e.message });
      }
      throw e;
    }
    redirectWithFlash(req, res, '/Products', {
      message: '商品を削除しました。',
    });
  }

  /**
   * 登録（id が undefined）・編集画面に渡す値。
   * form は入力エラーのときは送信された値、それ以外は登録済みの値。
   */
  private editView(
    id: number | undefined,
    form: object,
    errors: FieldErrors = {},
    businessErrors: string[] = [],
  ) {
    return { isNew: id === undefined, id, form, errors, businessErrors };
  }
}
