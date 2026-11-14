-- Sample data. Run after schema.sql (which empties every table), so the
-- SERIAL ids start at 1 and follow insertion order. Loans refer to items
-- and members by those ids.
-- Inserted in foreign-key order: categories -> members -> items -> loans.

INSERT INTO categories (name) VALUES
  ('Books'),          -- 1
  ('Board Games'),    -- 2
  ('Video Games'),    -- 3
  ('Outdoor Gear'),   -- 4
  ('Electronics');    -- 5

-- Emails use example.com, a domain reserved for examples (no real inboxes).
INSERT INTO members (name, email, join_date) VALUES
  ('Avery Chen',     'avery.chen@example.com',     '2026-08-17'),  -- 1
  ('Jordan Patel',   'jordan.patel@example.com',   '2026-08-17'),  -- 2
  ('Maya Rodriguez', 'maya.rodriguez@example.com', '2026-08-17'),  -- 3
  ('Ethan Kim',      'ethan.kim@example.com',      '2026-08-18'),  -- 4
  ('Sofia Nguyen',   'sofia.nguyen@example.com',   '2026-08-18'),  -- 5
  ('Noah Williams',  'noah.williams@example.com',  '2026-08-18'),  -- 6
  ('Priya Shah',     'priya.shah@example.com',     '2026-08-19'),  -- 7
  ('Lucas Martin',   'lucas.martin@example.com',   '2026-08-19'),  -- 8
  ('Hannah Lee',     'hannah.lee@example.com',     '2026-08-20'),  -- 9
  ('Diego Alvarez',  'diego.alvarez@example.com',  '2026-08-20');  -- 10

-- (title, category_id, total_copies)
INSERT INTO items (title, category_id, total_copies) VALUES
  ('Dune',                        1, 2),  -- 1
  ('Project Hail Mary',           1, 1),  -- 2
  ('The Pragmatic Programmer',    1, 2),  -- 3
  ('Clean Code',                  1, 1),  -- 4
  ('Database System Concepts',    1, 3),  -- 5
  ('Catan',                       2, 2),  -- 6
  ('Ticket to Ride',              2, 1),  -- 7
  ('Codenames',                   2, 3),  -- 8
  ('Pandemic',                    2, 1),  -- 9
  ('Wingspan',                    2, 2),  -- 10
  ('Mario Kart 8 Deluxe',         3, 2),  -- 11
  ('Stardew Valley',              3, 1),  -- 12
  ('Super Smash Bros. Ultimate',  3, 1),  -- 13
  ('Overcooked 2',                3, 2),  -- 14
  ('Celeste',                     3, 1),  -- 15
  ('2-Person Tent',               4, 2),  -- 16
  ('Sleeping Bag',                4, 3),  -- 17
  ('Camping Stove',               4, 1),  -- 18
  ('Hiking Backpack (50L)',       4, 2),  -- 19
  ('Hammock',                     4, 2),  -- 20
  ('Projector',                   5, 1),  -- 21
  ('Bluetooth Speaker',           5, 2),  -- 22
  ('Raspberry Pi 5 Kit',          5, 3),  -- 23
  ('TI-84 Graphing Calculator',   5, 3),  -- 24
  ('Portable Power Bank',         5, 2);  -- 25

