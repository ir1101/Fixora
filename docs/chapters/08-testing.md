# 8. Testing

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Samriddhi Shaw (tester and quality lead), with Aruhi Sharma | Parth Bagwe | 6.1 to 6.4 | Weeks 9 to 10 | Version 1.0, 13 December 2026, ahead of the baseline. Week 9: test plan (8.2), black-box test design and cases (8.3, 8.4), record sheet for the M4 review (8.5). Week 10: every case run, white-box test (8.6), defect log (8.7), results and test report (8.8, 8.9). The M4 review and the three demo checks are still to be done by the team |

## 8.1 Test approach

Test cases are written beside each requirement, an idea borrowed from the V-model: the acceptance criteria were written with the SRS in Week 4 (chapter 4, section 4.9), and each test case below names the criterion it checks. Most cases are automated with `pytest`, so the whole suite is rerun after every change as a regression test. A few criteria need a person (a timed trial, real browsers, a PC with no internet) and are checked at the M4 demo. At the same demo a stand-in shop owner (a team member who did not build the screens) reviews Increment 1 with the persona and the heuristics used for the Week 3 paper prototype (chapter 4, Appendix C; Nielsen and Molich, 1990).

| Level or technique | What it covers | WBS |
| --- | --- | --- |
| Acceptance criteria | One or more per requirement in the SRS: AC1.1 to AC15.3 and ACN1.1 to ACN8.2, written in Week 4 (chapter 4, section 4.9) | 6.1 |
| Black-box: equivalence partitioning | Valid and invalid classes for every input of the Increment 1 flows (section 8.3.1) | 6.2 |
| Black-box: boundary value analysis | Each limit tried on the edge and one step past it (section 8.3.2) | 6.2 |
| Black-box: state transition testing | Every allowed and every refused move in the job card state diagram (Figure 6.6) | 6.2 |
| White-box: basis path testing | `status_service.change_status`, with a control flow graph and cyclomatic complexity (section 8.6) | 6.3 |
| Increment review | Stand-in shop owner walkthrough and heuristic review of Increment 1 at the M4 demo (section 8.5) | 5.2 |
| Automated regression | The full `pytest` suite after every change (section 8.8) | 5.2, 6.3 |

## 8.2 Test plan

WBS 6.2, Week 9. The headings follow the test plan outline of IEEE 829 (IEEE, 2008), cut down to what a one-increment student project needs.

| Item | Detail |
| --- | --- |
| Plan identifier | RSMS-TP-1, version 1.0, 13 December 2026 |
| Items under test | The Increment 1 build in `prototype/` on the branch the team demonstrates at M4: routes, services and data access for log in, staff accounts and settings, creating a job card, updating its status, assigning a technician and searching jobs |
| Features to be tested | FR1 to FR6 through acceptance criteria AC1.1 to AC6.6; NFR1 to NFR8 where they apply to Increment 1 (ACN1.1 to ACN8.2) |
| Features not to be tested | FR7 to FR15 (Increments 2 and 3, which exist as design only); erasing old customers (BR18, a later increment); more than one shop or more than 10,000 jobs |
| Approach | Black-box cases designed with equivalence partitioning, boundary value analysis and state transitions (Myers, Sandler and Badgett, 2011), automated at service level and through the pages with Flask's test client; basis path testing of one module (Week 10); manual checks at the demo for ACN2.1, ACN3.2 and ACN6.2 |
| Pass and fail criteria | A case passes when the actual result equals the expected result. Increment 1 passes when every automated case passes, every Must acceptance criterion for FR1 to FR6 passes, and no defect of high severity is open |
| Suspension and resumption | Testing stops if the build will not start or more than a fifth of the cases fail, and starts again with the full suite once the cause is fixed |
| Severity scale | High: data lost or wrong, a security rule broken, or a flow blocked. Medium: a business rule broken but the work can still be done. Low: wording or layout |
| Test deliverables | This plan; the test design and cases (8.3, 8.4); the M4 review record (8.5); the white-box test (8.6); the defect log (8.7); the `pytest` output and the test report (8.8, 8.9) |
| Environment | Python 3.10 or later (3.13 used), Flask 3.1, SQLite, on the lab PC (Windows) and a member's laptop; Chrome, Edge and Firefox on the PC and Chrome on an Android phone; Playwright with Chromium for ACN6.1. The tests freeze the clock at 9 December 2026, 10:30, so dates give the same result on any day |
| Test data | Made by the tests themselves: the three seeded staff accounts, invented customers with phone numbers from 6000000000 to 9999999999, and up to 10,000 generated jobs for NFR1. No real customer data is used |
| Responsibilities | Samriddhi Shaw writes the plan and cases and the test report; Aruhi Sharma checks the cases against the SRS; Ishu Raj fixes defects; Parth Bagwe reviews the chapter |
| Schedule | Week 9: plan, cases and the M4 demo. Week 10: run every case, white-box test, defect log, fixes and the test report |
| Risks | The stand-in is not a real shop owner (R5); the fixed clock could hide a date fault, so the date limits are tested on both sides; time for fixes is half a week (5.3) |

