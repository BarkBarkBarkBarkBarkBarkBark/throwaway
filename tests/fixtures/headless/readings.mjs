export function readings() {
  let record = { revision: 0, value: null };
  return {
    read: () => ({ ...record }),
    write(value, expectedRevision) {
      if (record.revision !== expectedRevision) throw new Error('stale revision');
      record = { revision: expectedRevision + 1, value };
    },
  };
}
