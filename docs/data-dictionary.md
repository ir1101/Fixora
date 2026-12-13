# Data dictionary

Owner: Shravya Sinha (analysis and data modeller). WBS 3.2. Status: version 0.3, Week 7 (13 December 2026). Version 0.2 brought it in line with SRS v1.0; version 0.3 applies the findings of the Week 7 design review by Dheeraj Rao (chapter 6, section 6.8).

This file decides every entity and attribute name. The DFDs, ER diagram, class diagram, database tables and prototype code all use these names exactly. Change a name here first, then in every diagram and chapter in the same commit.

## Naming conventions

| Item | Convention | Example |
| --- | --- | --- |
| Entity, class and table | Singular, PascalCase | `JobCard` |
| Attribute and column | snake_case | `promised_date` |
| Primary key | `<entity>_id`, integer, generated | `job_id` |
| Foreign key | Same name as the primary key it refers to, unless a role name is clearer | `customer_id`, `assigned_technician_id` |
| Money | Decimal, 2 places, Indian rupees. Stored in the database as whole paise (chapter 6, section 6.5.3) | `unit_price` |
| Rate | Decimal, 2 places, per cent. Stored in the database as hundredths of a per cent | `gst_rate` |
| Date and time | ISO 8601 | `2027-01-15 10:30` |

Key: PK primary key, FK foreign key, M mandatory, O optional.

**Derived values are worked out, not stored.** Totals, GST amounts, free stock and whether a job is late follow from other attributes, so they are calculated when needed (business rule BR13 in chapter 4 fixes how GST is worked out and rounded). This keeps every table in third normal form (chapter 6, section 6.5). The only stored running figures are `Part.stock_quantity` and `Part.reserved_quantity`, which depend on the part alone and are changed only inside one database transaction (BR11).

## Changes in version 0.3

The Week 7 design review (chapter 6, section 6.8) checked every name against the database schema, the ER diagram, the class diagram and the DFDs with `tools/check_names.py`. All names matched. The review made the five small changes below; one attribute moves to another entity and none is added or renamed.

| Change | Reason |
| --- | --- |
| `Quote.quote_status` gains the value Replaced | A revised quote replaces the old one (relationship table below), and BR11 releases the old quote's reservations. The old quote needs a status that says it is no longer live, while it keeps the price the customer was first given. A job has at most one quote that is not Replaced |
| `QuoteItem`: one line per part on a quote | Two lines for the same part would reserve it twice; the quantity is raised instead. `PurchaseOrderItem` already had this rule |
| `Customer.phone` is stored as the 10 digits only | BR1 ignores spaces, dashes and a leading +91, 91 or 0, so the stored number is the cleaned one and search can match on it |
| `condition_notes` moves from `Device` to `JobCard` (finding D13, Week 8) | The notes record the device's state at one intake. A returning customer's device is picked from a list (finding P1), so on `Device` the notes of a new intake would overwrite those of the last one, and with them the evidence for any dispute about earlier damage |
| `Warranty`: no row when the period is none | BR20 lets the front desk choose no warranty, and a device returned unrepaired gets none, so a row with a zero-length period would mean nothing |

## Changes in version 0.2

Version 0.2 applies the SRS v1.0 decisions (chapter 4, section 4.8) and settles the open question left by version 0.1. The three new entities are change log C8.

