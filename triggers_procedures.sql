USE music_app;

-- ==========================================================
-- ЧАСТИНА 1: Таблиці та Логування
-- ==========================================================

-- 1. Таблиця Subscriptions (Вимога: Додаткова таблиця 1:M)
DROP TABLE IF EXISTS subscriptions;
CREATE TABLE subscriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,            -- Логічний FK
    plan_type ENUM('Free', 'Premium', 'Family', 'Student') NOT NULL,
    price DECIMAL(5,2) NOT NULL,
    start_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    end_date DATETIME,
    status ENUM('Active', 'Expired', 'Cancelled') DEFAULT 'Active'
);

-- Журнали (Вимога: Таблиці-журнали для UPDATE та DELETE)
CREATE TABLE IF NOT EXISTS subscription_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(255),
    log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблиця для логів видалення (Delete)
DROP TABLE IF EXISTS delete_logs;
CREATE TABLE delete_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    info VARCHAR(255),
    deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================================
-- ЧАСТИНА 2: Тригери
-- ==========================================================

-- 1. Емуляція FK (Вимога: Цілісність через тригери) 
DROP TRIGGER IF EXISTS trg_sub_check_user;
DELIMITER //
CREATE TRIGGER trg_sub_check_user
BEFORE INSERT ON subscriptions
FOR EACH ROW
BEGIN
    IF NOT EXISTS (SELECT 1 FROM users WHERE id = NEW.user_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Integrity Error: User ID does not exist';
    END IF;
END //
DELIMITER ;

-- 2. Логіка вводу (Вимога: Тригер модифікації даних) 
DROP TRIGGER IF EXISTS trg_sub_set_end_date;
DELIMITER //
CREATE TRIGGER trg_sub_set_end_date
BEFORE INSERT ON subscriptions
FOR EACH ROW
BEGIN
    IF NEW.end_date IS NULL THEN
        SET NEW.end_date = DATE_ADD(NEW.start_date, INTERVAL 30 DAY);
    END IF;
END //
DELIMITER ;

-- 3. Валідація (Вимога: Тригер заборони/обмеження)
DROP TRIGGER IF EXISTS trg_sub_prevent_duplicate;
DELIMITER //
CREATE TRIGGER trg_sub_prevent_duplicate
BEFORE INSERT ON subscriptions
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM subscriptions WHERE user_id = NEW.user_id AND status = 'Active') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User already has an active subscription';
    END IF;
END //
DELIMITER ;

-- 4. Лог UPDATE (Вимога: Журнал модифікації)
DROP TRIGGER IF EXISTS trg_sub_log_update;
DELIMITER //
CREATE TRIGGER trg_sub_log_update
AFTER UPDATE ON subscriptions
FOR EACH ROW
BEGIN
    IF OLD.status = 'Active' AND NEW.status = 'Cancelled' THEN
        INSERT INTO subscription_logs (user_id, action) 
        VALUES (NEW.user_id, CONCAT('Subscription ', OLD.plan_type, ' cancelled'));
    END IF;
END //
DELIMITER ;

-- 5. Лог DELETE (Вимога: Журнал видалення) 
DROP TRIGGER IF EXISTS trg_log_subscription_delete;
DELIMITER //
CREATE TRIGGER trg_log_subscription_delete
AFTER DELETE ON subscriptions
FOR EACH ROW
BEGIN
    INSERT INTO delete_logs (info) 
    VALUES (CONCAT('Deleted subscription ID: ', OLD.id, ' for User ID: ', OLD.user_id));
END //
DELIMITER ;

-- ==========================================================
-- ЧАСТИНА 3: Функції (Вимога: Функція Aggregate) 
-- ==========================================================

