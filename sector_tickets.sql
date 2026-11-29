DROP TABLE IF EXISTS `sector`;
CREATE TABLE `sector` (
    `sector_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `venue_id` int(10) unsigned NOT NULL,
    `sector_coefficient` DECIMAL (4, 2) unsigned NOT NULL,
    `sector_name` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
    `capacity` int(10) unsigned DEFAULT NULL,
    `fixed_seats` varchar(5) COLLATE utf8_unicode_ci DEFAULT NULL,
    PRIMARY KEY (`sector_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `sector`
(`sector_id`, `venue_id`, `sector_coefficient`, `sector_name`, `capacity`, `fixed_seats`)
VALUES
(1, 1, 1.4, 'партер', 530, 'так'),
(2, 3, 1.4, 'партер', 200, 'так'),
(3, 2, 1, 'фан-зона', NULL, 'ні'),
(4, 3, 1, 'фан-зона', NULL, 'ні'),
(5, 1, 1.2, 'балкон', 315, 'так'),
(6, 2, 1.8, 'VIP-ложа', NULL, 'ні'),
(7, 3, 1.8, 'VIP-ложа', 15, 'так');

DROP TABLE IF EXISTS `tickets`;
CREATE TABLE `tickets` (
    `tickets_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `event_id` int(10) unsigned NOT NULL,
    `sector_id` int(10) unsigned NOT NULL,
    `seat_id` int(10) DEFAULT NULL,
    `status` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
    PRIMARY KEY (`tickets_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO `tickets` 
(`tickets_id`, `event_id`, `sector_id`, `seat_id` , `status`)
VALUES
(001, 1, 1, 16, 'проданий'),
(002, 2, 7, 1, 'доступний'),
(003, 2, 2, 200, 'заброньований'),
(021, 3, 3, NULL, 'погашений'),
(050, 3, 6, NULL, 'проданий'),
(109, 4, 5, 10, 'доступний');