| Change | Reason |
| --- | --- |
| New entity `InvoiceItem`: one line of a bill | Rule 46 needs a description, HSN or SAC code, quantity and taxable value for each line (BR15), and a bill for a diagnosis charge has no quote to copy lines from (BR17). An issued bill must not change when a part's details change later (BR16) |
| New entity `PurchaseOrderItem`: one part line of a reorder list | One reorder list holds many parts. Keeping them in `PurchaseOrder` would be a repeating group, which first normal form forbids. This settles the open question from version 0.1 |
| New entity `StatusAlert`: one simulated alert | UC14 records every alert as sent or failed and shows a failure on the job page (FR13, BR19, AC13.2) |
| `Quote`: `parts_total` and `total_amount` removed; `gst_rate` and `sent_at` added | The totals are derived from the lines (third normal form). The rate is kept because it may change later; `sent_at` starts the validity period (BR12) and dates price-change flags (BR21) |
| `Invoice`: `subtotal`, `gst_rate`, `gst_amount` and `total_amount` removed; `recipient_name`, `recipient_address` and `recipient_gstin` added; `invoice_number` widened to 16 characters | Amounts are derived from `InvoiceItem`. Rule 46(d) to (f) needs the customer's details on some bills, kept with the bill so that erasing the customer later does not change it (BR15, BR18). Rule 46(b) allows 16 characters |
| `Part`: `hsn_code` added | Every part line of a bill shows its HSN code (BR15) |
| `Customer`: `erased_at` added; `phone` mandatory only until the customer is erased | Personal data is removed three years after the last job (BR18) |
| Shop settings listed as configuration, not as an entity | The shop's own details and rates are one set of values, not records (see Configuration settings below) |

## Entities

The plan listed 13 entities; version 0.2 adds three line and log entities (change log C8). Increment shows when each entity is first built.

| Entity | Meaning | Increment |
| --- | --- | --- |
| Customer | A person who brings a device to the shop | 1 |
| Device | A phone, laptop or tablet owned by a customer | 1 |
| JobCard | One repair job for one device, from intake to closure | 1 |
| Staff | A user of the system: owner, front desk or technician | 1 |
| StatusLog | One recorded change of a job card's status | 1 |
| Quote | The price offered for a repair, with its approval decision | 2 |
| QuoteItem | One part line on a quote | 2 |
| Part | A spare part kept in stock | 2 |
| Supplier | A business that supplies parts | 2 |
| PurchaseOrder | A reorder list sent to one supplier | 2 |
| PurchaseOrderItem | One part line on a reorder list | 2 |
| Invoice | The tax invoice (bill) for a job | 2 |
| InvoiceItem | One line of a bill: a part, labour or a diagnosis charge | 2 |
| Payment | Money received against an invoice | 2 |
| Warranty | The warranty period given on a completed job | 3 |
| StatusAlert | One status alert sent, or tried, to a customer | 3 |

### Customer

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| customer_id | Integer | PK | M | Unique customer number |
| name | Text (100) | | M | Customer's full name; "Erased customer" once erased (BR18) |
| phone | Text (15) | Unique | M until erased | 10-digit mobile number, stored as the 10 digits only (BR1), used to find the customer and to search jobs (FR6). Cleared when the customer is erased |
| email | Text (100) | | O | For simulated alerts (FR13) |
| created_at | Date and time | | M | When the customer was registered |
| erased_at | Date and time | | O | When the personal data was removed (BR18); empty for a current customer |

Only the data the shop needs is stored (NFR8). A customer has a phone number unless `erased_at` is set.

### Device

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| device_id | Integer | PK | M | Unique device number |
| customer_id | Integer | FK | M | Owner of the device |
| device_type | Text (20) | | M | Phone, Laptop or Tablet |
| brand | Text (50) | | M | For example Samsung |
| model | Text (50) | | M | For example Galaxy A54 |
| serial_or_imei | Text (30) | | O | Serial number or IMEI number |

### JobCard

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| job_id | Integer | PK | M | Internal identifier |
| job_number | Text (12) | Unique | M | Number printed on the receipt, for example RS-2027-0001 (FR3, BR5) |
| device_id | Integer | FK | M | Device being repaired |
| received_by | Integer | FK (Staff) | M | Front desk user who created the job card |
| assigned_technician_id | Integer | FK (Staff) | O | Technician assigned to the job (FR5, BR6) |
| fault_description | Text (500) | | M | Fault as reported by the customer |
| condition_notes | Text (500) | | O | Visible damage and accessories at this intake; never an unlock code (BR9) |
| promised_date | Date | | M | Date promised to the customer, today to 90 days ahead (BR4) |
| status | Text (20) | | M | Current job status, one of the job statuses below |
| original_job_id | Integer | FK (JobCard) | O | Set when this job is a warranty return (FR12) |
| created_at | Date and time | | M | When the job card was created |
| closed_at | Date and time | | O | When the job reached Closed |

