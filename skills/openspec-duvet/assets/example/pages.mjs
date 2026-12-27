//= openspec/specs/pagination/spec.md#requirement-page-count
//# For a positive page size, the paginator MUST count each partial page as one full page.
export function pageCount(items, pageSize) {
  return Math.ceil(items / pageSize);
}
