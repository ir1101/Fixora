"""Shop settings: the shop's own details and rates (data dictionary, Configuration settings).

The settings live in a JSON file beside the database (instance/settings.json), not in a table,
because they are one set of values rather than records (chapter 6, section 6.1). A setting that
is not in the file takes its default. RSMS_SHOP_NAME, RSMS_SHOP_ADDRESS and RSMS_SHOP_PHONE
override the file, which is handy for a demonstration.
"""
import json
import os
import re
from decimal import Decimal, InvalidOperation

from flask import current_app

from .errors import ValidationError

DEFAULTS = {
    "shop_name": "Repair shop",
    "shop_address": "",
    "shop_phone": "",
    "shop_gstin": "",
    "shop_state": "Telangana (36)",
    "gst_rate": "18.00",
    "sac_phone": "998716",
    "sac_laptop": "998713",
    "diagnosis_charge": "0.00",
    "quote_valid_days": 7,
    "warranty_periods": [0, 30, 90, 180],
    "warranty_terms": ("Covers the same fault and the parts replaced. Does not cover physical or "
                       "liquid damage after collection, or a device opened elsewhere."),
    "retention_years": 3,
    "session_hours": 12,
}

ENV_OVERRIDES = {"shop_name": "RSMS_SHOP_NAME", "shop_address": "RSMS_SHOP_ADDRESS",
                 "shop_phone": "RSMS_SHOP_PHONE"}

# The settings the owner changes on the Settings page in Increment 1.
EDITABLE = {"shop_name": 100, "shop_address": 200, "shop_phone": 15}
MAX_DIAGNOSIS_CHARGE = Decimal("100000.00")
# Increment 2: the shop's GSTIN and GST rate, printed on quotes and bills (BR13, BR15).
TAX_SETTINGS = ("shop_gstin", "gst_rate")
GSTIN_RE = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")


def _path():
    return current_app.config["SETTINGS_FILE"]


def get_settings():
    """Return every setting, with diagnosis_charge as a Decimal in rupees."""
    values = dict(DEFAULTS)
    try:
        with open(_path(), encoding="utf-8") as f:
            stored = json.load(f)
        values.update({k: v for k, v in stored.items() if k in DEFAULTS})
    except FileNotFoundError:
        pass
    for key, env in ENV_OVERRIDES.items():
        if os.environ.get(env):
            values[key] = os.environ[env]
    values["diagnosis_charge"] = Decimal(str(values["diagnosis_charge"])).quantize(Decimal("0.01"))
    return values


def privacy_notice():
    """The notice printed on every receipt (BR18)."""
    years = get_settings()["retention_years"]
    return ("We keep your name and phone number to manage your repair and to tell you its "
            f"status. We delete them {years} years after your last repair. Ask at the counter "
            "to see or correct them.")


def validate_shop_details(form):
    """Check the owner's Settings form and return clean values, or raise ValidationError."""
    errors, clean = {}, {}
    for key, limit in EDITABLE.items():
        value = " ".join((form.get(key) or "").split())
        if len(value) > limit:
            errors[key] = f"Must be {limit} characters or fewer."
        clean[key] = value
    if not clean["shop_name"]:
        errors["shop_name"] = "Shop name is required."
    if clean["shop_phone"] and not re.fullmatch(r"[0-9+ -]{6,15}", clean["shop_phone"]):
        errors["shop_phone"] = "Enter a phone number using digits, spaces, + or -."
    raw = (form.get("diagnosis_charge") or "").replace(",", "").strip() or "0"
    try:
        charge = Decimal(raw)
        if not charge.is_finite() or charge < 0 or charge > MAX_DIAGNOSIS_CHARGE \
                or charge != charge.quantize(Decimal("0.01")):
            raise InvalidOperation
    except InvalidOperation:
        errors["diagnosis_charge"] = "Enter an amount in rupees from 0 to 1,00,000, with at most 2 decimal places."
    else:
        clean["diagnosis_charge"] = f"{charge:.2f}"
    # A form without the tax fields keeps the stored values.
    if form.get("shop_gstin") is not None:
        gstin = form.get("shop_gstin").replace(" ", "").upper()
        if gstin and not GSTIN_RE.match(gstin):
            errors["shop_gstin"] = ("Enter the 15-character GSTIN, such as 36ABCDE1234F1Z5, or "
                                    "leave it blank until the shop has one.")
        clean["shop_gstin"] = gstin
    if form.get("gst_rate") is not None:
        raw = form.get("gst_rate").replace("%", "").strip()
        try:
            rate = Decimal(raw)
            if not rate.is_finite() or rate < 0 or rate > 28 or rate != rate.quantize(Decimal("0.01")):
                raise InvalidOperation
        except InvalidOperation:
            errors["gst_rate"] = "Enter a GST rate from 0 to 28, such as 18."
        else:
            clean["gst_rate"] = f"{rate:.2f}"
    if errors:
        raise ValidationError(errors)
    return clean


def save_shop_details(form):
    """Validate and store the shop's details, diagnosis charge, GSTIN and GST rate (owner only,
    BR3, BR13, BR15, BR17)."""
    clean = validate_shop_details(form)
    try:
        with open(_path(), encoding="utf-8") as f:
            stored = json.load(f)
    except FileNotFoundError:
        stored = {}
    stored.update(clean)
    tmp = _path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(stored, f, indent=2, ensure_ascii=False)
    os.replace(tmp, _path())    # a crash mid-write leaves the old file whole
    return get_settings()
