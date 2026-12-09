-- 2-C1 第三部分（卷 A）的正確版
SELECT category, SUM(amount) FROM entries WHERE date LIKE '2026-12%' AND amount IS NOT NULL GROUP BY category;
