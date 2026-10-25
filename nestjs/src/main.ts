import { NestFactory } from '@nestjs/core';
import type { NestExpressApplication } from '@nestjs/platform-express';
import type { NextFunction, Request, Response } from 'express';
import session from 'express-session';
import nunjucks from 'nunjucks';
import { join } from 'node:path';
import { AppModule } from './app.module.js';
import { formatDateTime } from './common/dates.js';
import { flashMiddleware } from './common/flash.js';

const root = join(import.meta.dirname, '..');

async function bootstrap() {
  const app = await NestFactory.create<NestExpressApplication>(AppModule);

  // CSS・JavaScript など（public/ 配下をそのまま返す）
  app.useStaticAssets(join(root, 'public'));

  // 画面テンプレート（Nunjucks）
  const env = nunjucks.configure(join(root, 'views'), {
    express: app.getHttpAdapter().getInstance(),
    autoescape: true,
    noCache: true,
  });
  env.addFilter('number', (value: unknown) =>
    Number(value).toLocaleString('ja-JP'),
  );
  env.addFilter('date', (value: string) => value.replaceAll('-', '/'));
  env.addFilter('datetime', (value: Date) => formatDateTime(value));
  app.setViewEngine('njk');

  app.use(
    session({
      secret: 'order-management-sample',
      resave: false,
      saveUninitialized: false,
    }),
  );
  app.use(rejectCrossSitePost);
  app.use(flashMiddleware);

  await app.listen(process.env.PORT ?? 3000);
}

/**
 * CSRF 対策：ブラウザが付ける Sec-Fetch-Site / Origin ヘッダを見て、他サイトからの POST を拒否する
 * （NestJS には標準の CSRF 対策が無いため、Go 版の http.CrossOriginProtection と同じ考え方で実装）
 */
function rejectCrossSitePost(req: Request, res: Response, next: NextFunction) {
  if (req.method === 'POST') {
    const site = req.get('sec-fetch-site');
    const origin = req.get('origin');
    const crossSite = site
      ? site !== 'same-origin' && site !== 'none'
      : origin !== undefined && new URL(origin).host !== req.get('host');
    if (crossSite) {
      res.status(403).send('Forbidden');
      return;
    }
  }
  next();
}

await bootstrap();