A job is late when its promised date is before today and its status is not Ready for pickup, Returned unrepaired or Closed. This is worked out, not stored.

### Staff

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| staff_id | Integer | PK | M | Unique staff number |
| name | Text (100) | | M | Staff member's name |
| username | Text (30) | Unique | M | Login name |
| password_hash | Text (255) | | M | Salted hash of the password, never plain text (NFR4) |
| role | Text (15) | | M | Owner, Front desk or Technician (FR1, BR3) |
| skills | Text (200) | | O | Technician skills, used for assignment |
| is_active | Boolean | | M | False once the staff member leaves; an inactive account cannot log in |

### StatusLog

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| status_log_id | Integer | PK | M | Unique log entry |
| job_id | Integer | FK | M | Job whose status changed |
| from_status | Text (20) | | O | Status before the change; empty for the first entry |
| to_status | Text (20) | | M | Status after the change |
| changed_by | Integer | FK (Staff) | M | Who made the change (FR4) |
| changed_at | Date and time | | M | When the change was made (FR4) |
| note | Text (300) | | O | Reason, for example the test that failed, or how the customer answered a quote (BR7, BR14) |

### Quote

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| quote_id | Integer | PK | M | Unique quote number |
| job_id | Integer | FK | M | Job the quote is for |
| prepared_by | Integer | FK (Staff) | M | Technician who prepared it (FR7) |
| labour_charge | Money | | M | Labour cost before GST |
| gst_rate | Rate | | M | GST rate when the quote was made, for example 18.00 (BR13) |
| valid_until | Date | | M | Last date the price holds: 7 days after sending unless changed (BR12) |
| quote_status | Text (15) | | M | Draft, Sent, Approved, Rejected or Replaced (by a revised quote) |
| price_change_flag | Boolean | | M | True when a part price changed after the quote was sent (FR14, BR21) |
| created_at | Date and time | | M | When the quote was started |
| sent_at | Date and time | | O | When the quote was sent; empty for a draft |
| decided_at | Date and time | | O | When the customer approved or rejected it (BR14) |

