-- RSMS database schema, all three increments (16 tables in third normal form).
-- Owner: Shravya Sinha. WBS 4.2 (Week 7). Design chapter 6, section 6.5.
--
-- Every table and column name is taken from docs/data-dictionary.md (version 0.3).
-- tools/check_names.py checks this file against the data dictionary, the ER diagram,
-- the class diagram and the prototype schema (risk R2).
--
-- Physical design rules (section 6.5.3):
--   * Money columns hold whole paise as INTEGER: Rs 4,200.00 is stored as 420000.
--     SQLite has no exact decimal type, and a floating-point number cannot hold
--     every paisa exactly. The data access layer converts to Python Decimal rupees.
--   * Rate columns hold hundredths of a per cent as INTEGER: 18.00% is stored as 1800.
--   * Dates are ISO 8601 text (YYYY-MM-DD); dates with times are YYYY-MM-DD HH:MM:SS.
--   * Booleans are INTEGER 0 or 1.
--   * Each connection runs PRAGMA foreign_keys = ON. No foreign key cascades: records
--     are never deleted, and a customer is erased by clearing fields (BR18).
--   * Derived values (totals, GST, free stock, late jobs) are not stored (BR13).

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------------
-- Increment 1: customers, devices, jobs, staff and status history
-- ---------------------------------------------------------------------------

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

-- ---------------------------------------------------------------------------
-- Increment 2: quotes, parts, suppliers, reorder lists and bills
-- ---------------------------------------------------------------------------

CREATE TABLE Supplier (
    supplier_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL CHECK (length(supplier_name) BETWEEN 1 AND 100),
    phone         TEXT NOT NULL CHECK (length(phone) BETWEEN 1 AND 15),
    email         TEXT CHECK (email IS NULL OR length(email) <= 100)
);

CREATE TABLE Part (
    part_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    part_name         TEXT    NOT NULL CHECK (length(part_name) BETWEEN 1 AND 100),
    supplier_id       INTEGER NOT NULL REFERENCES Supplier (supplier_id),
    hsn_code          TEXT    NOT NULL CHECK (length(hsn_code) BETWEEN 4 AND 8
                                              AND hsn_code NOT GLOB '*[^0-9]*'),
    unit_price        INTEGER NOT NULL CHECK (unit_price >= 0),
    stock_quantity    INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    reserved_quantity INTEGER NOT NULL DEFAULT 0
                              CHECK (reserved_quantity BETWEEN 0 AND stock_quantity),
    reorder_level     INTEGER NOT NULL DEFAULT 0 CHECK (reorder_level >= 0),
    price_changed_at  TEXT    CHECK (price_changed_at IS NULL OR datetime(price_changed_at) IS NOT NULL)
);

CREATE TABLE Quote (
    quote_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id            INTEGER NOT NULL REFERENCES JobCard (job_id),
    prepared_by       INTEGER NOT NULL REFERENCES Staff (staff_id),
    labour_charge     INTEGER NOT NULL CHECK (labour_charge >= 0),
    gst_rate          INTEGER NOT NULL CHECK (gst_rate BETWEEN 0 AND 10000),
    valid_until       TEXT    NOT NULL CHECK (valid_until IS date(valid_until)),
    quote_status      TEXT    NOT NULL DEFAULT 'Draft'
                              CHECK (quote_status IN ('Draft', 'Sent', 'Approved', 'Rejected', 'Replaced')),
    price_change_flag INTEGER NOT NULL DEFAULT 0 CHECK (price_change_flag IN (0, 1)),
    created_at        TEXT    NOT NULL CHECK (datetime(created_at) IS NOT NULL),
    sent_at           TEXT    CHECK (sent_at IS NULL OR datetime(sent_at) IS NOT NULL),
    decided_at        TEXT    CHECK (decided_at IS NULL OR datetime(decided_at) IS NOT NULL),
    CHECK (quote_status = 'Draft' OR sent_at IS NOT NULL),
    CHECK ((quote_status IN ('Approved', 'Rejected')) = (decided_at IS NOT NULL))
);