-- Функція: Рахує сумарну вартість всіх пісень в альбомі
DROP FUNCTION IF EXISTS f_get_album_price_sum;
DELIMITER //
CREATE FUNCTION f_get_album_price_sum(p_album_id INT) RETURNS DECIMAL(10,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_sum DECIMAL(10,2);
    SELECT SUM(price) INTO v_sum FROM songs WHERE album_id = p_album_id;
    RETURN COALESCE(v_sum, 0);
END //
DELIMITER ;

-- ==========================================================
-- ЧАСТИНА 4: Процедури
-- ==========================================================

-- 1. Параметризована вставка (Вимога: Parameterized Insert) [cite: 58]
DROP PROCEDURE IF EXISTS sp_create_subscription;
DELIMITER //
CREATE PROCEDURE sp_create_subscription(
    IN p_user_id INT,
    IN p_plan_type VARCHAR(20),
    IN p_price DECIMAL(5,2)
)
BEGIN
    INSERT INTO subscriptions (user_id, plan_type, price) 
    VALUES (p_user_id, p_plan_type, p_price);
END //
DELIMITER ;

-- 2. М:М зв'язок за іменами (Вимога: Insert into junction based on names) 
-- Зв'язуємо User та Artist (таблиця artist_followers) за їх іменами
DROP PROCEDURE IF EXISTS sp_follow_artist_by_name;
DELIMITER //
CREATE PROCEDURE sp_follow_artist_by_name(
    IN p_username VARCHAR(50),
    IN p_artist_name VARCHAR(255)
)
BEGIN
    DECLARE v_user_id INT;
    DECLARE v_artist_id INT;

    SELECT id INTO v_user_id FROM users WHERE username = p_username LIMIT 1;
    SELECT id INTO v_artist_id FROM artists WHERE name = p_artist_name LIMIT 1;

    IF v_user_id IS NOT NULL AND v_artist_id IS NOT NULL THEN
        INSERT IGNORE INTO artist_followers (user_id, artist_id) VALUES (v_user_id, v_artist_id);
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User or Artist not found';
    END IF;
END //
DELIMITER ;

-- 3. Виклик функції у SELECT (Вимога: Procedure calling function) 
DROP PROCEDURE IF EXISTS sp_get_album_financials;
DELIMITER //
CREATE PROCEDURE sp_get_album_financials(IN p_album_id INT)
BEGIN
    SELECT title, f_get_album_price_sum(id) AS total_album_price 
    FROM albums 
    WHERE id = p_album_id;
END //
DELIMITER ;

-- 4. Пакетна вставка (Вимога: Insert 10 rows <Name+No>) 
DROP PROCEDURE IF EXISTS sp_batch_fake_subs;
DELIMITER //
CREATE PROCEDURE sp_batch_fake_subs()
BEGIN
    DECLARE i INT DEFAULT 1;
    -- Тимчасовий юзер для тесту
    INSERT IGNORE INTO users (username, email, country_id) VALUES ('tester_bot', 'bot@test.com', 1);
    SET @uid = (SELECT id FROM users WHERE username = 'tester_bot' LIMIT 1);

    WHILE i <= 10 DO
        -- Вставляємо 10 "протермінованих" підписок для тесту
        INSERT INTO subscriptions (user_id, plan_type, price, status) 
        VALUES (@uid, 'Free', 0.00, 'Expired');
        SET i = i + 1;
    END WHILE;
END //
DELIMITER ;

-- 5. Курсор (Вимога: Dynamic creation + Copy)
DROP PROCEDURE IF EXISTS sp_archive_expired_subs;
DELIMITER //
CREATE PROCEDURE sp_archive_expired_subs()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_sub_id INT;
    DECLARE v_user_id INT;
    DECLARE v_plan VARCHAR(50);
    DECLARE v_archive_table VARCHAR(64);
    
    DECLARE cur_subs CURSOR FOR 
        SELECT id, user_id, plan_type FROM subscriptions WHERE status = 'Expired';
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    -- Динамічне ім'я таблиці з timestamp
    SET v_archive_table = CONCAT('subs_archive_', DATE_FORMAT(NOW(), '%Y%m%d%H%i%s'));

    -- Створення таблиці архіву
    SET @sql_create = CONCAT('CREATE TABLE ', v_archive_table, ' (sub_id INT, user_id INT, plan VARCHAR(50))');
    PREPARE stmt_create FROM @sql_create;
    EXECUTE stmt_create;
    DEALLOCATE PREPARE stmt_create;

    OPEN cur_subs;
    read_loop: LOOP
        FETCH cur_subs INTO v_sub_id, v_user_id, v_plan;
        IF done THEN LEAVE read_loop; END IF;

        -- 1. Копіювання в архів (INSERT)
        SET @sql_ins = CONCAT('INSERT INTO ', v_archive_table, ' VALUES (?, ?, ?)');
        PREPARE stmt_ins FROM @sql_ins;
        SET @p1 = v_sub_id;
        SET @p2 = v_user_id;
        SET @p3 = v_plan;
        EXECUTE stmt_ins USING @p1, @p2, @p3;
        DEALLOCATE PREPARE stmt_ins;

        -- 2. Видалення з основної таблиці (DELETE)
        DELETE FROM subscriptions WHERE id = v_sub_id;
        
    END LOOP;
    CLOSE cur_subs;
    
    SELECT CONCAT('Archived and deleted expired subscriptions to: ', v_archive_table) as message;
END //
DELIMITER ;