-- 60 loans, 14-day loan period (due_date = checkout_date + 14).
-- return_date NULL = still out. "overdue" = still out and due before 2026-11-10.
-- No still-out loan is due Nov 10-12, so the overdue count doesn't change
-- between a practice run and the recording.
-- No item ever has more loans out at once than its total_copies.
-- (item_id, member_id, checkout_date, due_date, return_date)
INSERT INTO loans (item_id, member_id, checkout_date, due_date, return_date) VALUES
  -- August
  ( 1,  1, '2026-08-20', '2026-09-03', '2026-08-30'),
  ( 6,  2, '2026-08-21', '2026-09-04', '2026-08-25'),
  (11,  3, '2026-08-21', '2026-09-04', '2026-09-02'),
  (16,  4, '2026-08-22', '2026-09-05', '2026-08-26'),
  (21,  5, '2026-08-24', '2026-09-07', '2026-08-27'),
  ( 8,  6, '2026-08-25', '2026-09-08', '2026-09-01'),
  ( 3,  7, '2026-08-27', '2026-09-10', '2026-09-12'),  -- returned late
  (12,  8, '2026-08-28', '2026-09-11', '2026-09-05'),
  (17,  9, '2026-08-29', '2026-09-12', '2026-09-02'),
  -- September
  ( 5, 10, '2026-09-01', '2026-09-15', '2026-09-14'),
  ( 7,  1, '2026-09-02', '2026-09-16', '2026-09-08'),
  (13,  2, '2026-09-03', '2026-09-17', '2026-09-10'),
  (22,  3, '2026-09-04', '2026-09-18', '2026-09-11'),
  ( 2,  4, '2026-09-05', '2026-09-19', '2026-09-21'),  -- returned late
  ( 9,  5, '2026-09-07', '2026-09-21', '2026-09-13'),
  (18,  6, '2026-09-08', '2026-09-22', '2026-09-15'),
  (24,  7, '2026-09-09', '2026-09-23', NULL),          -- overdue
  (14,  8, '2026-09-10', '2026-09-24', '2026-09-20'),
  ( 6,  9, '2026-09-12', '2026-09-26', '2026-09-19'),
  ( 4, 10, '2026-09-14', '2026-09-28', '2026-09-27'),
  (19,  1, '2026-09-15', '2026-09-29', '2026-09-22'),
  (10,  2, '2026-09-17', '2026-10-01', '2026-09-30'),
  (23,  3, '2026-09-19', '2026-10-03', NULL),          -- overdue
  (15,  4, '2026-09-21', '2026-10-05', '2026-09-29'),
  ( 1,  5, '2026-09-23', '2026-10-07', '2026-10-02'),
  (20,  6, '2026-09-25', '2026-10-09', '2026-10-01'),
  ( 8,  7, '2026-09-28', '2026-10-12', '2026-10-04'),
  -- October
  ( 6,  8, '2026-10-01', '2026-10-15', '2026-10-08'),
  (11,  9, '2026-10-02', '2026-10-16', '2026-10-14'),
  (21, 10, '2026-10-03', '2026-10-17', '2026-10-06'),
  ( 9,  1, '2026-10-05', '2026-10-19', '2026-10-23'),  -- returned late
  ( 3,  2, '2026-10-06', '2026-10-20', NULL),          -- overdue
  (17,  3, '2026-10-08', '2026-10-22', '2026-10-13'),
  ( 7,  4, '2026-10-09', '2026-10-23', '2026-10-20'),
  (12,  5, '2026-10-10', '2026-10-24', NULL),          -- overdue
  (25,  6, '2026-10-12', '2026-10-26', '2026-10-19'),
  ( 5,  7, '2026-10-13', '2026-10-27', '2026-10-26'),
  (10,  8, '2026-10-14', '2026-10-28', NULL),          -- overdue
  (16,  9, '2026-10-16', '2026-10-30', '2026-10-19'),
  (13, 10, '2026-10-17', '2026-10-31', '2026-10-29'),
  ( 8,  1, '2026-10-19', '2026-11-02', '2026-10-27'),
  (22,  2, '2026-10-20', '2026-11-03', '2026-11-01'),
  ( 1,  3, '2026-10-21', '2026-11-04', NULL),          -- overdue
  (18,  4, '2026-10-22', '2026-11-05', '2026-10-27'),
  ( 6,  5, '2026-10-23', '2026-11-06', '2026-11-04'),
  (14,  6, '2026-10-24', '2026-11-07', NULL),          -- overdue
  (24,  7, '2026-10-25', '2026-11-08', '2026-11-03'),
  (19,  8, '2026-10-26', '2026-11-09', NULL),          -- overdue
  -- Still out, not yet due (due Nov 13 or later)
  ( 7,  9, '2026-10-30', '2026-11-13', NULL),
  ( 2, 10, '2026-10-31', '2026-11-14', NULL),
  (11,  1, '2026-11-01', '2026-11-15', NULL),
  ( 8,  2, '2026-11-02', '2026-11-16', NULL),
  (21,  3, '2026-11-03', '2026-11-17', NULL),
  (17,  4, '2026-11-03', '2026-11-17', NULL),
  ( 9,  6, '2026-11-04', '2026-11-18', NULL),
  (23,  5, '2026-11-05', '2026-11-19', NULL),
  (15,  7, '2026-11-06', '2026-11-20', NULL),
  (20,  8, '2026-11-07', '2026-11-21', NULL),
  ( 6, 10, '2026-11-08', '2026-11-22', NULL),
  ( 4,  9, '2026-11-09', '2026-11-23', NULL);