CREATE TABLE QuoteItem (
    quote_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    quote_id      INTEGER NOT NULL REFERENCES Quote (quote_id),
    part_id       INTEGER NOT NULL REFERENCES Part (part_id),
    quantity      INTEGER NOT NULL CHECK (quantity >= 1),
    unit_price    INTEGER NOT NULL CHECK (unit_price >= 0),
    is_reserved   INTEGER NOT NULL DEFAULT 0 CHECK (is_reserved IN (0, 1)),
    UNIQUE (quote_id, part_id)
);

CREATE TABLE PurchaseOrder (
    purchase_order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id       INTEGER NOT NULL REFERENCES Supplier (supplier_id),
    created_by        INTEGER NOT NULL REFERENCES Staff (staff_id),
    created_at        TEXT    NOT NULL CHECK (datetime(created_at) IS NOT NULL),
    order_status      TEXT    NOT NULL DEFAULT 'Draft'
                              CHECK (order_status IN ('Draft', 'Sent', 'Received'))
);

CREATE TABLE PurchaseOrderItem (
    purchase_order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    purchase_order_id      INTEGER NOT NULL REFERENCES PurchaseOrder (purchase_order_id),
    part_id                INTEGER NOT NULL REFERENCES Part (part_id),
    quantity_ordered       INTEGER NOT NULL CHECK (quantity_ordered >= 1),
    quantity_received      INTEGER NOT NULL DEFAULT 0 CHECK (quantity_received >= 0),
    UNIQUE (purchase_order_id, part_id)
);

CREATE TABLE Invoice (
    invoice_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number    TEXT    NOT NULL UNIQUE CHECK (length(invoice_number) BETWEEN 1 AND 16),
    job_id            INTEGER NOT NULL UNIQUE REFERENCES JobCard (job_id),
    issued_by         INTEGER NOT NULL REFERENCES Staff (staff_id),
    issued_at         TEXT    NOT NULL CHECK (datetime(issued_at) IS NOT NULL),
    recipient_name    TEXT    CHECK (recipient_name IS NULL OR length(recipient_name) <= 100),
    recipient_address TEXT    CHECK (recipient_address IS NULL OR length(recipient_address) <= 200),
    recipient_gstin   TEXT    CHECK (recipient_gstin IS NULL OR length(recipient_gstin) = 15)
);

CREATE TABLE InvoiceItem (
    invoice_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id      INTEGER NOT NULL REFERENCES Invoice (invoice_id),
    line_type       TEXT    NOT NULL CHECK (line_type IN ('Part', 'Labour', 'Diagnosis')),
    part_id         INTEGER REFERENCES Part (part_id),
    description     TEXT    NOT NULL CHECK (length(description) BETWEEN 1 AND 100),
    hsn_or_sac      TEXT    NOT NULL CHECK (length(hsn_or_sac) BETWEEN 4 AND 8
                                            AND hsn_or_sac NOT GLOB '*[^0-9]*'),
    quantity        INTEGER NOT NULL CHECK (quantity >= 1),
    unit_price      INTEGER NOT NULL CHECK (unit_price >= 0),
    gst_rate        INTEGER NOT NULL CHECK (gst_rate BETWEEN 0 AND 10000),
    CHECK ((line_type = 'Part') = (part_id IS NOT NULL))
);

CREATE TABLE Payment (
    payment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id   INTEGER NOT NULL REFERENCES Invoice (invoice_id),
    amount       INTEGER NOT NULL CHECK (amount > 0),
    payment_mode TEXT    NOT NULL CHECK (payment_mode IN ('Cash', 'UPI', 'Card')),
    received_by  INTEGER NOT NULL REFERENCES Staff (staff_id),
    paid_at      TEXT    NOT NULL CHECK (datetime(paid_at) IS NOT NULL)
);

-- ---------------------------------------------------------------------------
-- Increment 3: warranty and status alerts
-- ---------------------------------------------------------------------------

