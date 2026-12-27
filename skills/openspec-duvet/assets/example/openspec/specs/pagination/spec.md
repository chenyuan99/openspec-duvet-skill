# Pagination Specification

## Purpose

Give readers a predictable page count for a collection of items.

## Requirements

### Requirement: Page count

For a positive page size, the paginator MUST count each partial page as one full page.

#### Scenario: One item spills onto the next page

- **WHEN** 11 items are grouped into pages of 5
- **THEN** the page count is 3

#### Scenario: Exact fit

- **WHEN** 10 items are grouped into pages of 5
- **THEN** the page count is 2
