import type {
  EntityManager,
  EntityTarget,
  FindOptionsWhere,
  ObjectLiteral,
} from 'typeorm';
import type { QueryDeepPartialEntity } from 'typeorm/query-builder/QueryPartialEntity.js';
import { ConcurrencyException } from './exceptions.js';

/**
 * version が一致する行だけを更新し、version を 1 進める（楽観的排他制御）。
 * 更新件数が 0 なら他の利用者が先に更新しているので ConcurrencyException にする。
 */
export async function updateWithVersion<T extends ObjectLiteral>(
  manager: EntityManager,
  entity: EntityTarget<T>,
  where: FindOptionsWhere<T>,
  version: number,
  values: QueryDeepPartialEntity<T>,
): Promise<void> {
  const result = await manager.update(
    entity,
    { ...where, version } as FindOptionsWhere<T>,
    { ...values, version: () => 'version + 1' },
  );
  if (!result.affected) {
    throw new ConcurrencyException();
  }
}