## 8.3 Black-box test design

### 8.3.1 Equivalence classes

Each input is split into classes that the system should treat the same way; one value from each class is enough (Myers, Sandler and Badgett, 2011). V marks a valid class and I an invalid one.

| Input | Valid classes | Invalid classes |
| --- | --- | --- |
| Customer phone (FR2, BR1) | V1: 10 digits starting 6 to 9, typed with or without +91, a leading 0, spaces or dashes | I1: empty. I2: fewer than 10 digits. I3: more than 10 digits that are not a +91 or 0 prefix. I4: first digit 0 to 5. I5: letters |
| Customer name (BR2) | V2: 1 to 100 characters | I6: empty. I7: over 100 |
| Email | V3: empty. V4: an address with @ and a domain, up to 100 characters | I8: no @ or no domain. I9: over 100 |
| Device type | V5: Phone, Tablet or Laptop | I10: any other value |
| Brand and model | V6: 1 to 50 characters | I11: empty for a new device. I12: over 50 |
| Serial or IMEI | V7: empty, or up to 30 characters | I13: over 30 |
| Fault and condition notes (BR9) | V8: fault 1 to 500 characters; notes up to 500 | I14: fault empty. I15: over 500. I16: an unlock code, such as "PIN 1234" |
| Promised date (BR4) | V9: today to 90 days ahead | I17: before today. I18: more than 90 days ahead. I19: not a date |
| Technician at intake (BR6) | V10: none. V11: an active technician | I20: a staff member who is not a technician. I21: an unknown number |
| Earlier device (AC2.2) | V12: a device of the customer found by phone | I22: another customer's device. I23: an unknown number |
| Role creating a job (BR3) | V13: Owner or Front desk | I24: Technician |
| Next status (FR4) | V14: a status the state diagram allows from the current one | I25: a status it does not allow, including the same status. I26: an unknown status |
| Status note (BR7) | V15: up to 300 characters where none is needed. V16: 1 to 300 where BR7 needs one | I27: empty where BR7 needs one. I28: over 300 |
| Page freshness (AC4.6) | V17: no change since the page was opened | I29: the job changed since the page was opened |
| Received to Diagnosing (BR6) | V18: a technician is assigned | I30: no technician |
| Assignment (FR5) | V19: an active technician, a job before Testing, by the owner or front desk | I31: an inactive technician. I32: a job in Testing or later. I33: by a technician |
| Search text (FR6, BR8) | V20: a job number in any letter case. V21: 4 to 10 digits of a phone number, with or without a prefix. V22: empty | I34: 1 to 3 digits. I35: any other text |
| Status filter | V23: one of the nine statuses | I36: any other text |
| Technician filter | V24: a technician | I37: a staff member who is not a technician, or an unknown number |
| Late and due today (AC6.5) | V25: all, late or due today | |
| Closed jobs | V26: hidden by default. V27: shown when asked for | |
| Log in (FR1, NFR4) | V28: an active account with its password, username in any letter case | I38: wrong password. I39: unknown username. I40: inactive account. I41: no form token. I42: a session older than 12 hours |
| New password | V29: 8 to 128 characters | I43: under 8. I44: over 128 |
| New username | V30: 3 to 30 letters, digits, dots, dashes or underscores, not yet used | I45: under 3, over 30, or other characters. I46: already used, in any letter case |
| Shop name and phone (settings) | V31: name 1 to 100 characters. V32: phone empty or 6 to 15 digits, spaces, + or - | I47: name empty. I48: name over 100. I49: phone with other characters |
| Diagnosis charge (BR17) | V33: 0 to 1,00,000.00 with at most 2 decimal places, commas allowed | I50: negative. I51: over 1,00,000. I52: 3 decimal places. I53: not a number |

### 8.3.2 Boundary values

| Input | Limit | Values tried | Expected |
| --- | --- | --- | --- |
| Name, staff name, shop name | 100 characters | 100, 101 | 100 accepted, 101 refused |
| Brand, model | 50 characters | 50, 51 | Accepted, refused |
| Serial or IMEI | 30 characters | 30, 31 | Accepted, refused |
| Fault, condition notes | 500 characters | 500, 501 | Accepted, refused |
| Email | 100 characters | 100, 101 | Accepted, refused |
| Skills | 200 characters | 200, 201 | Accepted, refused |
| Status note | 300 characters | 300, 301 | Accepted, refused |
| Phone length | 10 digits | 9, 10, 11 | Refused, accepted, refused |
| Phone first digit | 6 to 9 | 5, 6, 9, 0 | Refused, accepted, accepted, refused |
| Promised date | Today to today + 90 days | −1, 0, 90, 91 days | Refused, accepted, accepted, refused |
| Phone digits in a search | 4 or more | 3, 4 | Refused, accepted |
| Password | 8 to 128 characters | 7, 8, 128, 129 | Refused, accepted, accepted, refused |
| Username | 3 to 30 characters | 2, 3, 30, 31 | Refused, accepted, accepted, refused |
| Diagnosis charge | 0 to 1,00,000.00 | −1, 0, 0.01, 1,00,000.00, 1,00,000.01 | Refused, accepted, accepted, accepted, refused |
| Rows on the job board | 200 | More than the limit | The first 200 shown, with a message that the list is cut short |
| Jobs stored (NFR1) | 10,000 | 10,000 | Every search in under 2 seconds |
| Session (NFR4) | 12 hours | Just over 12 hours | Asked to log in again |

