# Data dictionary

Owner: Shravya Sinha (analysis and data modeller). WBS 3.2. Status: seed draft, to be reviewed by Dheeraj Rao in the Week 7 design review.

This file decides every entity and attribute name. The DFDs, ER diagram, class diagram, database tables and prototype code all use these names exactly. Change a name here first, then in every diagram and chapter in the same commit.

## Naming conventions

| Item | Convention | Example |
| --- | --- | --- |
| Entity, class and table | Singular, PascalCase | `JobCard` |
| Attribute and column | snake_case | `promised_date` |
| Primary key | `<entity>_id`, integer, generated | `job_id` |
| Foreign key | Same name as the primary key it refers to, unless a role name is clearer | `customer_id`, `assigned_technician_id` |
| Money | Decimal, 2 places, Indian rupees | `total_amount` |
| Date and time | ISO 8601 | `2027-01-15 10:30` |

Key: PK primary key, FK foreign key, M mandatory, O optional.

## Entities

The 13 entities come from the ER diagram list in the plan. Increment shows when each entity is first built.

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
| Invoice | The bill for a job, with GST | 2 |
| Payment | Money received against an invoice | 2 |
| Warranty | The warranty period given on a completed job | 3 |

### Customer

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| customer_id | Integer | PK | M | Unique customer number |
| name | Text (100) | | M | Customer's full name |
| phone | Text (15) | Unique | M | Mobile number, used to find the customer and to search jobs (FR6) |
| email | Text (100) | | O | For simulated alerts (FR13) |
| created_at | Date and time | | M | When the customer was registered |

Only the data the shop needs is stored (NFR8).

### Device

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| device_id | Integer | PK | M | Unique device number |
| customer_id | Integer | FK | M | Owner of the device |
| device_type | Text (20) | | M | Phone, Laptop or Tablet |
| brand | Text (50) | | M | For example Samsung |
| model | Text (50) | | M | For example Galaxy A54 |
| serial_or_imei | Text (30) | | O | Serial number or IMEI number |
| condition_notes | Text (500) | | O | Visible damage and accessories at intake |

### JobCard

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| job_id | Integer | PK | M | Internal identifier |
| job_number | Text (12) | Unique | M | Number printed on the receipt, for example RS-2027-0001 (FR3) |
| device_id | Integer | FK | M | Device being repaired |
| received_by | Integer | FK (Staff) | M | Front desk user who created the job card |
| assigned_technician_id | Integer | FK (Staff) | O | Technician assigned to the job (FR5) |
| fault_description | Text (500) | | M | Fault as reported by the customer |
| promised_date | Date | | M | Date promised to the customer |
| status | Text (20) | | M | Current job status, one of the job statuses below |
| original_job_id | Integer | FK (JobCard) | O | Set when this job is a warranty return (FR12) |
| created_at | Date and time | | M | When the job card was created |
| closed_at | Date and time | | O | When the job reached Closed |

### Staff

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| staff_id | Integer | PK | M | Unique staff number |
| name | Text (100) | | M | Staff member's name |
| username | Text (30) | Unique | M | Login name |
| password_hash | Text (255) | | M | Hashed password, never plain text (NFR4) |
| role | Text (15) | | M | Owner, Front desk or Technician (FR1) |
| skills | Text (200) | | O | Technician skills, used for assignment |
| is_active | Boolean | | M | False once the staff member leaves |

### StatusLog

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| status_log_id | Integer | PK | M | Unique log entry |
| job_id | Integer | FK | M | Job whose status changed |
| from_status | Text (20) | | O | Status before the change; empty for the first entry |
| to_status | Text (20) | | M | Status after the change |
| changed_by | Integer | FK (Staff) | M | Who made the change (FR4) |
| changed_at | Date and time | | M | When the change was made (FR4) |
| note | Text (300) | | O | Reason, for example the test that failed |

### Quote

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| quote_id | Integer | PK | M | Unique quote number |
| job_id | Integer | FK | M | Job the quote is for |
| prepared_by | Integer | FK (Staff) | M | Technician who prepared it (FR7) |
| labour_charge | Money | | M | Labour cost |
| parts_total | Money | | M | Sum of the quote items |
| total_amount | Money | | M | labour_charge plus parts_total, before GST |
| valid_until | Date | | M | Last date the price holds |
| quote_status | Text (15) | | M | Draft, Sent, Approved or Rejected |
| price_change_flag | Boolean | | M | True when a part price changed after the quote was sent (FR14) |
| created_at | Date and time | | M | When the quote was prepared |
| decided_at | Date and time | | O | When the customer approved or rejected it |

