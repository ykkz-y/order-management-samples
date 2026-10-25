import { plainToInstance, Transform } from 'class-transformer';
import { validate, type ValidationError } from 'class-validator';

/** 項目名 → エラーメッセージ（項目ごとに 1 件） */
export type FieldErrors = Record<string, string>;

export const INVALID_FORMAT = '入力値の形式が正しくありません。';

/** 前後の空白を除き、空文字は未入力（undefined）にする */
export const Trim = () =>
  Transform(({ value }: { value: unknown }) => {
    const text = typeof value === 'string' ? value.trim() : value;
    return text === '' ? undefined : text;
  });

/** 整数に変換する。未入力は undefined、整数でない値は NaN（@IsInt でエラーになる） */
export const ToInteger = () =>
  Transform(({ value }: { value: unknown }) => {
    const text = typeof value === 'string' ? value.trim() : '';
    if (text === '') {
      return undefined;
    }
    return /^[+-]?\d+$/.test(text) ? Number(text) : NaN;
  });

/**
 * 画面から送信された値をフォームクラスに変換して入力チェックする。
 * messages はエラーメッセージを画面の項目順（フォームクラスのプロパティ順、明細は行番号順）に並べたもの。
 */
export async function validateForm<T extends object>(
  formClass: new () => T,
  body: unknown,
): Promise<{ form: T; errors: FieldErrors; messages: string[] }> {
  const form = plainToInstance(formClass, body ?? {});
  const errors: FieldErrors = {};
  const messages: string[] = [];
  collect(await validate(form), '', errors, messages);
  return { form, errors, messages };
}

function collect(
  validationErrors: ValidationError[],
  prefix: string,
  errors: FieldErrors,
  messages: string[],
) {
  for (const error of validationErrors) {
    const path = prefix + error.property;
    if (error.constraints) {
      // class-validator はデコレータをソースの下から順に評価するので、
      // 最後の要素が「ソース上でいちばん上に書いたチェック」のメッセージになる
      const message = Object.values(error.constraints).at(-1)!;
      errors[path] = message;
      messages.push(message);
    }
    collect(error.children ?? [], `${path}.`, errors, messages);
  }
}
