from contextlib import contextmanager
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).with_name("tickets.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def open_db():
    conn = get_connection()
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db() -> None:
    if DB_PATH.exists():
        return

    conn = get_connection()
    with conn:
        conn.executescript(
            """
            CREATE TABLE venue (
                venue_id INTEGER PRIMARY KEY AUTOINCREMENT,
                venue_name TEXT NOT NULL,
                address TEXT NOT NULL,
                total_capacity INTEGER NOT NULL
            );

            CREATE TABLE customer (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL
            );

            CREATE TABLE sector (
                sector_id INTEGER PRIMARY KEY AUTOINCREMENT,
                venue_id INTEGER NOT NULL,
                sector_coefficient REAL NOT NULL,
                sector_name TEXT NOT NULL,
                capacity INTEGER,
                fixed_seats TEXT,
                FOREIGN KEY (venue_id) REFERENCES venue (venue_id)
            );

            CREATE TABLE seat (
                seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sector_id INTEGER NOT NULL,
                row_no INTEGER NOT NULL,
                seat_no INTEGER NOT NULL,
                UNIQUE (sector_id, row_no, seat_no),
                FOREIGN KEY (sector_id) REFERENCES sector (sector_id)
            );

            CREATE TABLE event (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                venue_id INTEGER NOT NULL,
                event_name TEXT NOT NULL,
                event_type TEXT NOT NULL,
                genre TEXT NOT NULL,
                start_datetime TEXT NOT NULL,
                duration_min INTEGER NOT NULL,
                age_limit INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (venue_id) REFERENCES venue (venue_id)
            );

            CREATE TABLE price_wave (
                wave_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER NOT NULL,
                wave_name TEXT NOT NULL,
                base_price REAL NOT NULL,
                sale_start TEXT NOT NULL,
                sale_end TEXT NOT NULL,
                UNIQUE (event_id, wave_name),
                FOREIGN KEY (event_id) REFERENCES event (event_id)
            );

            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT NOT NULL UNIQUE,
                customer_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                payment_status TEXT NOT NULL DEFAULT 'очікує'
                    CHECK (payment_status IN ('очікує', 'оплачено', 'анульовано')),
                FOREIGN KEY (customer_id) REFERENCES customer (customer_id)
            );

            CREATE TABLE tickets (
                tickets_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER NOT NULL,
                sector_id INTEGER NOT NULL,
                seat_id INTEGER,
                order_id INTEGER,
                barcode TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL DEFAULT 'доступний'
                    CHECK (status IN ('доступний', 'заброньований', 'проданий', 'погашений')),
                checked_in_at TEXT,
                FOREIGN KEY (event_id) REFERENCES event (event_id),
                FOREIGN KEY (sector_id) REFERENCES sector (sector_id),
                FOREIGN KEY (seat_id) REFERENCES seat (seat_id),
                FOREIGN KEY (order_id) REFERENCES orders (order_id)
            );
            """
        )

        # Дані з файлів команди
        conn.executemany(
            "INSERT INTO venue (venue_id, venue_name, address, total_capacity) VALUES (?, ?, ?, ?)",
            [
                (1, "Палац Україна", "м. Київ, вул. Велика Васильківська, 103", 845),
                (2, "Stereo Plaza", "м. Київ, пр-т Лобановського, 119", 1500),
                (3, "Одеський театр опери та балету", "м. Одеса, пров. Театральний, 1", 600),
                (4, "Львівська національна опера", "м. Львів, пр-т Свободи, 28", 1000),
                (5, "Палац спорту", "м. Київ, Спортивна площа, 1", 5000),
                (6, "Malevich Concert Arena", "м. Львів, пр-т В'ячеслава Чорновола, 2", 1200),
            ],
        )

        conn.executemany(
            "INSERT INTO customer (customer_id, full_name, email, phone) VALUES (?, ?, ?, ?)",
            [
                (1, "Коваленко Олександр Ігорович", "o.kovalenko@gmail.com", "+380671234567"),
                (2, "Шевченко Марія Петрівна", "m.shevchenko@ukr.net", "+380502345678"),
                (3, "Бондаренко Дмитро Сергійович", "d.bondarenko@gmail.com", "+380633456789"),
                (4, "Мельник Ірина Андріївна", "i.melnyk@icloud.com", "+380974567890"),
                (5, "Ткаченко Артем Олегович", "a.tkachenko@gmail.com", "+380995678901"),
                (6, "Кравчук Софія Вікторівна", "s.kravchuk@ukr.net", "+380686789012"),
                (7, "Поліщук Назар Миколайович", "n.polishchuk@gmail.com", "+380937890123"),
            ],
        )

        conn.executemany(
            "INSERT INTO sector (sector_id, venue_id, sector_coefficient, sector_name, capacity, fixed_seats) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (1, 1, 1.4, "партер", 530, "так"),
                (2, 3, 1.4, "партер", 200, "так"),
                (3, 2, 1.0, "фан-зона", None, "ні"),
                (4, 3, 1.0, "фан-зона", None, "ні"),
                (5, 1, 1.2, "балкон", 315, "так"),
                (6, 2, 1.8, "VIP-ложа", None, "ні"),
                (7, 3, 1.8, "VIP-ложа", 15, "так"),
                # Сектори для решти майданчиків (4, 5, 6), щоб усі події працювали в інтерфейсі
                (8, 4, 1.2, "партер", 400, "так"),
                (9, 4, 1.6, "VIP-ложа", 40, "так"),
                (10, 5, 1.0, "фан-зона", 2500, "ні"),
                (11, 5, 1.2, "партер", 1500, "так"),
                (12, 6, 1.0, "фан-зона", 900, "ні"),
                (13, 6, 1.6, "VIP-ложа", 120, "так"),
            ],
        )

        conn.executemany(
            "INSERT INTO seat (seat_id, sector_id, row_no, seat_no) VALUES (?, ?, ?, ?)",
            [
                # Оригінальні місця з 3_seat.sql
                (1, 7, 1, 1),
                (10, 5, 1, 10),
                (16, 1, 1, 16),
                (200, 2, 1, 200),
                # Додаткові місця для наочності схеми залу
                (2, 7, 1, 2),
                (3, 7, 1, 3),
                (11, 5, 1, 11),
                (12, 5, 1, 12),
                (13, 5, 2, 1),
                (14, 5, 2, 2),
                (17, 1, 1, 17),
                (18, 1, 1, 18),
                (19, 1, 2, 1),
                (20, 1, 2, 2),
                (201, 2, 1, 201),
                (202, 2, 1, 202),
                (203, 2, 2, 1),
                (204, 2, 2, 2),
                (210, 8, 1, 1),
                (211, 8, 1, 2),
                (212, 8, 1, 3),
                (213, 9, 1, 1),
                (214, 9, 1, 2),
                (220, 11, 1, 1),
                (221, 11, 1, 2),
                (222, 11, 1, 3),
            ],
        )

        conn.executemany(
            """
            INSERT INTO event
            (event_id, venue_id, event_name, event_type, genre, start_datetime, duration_min, age_limit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (1, 1, "Океан Ельзи. Без меж", "концерт", "рок", "2026-12-12 19:00:00", 150, 12),
                (2, 3, "Вечір класичної музики", "концерт", "класична музика", "2026-12-20 18:00:00", 120, 6),
                (3, 2, "Atlas Weekend Winter", "фестиваль", "електронна музика", "2027-01-17 16:00:00", 480, 16),
                (4, 1, "Jamala. Live in Kyiv", "концерт", "поп", "2027-02-14 19:00:00", 120, 0),
                (5, 4, "Опера «Наталка Полтавка»", "концерт", "опера", "2027-03-08 18:00:00", 180, 6),
                (6, 5, "The Hardkiss. Тур 2027", "концерт", "рок", "2027-04-10 19:30:00", 140, 12),
                (7, 6, "Leopolis Jazz Fest", "фестиваль", "джаз", "2027-05-22 15:00:00", 420, 0),
                (8, 2, "Kyiv Indie Fest", "фестиваль", "інді", "2027-06-05 14:00:00", 540, 16),
            ],
        )

        conn.executemany(
            """
            INSERT INTO price_wave
            (wave_id, event_id, wave_name, base_price, sale_start, sale_end)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (1, 1, "Early Bird", 800.00, "2026-09-01 10:00:00", "2026-10-01 23:59:59"),
                (2, 1, "Standard", 1100.00, "2026-10-02 00:00:00", "2026-12-01 23:59:59"),
                (3, 1, "Last Call", 1400.00, "2026-12-02 00:00:00", "2026-12-12 18:00:00"),
                (4, 2, "Early Bird", 350.00, "2026-10-01 10:00:00", "2026-11-01 23:59:59"),
                (5, 2, "Standard", 500.00, "2026-11-02 00:00:00", "2026-12-20 17:00:00"),
                (6, 3, "Early Bird", 1200.00, "2026-10-15 10:00:00", "2026-11-30 23:59:59"),
                (7, 3, "Standard", 1600.00, "2026-12-01 00:00:00", "2027-01-10 23:59:59"),
                (8, 3, "Last Call", 2000.00, "2027-01-11 00:00:00", "2027-01-17 15:00:00"),
                (9, 4, "Standard", 900.00, "2026-11-15 10:00:00", "2027-02-14 18:00:00"),
                (10, 5, "Standard", 450.00, "2026-12-01 10:00:00", "2027-03-08 17:00:00"),
                (11, 6, "Early Bird", 700.00, "2026-12-01 10:00:00", "2027-01-31 23:59:59"),
                (12, 6, "Standard", 950.00, "2027-02-01 00:00:00", "2027-04-10 18:30:00"),
                (13, 7, "Early Bird", 600.00, "2027-01-15 10:00:00", "2027-03-15 23:59:59"),
                (14, 7, "Standard", 850.00, "2027-03-16 00:00:00", "2027-05-22 14:00:00"),
                (15, 8, "Early Bird", 900.00, "2027-02-01 10:00:00", "2027-04-01 23:59:59"),
                (16, 8, "Last Call", 1500.00, "2027-05-25 00:00:00", "2027-06-05 13:00:00"),
            ],
        )

        conn.executemany(
            "INSERT INTO orders (order_id, order_number, customer_id, created_at, payment_status) VALUES (?, ?, ?, ?, ?)",
            [
                (1, "ORD-2026-0001", 1, "2026-11-10 12:15:00", "оплачено"),
                (2, "ORD-2026-0002", 2, "2026-11-12 18:40:00", "очікує"),
                (3, "ORD-2026-0003", 4, "2026-11-15 09:05:00", "анульовано"),
            ],
        )

        conn.executemany(
            """
            INSERT INTO tickets
            (tickets_id, event_id, sector_id, seat_id, order_id, barcode, status, checked_in_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                # Оригінальні 6 квитків із sector_tickets.sql
                (1, 1, 1, 16, 1, "TKT-0001", "проданий", None),
                (2, 2, 7, 1, None, "TKT-0002", "доступний", None),
                (3, 2, 2, 200, 2, "TKT-0003", "заброньований", None),
                (21, 3, 3, None, 1, "TKT-0021", "погашений", "2026-11-28 19:10:00"),
                (50, 3, 6, None, 1, "TKT-0050", "проданий", None),
                (109, 4, 5, 10, None, "TKT-0109", "доступний", None),
                # Додаткові квитки для демонстрації секторів, бронювань і Sold Out
                # Подія 1 (Палац Україна): партер + балкон
                (110, 1, 1, 17, None, "TKT-0110", "доступний", None),
                (111, 1, 1, 18, None, "TKT-0111", "доступний", None),
                (112, 1, 1, 19, 2, "TKT-0112", "заброньований", None),
                (113, 1, 1, 20, None, "TKT-0113", "доступний", None),
                (114, 1, 5, 10, None, "TKT-0114", "доступний", None),
                (115, 1, 5, 11, 1, "TKT-0115", "проданий", None),
                (116, 1, 5, 12, None, "TKT-0116", "доступний", None),
                # Подія 2 (Одеський театр): партер, фан-зона, VIP-ложа
                (120, 2, 2, 201, None, "TKT-0120", "доступний", None),
                (121, 2, 2, 202, None, "TKT-0121", "доступний", None),
                (122, 2, 2, 203, 1, "TKT-0122", "проданий", None),
                (123, 2, 4, None, None, "TKT-0123", "доступний", None),
                (124, 2, 4, None, None, "TKT-0124", "доступний", None),
                (125, 2, 7, 2, None, "TKT-0125", "доступний", None),
                (126, 2, 7, 3, 2, "TKT-0126", "заброньований", None),
                # Подія 3 (Atlas Weekend Winter): фан-зона + VIP-ложа
                (130, 3, 3, None, None, "TKT-0130", "доступний", None),
                (131, 3, 3, None, None, "TKT-0131", "доступний", None),
                (132, 3, 6, None, None, "TKT-0132", "доступний", None),
                # Подія 4 (Jamala): партер і балкон
                (140, 4, 1, 16, None, "TKT-0140", "доступний", None),
                (141, 4, 1, 17, 1, "TKT-0141", "проданий", None),
                (142, 4, 5, 11, None, "TKT-0142", "доступний", None),
                # Подія 5 (Львівська опера): партер + VIP-ложа
                (150, 5, 8, 210, None, "TKT-0150", "доступний", None),
                (151, 5, 8, 211, None, "TKT-0151", "доступний", None),
                (152, 5, 8, 212, 2, "TKT-0152", "заброньований", None),
                (153, 5, 9, 213, None, "TKT-0153", "доступний", None),
                (154, 5, 9, 214, 1, "TKT-0154", "проданий", None),
                # Подія 6 (Палац спорту): фан-зона + партер
                (160, 6, 10, None, None, "TKT-0160", "доступний", None),
                (161, 6, 10, None, None, "TKT-0161", "доступний", None),
                (162, 6, 11, 220, None, "TKT-0162", "доступний", None),
                (163, 6, 11, 221, 1, "TKT-0163", "проданий", None),
                # Подія 7 (Leopolis Jazz Fest): спеціально повністю розпродана (Sold Out) для демонстрації SQL-аналітики
                (170, 7, 12, None, 1, "TKT-0170", "проданий", None),
                (171, 7, 12, None, 1, "TKT-0171", "проданий", None),
                (172, 7, 13, None, 1, "TKT-0172", "погашений", "2026-11-29 12:00:00"),
                # Подія 8 (Kyiv Indie Fest): фан-зона + VIP-ложа
                (180, 8, 3, None, None, "TKT-0180", "доступний", None),
                (181, 8, 3, None, None, "TKT-0181", "доступний", None),
                (182, 8, 6, None, None, "TKT-0182", "доступний", None),
            ],
        )

    conn.close()


# SQL-вираз для визначення поточної (або першої доступної) базової ціни хвилі події
CURRENT_WAVE_CTE = """
WITH event_wave AS (
    SELECT
        pw.event_id,
        pw.wave_name,
        pw.base_price,
        ROW_NUMBER() OVER (
            PARTITION BY pw.event_id
            ORDER BY
                CASE
                    WHEN datetime('now', 'localtime') BETWEEN pw.sale_start AND pw.sale_end THEN 0
                    WHEN pw.sale_start > datetime('now', 'localtime') THEN 1
                    ELSE 2
                END,
                pw.sale_start ASC
        ) AS rn
    FROM price_wave pw
)
"""


def get_filter_options() -> dict:
    with open_db() as conn:
        genres = [
            row["genre"]
            for row in conn.execute("SELECT DISTINCT genre FROM event ORDER BY genre").fetchall()
        ]
        addresses = [
            row["address"]
            for row in conn.execute("SELECT DISTINCT address FROM venue ORDER BY address").fetchall()
        ]
        cities = sorted({addr.split(",")[0].replace("м.", "").strip() for addr in addresses if addr})
        events = [
            dict(row)
            for row in conn.execute(
                """
                SELECT e.event_id, e.event_name, e.start_datetime, v.venue_name
                FROM event e
                JOIN venue v ON v.venue_id = e.venue_id
                ORDER BY e.start_datetime
                """
            ).fetchall()
        ]
        return {"genres": genres, "cities": cities, "events": events}


def get_poster(date_from: str = "", date_to: str = "", city: str = "", genre: str = "") -> list[dict]:
    conditions = []
    params: list = []

    if date_from:
        conditions.append("date(e.start_datetime) >= date(?)")
        params.append(date_from)
    if date_to:
        conditions.append("date(e.start_datetime) <= date(?)")
        params.append(date_to)
    if city:
        conditions.append("v.address LIKE ?")
        params.append(f"%{city}%")
    if genre:
        conditions.append("e.genre = ?")
        params.append(genre)

    where_clause = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    query = f"""
    {CURRENT_WAVE_CTE}
    SELECT
        e.event_id,
        e.event_name,
        e.event_type,
        e.genre,
        e.start_datetime,
        e.duration_min,
        e.age_limit,
        v.venue_id,
        v.venue_name,
        v.address,
        v.total_capacity,
        ew.wave_name,
        ew.base_price,
        COUNT(t.tickets_id) AS total_tickets,
        SUM(CASE WHEN t.status = 'доступний' THEN 1 ELSE 0 END) AS free_count,
        SUM(CASE WHEN t.status = 'заброньований' THEN 1 ELSE 0 END) AS reserved_count,
        SUM(CASE WHEN t.status IN ('проданий', 'погашений') THEN 1 ELSE 0 END) AS sold_count,
        CASE
            WHEN COUNT(t.tickets_id) = 0 THEN 1
            WHEN SUM(CASE WHEN t.status = 'доступний' THEN 1 ELSE 0 END) = 0 THEN 1
            ELSE 0
        END AS is_sold_out,
        ROUND(
            COALESCE(SUM(CASE WHEN t.status IN ('проданий', 'погашений') THEN 1 ELSE 0 END), 0) * 100.0
            / v.total_capacity,
            2
        ) AS occupancy_pct,
        ROUND(
            COALESCE(
                SUM(
                    CASE
                        WHEN t.status IN ('проданий', 'погашений')
                        THEN COALESCE(ew.base_price, 0) * s.sector_coefficient
                        ELSE 0
                    END
                ),
                0
            ),
            2
        ) AS total_revenue
    FROM event e
    JOIN venue v ON v.venue_id = e.venue_id
    LEFT JOIN event_wave ew ON ew.event_id = e.event_id AND ew.rn = 1
    LEFT JOIN tickets t ON t.event_id = e.event_id
    LEFT JOIN sector s ON s.sector_id = t.sector_id
    {where_clause}
    GROUP BY e.event_id
    ORDER BY e.start_datetime ASC
    """
    with open_db() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def get_venue_map(event_id: int) -> dict:
    with open_db() as conn:
        event_row = conn.execute(
            f"""
            {CURRENT_WAVE_CTE}
            SELECT
                e.event_id,
                e.event_name,
                e.event_type,
                e.genre,
                e.start_datetime,
                e.duration_min,
                e.age_limit,
                v.venue_id,
                v.venue_name,
                v.address,
                v.total_capacity,
                ew.wave_name,
                ew.base_price,
                SUM(CASE WHEN t.status = 'доступний' THEN 1 ELSE 0 END) AS free_count,
                SUM(CASE WHEN t.status IN ('проданий', 'погашений') THEN 1 ELSE 0 END) AS sold_count,
                CASE
                    WHEN COUNT(t.tickets_id) = 0 THEN 1
                    WHEN SUM(CASE WHEN t.status = 'доступний' THEN 1 ELSE 0 END) = 0 THEN 1
                    ELSE 0
                END AS is_sold_out,
                ROUND(
                    COALESCE(SUM(CASE WHEN t.status IN ('проданий', 'погашений') THEN 1 ELSE 0 END), 0) * 100.0
                    / v.total_capacity,
                    2
                ) AS occupancy_pct,
                ROUND(
                    COALESCE(
                        SUM(
                            CASE
                                WHEN t.status IN ('проданий', 'погашений')
                                THEN COALESCE(ew.base_price, 0) * s.sector_coefficient
                                ELSE 0
                            END
                        ),
                        0
                    ),
                    2
                ) AS total_revenue
            FROM event e
            JOIN venue v ON v.venue_id = e.venue_id
            LEFT JOIN event_wave ew ON ew.event_id = e.event_id AND ew.rn = 1
            LEFT JOIN tickets t ON t.event_id = e.event_id
            LEFT JOIN sector s ON s.sector_id = t.sector_id
            WHERE e.event_id = ?
            GROUP BY e.event_id
            """,
            (event_id,),
        ).fetchone()

        if not event_row:
            raise ValueError("Подію не знайдено")

        sectors = conn.execute(
            f"""
            {CURRENT_WAVE_CTE}
            SELECT
                s.sector_id,
                s.sector_name,
                s.sector_coefficient,
                s.capacity,
                s.fixed_seats,
                ROUND(COALESCE(ew.base_price, 0) * s.sector_coefficient, 2) AS current_price,
                COUNT(t.tickets_id) AS total_tickets,
                SUM(CASE WHEN t.status = 'доступний' THEN 1 ELSE 0 END) AS free_count,
                SUM(CASE WHEN t.status = 'заброньований' THEN 1 ELSE 0 END) AS reserved_count,
                SUM(CASE WHEN t.status = 'проданий' THEN 1 ELSE 0 END) AS sold_count,
                SUM(CASE WHEN t.status = 'погашений' THEN 1 ELSE 0 END) AS redeemed_count,
                CASE
                    WHEN COUNT(t.tickets_id) = 0 THEN 1
                    WHEN SUM(CASE WHEN t.status = 'доступний' THEN 1 ELSE 0 END) = 0 THEN 1
                    ELSE 0
                END AS is_sold_out
            FROM sector s
            JOIN event e ON e.venue_id = s.venue_id
            LEFT JOIN event_wave ew ON ew.event_id = e.event_id AND ew.rn = 1
            LEFT JOIN tickets t ON t.sector_id = s.sector_id AND t.event_id = e.event_id
            WHERE e.event_id = ?
            GROUP BY s.sector_id
            ORDER BY s.sector_id
            """,
            (event_id,),
        ).fetchall()

        tickets = conn.execute(
            f"""
            {CURRENT_WAVE_CTE}
            SELECT
                t.tickets_id,
                t.barcode,
                t.sector_id,
                s.sector_name,
                s.fixed_seats,
                st.row_no,
                st.seat_no,
                t.status,
                t.order_id,
                ROUND(COALESCE(ew.base_price, 0) * s.sector_coefficient, 2) AS price
            FROM tickets t
            JOIN sector s ON s.sector_id = t.sector_id
            LEFT JOIN seat st ON st.seat_id = t.seat_id
            LEFT JOIN event_wave ew ON ew.event_id = t.event_id AND ew.rn = 1
            WHERE t.event_id = ?
            ORDER BY s.sector_id, COALESCE(st.row_no, 0), COALESCE(st.seat_no, 0), t.tickets_id
            """,
            (event_id,),
        ).fetchall()

        return {
            "event": dict(event_row),
            "sectors": [dict(r) for r in sectors],
            "tickets": [dict(r) for r in tickets],
        }


def get_customers() -> list[dict]:
    with open_db() as conn:
        rows = conn.execute(
            "SELECT customer_id, full_name, email, phone FROM customer ORDER BY full_name"
        ).fetchall()
        return [dict(r) for r in rows]


def get_orders() -> list[dict]:
    with open_db() as conn:
        rows = conn.execute(
            f"""
            {CURRENT_WAVE_CTE}
            SELECT
                o.order_id,
                o.order_number,
                o.created_at,
                o.payment_status,
                c.customer_id,
                c.full_name,
                c.phone,
                COUNT(t.tickets_id) AS ticket_count,
                GROUP_CONCAT(t.barcode, ', ') AS barcodes,
                GROUP_CONCAT(DISTINCT e.event_name) AS event_name,
                ROUND(
                    COALESCE(SUM(COALESCE(ew.base_price, 0) * s.sector_coefficient), 0),
                    2
                ) AS total_amount
            FROM orders o
            JOIN customer c ON c.customer_id = o.customer_id
            LEFT JOIN tickets t ON t.order_id = o.order_id
            LEFT JOIN sector s ON s.sector_id = t.sector_id
            LEFT JOIN event e ON e.event_id = t.event_id
            LEFT JOIN event_wave ew ON ew.event_id = t.event_id AND ew.rn = 1
            GROUP BY o.order_id
            ORDER BY o.order_id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def create_order(
    ticket_ids: list[int],
    payment_status: str,
    customer_id: int | None = None,
    new_customer: dict | None = None,
) -> dict:
    if not ticket_ids:
        raise ValueError("Оберіть хоча б один квиток.")
    if payment_status not in ("очікує", "оплачено"):
        raise ValueError("Некоректний статус оплати.")

    target_ticket_status = "проданий" if payment_status == "оплачено" else "заброньований"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_connection()
    try:
        with conn:
            if new_customer:
                full_name = new_customer.get("full_name", "").strip()
                email = new_customer.get("email", "").strip()
                phone = new_customer.get("phone", "").strip()
                if not full_name or not email or not phone:
                    raise ValueError("Заповніть ПІБ, email та телефон нового покупця.")
                existing = conn.execute(
                    "SELECT customer_id FROM customer WHERE email = ?", (email,)
                ).fetchone()
                if existing:
                    customer_id = existing["customer_id"]
                else:
                    cur = conn.execute(
                        "INSERT INTO customer (full_name, email, phone) VALUES (?, ?, ?)",
                        (full_name, email, phone),
                    )
                    customer_id = cur.lastrowid

            if not customer_id:
                raise ValueError("Оберіть покупця.")

            placeholders = ",".join("?" for _ in ticket_ids)
            selected = conn.execute(
                f"SELECT tickets_id, status FROM tickets WHERE tickets_id IN ({placeholders})",
                ticket_ids,
            ).fetchall()

            if len(selected) != len(ticket_ids):
                raise ValueError("Один або кілька вибраних квитків не знайдено.")

            unavailable = [r["tickets_id"] for r in selected if r["status"] != "доступний"]
            if unavailable:
                raise ValueError(f"Квитки вже зайняті (ID: {', '.join(map(str, unavailable))}).")

            next_num_row = conn.execute("SELECT COALESCE(MAX(order_id), 0) + 1 AS next_id FROM orders").fetchone()
            order_number = f"ORD-2026-{next_num_row['next_id']:04d}"

            cur = conn.execute(
                """
                INSERT INTO orders (order_number, customer_id, created_at, payment_status)
                VALUES (?, ?, ?, ?)
                """,
                (order_number, customer_id, now_str, payment_status),
            )
            order_id = cur.lastrowid

            conn.execute(
                f"UPDATE tickets SET order_id = ?, status = ? WHERE tickets_id IN ({placeholders})",
                [order_id, target_ticket_status, *ticket_ids],
            )

            return {
                "order_id": order_id,
                "order_number": order_number,
                "payment_status": payment_status,
                "ticket_status": target_ticket_status,
            }
    finally:
        conn.close()


def update_order_status(order_id: int, new_payment_status: str) -> dict:
    if new_payment_status not in ("оплачено", "анульовано"):
        raise ValueError("Дозволено лише перехід у статус «оплачено» або «анульовано».")

    conn = get_connection()
    try:
        with conn:
            order = conn.execute(
                "SELECT order_id, order_number, payment_status FROM orders WHERE order_id = ?",
                (order_id,),
            ).fetchone()
            if not order:
                raise ValueError("Замовлення не знайдено.")
            if order["payment_status"] != "очікує":
                raise ValueError("Змінити статус можна лише для замовлення зі статусом «очікує».")

            conn.execute(
                "UPDATE orders SET payment_status = ? WHERE order_id = ?",
                (new_payment_status, order_id),
            )

            if new_payment_status == "оплачено":
                conn.execute(
                    "UPDATE tickets SET status = 'проданий' WHERE order_id = ? AND status = 'заброньований'",
                    (order_id,),
                )
            else:
                conn.execute(
                    "UPDATE tickets SET status = 'доступний', order_id = NULL WHERE order_id = ?",
                    (order_id,),
                )

            return {"order_id": order_id, "order_number": order["order_number"], "payment_status": new_payment_status}
    finally:
        conn.close()


def check_and_redeem_ticket(raw_code: str, redeem: bool = True) -> dict:
    code = raw_code.strip().upper()
    if not code:
        raise ValueError("Введіть штрихкод або номер квитка.")

    numeric_id = int(code) if code.isdigit() else None

    conn = get_connection()
    try:
        with conn:
            row = conn.execute(
                f"""
                {CURRENT_WAVE_CTE}
                SELECT
                    t.tickets_id,
                    t.barcode,
                    t.status,
                    t.checked_in_at,
                    e.event_name,
                    e.start_datetime,
                    v.venue_name,
                    s.sector_name,
                    st.row_no,
                    st.seat_no,
                    o.order_number,
                    c.full_name AS customer_name,
                    ROUND(COALESCE(ew.base_price, 0) * s.sector_coefficient, 2) AS price
                FROM tickets t
                JOIN event e ON e.event_id = t.event_id
                JOIN venue v ON v.venue_id = e.venue_id
                JOIN sector s ON s.sector_id = t.sector_id
                LEFT JOIN seat st ON st.seat_id = t.seat_id
                LEFT JOIN orders o ON o.order_id = t.order_id
                LEFT JOIN customer c ON c.customer_id = o.customer_id
                LEFT JOIN event_wave ew ON ew.event_id = t.event_id AND ew.rn = 1
                WHERE UPPER(t.barcode) = ? OR (? IS NOT NULL AND t.tickets_id = ?)
                """,
                (code, numeric_id, numeric_id),
            ).fetchone()

            if not row:
                return {
                    "valid": False,
                    "outcome": "not_found",
                    "message": f"Квиток зі штрихкодом «{raw_code.strip()}» не знайдено в базі даних.",
                    "ticket": None,
                }

            ticket = dict(row)
            status = ticket["status"]

            if status == "проданий":
                if redeem:
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute(
                        "UPDATE tickets SET status = 'погашений', checked_in_at = ? WHERE tickets_id = ?",
                        (now_str, ticket["tickets_id"]),
                    )
                    ticket["status"] = "погашений"
                    ticket["checked_in_at"] = now_str
                    return {
                        "valid": True,
                        "outcome": "redeemed",
                        "message": f"Прохід дозволено! Квиток {ticket['barcode']} погашено о {now_str}.",
                        "ticket": ticket,
                    }
                return {
                    "valid": True,
                    "outcome": "valid_not_redeemed",
                    "message": f"Квиток {ticket['barcode']} дійсний (статус: проданий).",
                    "ticket": ticket,
                }

            if status == "погашений":
                return {
                    "valid": False,
                    "outcome": "already_redeemed",
                    "message": f"Увага! Квиток {ticket['barcode']} уже погашено раніше ({ticket['checked_in_at'] or 'час не вказано'}).",
                    "ticket": ticket,
                }

            return {
                "valid": False,
                "outcome": "not_paid",
                "message": f"Вхід заборонено: квиток {ticket['barcode']} має статус «{status}» (не оплачений).",
                "ticket": ticket,
            }
    finally:
        conn.close()


def get_sample_barcodes() -> list[dict]:
    with open_db() as conn:
        rows = conn.execute(
            """
            SELECT t.barcode, t.status, t.checked_in_at, e.event_name, s.sector_name
            FROM tickets t
            JOIN event e ON e.event_id = t.event_id
            JOIN sector s ON s.sector_id = t.sector_id
            ORDER BY
                CASE t.status
                    WHEN 'проданий' THEN 0
                    WHEN 'погашений' THEN 1
                    WHEN 'заброньований' THEN 2
                    ELSE 3
                END,
                t.tickets_id
            LIMIT 12
            """
        ).fetchall()
        return [dict(r) for r in rows]