### 8.3.3 State transitions

The job card state diagram (Figure 6.6) has nine statuses and 12 allowed moves. The other 69 status pairs (60 moves to another status and 9 to the same status) must all be refused, with nothing written to the status log. Every allowed move and every refused pair is a test case of its own (TC28, TC29), so the state diagram has full transition coverage.

## 8.4 Black-box test cases

Each case names the classes or limits it covers, the acceptance criterion it checks and the automated test that runs it (module and function in `prototype/tests`). All 61 cases were run on 13 December 2026 (Week 10 work, ahead of the baseline); the full output is in `docs/testing/test-run-2026-12-13.txt`.

| ID | Requirement and criterion | Technique | Input | Expected result | Automated test | Actual result | Pass or fail |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC01 | FR1, AC1.1 | EP: V28 | owner with the right password | Job board opens with the owner's menu | test_login: test_ac1_1_right_password_opens_board_with_role_menu | As expected | Pass |
| TC02 | FR1, AC1.2 | EP: I38, I39 | Wrong password; unknown username | The same message, "Wrong username or password.", for both | test_login: test_ac1_2_wrong_username_or_password_gives_one_message | As expected | Pass |
| TC03 | FR1, AC1.3 | EP: I40 | An inactive account with its password | Refused | test_login: test_ac1_3_inactive_account_cannot_log_in | As expected | Pass |
| TC04 | FR1 | EP: V28 | Username typed as OWNER | Logs in | test_login: test_username_is_not_case_sensitive | As expected | Pass |
| TC05 | NFR4, ACN4.3 | EP: I41 | Each form sent without its token | Refused with 400 | test_login: test_acn4_3_form_without_token_is_refused | As expected | Pass |
| TC06 | NFR4, ACN4.4 | BVA: session | A session just over 12 hours old | Sent to log in, with a message | test_login: test_acn4_4_session_older_than_12_hours_asks_to_log_in_again | As expected | Pass |
| TC07 | NFR4 | BVA: password | 7, 8, 128, 129 characters | Refused, accepted, accepted, refused | test_login: test_password_length_boundaries | As expected | Pass |
| TC08 | FR1 | BVA: username | 2, 3, 30, 31 characters | Refused, accepted, accepted, refused | test_boundaries: test_username_length_boundary | As expected | Pass |
| TC09 | FR1 | EP: I45, I46 | "owner", "OWNER", "a b" for a new account | "That username is taken." twice; the username rule once | test_login: test_new_staff_form_is_checked | As expected | Pass |
| TC10 | FR1, AC1.5 | EP: role | Front desk and technician open each owner page | Refused with 403 | test_login: test_ac1_5_owner_pages_refused_to_other_roles | As expected | Pass |
| TC11 | NFR4, ACN4.2 | EP: I24 | Technician opens New job, or posts the form | Refused with 403 | test_login: test_acn4_2_technician_cannot_take_in_devices, test_acn4_2_technician_cannot_post_a_new_job | As expected | Pass |
| TC12 | FR2, FR3, AC2.1, AC3.1 | EP: V1 to V9 | A complete valid form | Job RS-2026-0001, status Received, one status log row | test_create_job_card: test_valid_job_gets_number_status_and_first_log_entry | As expected | Pass |
| TC13 | FR3, AC3.2 | EP | The first job of a new year | The number restarts at 0001 with the new year | test_create_job_card: test_job_numbers_increase_and_restart_each_year | As expected | Pass |
| TC14 | FR2, AC2.3 | EP: V1 | "+91 98765 43210", "098765 43210", "98765-43210", "919876543210" | All stored as 9876543210 | test_create_job_card: test_phone_formats_are_normalised | As expected | Pass |
| TC15 | FR2, BR1 | EP: I1 to I5 | "", "987654321", "98765432101", "5876543210", "98765abcde" | Refused with the phone rule | test_create_job_card: test_invalid_phone_is_rejected | As expected | Pass |
| TC16 | FR2, BR1 | BVA: first digit | 6000000000, 9999999999, 5999999999, 0000000000 | Accepted, accepted, refused, refused | test_boundaries: test_phone_first_digit_boundary | As expected | Pass |
| TC17 | FR2, AC2.4 | EP: I6, I11, I14 | Name, brand, model, fault or promised date left empty | Refused, with the message beside that field and the other input kept | test_create_job_card: test_missing_mandatory_field_is_rejected, test_new_job_form_shows_errors_and_keeps_input | As expected | Pass |
| TC18 | FR2, AC2.5 | EP: I8, I10 | Email "anita@"; device type "Watch" | Both refused | test_create_job_card: test_invalid_device_type_and_email_are_rejected | As expected | Pass |
| TC19 | FR2, BR2 | BVA: text lengths | Each text field at its limit and one over | On the limit accepted, one over refused | test_create_job_card: test_text_length_limits | As expected | Pass |
| TC20 | FR2 | BVA: email | 100 and 101 characters | Accepted, refused | test_boundaries: test_email_length_boundary | As expected | Pass |
| TC21 | FR3, AC3.3 | BVA: promised date | Yesterday, today, today + 90, today + 91 | Refused, accepted, accepted, refused | test_create_job_card: test_promised_date_boundaries | As expected | Pass |
| TC22 | FR3, BR4 | EP: I19 | "31/12/2026" (not in the date format) | Refused | test_create_job_card: test_unparseable_promised_date_is_rejected | As expected | Pass |
| TC23 | FR2, BR9 | EP: I16 | "PIN 1234", "password: 4321", "unlock code 123456" in the notes; "Charging pin bent" | The first three refused; the last accepted | test_create_job_card: test_br9_unlock_code_in_notes_is_refused, test_br9_ordinary_notes_are_accepted | As expected | Pass |
| TC24 | FR2, AC2.2 | EP: V12 | Find with a registered phone, then choose an earlier device | The name and earlier devices shown; the job uses that device; each job keeps its own condition notes | test_create_job_card: test_ac2_2_find_shows_returning_customer_and_earlier_devices, test_ac2_2_earlier_device_is_reused_and_condition_kept_per_job | As expected | Pass |
| TC25 | FR2 | EP: I22, I23 | Another customer's device; device 999 | Refused | test_create_job_card: test_another_customers_device_is_refused, test_unknown_earlier_device_is_refused | As expected | Pass |
| TC26 | FR2, BR1 | EP | A registered phone typed with another name | The job goes to the registered customer and staff are told | test_create_job_card: test_reused_phone_with_another_name_is_reported | As expected | Pass |
| TC27 | FR3, AC3.4, AC3.5 | EP | Open the receipt of a saved job, then reprint it from the job page | Every BR10 item, including the diagnosis charge and the privacy notice | test_create_job_card: test_ac3_4_receipt_shows_every_br10_item, test_ac3_5_receipt_can_be_printed_again_from_the_job_page | As expected | Pass |
| TC28 | FR4, AC4.1 | State: allowed | Each of the 12 allowed moves | Status changed; one log row with who and when | test_update_status: test_every_allowed_transition_works | As expected | Pass |
| TC29 | FR4, AC4.2 | State: I25 | Each of the 69 refused pairs | Refused; nothing logged | test_update_status: test_every_disallowed_transition_is_rejected | As expected | Pass |
| TC30 | FR4 | EP: I26 | Status "Fixed" | Refused | test_update_status: test_unknown_status_is_rejected | As expected | Pass |
| TC31 | FR4, AC4.3 | EP: I30, V18 | Received to Diagnosing with no technician, then with one | Refused, then accepted | test_update_status: test_diagnosing_needs_a_technician, test_assigned_technician_starts_diagnosis | As expected | Pass |
| TC32 | FR4, AC4.4 | EP: I27 | Testing to In repair, and the two moves to Returned unrepaired, with no note | Refused | test_update_status: test_ac4_4_moves_that_need_a_note_are_refused_without_one | As expected | Pass |
| TC33 | FR4, AC4.5 | BVA: note | 300 and 301 characters | Accepted, refused | test_update_status: test_note_length_boundary | As expected | Pass |
| TC34 | FR4, AC4.6 | EP: I29 | Two pages open on one job; both saved | The second is refused and told to reload | test_update_status: test_ac4_6_second_of_two_open_pages_is_refused, test_change_made_meanwhile_by_someone_else_is_rejected | As expected | Pass |
| TC35 | FR4, AC4.7 | State | Open a job page in Testing | Only In repair and Ready for pickup offered, with a hint that In repair needs a note | test_update_status: test_ac4_7_job_page_offers_only_the_next_statuses | As expected | Pass |
| TC36 | FR4, NFR5 | State: path | Received to Closed with one rework loop | Every step logged in order | test_update_status: test_full_repair_with_rework_loop_is_logged | As expected | Pass |
| TC37 | FR5, AC5.1, AC5.3 | EP: V19 | Front desk assigns, then the owner assigns another technician | The job shows the new technician in place of the old one | test_update_status: test_ac5_1_front_desk_assigns_on_the_job_page, test_ac5_3_a_new_technician_replaces_the_old_one | As expected | Pass |
| TC38 | FR5, AC5.2 | EP: I20, I31 | A front desk user; an inactive technician | Refused | test_update_status: test_ac5_2_only_an_active_technician_can_be_assigned, test_ac5_2_inactive_technician_cannot_be_assigned | As expected | Pass |
| TC39 | FR5, AC5.4 | EP: I32 | Assign at Testing, Ready for pickup, Returned unrepaired, Closed; and at Received, Diagnosing, In repair | The first four refused, the last three accepted | test_update_status: test_ac5_4_no_assignment_from_testing_on, test_ac5_4_assignment_allowed_before_testing | As expected | Pass |
| TC40 | FR5, AC5.5 | EP: I33 | A technician posts an assignment | Refused with 403 | test_update_status: test_ac5_5_technician_cannot_assign | As expected | Pass |
| TC41 | FR6, AC6.1 | EP: V20 | "rs-2026-0002" | That job, opened directly | test_search_jobs: test_search_by_job_number_any_case, test_board_lists_jobs_and_opens_exact_job_number | As expected | Pass |
| TC42 | FR6, AC6.2 | EP: V21 | "9123456780", "4567", "+91 91234 56780" | The same job each time | test_search_jobs: test_search_by_full_partial_and_prefixed_phone | As expected | Pass |
| TC43 | FR6, BR8 | BVA: digits | "456", "4567" | Refused, found | test_boundaries: test_phone_search_needs_four_digits | As expected | Pass |
| TC44 | FR6, BR8 | EP: I34, I35 | "123", "abcd", "RS-26-1" | A message saying what can be searched | test_search_jobs: test_invalid_query_is_rejected | As expected | Pass |
| TC45 | FR6, AC6.3 | EP: V23, I36 | "Awaiting parts"; "Fixed" | Only jobs in that status; refused | test_search_jobs: test_search_by_status, test_invalid_status_is_rejected | As expected | Pass |
| TC46 | FR6, AC6.4 | EP: V24, I37 | A technician; "owner", "999", "x" | Only that technician's jobs; refused | test_search_jobs: test_ac6_4_technician_filter, test_technician_filter_must_name_a_technician | As expected | Pass |
| TC47 | FR6 | EP: V26, V27 | Search with and without "show closed" | Closed jobs only when asked for | test_search_jobs: test_closed_jobs_hidden_unless_asked_for | As expected | Pass |
| TC48 | FR6, AC6.5 | EP: V25 | Late and Due today buttons | Earliest promised date first; late jobs marked; the counts match | test_search_jobs: test_ac6_5_sorted_by_promised_date_with_late_marked, test_late_and_due_today_filters_and_counts | As expected | Pass |
| TC49 | FR6, AC6.6 | EP | A search that matches nothing | "No jobs match this search.", with the search text kept | test_search_jobs: test_ac6_6_no_match_keeps_the_search_text | As expected | Pass |
| TC50 | FR6 | BVA: rows | More jobs than the row limit | The first rows shown, with a message that the list is cut short | test_search_jobs: test_board_says_when_the_list_is_cut_short | As expected | Pass |
| TC51 | NFR1, ACN1.1 | BVA: 10,000 jobs | Search by job number, phone, status and technician | Each in under 2 seconds | test_search_jobs: test_search_within_two_seconds_with_10000_jobs | As expected | Pass |
| TC52 | BR10, BR17 | EP: I47 to I53 | Shop name empty or 101 characters; phone "call me"; charge −1, 12.345, 100000.01, NaN | Each refused | test_create_job_card: test_settings_form_is_checked | As expected | Pass |
| TC53 | BR17 | BVA: charge | 0, 0.01, 100000.00, "1,00,000" | All accepted | test_boundaries: test_diagnosis_charge_accepted_on_the_edges | As expected | Pass |
| TC54 | FR1 | BVA: staff text | Staff name 100 and 101; skills 200 and 201 | Accepted, refused | test_boundaries: test_staff_text_length_boundary | As expected | Pass |
| TC55 | NFR3, ACN3.1 | EP | Run the backup, then restore it into a new install | A dated copy; the restored system has the same jobs and accepts a log in | test_backup: test_acn3_1_backup_restores_to_a_working_system | As expected | Pass |
| TC56 | NFR5, ACN5.1, ACN5.2 | EP | A save that fails part-way; an attempt to change or delete a status log row | Nothing stored; the change refused by the database | test_design: test_acn5_1_a_save_that_fails_part_way_stores_nothing, test_acn5_2_status_history_cannot_be_changed_or_deleted | As expected | Pass |
| TC57 | NFR6, ACN6.1 | BVA: 360 pixels | Every Increment 1 page at 360 pixels wide | No sideways scrolling | test_phone_width: test_acn6_1_pages_fit_360_pixels | As expected | Pass |
| TC58 | NFR7, ACN7.1 | Inspection by script | The prototype's imports and SQL | No route imports data access; only data access runs SQL | test_design: test_acn7_1_* | As expected | Pass |
| TC59 | NFR8, ACN8.1, ACN8.2 | Inspection by script; EP | The Customer table; a receipt with no diagnosis charge | Only name, phone and email kept; the privacy notice printed | test_design: test_acn8_1_only_name_phone_and_email_are_kept_about_a_customer; test_create_job_card: test_acn8_2_receipt_with_no_charge_still_has_the_privacy_notice | As expected | Pass |
| TC60 | FR1, AC1.4 | EP | Log out, then open the job board | Sent to the log in page | test_login: test_ac1_4_log_out_ends_the_session | As expected | Pass |
| TC61 | NFR4, ACN4.1 | Inspection by script | The stored password of every account; a new install | Only a salted hash is stored, never the password; the real app uses scrypt | test_login: test_acn4_1_only_a_salted_hash_is_stored, test_acn4_1_real_app_uses_scrypt | As expected | Pass |

