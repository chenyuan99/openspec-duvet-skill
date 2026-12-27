import assert from 'node:assert/strict';
import test from 'node:test';
import { pageCount } from './pages.mjs';

//= openspec/specs/pagination/spec.md#requirement-page-count
//# For a positive page size, the paginator MUST count each partial page as one full page.
test('one item spills onto the next page', () => {
  assert.equal(pageCount(11, 5), 3);
});

test('an exact fit adds no extra page', () => {
  assert.equal(pageCount(10, 5), 2);
});
