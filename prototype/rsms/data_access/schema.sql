-- RSMS prototype schema (Increment 1 tables only).
-- Table and column names follow docs/data-dictionary.md exactly.

DROP TABLE IF EXISTS StatusLog;
DROP TABLE IF EXISTS JobCard;
DROP TABLE IF EXISTS Device;
DROP TABLE IF EXISTS Customer;
DROP TABLE IF EXISTS Staff;

CREATE TABLE Staff (
    staff_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL CHECK (length(name) <= 100),
    username      TEXT    NOT NULL UNIQUE CHECK (length(username) <= 30),
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL CHECK (role IN ('Owner', 'Front desk', 'Technician')),
    skills        TEXT    CHECK (skills IS NULL OR length(skills) <= 200),
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE Customer (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL CHECK (length(name) <= 100),
    phone       TEXT NOT NULL UNIQUE CHECK (length(phone) <= 15),
    email       TEXT CHECK (email IS NULL OR length(email) <= 100),
    created_at  TEXT NOT NULL
);

CREATE TABLE Device (
    device_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id     INTEGER NOT NULL REFERENCES Customer (customer_id),
    device_type     TEXT    NOT NULL CHECK (device_type IN ('Phone', 'Laptop', 'Tablet')),
    brand           TEXT    NOT NULL CHECK (length(brand) <= 50),
    model           TEXT    NOT NULL CHECK (length(model) <= 50),
    serial_or_imei  TEXT    CHECK (serial_or_imei IS NULL OR length(serial_or_imei) <= 30),
    condition_notes TEXT    CHECK (condition_notes IS NULL OR length(condition_notes) <= 500)
);

CREATE TABLE JobCard (
    job_id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    job_number             TEXT    NOT NULL UNIQUE CHECK (length(job_number) <= 12),
    device_id              INTEGER NOT NULL REFERENCES Device (device_id),
    received_by            INTEGER NOT NULL REFERENCES Staff (staff_id),
    assigned_technician_id INTEGER REFERENCES Staff (staff_id),
    fault_description      TEXT    NOT NULL CHECK (length(fault_description) <= 500),
    promised_date          TEXT    NOT NULL,
    status                 TEXT    NOT NULL CHECK (status IN (
                               'Received', 'Diagnosing', 'Quote sent', 'Awaiting parts', 'In repair',
                               'Testing', 'Ready for pickup', 'Returned unrepaired', 'Closed')),
    original_job_id        INTEGER REFERENCES JobCard (job_id),
    created_at             TEXT    NOT NULL,
    closed_at              TEXT
);

CREATE TABLE StatusLog (
    status_log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id        INTEGER NOT NULL REFERENCES JobCard (job_id),
    from_status   TEXT,
    to_status     TEXT    NOT NULL,
    changed_by    INTEGER NOT NULL REFERENCES Staff (staff_id),
    changed_at    TEXT    NOT NULL,
    note          TEXT    CHECK (note IS NULL OR length(note) <= 300)
);

-- Indexes for job search (FR6, NFR1).
CREATE INDEX idx_jobcard_status ON JobCard (status);
CREATE INDEX idx_jobcard_device ON JobCard (device_id);
CREATE INDEX idx_device_customer ON Device (customer_id);
CREATE INDEX idx_statuslog_job ON StatusLog (job_id);
