-- A week of staples for a small household. Quantities are multiples of the
-- size StatCan prices, so 0.5 of "per kilogram" is 500 g.

CREATE OR REPLACE TABLE basket_items (product VARCHAR, quantity DOUBLE);
INSERT INTO basket_items VALUES
    ('Milk, 4 litres', 1),
    ('Eggs, 1 dozen', 1),
    ('Block cheese, 500 grams', 1),
    ('Butter, 454 grams', 0.5),
    ('White bread, 675 grams', 2),
    ('Dry or fresh pasta, 500 grams', 1),
    ('White rice, 2 kilograms', 0.5),
    ('Chicken breasts, per kilogram', 1),
    ('Ground beef, per kilogram', 0.5),
    ('Potatoes, 4.54 kilograms', 0.5),
    ('Carrots, 1.36 kilograms', 1),
    ('Onions, 1.36 kilograms', 0.5),
    ('Apples, per kilogram', 1),
    ('Bananas, per kilogram', 1),
    ('Canned tomatoes, 796 millilitres', 1);

-- Newfoundland and Labrador has no 4 L milk price, so it is left out rather
-- than shown with a basket that looks cheaper than it is.
CREATE OR REPLACE VIEW basket_cost AS
SELECT p.geo, p.month, sum(p.price * b.quantity) AS cost, count(*) AS items
FROM prices p
JOIN basket_items b USING (product)
GROUP BY p.geo, p.month
HAVING count(*) = (SELECT count(*) FROM basket_items);
