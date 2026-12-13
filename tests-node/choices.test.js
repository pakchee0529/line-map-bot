'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const { buildFlexMessage } = require('../line_flex_builder');
const bubble = (extra) => buildFlexMessage({ cards: [{
  status: 'unresolved', title: '候補', suggestionText: '見本1', ...extra,
}] }).contents;

test('warning appears before notes, preserving 3 distinct entries', () => {
  const body = bubble({ notes: ['注意点', '補足', '別紙', '欄外'], warnings: [null, ' ', '注意点'] }).body.contents;
  assert.deepEqual(body.slice(-3).map((x) => x.text), ['注意　注意点', '補足', '別紙']);
});
test('three exact messages, no truncation or duplicates', () => {
  const names = ['見本1', '見本2', '見本3'];
  const result = bubble({ candidates: ['見本1', 'あ'.repeat(21), 'A\nB', '見本2', '見本3', '見本4'] });
  assert.deepEqual(result.footer.contents.map((b) => b.action), names.map((text) => ({ type: 'message', label: text, text })));
});
test('keep single candidates visible and links clickable', () => {
  assert.ok(bubble({}).body.contents.some((i) => i.text === '候補　見本1'));
  assert.equal(bubble({ secondaryUrl: 'https://example.org/map', candidates: ['見本2'] }).footer.contents[0].action.type, 'uri');
  assert.equal(bubble({ suggestionText: 'あ'.repeat(301) }).footer, undefined);
});
