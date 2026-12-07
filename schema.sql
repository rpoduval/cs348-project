-- Re-runnable during development: drops and recreates everything.
DROP TABLE IF EXISTS loans, items, members, categories;

CREATE TABLE categories (
  category_id SERIAL PRIMARY KEY,
  name        VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE members (
  member_id SERIAL PRIMARY KEY,
  name      VARCHAR(100) NOT NULL,
  email     VARCHAR(100) NOT NULL UNIQUE,
  join_date DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE items (
  item_id      SERIAL PRIMARY KEY,
  title        VARCHAR(200) NOT NULL,
  category_id  INT NOT NULL REFERENCES categories(category_id),
  total_copies INT NOT NULL CHECK (total_copies > 0)
);

CREATE TABLE loans (
  loan_id       SERIAL PRIMARY KEY,
  item_id       INT  NOT NULL REFERENCES items(item_id),
  member_id     INT  NOT NULL REFERENCES members(member_id),
  checkout_date DATE NOT NULL,
  due_date      DATE NOT NULL,
  return_date   DATE,                      -- NULL = still checked out
  CHECK (due_date >= checkout_date),
  CHECK (return_date IS NULL OR return_date >= checkout_date)
);

-- Indexes. Postgres already indexes primary keys and UNIQUE columns
-- (categories.name covers the category dropdown), but not foreign keys.

-- Report: start/end date filter. Loans list: ORDER BY checkout_date.
CREATE INDEX idx_loans_checkout_date ON loans(checkout_date);
-- New loan: counting copies still out of an item. Report: loans of each item.
CREATE INDEX idx_loans_item_id       ON loans(item_id);
-- Report: member filter.
CREATE INDEX idx_loans_member_id     ON loans(member_id);
-- Report: category filter (finds the items in that category).
CREATE INDEX idx_items_category_id   ON items(category_id);
-- Member dropdowns (loan form, report): ORDER BY name.
CREATE INDEX idx_members_name        ON members(name);
-- Item dropdown (loan form): ORDER BY title.
CREATE INDEX idx_items_title         ON items(title);
