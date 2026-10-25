import { Controller, Get, Render } from '@nestjs/common';
import { OrderStatus } from './orders/order-status.js';
import { OrdersService } from './orders/orders.service.js';

@Controller()
export class HomeController {
  constructor(private readonly ordersService: OrdersService) {}

  @Get()
  @Render('home/index')
  async index() {
    return {
      summary: await this.ordersService.dashboardSummary(),
      recentOrders: await this.ordersService.findRecent(),
      statusReceived: OrderStatus.Received,
    };
  }
}
