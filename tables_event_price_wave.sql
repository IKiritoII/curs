-- Курсова робота. Сервіс продажу квитків на концертно-фестивальні події
-- Команда #3. Таблиці: event (події та фестивалі), price_wave (цінові
--   категорії та хвилі продажів)
-- Виконав: Чайка Р. А., ІКМ-225к
-- Залежить від таблиці venue (Єгор), на event посилається tickets (Поліна)

SET NAMES utf8;
SET foreign_key_checks = 0;

DROP TABLE IF EXISTS `event`;
CREATE TABLE `event` (
    `event_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `venue_id` int(10) unsigned NOT NULL,
    `event_name` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
    `event_type` varchar(20) COLLATE utf8_unicode_ci NOT NULL,
    `genre` varchar(100) COLLATE utf8_unicode_ci NOT NULL,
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
    `wave_name` varchar(20) COLLATE utf8_unicode_ci NOT NULL,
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
(10, 5, 'Standard', 450.00, '2026-12-01 10:00:00', '2027-03-08 17:00:00'),
(11, 6, 'Early Bird', 700.00, '2026-12-01 10:00:00', '2027-01-31 23:59:59'),
(12, 6, 'Standard', 950.00, '2027-02-01 00:00:00', '2027-04-10 18:30:00'),
(13, 7, 'Early Bird', 600.00, '2027-01-15 10:00:00', '2027-03-15 23:59:59'),
(14, 7, 'Standard', 850.00, '2027-03-16 00:00:00', '2027-05-22 14:00:00'),
(15, 8, 'Early Bird', 900.00, '2027-02-01 10:00:00', '2027-04-01 23:59:59'),
(16, 8, 'Last Call', 1500.00, '2027-05-25 00:00:00', '2027-06-05 13:00:00');

SET foreign_key_checks = 1;