### QuoteItem

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| quote_item_id | Integer | PK | M | Unique line number |
| quote_id | Integer | FK | M | Quote the line belongs to |
| part_id | Integer | FK | M | Part quoted |
| quantity | Integer | | M | Number of units, at least 1 |
| unit_price | Money | | M | Part price when the quote was made |
| is_reserved | Boolean | | M | True while stock is held for this line (FR9) |

### Part

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| part_id | Integer | PK | M | Unique part number |
| part_name | Text (100) | | M | For example Galaxy A54 screen |
| supplier_id | Integer | FK | M | Usual supplier |
| unit_price | Money | | M | Current selling price |
| stock_quantity | Integer | | M | Units on the shelf |
| reserved_quantity | Integer | | M | Units held for sent quotes (FR9) |
| reorder_level | Integer | | M | Reorder when free stock falls to this level (FR8) |
| price_changed_at | Date and time | | O | Last price change, used for FR14 |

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

Open question for the Week 7 design review: one purchase order lists many parts, so third normal form needs a line entity (for example `PurchaseOrderItem`). It is not in the plan's entity list, so the team must agree it and log it in `change-log.md` before it is added.

### Invoice

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| invoice_id | Integer | PK | M | Internal identifier |
| invoice_number | Text (15) | Unique | M | Number printed on the bill |
| job_id | Integer | FK | M | Job being billed (FR11) |
| issued_by | Integer | FK (Staff) | M | Front desk user who generated the bill |
| subtotal | Money | | M | Amount before GST |
| gst_rate | Decimal | | M | GST rate applied, for example 18.00 |
| gst_amount | Money | | M | subtotal × gst_rate ÷ 100 |
| total_amount | Money | | M | subtotal plus gst_amount |
| issued_at | Date and time | | M | When the bill was generated |

### Payment

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| payment_id | Integer | PK | M | Unique payment number |
| invoice_id | Integer | FK | M | Invoice being paid |
| amount | Money | | M | Amount received |
| payment_mode | Text (10) | | M | Cash, UPI or Card (FR11); no online payment |
| received_by | Integer | FK (Staff) | M | Front desk user who took the payment |
| paid_at | Date and time | | M | When the payment was taken |

### Warranty

| Attribute | Type | Key | M/O | Description |
| --- | --- | --- | --- | --- |
| warranty_id | Integer | PK | M | Unique warranty number |
| job_id | Integer | FK | M | Completed job the warranty covers (FR12) |
| start_date | Date | | M | Usually the collection date |
| end_date | Date | | M | Last day of cover |
| terms | Text (300) | | O | What the warranty covers |

## Relationships

| Relationship | Cardinality |
| --- | --- |
| Customer owns Device | 1 to many (at least one) |
| Device has JobCard | 1 to many |
| Staff (front desk) receives JobCard | 1 to many |
| Staff (technician) is assigned JobCard | 1 to many, optional |
| JobCard has StatusLog | 1 to many |
| Staff changes StatusLog | 1 to many |
| JobCard has Quote | 1 to many (a revised quote replaces the old one) |
| Staff (technician) prepares Quote | 1 to many |
| Quote contains QuoteItem | 1 to many |
| Part appears in QuoteItem | 1 to many |
| Supplier supplies Part | 1 to many |
| Supplier receives PurchaseOrder | 1 to many |
| Staff (owner) creates PurchaseOrder | 1 to many |
| JobCard has Invoice | 1 to 0 or 1 |
| Staff (front desk) issues Invoice | 1 to many |
| Invoice has Payment | 1 to many |
| Staff (front desk) receives Payment | 1 to many |
| JobCard has Warranty | 1 to 0 or 1 |
| JobCard is a warranty return of JobCard | many to 0 or 1 |

## Domain values

### Job status (`JobCard.status`, `StatusLog.from_status`, `StatusLog.to_status`)

Received, Diagnosing, Quote sent, Awaiting parts, In repair, Testing, Ready for pickup, Returned unrepaired, Closed.

The allowed transitions are in `docs/project-plan.md` and `diagrams/06-state-job-card.puml`.

### Other value lists

| Attribute | Values |
| --- | --- |
| Staff.role | Owner, Front desk, Technician |
| Device.device_type | Phone, Laptop, Tablet |
| Quote.quote_status | Draft, Sent, Approved, Rejected |
| PurchaseOrder.order_status | Draft, Sent, Received |
| Payment.payment_mode | Cash, UPI, Card |

## Data stores (DFD level 1)

| Data store | Entities it holds |
| --- | --- |
| D1 Customers | Customer, Device |
| D2 Jobs | JobCard, StatusLog, Quote, QuoteItem, Warranty |
| D3 Parts | Part, PurchaseOrder |
| D4 Suppliers | Supplier |
| D5 Invoices | Invoice, Payment |

Staff records sit outside the five DFD stores; the analysis chapter should say whether they appear as a sixth store or as part of the login process.