## 8.5 Increment 1 review at the M4 demo

WBS 5.2, Week 9. To be filled in at the demo. A team member who did not build the screens plays the persona Prakash Naidu (chapter 4, Appendix B), as in the Week 3 review; the developer watches and does not help. No real shop owner takes part (change log C5).

**Tasks.** The same kind of tasks as in Week 3, now on the working build, on the counter PC and on a phone.

| No. | Task | Checks |
| --- | --- | --- |
| R1 | A customer who came last month brings the same phone back with a new fault. Take it in and print the receipt | AC2.2, AC3.4; findings P1, P2, P3, P6 |
| R2 | On a phone, as the technician, find your own jobs and start diagnosis on the new one | AC6.4, AC4.3; findings P8, P9, P11 |
| R3 | A customer calls: "Is my phone ready?" Find the job from part of the number | AC6.2; findings P10, P26 |
| R4 | The repaired phone fails its test. Send it back to repair | AC4.4; finding P8 |
| R5 | Show the late jobs and give one of them to another technician | AC5.1, AC6.5; finding P7 |
| R6 | Close of day: make a backup to the USB drive | ACN3.1 |

**Week 3 findings checked on the build.** The column "In the build" says what Increment 1 does; the reviewer confirms or disagrees at the demo.

| Finding | In the build | Reviewer agrees (yes or no, with a note) |
| --- | --- | --- |
| P1 | Find shows the returning customer and earlier devices; choosing one fills in the device | |
| P2 | Today, Tomorrow and +3 days buttons beside the promised date | |
| P3 | Required fields are marked with an asterisk | |
| P4 | A notice on the form says never to write down the unlock code, and text that holds one is refused (BR9) | |
| P5 | The condition box prompts for screen, body, buttons, camera, liquid damage, power and accessories. Photos are not in scope (change log C7) | |
| P6 | The receipt has every BR10 item (Figure 6.12) | |
| P7 | The board is sorted by promised date, late jobs are marked, and Late and Due today buttons show counts | |
| P8 | Each job has its own page, headed with the job number, customer and device, and the status history | |
| P9 | The technician is chosen on the job page; Diagnosing needs one | |
| P10 | The phone number is under the customer's name, as a link that dials it | |
| P11 | A technician filter on the board (change log C7) | |
| P25 | The owner's account can do every front desk and technician task (BR3) | |
| P26 | Search answers the call; WhatsApp alerts come in Increment 3 (change log C7) | |

