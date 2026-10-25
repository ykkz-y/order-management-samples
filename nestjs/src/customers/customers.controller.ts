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
import { CustomerForm } from './customer.form.js';
import { CustomersService } from './customers.service.js';

/** URL の id。数字でなければ 404 */
const idPipe = new ParseIntPipe({ errorHttpStatusCode: HttpStatus.NOT_FOUND });

@Controller('Customers')
export class CustomersController {
  constructor(private readonly customersService: CustomersService) {}

  @Get()
  @Render('customers/index')
  async index(@Query() query: Record<string, unknown>) {
    const cond = {
      customerCode: queryString(query.customerCode),
      customerName: queryString(query.customerName),
      page: queryInt(query.page) ?? 1,
    };
    return { cond, result: await this.customersService.search(cond) };
  }

  @Get('Create')
  @Render('customers/edit')
  create() {
    return this.editView(undefined, { version: 0 });
  }

  @Post('Create')
  @HttpCode(HttpStatus.OK) // 入力エラーで再表示するときのステータス（POST の既定は 201）
  async store(
    @Body() body: Record<string, unknown>,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    const { form, errors } = await validateForm(CustomerForm, body);
    if (Object.keys(errors).length > 0) {
      return res.render(
        'customers/edit',
        this.editView(undefined, body, errors),
      );
    }

    try {
      await this.customersService.create(form);
    } catch (e) {
      if (e instanceof BusinessException) {
        return res.render(
          'customers/edit',
          this.editView(undefined, body, errors, [e.message]),
        );
      }
      throw e;
    }
    redirectWithFlash(req, res, '/Customers', {
      message: `顧客「${form.customerName}」を登録しました。`,
    });
  }

  @Get('Edit/:id')
  @Render('customers/edit')
  async edit(@Param('id', idPipe) id: number) {
    const customer = await this.customersService.findById(id);
    if (!customer) {
      throw new NotFoundException();
    }
    return this.editView(id, customer);
  }

  @Post('Edit/:id')
  @HttpCode(HttpStatus.OK)
  async update(
    @Param('id', idPipe) id: number,
    @Body() body: Record<string, unknown>,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    const { form, errors } = await validateForm(CustomerForm, body);
    if (Object.keys(errors).length > 0) {
      return res.render('customers/edit', this.editView(id, body, errors));
    }

    try {
      await this.customersService.update(id, form);
    } catch (e) {
      if (e instanceof BusinessException) {
        return res.render(
          'customers/edit',
          this.editView(id, body, errors, [e.message]),
        );
      }
      throw e;
    }
    redirectWithFlash(req, res, '/Customers', {
      message: `顧客「${form.customerName}」を更新しました。`,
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
      await this.customersService.delete(id, Number(version));
    } catch (e) {
      if (e instanceof BusinessException) {
        return redirectWithFlash(req, res, '/Customers', { error: e.message });
      }
      throw e;
    }
    redirectWithFlash(req, res, '/Customers', {
      message: '顧客を削除しました。',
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
