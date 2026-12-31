import assert from 'node:assert/strict';
import test from 'node:test';

import { readings } from './readings.mjs';

test('headless resource owns writes and rejects a stale write', () => {
  const resource = readings();
  const view = resource.read();
  resource.write(0, view.revision);
  assert.throws(() => resource.write(42, view.revision), /stale revision/);
  resource.read().value = 12;
  assert.deepEqual(resource.read(), { revision: 1, value: 0 });
});