**Timed trial (ACN2.1).** After 15 minutes of training, the stand-in creates a job card for a new customer three times. Pass: at least two tries under 3 minutes.

| Try | Start time | End time | Minutes and seconds | Under 3 minutes |
| --- | --- | --- | --- | --- |
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

**Browsers (ACN6.2) and no internet (ACN3.2).** Pass: tasks R1 to R5 work in each.

| Browser and device | Version | R1 | R2 | R3 | R4 | R5 | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chrome on the PC | | | | | | | |
| Edge on the PC | | | | | | | |
| Firefox on the PC | | | | | | | |
| Chrome on an Android phone | | | | | | | |
| The PC with Wi-Fi on but no internet | | | | | | | |

**New findings.** Rated with the same heuristics and severity scale as Appendix C (0 none to 4 catastrophe).

| No. | Screen | Task | Problem found | Heuristic | Severity | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | | | | | | |
| M2 | | | | | | |
| M3 | | | | | | |

**M4 sign-off: Increment 1 demonstrated.**

| Name | Role | Decision (accept, or accept with changes) | Date | Signature |
| --- | --- | --- | --- | --- |
| Parth Bagwe | Project lead | | | |
| Ishu Raj | UI designer and developer | | | |
| Samriddhi Shaw | Tester (stand-in shop owner) | | | |
| Aruhi Sharma | Requirements analyst | | | |
| Shravya Sinha | Analysis and data modeller | | | |
| Dheeraj Rao | System designer | | | |

