-- RSMS prototype schema: the Increment 1 tables of docs/design/rsms-schema.sql.
-- Each CREATE TABLE below is copied from the design schema unchanged; tools/check_names.py and
-- tests/test_design.py fail if the two drift apart (design review finding D1, risk R2).
-- The Increment 2 and 3 tables are designed there but not built in this project.

PRAGMA foreign_keys = ON;

DROP TRIGGER IF EXISTS trg_statuslog_no_update;
DROP TRIGGER IF EXISTS trg_statuslog_no_delete;
DROP TABLE IF EXISTS StatusLog;
DROP TABLE IF EXISTS JobCard;
DROP TABLE IF EXISTS Device;
DROP TABLE IF EXISTS Customer;
DROP TABLE IF EXISTS Staff;

CREATE TABLE Staff (
    staff_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
    username      TEXT    NOT NULL UNIQUE CHECK (length(username) BETWEEN 1 AND 30),
    password_hash TEXT    NOT NULL CHECK (length(password_hash) <= 255),
    role          TEXT    NOT NULL CHECK (role IN ('Owner', 'Front desk', 'Technician')),
    skills        TEXT    CHECK (skills IS NULL OR length(skills) <= 200),
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE Customer (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
    phone       TEXT UNIQUE CHECK (phone IS NULL OR phone GLOB '[6-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]'),
    email       TEXT CHECK (email IS NULL OR length(email) <= 100),
    created_at  TEXT NOT NULL CHECK (datetime(created_at) IS NOT NULL),
    erased_at   TEXT CHECK (erased_at IS NULL OR datetime(erased_at) IS NOT NULL),
    -- BR18: a current customer has a phone number; an erased one has no personal data.
    CHECK ((erased_at IS NULL AND phone IS NOT NULL)
        OR (erased_at IS NOT NULL AND phone IS NULL AND email IS NULL))
);

CREATE TABLE Device (
    device_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id     INTEGER NOT NULL REFERENCES Customer (customer_id),
    device_type     TEXT    NOT NULL CHECK (device_type IN ('Phone', 'Laptop', 'Tablet')),
    brand           TEXT    NOT NULL CHECK (length(brand) BETWEEN 1 AND 50),
    model           TEXT    NOT NULL CHECK (length(model) BETWEEN 1 AND 50),
    serial_or_imei  TEXT    CHECK (serial_or_imei IS NULL OR length(serial_or_imei) <= 30)
);

CREATE TABLE JobCard (
    job_id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    job_number             TEXT    NOT NULL UNIQUE
                                   CHECK (job_number GLOB 'RS-[0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9]'),
    device_id              INTEGER NOT NULL REFERENCES Device (device_id),
    received_by            INTEGER NOT NULL REFERENCES Staff (staff_id),
    assigned_technician_id INTEGER REFERENCES Staff (staff_id),
    fault_description      TEXT    NOT NULL CHECK (length(fault_description) BETWEEN 1 AND 500),
    condition_notes        TEXT    CHECK (condition_notes IS NULL OR length(condition_notes) <= 500),
    promised_date          TEXT    NOT NULL CHECK (promised_date IS date(promised_date)),
    status                 TEXT    NOT NULL CHECK (status IN (
                               'Received', 'Diagnosing', 'Quote sent', 'Awaiting parts', 'In repair',
                               'Testing', 'Ready for pickup', 'Returned unrepaired', 'Closed')),
    original_job_id        INTEGER REFERENCES JobCard (job_id) CHECK (original_job_id <> job_id),
    created_at             TEXT    NOT NULL CHECK (datetime(created_at) IS NOT NULL),
    closed_at              TEXT    CHECK (closed_at IS NULL OR datetime(closed_at) IS NOT NULL),
    CHECK ((status = 'Closed') = (closed_at IS NOT NULL))
);

CREATE TABLE StatusLog (
    status_log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id        INTEGER NOT NULL REFERENCES JobCard (job_id),
    from_status   TEXT    CHECK (from_status IS NULL OR from_status IN (
                      'Received', 'Diagnosing', 'Quote sent', 'Awaiting parts', 'In repair',
                      'Testing', 'Ready for pickup', 'Returned unrepaired', 'Closed')),
    to_status     TEXT    NOT NULL CHECK (to_status IN (
                      'Received', 'Diagnosing', 'Quote sent', 'Awaiting parts', 'In repair',
                      'Testing', 'Ready for pickup', 'Returned unrepaired', 'Closed')),
    changed_by    INTEGER NOT NULL REFERENCES Staff (staff_id),
    changed_at    TEXT    NOT NULL CHECK (datetime(changed_at) IS NOT NULL),
    note          TEXT    CHECK (note IS NULL OR length(note) <= 300)
);

-- Indexes for job search (FR6, NFR1).
CREATE INDEX idx_device_customer   ON Device (customer_id);
CREATE INDEX idx_jobcard_device    ON JobCard (device_id);
CREATE INDEX idx_jobcard_status    ON JobCard (status, promised_date);
CREATE INDEX idx_jobcard_tech      ON JobCard (assigned_technician_id);
CREATE INDEX idx_statuslog_job     ON StatusLog (job_id);

-- BR7 and FR4: the status history is a record of what happened.
CREATE TRIGGER trg_statuslog_no_update BEFORE UPDATE ON StatusLog
BEGIN SELECT RAISE(ABORT, 'Status history cannot be changed (BR7).'); END;
CREATE TRIGGER trg_statuslog_no_delete BEFORE DELETE ON StatusLog
BEGIN SELECT RAISE(ABORT, 'Status history cannot be deleted (BR7).'); END;
