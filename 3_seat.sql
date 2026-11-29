DROP TABLE IF EXISTS seat;

CREATE TABLE seat (
  seat_id int(10) unsigned NOT NULL AUTO_INCREMENT,
  sector_id int(10) unsigned NOT NULL,
  row_no smallint(5) unsigned NOT NULL,
  seat_no smallint(5) unsigned NOT NULL,
  PRIMARY KEY (seat_id),
  UNIQUE KEY uq_seat_position (sector_id, row_no, seat_no),
  CONSTRAINT fk_seat_sector FOREIGN KEY (sector_id) REFERENCES sector (sector_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

INSERT INTO seat (seat_id, sector_id, row_no, seat_no) VALUES
(1, 7, 1, 1),
(10, 5, 1, 10),
(16, 1, 1, 16),
(200, 2, 1, 200);
