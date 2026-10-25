import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { CustomersModule } from './customers/customers.module.js';
import { HomeController } from './home.controller.js';
import { OrdersModule } from './orders/orders.module.js';
import { ProductsModule } from './products/products.module.js';

@Module({
  imports: [
    TypeOrmModule.forRoot({
      type: 'postgres',
      host: process.env.DB_HOST ?? 'localhost',
      port: Number(process.env.DB_PORT ?? 5432),
      username: process.env.DB_USER ?? 'orderapp',
      password: process.env.DB_PASSWORD ?? 'orderapp',
      database: process.env.DB_NAME ?? 'order_management',
      // テーブルはスキーマ nestjs にある（データベースは他の版と共用）
      extra: { options: '-c search_path=nestjs' },
      // 各モジュールの TypeOrmModule.forFeature に書いたエンティティを使う
      autoLoadEntities: true,
      // 実行した SQL をログに出す（動作確認用）
      logging: ['query', 'error'],
    }),
    CustomersModule,
    ProductsModule,
    OrdersModule,
  ],
  controllers: [HomeController],
})
export class AppModule {}