CREATE TABLE Warranty (
    warranty_id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id      INTEGER NOT NULL UNIQUE REFERENCES JobCard (job_id),
    start_date  TEXT    NOT NULL CHECK (start_date IS date(start_date)),
    end_date    TEXT    NOT NULL CHECK (end_date IS date(end_date) AND end_date > start_date),
    terms       TEXT    CHECK (terms IS NULL OR length(terms) <= 300)
);

CREATE TABLE StatusAlert (
    status_alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
    status_log_id   INTEGER NOT NULL UNIQUE REFERENCES StatusLog (status_log_id),
    channel         TEXT    NOT NULL CHECK (channel IN ('SMS', 'WhatsApp', 'Email')),
    message         TEXT    NOT NULL CHECK (length(message) BETWEEN 1 AND 160),
    alert_status    TEXT    NOT NULL CHECK (alert_status IN ('Sent', 'Failed')),
    sent_at         TEXT    NOT NULL CHECK (datetime(sent_at) IS NOT NULL)
);

-- ---------------------------------------------------------------------------
-- Indexes: one for each search and join the use cases need (NFR1)
-- ---------------------------------------------------------------------------

CREATE INDEX idx_device_customer   ON Device (customer_id);
CREATE INDEX idx_jobcard_device    ON JobCard (device_id);
CREATE INDEX idx_jobcard_status    ON JobCard (status, promised_date);
CREATE INDEX idx_jobcard_tech      ON JobCard (assigned_technician_id);
CREATE INDEX idx_statuslog_job     ON StatusLog (job_id);
CREATE INDEX idx_part_supplier     ON Part (supplier_id);
CREATE INDEX idx_quote_job         ON Quote (job_id);
CREATE INDEX idx_quoteitem_part    ON QuoteItem (part_id);
CREATE INDEX idx_poitem_part       ON PurchaseOrderItem (part_id);
CREATE INDEX idx_invoiceitem_inv   ON InvoiceItem (invoice_id);
CREATE INDEX idx_payment_invoice   ON Payment (invoice_id);

-- A job has at most one quote that has not been replaced by a revised one.
CREATE UNIQUE INDEX uq_quote_live_per_job ON Quote (job_id) WHERE quote_status <> 'Replaced';

-- ---------------------------------------------------------------------------
-- Triggers: records the law or the business rules say must never change
-- ---------------------------------------------------------------------------

-- BR7 and FR4: the status history is a record of what happened.
CREATE TRIGGER trg_statuslog_no_update BEFORE UPDATE ON StatusLog
BEGIN SELECT RAISE(ABORT, 'Status history cannot be changed (BR7).'); END;
CREATE TRIGGER trg_statuslog_no_delete BEFORE DELETE ON StatusLog
BEGIN SELECT RAISE(ABORT, 'Status history cannot be deleted (BR7).'); END;

-- BR16 and CGST Act section 36: an issued bill, its lines and its payments never change.
CREATE TRIGGER trg_invoice_no_update BEFORE UPDATE ON Invoice
BEGIN SELECT RAISE(ABORT, 'An issued bill cannot be changed (BR16).'); END;
CREATE TRIGGER trg_invoice_no_delete BEFORE DELETE ON Invoice
BEGIN SELECT RAISE(ABORT, 'An issued bill cannot be deleted (BR16).'); END;
CREATE TRIGGER trg_invoiceitem_no_update BEFORE UPDATE ON InvoiceItem
BEGIN SELECT RAISE(ABORT, 'An issued bill cannot be changed (BR16).'); END;
CREATE TRIGGER trg_invoiceitem_no_delete BEFORE DELETE ON InvoiceItem
BEGIN SELECT RAISE(ABORT, 'An issued bill cannot be deleted (BR16).'); END;
CREATE TRIGGER trg_payment_no_update BEFORE UPDATE ON Payment
BEGIN SELECT RAISE(ABORT, 'A recorded payment cannot be changed (BR16).'); END;
CREATE TRIGGER trg_payment_no_delete BEFORE DELETE ON Payment
BEGIN SELECT RAISE(ABORT, 'A recorded payment cannot be deleted (BR16).'); END;
