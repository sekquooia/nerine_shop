-- Тестовые данные (Seed-данные)

-- 1. Администратор (пароль: admin123, хеш сгенерирован Argon2)
INSERT INTO users (username, hashed_password, is_admin, display_name) 
VALUES ('admin', '$argon2id$v=19$m=65536,t=3,p=4$...', TRUE, 'Администратор');

-- 2. Обычный пользователь (пароль: 123456)
INSERT INTO users (username, hashed_password, is_admin) 
VALUES ('test', '$argon2id$v=19$m=65536,t=3,p=4$...', FALSE);

-- 3. Тестовые товары
INSERT INTO products (name, brand, description, price, image_url) VALUES 
('PANDORA PARFUM #5', 'Pandora', 'Парфюмерная вода', 1592.0, '/static/uploads/pandora.jpg'),
('ESSENTIAL PARFUMS PARIS Velvet Iris', 'Essential Parfums', 'Парфюмерная вода', 13178.0, '/static/uploads/velvet.jpg'),
('Etro ETRA ETRO', 'Etro', 'Туалетная вода', 7350.0, '/static/uploads/etro.jpg'),
('BYBOZO HORMONE OF HAPPINESS', 'Bybozo', 'Парфюмерный набор', 12900.0, '/static/uploads/bybozo.jpg'),
('CHRISTINE LAVOISIER Parfums Elle 18 Cherry desire', 'Christine Lavoisier', 'Духи', 1512.0, '/static/uploads/elle18.jpg'),
('Preparfumer Cherry Gourmet', 'Preparfumer', 'Духи', 3990.0, '/static/uploads/cherry.jpg');