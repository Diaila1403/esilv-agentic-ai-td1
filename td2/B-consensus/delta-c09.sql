-- TD 2, Step 2 (Pair B): delta query for case C09.
-- For every order line, evaluate the reference WHERE clause and the WHERE clause of
-- each faulty query (copied from queries-c09.sql, same tables, same order lines).
-- One row per (faulty query, customer) where the two disagree or the reference counts:
--   missed_cents = counted by the reference, not by the faulty query
--   added_cents  = counted by the faulty query, not by the reference
-- Check: reference - SUM(missed_cents) + SUM(added_cents) = the faulty value.
-- Run read-only on data/boutique.sqlite: py td2/B-consensus/c09_evidence.py
WITH lines AS (
  SELECT c.customer_id, c.birth_date, o.quantity_product * p.price AS cents,
         -- reference (td1/reference-td1.csv)
         (c.birth_date <= date('2026-09-26', '-25 years')
          AND c.birth_date > date('2026-09-26', '-26 years')) AS in_reference,
         -- openrouter:cohere/north-mini-code:free
         ((CAST(SUBSTR(c.birth_date, 1, 4) AS INTEGER) -
           CASE WHEN SUBSTR(c.birth_date, 6, 2) > '09' THEN 1
                WHEN SUBSTR(c.birth_date, 6, 2) = '09' AND SUBSTR(c.birth_date, 9, 2) > '26' THEN 1
                ELSE 0 END) = 25) AS in_cohere,
         -- groq:qwen/qwen3.8-27b
         ((strftime('%Y', o.date) - strftime('%Y', c.birth_date)) = 25
          AND strftime('%m-%d', o.date) >= strftime('%m-%d', c.birth_date)
          AND strftime('%m-%d', o.date) < strftime('%m-%d', date(c.birth_date, '+26 years'))) AS in_qwen,
         -- openrouter:dots-studio/dots-3-note-preview:free
         (c.birth_date IS NOT NULL
          AND strftime('%Y-%m-%d', '2026-09-26') = strftime('%Y-%m-%d', c.birth_date, '+' || (25) || ' years')) AS in_dots
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  JOIN product p ON o.product_id = p.product_id
)
SELECT 'north-mini-code' AS faulty_query, customer_id, birth_date,
       SUM(CASE WHEN in_reference AND NOT in_cohere THEN cents ELSE 0 END) AS missed_cents,
       SUM(CASE WHEN in_cohere AND NOT in_reference THEN cents ELSE 0 END) AS added_cents
FROM lines WHERE in_reference OR in_cohere GROUP BY customer_id
UNION ALL
SELECT 'qwen3.8-27b', customer_id, birth_date,
       SUM(CASE WHEN in_reference AND NOT in_qwen THEN cents ELSE 0 END),
       SUM(CASE WHEN in_qwen AND NOT in_reference THEN cents ELSE 0 END)
FROM lines WHERE in_reference OR in_qwen GROUP BY customer_id
UNION ALL
SELECT 'dots-3-note-preview', customer_id, birth_date,
       SUM(CASE WHEN in_reference AND NOT in_dots THEN cents ELSE 0 END),
       SUM(CASE WHEN in_dots AND NOT in_reference THEN cents ELSE 0 END)
FROM lines WHERE in_reference OR in_dots GROUP BY customer_id
ORDER BY faulty_query, customer_id;
