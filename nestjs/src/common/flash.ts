import type { Request, Response } from 'express';

/** リダイレクト先の画面に 1 回だけ表示するメッセージ（セッションに入れて受け渡す） */
export interface Flash {
  message?: string; // 処理結果（緑）
  error?: string; // エラー（赤）
}

declare module 'express-session' {
  interface SessionData {
    flash?: Flash;
  }
}

/** メッセージを付けて別の画面へ移動する（POST 後のリダイレクト） */
export function redirectWithFlash(
  req: Request,
  res: Response,
  url: string,
  flash: Flash,
): void {
  req.session.flash = flash;
  res.redirect(303, url);
}

/** 前の画面から引き継いだメッセージを取り出し、画面（res.locals）に渡す */
export function flashMiddleware(
  req: Request,
  res: Response,
  next: () => void,
): void {
  res.locals.flash = req.session.flash ?? {};
  delete req.session.flash;
  next();
}
