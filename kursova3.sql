SET NAMES utf8;
SET foreign_key_checks = 0;

DROP TABLE IF EXISTS `venue`;
CREATE TABLE `venue` (
    `venue_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `venue_name` varchar(255) NOT NULL,
    `address` varchar(255) NOT NULL,
    `total_capacity` int(10) unsigned NOT NULL,
    PRIMARY KEY (`venue_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `venue`
(`venue_id`, `venue_name`, `address`, `total_capacity`)
VALUES
(1, 'Палац Україна', 'м. Київ, вул. Велика Васильківська, 103', 845),
(2, 'Stereo Plaza', 'м. Київ, пр-т Лобановського, 119', 1500),
(3, 'Одеський театр опери та балету', 'м. Одеса, пров. Театральний, 1', 600),
(4, 'Львівська національна опера', 'м. Львів, пр-т Свободи, 28', 1000),
(5, 'Палац спорту', 'м. Київ, Спортивна площа, 1', 5000),
(6, 'Malevich Concert Arena', 'м. Львів, пр-т В''ячеслава Чорновола, 2', 1200);


DROP TABLE IF EXISTS `customer`;
CREATE TABLE `customer` (
    `customer_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `full_name` varchar(255) NOT NULL,
    `email` varchar(255) NOT NULL,
    `phone` varchar(20) NOT NULL,
    PRIMARY KEY (`customer_id`),
    UNIQUE KEY `uq_customer_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `customer`
(`customer_id`, `full_name`, `email`, `phone`)
VALUES
(1, 'Коваленко Олександр Ігорович', 'o.kovalenko@gmail.com', '+380671234567'),
(2, 'Шевченко Марія Петрівна', 'm.shevchenko@ukr.net', '+380502345678'),
(3, 'Бондаренко Дмитро Сергійович', 'd.bondarenko@gmail.com', '+380633456789'),
(4, 'Мельник Ірина Андріївна', 'i.melnyk@icloud.com', '+380974567890'),
(5, 'Ткаченко Артем Олегович', 'a.tkachenko@gmail.com', '+380995678901'),
(6, 'Кравчук Софія Вікторівна', 's.kravchuk@ukr.net', '+380686789012'),
(7, 'Поліщук Назар Миколайович', 'n.polishchuk@gmail.com', '+380937890123');

DROP TABLE IF EXISTS `sector`;
CREATE TABLE `sector` (
    `sector_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `venue_id` int(10) unsigned NOT NULL,
    `sector_coefficient` decimal(4,2) unsigned NOT NULL,
    `sector_name` varchar(255) NOT NULL,
    `capacity` int(10) unsigned DEFAULT NULL,
    `fixed_seats` enum('так','ні') NOT NULL DEFAULT 'так',
    PRIMARY KEY (`sector_id`),
    KEY `idx_sector_venue` (`venue_id`),
    CONSTRAINT `fk_sector_venue` FOREIGN KEY (`venue_id`)
        REFERENCES `venue` (`venue_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `sector`
(`sector_id`, `venue_id`, `sector_coefficient`, `sector_name`, `capacity`, `fixed_seats`)
VALUES
(1, 1, 1.4, 'партер', 530, 'так'),
(2, 3, 1.4, 'партер', 200, 'так'),
(3, 2, 1, 'фан-зона', NULL, 'ні'),
(4, 5, 1, 'фан-зона', NULL, 'ні'),
(5, 1, 1.2, 'балкон', 315, 'так'),
(6, 4, 1.2, 'балкон', 533, 'так'),
(7, 2, 1.6, 'VIP-ложа', NULL, 'ні'),
(8, 3, 1.6, 'VIP-ложа', 15, 'так'),
(9, 4, 1.4, 'партер', 467, 'так'),
(10, 6, 1.2, 'фан-зона', NULL, 'ні'),
(11, 6, 1.2, 'балкон', 400, 'так'),
(12, 5, 1.6, 'VIP-ложа', 24, 'так'),
(13, 5, 1.2, 'балкон', 520, 'так');

DROP TABLE IF EXISTS `seat`;
CREATE TABLE `seat` (
    `seat_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `sector_id` int(10) unsigned NOT NULL,
    `row_no` smallint(5) unsigned DEFAULT NULL,
    `seat_no` smallint(5) unsigned DEFAULT NULL,
    PRIMARY KEY (`seat_id`),
    UNIQUE KEY `uq_seat_position` (`sector_id`, `row_no`, `seat_no`),
    CONSTRAINT `fk_seat_sector` FOREIGN KEY (`sector_id`)
        REFERENCES `sector` (`sector_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `seat`
(`seat_id`, `sector_id`, `row_no`, `seat_no`)
VALUES
(1, 7, NULL, NULL),
(2, 5, 2, 10),
(3, 1, 16, 1),
(4, 2, 1, 13),
(5, 3, NULL, NULL),
(6, 4, NULL, NULL),
(7, 6, 5, 27),
(8, 9, 35, 9),
(9, 12, 1, 4),
(10, 13, 10, 13),
(11, 10, NULL, NULL),
(12, 8, 1, 1),
(13, 11, 3, 10);

DROP TABLE IF EXISTS `event`;
CREATE TABLE `event` (
    `event_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `venue_id` int(10) unsigned NOT NULL,
    `event_name` varchar(255) NOT NULL,
    `event_type` enum('концерт','фестиваль') NOT NULL,
    `genre` varchar(100) NOT NULL,
    `start_datetime` datetime NOT NULL,
    `duration_min` smallint(5) unsigned NOT NULL,
    `age_limit` tinyint(3) unsigned NOT NULL DEFAULT 0,
    PRIMARY KEY (`event_id`),
    KEY `idx_event_venue` (`venue_id`),
    CONSTRAINT `fk_event_venue` FOREIGN KEY (`venue_id`)
        REFERENCES `venue` (`venue_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `event`
(`event_id`, `venue_id`, `event_name`, `event_type`, `genre`,
 `start_datetime`, `duration_min`, `age_limit`)
VALUES
(1, 1, 'Океан Ельзи. Без меж', 'концерт', 'рок',
    '2026-12-12 19:00:00', 150, 12),
(2, 3, 'Вечір класичної музики', 'концерт', 'класична музика',
    '2026-12-20 18:00:00', 120, 6),
(3, 2, 'Atlas Weekend Winter', 'фестиваль', 'електронна музика',
    '2027-01-17 16:00:00', 480, 16),
(4, 1, 'Jamala. Live in Kyiv', 'концерт', 'поп',
    '2027-02-14 19:00:00', 120, 0),
(5, 4, 'Опера «Наталка Полтавка»', 'концерт', 'опера',
    '2027-03-08 18:00:00', 180, 6),
(6, 5, 'The Hardkiss. Тур 2027', 'концерт', 'рок',
    '2027-04-10 19:30:00', 140, 12),
(7, 6, 'Leopolis Jazz Fest', 'фестиваль', 'джаз',
    '2027-05-22 15:00:00', 420, 0),
(8, 2, 'Kyiv Indie Fest', 'фестиваль', 'інді',
    '2027-06-05 14:00:00', 540, 16);

DROP TABLE IF EXISTS `price_wave`;
CREATE TABLE `price_wave` (
    `wave_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `event_id` int(10) unsigned NOT NULL,
    `wave_name` varchar(20) NOT NULL,
    `base_price` decimal(10,2) unsigned NOT NULL,
    `sale_start` datetime NOT NULL,
    `sale_end` datetime NOT NULL,
    PRIMARY KEY (`wave_id`),
    UNIQUE KEY `uq_wave_event_name` (`event_id`, `wave_name`),
    CONSTRAINT `fk_wave_event` FOREIGN KEY (`event_id`)
        REFERENCES `event` (`event_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `price_wave`
(`wave_id`, `event_id`, `wave_name`, `base_price`, `sale_start`, `sale_end`)
VALUES
(1, 1, 'Early Bird', 800.00, '2026-09-01 10:00:00', '2026-10-01 23:59:59'),
(2, 1, 'Standard', 1100.00, '2026-10-02 00:00:00', '2026-12-01 23:59:59'),
(3, 1, 'Last Call', 1400.00, '2026-12-02 00:00:00', '2026-12-12 18:00:00'),
(4, 2, 'Early Bird', 350.00, '2026-10-01 10:00:00', '2026-11-01 23:59:59'),
(5, 2, 'Standard', 500.00, '2026-11-02 00:00:00', '2026-12-20 17:00:00'),
(6, 3, 'Early Bird', 1200.00, '2026-10-15 10:00:00', '2026-11-30 23:59:59'),
(7, 3, 'Standard', 1600.00, '2026-12-01 00:00:00', '2027-01-10 23:59:59'),
(8, 3, 'Last Call', 2000.00, '2027-01-11 00:00:00', '2027-01-17 15:00:00'),
(9, 4, 'Standard', 900.00, '2026-11-15 10:00:00', '2027-02-14 18:00:00'),
(10, 5, 'Standard', 450.00, '2026-11-15 10:00:00', '2027-03-08 17:00:00'),
(11, 6, 'Early Bird', 700.00, '2026-12-01 10:00:00', '2027-01-31 23:59:59'),
(12, 6, 'Standard', 950.00, '2027-02-01 00:00:00', '2027-04-10 18:30:00'),
(13, 7, 'Early Bird', 600.00, '2026-11-15 10:00:00', '2027-03-15 23:59:59'),
(14, 7, 'Standard', 850.00, '2027-03-16 00:00:00', '2027-05-22 14:00:00'),
(15, 8, 'Early Bird', 900.00, '2026-11-15 10:00:00', '2027-04-01 23:59:59'),
(16, 8, 'Last Call', 1500.00, '2027-05-25 00:00:00', '2027-06-05 13:00:00');

DROP TABLE IF EXISTS `orders`;
CREATE TABLE `orders` (
    `order_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `customer_id` int(10) unsigned NOT NULL,
    `created_at` datetime NOT NULL,
    `payment_status` enum('очікує','оплачено','анульовано')
        NOT NULL DEFAULT 'очікує',
    PRIMARY KEY (`order_id`),
    KEY `idx_orders_customer` (`customer_id`),
    CONSTRAINT `fk_orders_customer` FOREIGN KEY (`customer_id`)
        REFERENCES `customer` (`customer_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `orders`
(`order_id`, `customer_id`, `created_at`, `payment_status`)
VALUES
(1, 1, '2026-11-10 12:15:00', 'оплачено'),
(2, 3, '2026-11-16 18:40:00', 'очікує'),
(3, 4, '2026-11-17 09:05:00', 'анульовано'),
(4, 1, '2026-11-18 10:00:00', 'оплачено'),
(5, 2, '2026-11-19 11:00:00', 'оплачено'),
(6, 2, '2026-11-20 12:00:00', 'оплачено'),
(7, 3, '2026-11-21 13:00:00', 'очікує'),
(8, 4, '2026-11-22 14:00:00', 'оплачено'),
(9, 1, '2026-11-23 15:00:00', 'оплачено'),
(10, 2, '2026-11-24 16:00:00', 'оплачено');

DROP TABLE IF EXISTS `tickets`;
CREATE TABLE `tickets` (
    `tickets_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `event_id` int(10) unsigned NOT NULL,
    `sector_id` int(10) unsigned NOT NULL,
    `seat_id` int(10) unsigned DEFAULT NULL,
    `order_id` int(10) unsigned DEFAULT NULL,
    `status` enum('доступний','заброньований','проданий','погашений')
        NOT NULL DEFAULT 'доступний',
    `barcode` varchar(20) NOT NULL,
    `scanned_at` datetime DEFAULT NULL,
    PRIMARY KEY (`tickets_id`),
    UNIQUE KEY `uq_tickets_barcode` (`barcode`),
    KEY `idx_tickets_event` (`event_id`),
    KEY `idx_tickets_sector` (`sector_id`),
    KEY `idx_tickets_seat` (`seat_id`),
    KEY `idx_tickets_order` (`order_id`),
    CONSTRAINT `fk_tickets_event` FOREIGN KEY (`event_id`)
        REFERENCES `event` (`event_id`),
    CONSTRAINT `fk_tickets_sector` FOREIGN KEY (`sector_id`)
        REFERENCES `sector` (`sector_id`),
    CONSTRAINT `fk_tickets_seat` FOREIGN KEY (`seat_id`)
        REFERENCES `seat` (`seat_id`),
    CONSTRAINT `fk_tickets_order` FOREIGN KEY (`order_id`)
        REFERENCES `orders` (`order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `tickets`
(`tickets_id`, `event_id`, `sector_id`, `seat_id`, `order_id`, `status`, `barcode`, `scanned_at`)
VALUES
(1, 1, 1, 3, 1, 'погашений', 'TKT-000001', '2026-12-12 18:34:00'),
(2, 2, 8, 12, NULL, 'доступний', 'TKT-000002', NULL),
(3, 2, 2, 4, 2, 'заброньований', 'TKT-000003', NULL),
(4, 3, 3, 5, 4, 'проданий', 'TKT-000004', NULL),
(5, 4, 5, 2, 5, 'проданий', 'TKT-000005', NULL),
(6, 4, 1, 3, NULL, 'доступний', 'TKT-000006', NULL),
(7, 5, 6, 7, 6, 'проданий', 'TKT-000007', NULL),
(8, 6, 12, 9, NULL, 'доступний', 'TKT-000008', NULL),
(9, 7, 10, 11, 7, 'заброньований', 'TKT-000009', NULL),
(10, 7, 11, 13, 8, 'проданий', 'TKT-000010', NULL),
(11, 8, 3, 5, 9, 'проданий', 'TKT-000011', NULL),
(12, 8, 7, 1, NULL, 'доступний', 'TKT-000012', NULL),
(13, 5, 9, 8, 10, 'проданий', 'TKT-000013', NULL);

SET foreign_key_checks = 1;
