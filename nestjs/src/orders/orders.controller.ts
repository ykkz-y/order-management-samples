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
import { formatDate } from '../common/dates.js';
import { BusinessException } from '../common/exceptions.js';
import { redirectWithFlash } from '../common/flash.js';
import { queryDate, queryInt, queryString } from '../common/query.js';
import { validateForm } from '../common/validation.js';
import { CustomersService } from '../customers/customers.service.js';
import { ProductsService } from '../products/products.service.js';
import { isOrderStatus, ORDER_STATUSES } from './order-status.js';
import type { Order } from './order.entity.js';
import { OrderForm } from './order.form.js';
import { OrdersService } from './orders.service.js';

/** URL の id。数字でなければ 404 */
const idPipe = new ParseIntPipe({ errorHttpStatusCode: HttpStatus.NOT_FOUND });

/** 画面に表示する入力内容（送信された値、または登録済みの値） */
interface OrderFormView {
  version: unknown;
  orderDate: unknown;
  customerId: unknown;
  remarks: unknown;
  details: { productId?: unknown; unitPrice?: unknown; quantity?: unknown }[];
}

@Controller('Orders')
export class OrdersController {
  constructor(
    private readonly ordersService: OrdersService,
    private readonly customersService: CustomersService,
    private readonly productsService: ProductsService,
  ) {}

  @Get()
  @Render('orders/index')
  async index(@Query() query: Record<string, unknown>) {
    const status = queryInt(query.status);
    const cond = {
      orderNo: queryString(query.orderNo),
      customerId: queryInt(query.customerId),
      orderDateFrom: queryDate(query.orderDateFrom),
      orderDateTo: queryDate(query.orderDateTo),
      status:
        status !== undefined && isOrderStatus(status) ? status : undefined,
      page: queryInt(query.page) ?? 1,
    };
    return {
      cond,
      customers: await this.customersService.findAll(),
      statuses: ORDER_STATUSES,
      result: await this.ordersService.search(cond),
    };
  }

  @Get('Details/:id')
  @Render('orders/details')
  async details(@Param('id', idPipe) id: number) {
    return { order: await this.findOrder(id) };
  }

  @Get('Create')
  @Render('orders/edit')
  create() {
    return this.editView(null, {
      version: 0,
      orderDate: formatDate(new Date()),
      customerId: '',
      remarks: '',
      details: [],
    });
  }

  @Post('Create')
  @HttpCode(HttpStatus.OK) // 入力エラーで再表示するときのステータス（POST の既定は 201）
  async store(
    @Body() body: Record<string, unknown>,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    const { form, messages } = await validateForm(OrderForm, body);
    if (messages.length > 0) {
      return res.render(
        'orders/edit',
        await this.editView(null, this.posted(body), messages),
      );
    }

    let orderId: number;
    try {
      orderId = await this.ordersService.create(form);
    } catch (e) {
      if (e instanceof BusinessException) {
        return res.render(
          'orders/edit',
          await this.editView(null, this.posted(body), [e.message]),
        );
      }
      throw e;
    }
    redirectWithFlash(req, res, `/Orders/Details/${orderId}`, {
      message: '受注を登録しました。',
    });
  }

  @Get('Edit/:id')
  async edit(
    @Param('id', idPipe) id: number,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    const order = await this.findOrder(id);
    if (!order.canEdit) {
      return redirectWithFlash(req, res, `/Orders/Details/${id}`, {
        error: `${order.statusLabel}の受注は変更できません。`,
      });
    }

    res.render(
      'orders/edit',
      await this.editView(order, {
        version: order.version,
        orderDate: order.orderDate,
        customerId: order.customerId,
        remarks: order.remarks,
        details: order.details.map(({ productId, unitPrice, quantity }) => ({
          productId,
          unitPrice,
          quantity,
        })),
      }),
    );
  }

  @Post('Edit/:id')
  @HttpCode(HttpStatus.OK)
  async update(
    @Param('id', idPipe) id: number,
    @Body() body: Record<string, unknown>,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    const order = await this.findOrder(id);
    const { form, messages } = await validateForm(OrderForm, body);
    if (messages.length > 0) {
      return res.render(
        'orders/edit',
        await this.editView(order, this.posted(body), messages),
      );
    }

    try {
      await this.ordersService.update(id, form);
    } catch (e) {
      if (e instanceof BusinessException) {
        return res.render(
          'orders/edit',
          await this.editView(order, this.posted(body), [e.message]),
        );
      }
      throw e;
    }
    redirectWithFlash(req, res, `/Orders/Details/${id}`, {
      message: '受注を更新しました。',
    });
  }

  @Post('Ship/:id')
  async ship(
    @Param('id', idPipe) id: number,
    @Body('version') version: string,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    await this.changeStatus(
      () => this.ordersService.ship(id, Number(version)),
      '出荷済にしました。',
      id,
      req,
      res,
    );
  }

  @Post('Cancel/:id')
  async cancel(
    @Param('id', idPipe) id: number,
    @Body('version') version: string,
    @Req() req: Request,
    @Res() res: Response,
  ) {
    await this.changeStatus(
      () => this.ordersService.cancel(id, Number(version)),
      '受注をキャンセルしました。',
      id,
      req,
      res,
    );
  }

  private async changeStatus(
    change: () => Promise<void>,
    message: string,
    id: number,
    req: Request,
    res: Response,
  ) {
    try {
      await change();
    } catch (e) {
      if (e instanceof BusinessException) {
        return redirectWithFlash(req, res, `/Orders/Details/${id}`, {
          error: e.message,
        });
      }
      throw e;
    }
    redirectWithFlash(req, res, `/Orders/Details/${id}`, { message });
  }

  private async findOrder(id: number): Promise<Order> {
    const order = await this.ordersService.findById(id);
    if (!order) {
      throw new NotFoundException();
    }
    return order;
  }

  /** 送信された値をそのまま画面に再表示する */
  private posted(body: Record<string, unknown>): OrderFormView {
    return {
      version: body.version,
      orderDate: body.orderDate,
      customerId: body.customerId,
      remarks: body.remarks,
      details: Array.isArray(body.details)
        ? (body.details as OrderFormView['details'])
        : [],
    };
  }

  /** 受注の登録（order が null）と変更で共通の入力画面に渡す値 */
  private async editView(
    order: Order | null,
    form: OrderFormView,
    messages: string[] = [],
  ) {
    if (form.details.length === 0) {
      form.details = [{ productId: '', unitPrice: 0, quantity: 1 }];
    }
    return {
      isNew: order === null,
      order,
      form,
      messages,
      customers: await this.customersService.findAll(),
      products: await this.productsService.findAll(),
    };
  }
}
