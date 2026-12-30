-- Entirely synthetic seed data for SQL practice; no real customer records.
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
    order_id TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    order_date TEXT NOT NULL,
    product_category TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price >= 0),
    status TEXT NOT NULL CHECK (status IN ('completed', 'cancelled', 'returned'))
);
INSERT INTO orders VALUES
('O001','C01','2025-01-03','Technology',1,799.00,'completed'),
('O002','C02','2025-01-05','Home',2,45.00,'completed'),
('O003','C01','2025-02-14','Office',4,12.50,'completed'),
('O004','C03','2025-02-18','Technology',1,299.00,'completed'),
('O005','C04','2025-03-02','Home',1,89.00,'cancelled'),
('O006','C02','2025-03-12','Technology',1,499.00,'completed'),
('O007','C05','2025-03-22','Office',10,4.50,'completed'),
('O008','C01','2025-04-04','Home',3,29.00,'completed'),
('O009','C06','2025-04-11','Technology',1,999.00,'returned'),
('O010','C03','2025-04-23','Office',6,8.00,'completed'),
('O011','C04','2025-05-01','Technology',1,599.00,'completed'),
('O012','C02','2025-05-08','Home',2,39.00,'completed');

DROP TABLE IF EXISTS bookings;
CREATE TABLE bookings (
    booking_id TEXT PRIMARY KEY,
    hotel TEXT NOT NULL,
    market_segment TEXT NOT NULL,
    lead_time_days INTEGER NOT NULL CHECK (lead_time_days >= 0),
    is_cancelled INTEGER NOT NULL CHECK (is_cancelled IN (0,1)),
    adr REAL NOT NULL CHECK (adr >= 0),
    nights INTEGER NOT NULL CHECK (nights >= 0)
);
INSERT INTO bookings VALUES
('B001','City Hotel','Online TA',20,0,110,2),
('B002','City Hotel','Direct',5,0,125,1),
('B003','City Hotel','Online TA',80,1,105,3),
('B004','City Hotel','Corporate',10,0,95,2),
('B005','City Hotel','Direct',60,1,130,2),
('B006','Resort Hotel','Online TA',30,0,160,5),
('B007','Resort Hotel','Direct',12,0,180,4),
('B008','Resort Hotel','Online TA',90,1,150,6),
('B009','Resort Hotel','Agent',15,0,145,3),
('B010','Resort Hotel','Direct',8,0,175,2),
('B011','City Hotel','Online TA',22,0,108,2),
('B012','City Hotel','Online TA',35,1,112,3),
('B013','City Hotel','Online TA',18,0,115,2),
('B014','Resort Hotel','Direct',14,0,172,3),
('B015','Resort Hotel','Direct',19,0,168,4),
('B016','Resort Hotel','Direct',25,1,165,5);