## 8.6 White-box test: basis path testing

WBS 6.3, Week 10. Module: `status_service.change_status` (`prototype/rsms/services/status_service.py`), the one function every status change goes through (FR4, NFR5). It was chosen because it holds the most decisions in Increment 1: the state diagram, the BR6 and BR7 rules, the permission check and the check for a page that is out of date.

**Control flow graph.** Figure 8.1 draws one node for each block of statements and one for each `if` or `elif` decision, with a single exit E for the normal return and the six places where the function raises an error.

![Figure 8.1: Control flow graph of change_status](../../diagrams/png/08-flow-graph-change-status.png)

Figure 8.1: Control flow graph of `change_status` (`diagrams/08-flow-graph-change-status.puml`). Shaded nodes are decisions; the legend says what each node does.

**Cyclomatic complexity.** Worked out three ways, which agree (Pressman and Maxim, 2020):

| Method | Working | V(G) |
| --- | --- | --- |
| Edges and nodes | V(G) = E − N + 2 = 43 − 30 + 2 | 15 |
| Predicate nodes | V(G) = P + 1 = 14 + 1 (nodes 1, 3, 5, 7, 9, 11, 13, 14, 16, 19, 21, 23, 25, 27) | 15 |
| Regions | 14 enclosed regions and the outer region | 15 |