Derived, not stored: parts total (sum of quantity × unit price over the quote's items), taxable total (parts total plus labour), CGST and SGST (BR13) and the amount the customer pays.

### QuoteItem

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| quote_item_id | Integer | PK | M | Unique line number |
| quote_id | Integer | FK | M | Quote the line belongs to |
| part_id | Integer | FK | M | Part quoted |
| quantity | Integer | | M | Number of units, at least 1; one line per part on a quote |
| unit_price | Money | | M | Part price when the quote was made |
| is_reserved | Boolean | | M | True while stock is held for this line (FR9, BR11). A line of a sent quote that is not reserved is "to order" |

### Part

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| part_id | Integer | PK | M | Unique part number |
| part_name | Text (100) | | M | For example Galaxy A54 screen |
| supplier_id | Integer | FK | M | Usual supplier |
| hsn_code | Text (8) | | M | HSN code printed on bills, at least 4 digits (BR15) |
| unit_price | Money | | M | Current selling price before GST |
| stock_quantity | Integer | | M | Units on the shelf, 0 or more |
| reserved_quantity | Integer | | M | Units held for sent quotes (FR9, BR11), 0 to stock_quantity |
| reorder_level | Integer | | M | Reorder when free stock falls to this level (FR8) |
| price_changed_at | Date and time | | O | Last price change, used for FR14 |

Derived, not stored: free stock = stock_quantity − reserved_quantity.

### Supplier

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| supplier_id | Integer | PK | M | Unique supplier number |
| supplier_name | Text (100) | | M | Business name |
| phone | Text (15) | | M | Contact number |
| email | Text (100) | | O | Contact email |

### PurchaseOrder

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| purchase_order_id | Integer | PK | M | Unique reorder list number |
| supplier_id | Integer | FK | M | Supplier the list goes to (FR10) |
| created_by | Integer | FK (Staff) | M | Owner who produced the list |
| created_at | Date and time | | M | When the list was produced |
| order_status | Text (15) | | M | Draft, Sent or Received |

### PurchaseOrderItem

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| purchase_order_item_id | Integer | PK | M | Unique line number |
| purchase_order_id | Integer | FK | M | Reorder list the line belongs to |
| part_id | Integer | FK | M | Part to order; one line per part on a list |
| quantity_ordered | Integer | | M | Units asked for, at least 1 |
| quantity_received | Integer | | M | Units delivered so far, 0 until the delivery is recorded (UC10, flow 3a) |

### Invoice

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| invoice_id | Integer | PK | M | Internal identifier |
| invoice_number | Text (16) | Unique | M | Consecutive number, unique in the financial year, for example INV-2627-0001 (BR15) |
| job_id | Integer | FK, Unique | M | Job being billed (FR11); one bill per job |
| issued_by | Integer | FK (Staff) | M | Front desk user who issued the bill |
| issued_at | Date and time | | M | When the bill was issued; its date is the invoice date |
| recipient_name | Text (100) | | O | Printed when the bill is ₹50,000 or more, or the customer asks (rule 46(e), (f)) |
| recipient_address | Text (200) | | O | As recipient_name |
| recipient_gstin | Text (15) | | O | When the customer is a registered business (rule 46(d)) |

Derived, not stored: taxable value, CGST, SGST and total, from the invoice's items (BR13). An issued invoice and its items are never changed or deleted (BR16).

### InvoiceItem

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| invoice_item_id | Integer | PK | M | Unique line number |
| invoice_id | Integer | FK | M | Bill the line belongs to |
| line_type | Text (10) | | M | Part, Labour or Diagnosis |
| part_id | Integer | FK | O | Part sold, for a Part line only |
| description | Text (100) | | M | As printed, for example "Galaxy A54 screen" or "Labour: screen replacement" |
| hsn_or_sac | Text (8) | | M | HSN code for a part, SAC for labour or diagnosis (BR15) |
| quantity | Integer | | M | Units, at least 1 |
| unit_price | Money | | M | Price per unit before GST; 0.00 for work under warranty |
| gst_rate | Rate | | M | GST rate charged on the line, split equally into CGST and SGST |

The description, code, price and rate are copied onto the line when the bill is issued, so the bill stays as printed (BR16).

### Payment

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| payment_id | Integer | PK | M | Unique payment number |
| invoice_id | Integer | FK | M | Invoice being paid |
| amount | Money | | M | Amount received, more than 0 |
| payment_mode | Text (10) | | M | Cash, UPI or Card (FR11); no online payment |
| received_by | Integer | FK (Staff) | M | Front desk user who took the payment |
| paid_at | Date and time | | M | When the payment was taken |

### Warranty

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| warranty_id | Integer | PK | M | Unique warranty number |
| job_id | Integer | FK, Unique | M | Completed job the warranty covers (FR12) |
| start_date | Date | | M | The bill date (BR20) |
| end_date | Date | | M | Last day of cover: start date plus the chosen period |
| terms | Text (300) | | O | What the warranty covers, as printed on the bill |

A job billed with no warranty (BR20) has no Warranty row.

### StatusAlert

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| status_alert_id | Integer | PK | M | Unique alert number |
| status_log_id | Integer | FK, Unique | M | The status change that caused the alert (BR19); gives the job |
| channel | Text (10) | | M | SMS, WhatsApp or Email (FR13) |
| message | Text (160) | | M | Job number, new status and the shop's phone number only (BR19) |
| alert_status | Text (10) | | M | Sent or Failed |
| sent_at | Date and time | | M | When the alert was sent or tried |

The alert holds no phone number or email: the customer's details are looked up when it is sent, so erasing a customer leaves no copy behind (BR18).

## Relationships

| Relationship | Cardinality |
| --- | --- |
| Customer owns Device | 1 to many (at least one) |
| Device has JobCard | 1 to many |
| Staff (front desk) receives JobCard | 1 to many |
| Staff (technician) is assigned JobCard | 1 to many, optional |
| JobCard has StatusLog | 1 to many (at least one) |
| Staff changes StatusLog | 1 to many |
| StatusLog causes StatusAlert | 1 to 0 or 1 |
| JobCard has Quote | 1 to many (a revised quote replaces the old one, which becomes Replaced) |
| Staff (technician) prepares Quote | 1 to many |
| Quote contains QuoteItem | 1 to many |
| Part appears in QuoteItem | 1 to many |
| Supplier supplies Part | 1 to many |
| Supplier receives PurchaseOrder | 1 to many |
| Staff (owner) creates PurchaseOrder | 1 to many |
| PurchaseOrder contains PurchaseOrderItem | 1 to many (at least one) |
| Part appears in PurchaseOrderItem | 1 to many |
| JobCard has Invoice | 1 to 0 or 1 |
| Staff (front desk) issues Invoice | 1 to many |
| Invoice contains InvoiceItem | 1 to many (at least one) |
| Part appears in InvoiceItem | 1 to many, optional |
| Invoice has Payment | 1 to many |
| Staff (front desk) receives Payment | 1 to many |
| JobCard has Warranty | 1 to 0 or 1 |
| JobCard is a warranty return of JobCard | many to 0 or 1 |

## Domain values

### Job status (`JobCard.status`, `StatusLog.from_status`, `StatusLog.to_status`)

Received, Diagnosing, Quote sent, Awaiting parts, In repair, Testing, Ready for pickup, Returned unrepaired, Closed.

The allowed transitions are in chapter 4, section 4.3.1 and `diagrams/06-state-job-card.puml`.

### Other value lists

| Attribute | Values |
| --- | --- |
| Staff.role | Owner, Front desk, Technician |
| Device.device_type | Phone, Laptop, Tablet |
| Quote.quote_status | Draft, Sent, Approved, Rejected, Replaced |
| PurchaseOrder.order_status | Draft, Sent, Received |
| InvoiceItem.line_type | Part, Labour, Diagnosis |
| Payment.payment_mode | Cash, UPI, Card |
| StatusAlert.channel | SMS, WhatsApp, Email |
| StatusAlert.alert_status | Sent, Failed |

## Configuration settings

The shop's own details and rates are one set of values, set when RSMS is installed and changed by the owner (BR3). They are kept in a settings file beside the database, not in a table, and the daily backup copies both (NFR3). Increment 1 uses shop_name, shop_address, shop_phone and diagnosis_charge, which the owner edits on the Settings page, and retention_years and session_hours, which keep their defaults.

| Setting | Type | Default | Used by |
| --- | --- | --- | --- |
| shop_name | Text (100) | (set at installation) | Receipt and bill (BR10, BR15) |
| shop_address | Text (200) | (set at installation) | Receipt and bill |
| shop_phone | Text (15) | (set at installation) | Receipt, bill and alerts (BR19) |
| shop_gstin | Text (15) | (set at installation) | Bill (BR15) |
| shop_state | Text (40) | Telangana (36) | Bill: state name and code |
| gst_rate | Rate | 18.00 | Quote and bill (BR13, assumption A3) |
| sac_phone | Text (8) | 998716 | Labour and diagnosis lines for phones and tablets (BR15) |
| sac_laptop | Text (8) | 998713 | Labour and diagnosis lines for laptops (BR15) |
| diagnosis_charge | Money | 0.00 | Receipt and bill for a device returned unrepaired (BR17) |
| quote_valid_days | Integer | 7 | Quote valid-until date (BR12) |
| warranty_periods | List of integers (days) | 0, 30, 90, 180 | Bill (BR20) |
| warranty_terms | Text (300) | The terms in BR20 | Bill (BR20) |
| retention_years | Integer | 3 | Erasing old customers (BR18) |
| session_hours | Integer | 12 | Login session length (NFR4) |

## Data stores (DFD level 1)

| Data store | Entities it holds |
| --- | --- |
| D1 Customers | Customer, Device |
| D2 Jobs | JobCard, StatusLog, Quote, QuoteItem, Warranty, StatusAlert |
| D3 Parts | Part, PurchaseOrder, PurchaseOrderItem |
| D4 Suppliers | Supplier |
| D5 Invoices | Invoice, InvoiceItem, Payment |

Staff records are not a DFD data store. Logging in (FR1) controls who may use each process rather than transforming repair data, so the DFDs leave it out, as they leave out the configuration settings; the analysis chapter (section 5.2) explains this.
