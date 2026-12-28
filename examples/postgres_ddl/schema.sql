CREATE TABLE catalog_items (
  item_id BIGINT PRIMARY KEY,
  title VARCHAR(32) NOT NULL,
  unit_price DECIMAL(8,2) NOT NULL CHECK (unit_price >= 0.01 AND unit_price <= 999.99),
  available BOOLEAN NOT NULL,
  released_on DATE NOT NULL,
  updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL
);
CREATE TABLE purchases (
  purchase_id BIGINT PRIMARY KEY,
  item_id BIGINT NOT NULL REFERENCES catalog_items(item_id),
  quantity INTEGER NOT NULL CHECK (quantity >= 1 AND quantity <= 12),
  note TEXT NOT NULL
);