V(G) = 15 is the upper bound on the number of independent paths, and so on the number of tests needed to run every edge. McCabe (1976) suggested keeping a module at 10 or below. This function is above that because it keeps every status rule in one place, which NFR5 asks for; moving the checks in nodes 5 to 12 into a helper function would bring it under 10, and is noted for the maintenance plan (chapter 9).

**Independent paths.** Each path adds at least one edge that the paths before it did not use. Thirteen feasible paths cover all 43 edges, below the bound of 15, because the decisions are linked: once any of nodes 6, 8, 10 or 12 records an error, nodes 13 and 19 must take their false edge and node 21 its true edge. Combinations such as an invalid status followed by an assignment cannot be executed.

| Path | Nodes | Situation | Expected result | Test (`tests/test_basis_path.py`) | Result |
| --- | --- | --- | --- | --- | --- |
| BP01 | 1-3-5-7-9-11-13-14-16-18-21-23-25-27-28-29-E | Front desk moves a Received job to Diagnosing, choosing a technician, from an up-to-date page | Diagnosing; technician assigned; log row | test_bp01_baseline_desk_starts_diagnosis_and_assigns | Pass |
| BP02 | 1-2-E | Unknown job | NotFoundError | test_bp02_unknown_job | Pass |
| BP03 | 1-3-4-E | Unknown staff member | NotFoundError; nothing logged | test_bp03_unknown_staff_member | Pass |
| BP04 | 1-3-5-6-9-11-13-19-21-22-E | Status "Fixed" | "Choose a valid status." | test_bp04_status_that_does_not_exist | Pass |
| BP05 | 1-3-5-7-8-9-11-13-19-21-22-E | Received to Closed | "A job cannot move from Received to Closed." | test_bp05_move_the_state_diagram_does_not_allow | Pass |
| BP06 | 1-3-5-7-9-10-13-19-21-22-E | A 301-character note | Note error only | test_bp06_note_too_long | Pass |
| BP07 | 1-3-5-7-9-11-12-13-19-21-22-E | Testing to In repair with no note | "A note is required for this move. Say which test failed." | test_bp07_note_missing_where_br7_needs_one | Pass |
| BP08 | 1-3-5-7-9-11-13-14-15-E | A technician chooses a technician while starting diagnosis | ForbiddenError; nothing logged | test_bp08_technician_may_not_assign_in_the_same_step | Pass |
| BP09 | 1-3-5-7-9-11-13-14-16-17-21-22-E | Front desk chooses the owner as technician | Technician error | test_bp09_chosen_person_is_not_a_technician | Pass |
| BP10 | 1-3-5-7-9-11-13-19-20-21-22-E | Diagnosing with no technician on the job and none chosen | "Assign a technician before diagnosing starts." | test_bp10_diagnosis_with_no_technician_at_all | Pass |
| BP11 | 1-3-5-7-9-11-13-19-21-23-25-27-29-E | In repair to Testing | Testing; technician unchanged | test_bp11_ordinary_move_without_assignment | Pass |
| BP12 | 1-3-5-7-9-11-13-19-21-23-24-E | Another user changed the status between the read and the save | Stale message; nothing logged | test_bp12_status_changed_between_reading_and_saving | Pass |
| BP13 | 1-3-5-7-9-11-13-19-21-23-25-26-E | The page was opened before two later changes | Stale message; nothing logged | test_bp13_page_shows_an_older_history | Pass |

**Conditions inside the decisions.** Nodes 6 to 27 treat some compound conditions and conditional expressions as one decision. Five more tests make each part of them true and false at least once:

| Test | Part covered | Result |
| --- | --- | --- |
| test_c1_technician_number_that_finds_nobody | Node 16 with an unknown number, a non-ASCII digit and text | Pass |
| test_c2_note_given_where_br7_needs_one_is_kept | Node 11 with a note on a move that needs one | Pass |
| test_c3_no_note_records_the_trigger_text | Node 29: with no note, the trigger text is logged | Pass |
| test_c4_only_closed_sets_closed_at | Node 29: `closed_at` set only for Closed | Pass |
| test_c5_no_page_log_number_skips_the_check | Node 25 with a blank or missing log number | Pass |

**Coverage.** Measured with coverage.py (`pip install coverage`, then `python -m coverage run --branch -m pytest`), the basis path tests alone execute every statement and every branch of `change_status`. The full suite covers 98% of the statements and branches of the whole prototype (903 of 924 statements); the lines it misses are mostly defensive checks for input that the pages already prevent, and the real clock, which the tests replace with a fixed one.

## 8.7 Defect log

WBS 6.4. Every fault found from the start of Week 8, by a test or by looking at the pages, whether in the product or in the tests. DEF-6 was added in Week 11. The design review findings D1 to D13 (chapter 6, section 6.8) are gaps against the design, not faults, and are recorded there.

