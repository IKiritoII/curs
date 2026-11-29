DROP TABLE IF EXISTS `venue`;
CREATE TABLE `venue` (
    `venue_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
    `venue_name` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
    `address` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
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
    `full_name` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
    `email` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
    `phone` varchar(20) COLLATE utf8_unicode_ci NOT NULL,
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