| ID | Found in | How found | Description | Origin | Severity | Status | Fixed by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEF-1 | Week 8 | Automated test (schema defence in depth) | The date checks in the design schema, written `promised_date = date(promised_date)`, let a value that is not a date through: `date()` then gives NULL, and a CHECK that gives NULL passes. The service refused such dates first, so no bad date was stored | Design | Medium | Fixed: the checks read `IS date(...)` in the design and prototype schemas | Shravya Sinha |
| DEF-2 | Week 8 | Automated page tests | Every page that used the form macro failed with an error, because the imported macro could not see the form token | Code | High | Fixed: the macros are imported `with context` | Ishu Raj |
| DEF-3 | Week 8 | Screenshots at 360 pixels | On a phone the menu links split across two lines, and the Log out button used a different font size from the other links (NFR6) | Code | Low | Fixed in `style.css` | Ishu Raj |
| DEF-4 | Week 8 | Automated test | The NFR1 timing test put jobs in Closed without a closing time, which the new schema rule refuses | Test | Low | Fixed: the test data sets `closed_at` | Samriddhi Shaw |
| DEF-5 | Week 8 | Full test run | The phone width test failed, instead of being skipped, on a PC where Playwright is installed but its browser is not | Test | Low | Fixed: the test is skipped with a reason | Samriddhi Shaw |
| DEF-6 | Week 11 | Screenshots for the user manual | In the top bar, the Log out button sat lower than the Password link next to it | Code | Low | Fixed in `style.css`: the items line up on their text baseline | Ishu Raj |

No defect is open. None was found by the black-box cases or the basis path tests in Weeks 9 and 10: the code they test had already been through the Week 8 tests, so they serve as the record that it meets the acceptance criteria and as regression tests from now on.

## 8.8 Automated test results

Run on 13 December 2026 with Python 3.13, Flask 3.1 and pytest 9.2, with Chromium for the phone width test. Full output: `docs/testing/test-run-2026-12-13.txt`.

| Module | What it tests | Requirements | Tests | Passed | Failed |
| --- | --- | --- | --- | --- | --- |
| test_login.py | Log in, roles, form tokens, sessions, staff accounts | FR1, NFR4 | 67 | 67 | 0 |
| test_create_job_card.py | New job, returning customer, receipt, settings | FR2, FR3, BR9, BR10 | 67 | 67 | 0 |
| test_update_status.py | Status changes and assignment | FR4, FR5, NFR5 | 114 | 114 | 0 |
| test_search_jobs.py | Job board and search | FR6, NFR1 | 23 | 23 | 0 |
| test_boundaries.py | Boundary values not covered elsewhere | FR1, FR2, FR6, BR17 | 18 | 18 | 0 |
| test_basis_path.py | Basis paths of `change_status` | FR4 | 21 | 21 | 0 |
| test_design.py | Names, layers, transactions, schema rules | NFR5, NFR7, NFR8 | 27 | 27 | 0 |
| test_backup.py | Backup and restore | NFR3 | 3 | 3 | 0 |
| test_cli.py | Demo data and set-password commands | FR1 | 3 | 3 | 0 |
| test_phone_width.py | Pages at 360 pixels | NFR6 | 1 | 1 | 0 |
| Total | | | 344 | 344 | 0 |

## 8.9 Test report

WBS 6.4, Week 10 (done on 13 December 2026, ahead of the baseline).

| Item | Result |
| --- | --- |
| Build tested | Increment 1, `prototype/` on branch `claude/project-thread-w5z1l3` at the Week 10 commit |
| Black-box test cases | 61 run, 61 passed; together with the three demo checks in section 8.5 they cover all 48 acceptance criteria of Increment 1 |
| Basis path tests | 13 paths and 5 condition tests run, all passed; every statement and branch of `change_status` executed |
| Automated tests in all | 344 run, 344 passed |
| Acceptance criteria for Increment 1 | All automated criteria for FR1 to FR6 and NFR1, NFR3 to NFR8 pass. Three need the demo: ACN2.1 (timed trial), ACN3.2 (no internet) and ACN6.2 (four browsers), in section 8.5 |
| Defects | 5 found, 5 fixed, none open (section 8.7): 1 high, 1 medium, 3 low; by origin 1 design, 2 code, 2 test. DEF-6, a low one, was found and fixed in Week 11 |
| Coverage | 98% of the statements and branches of the prototype |
| Exit criteria (section 8.2) | Met for the automated part: every case passes and no high-severity defect is open. Increment 1 is complete once the three demo checks pass and the team signs M4 |

**What the testing cannot show.** All the data was invented and the stand-in user is a team member, so the tests show that RSMS does what the SRS says, not that the SRS is what a real shop needs (risk R5). The timings come from a test PC, not a shop PC that is also running other software. The automated tests use a fixed clock, which makes them repeatable but cannot catch a fault that only shows on a real date change; the date limits were tested on both sides to reduce that risk.

**Recommendation.** Increment 1 is ready for the M4 demo. Keep running the full suite after every change in Weeks 11 and 12, and add a test for any defect the demo finds before fixing it.
