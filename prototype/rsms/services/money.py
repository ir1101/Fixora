"""Money and GST (BR13): amounts are whole paise in the database and Decimal rupees on screen.

No amount is ever a floating-point number. A GST rate is kept in hundredths of a per cent, so
18% is 1800 (data dictionary, Quote.gst_rate).
"""
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

PAISE = Decimal("0.01")
MAX_AMOUNT = Decimal("10000000.00")       # one crore rupees: far above any repair


def to_paise(rupees):
    """Return a Decimal amount in rupees as whole paise."""
    return int((Decimal(rupees) * 100).to_integral_value(rounding=ROUND_HALF_UP))


def to_rupees(paise):
    """Return whole paise as a Decimal amount in rupees with two places."""
    return (Decimal(paise) / 100).quantize(PAISE)


def parse_rupees(raw, maximum=MAX_AMOUNT, allow_zero=True):
    """Read an amount typed in rupees, such as "2,500" or "2500.50", and return whole paise.

    Raises ValueError with a message for staff when the amount is not valid.
    """
    text = (raw or "").replace(",", "").replace("\u20b9", "").strip()
    try:
        value = Decimal(text)
        if not value.is_finite():
            raise InvalidOperation
    except InvalidOperation:
        raise ValueError("Enter an amount in rupees, such as 2500 or 2500.50.") from None
    if value != value.quantize(PAISE):
        raise ValueError("Use at most 2 decimal places.")
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError("Enter an amount above zero." if not allow_zero
                         else "The amount cannot be negative.")
    if value > maximum:
        raise ValueError(f"The amount must be at most {rupees(to_paise(maximum))}.")
    return to_paise(value)


def rate_from_text(raw):
    """Read a GST rate such as "18" or "18.00" and return it in hundredths of a per cent."""
    try:
        value = Decimal((raw or "").replace("%", "").strip())
    except InvalidOperation:
        raise ValueError("Enter a GST rate such as 18 or 18.00.") from None
    if not value.is_finite() or value < 0 or value > 100 or value != value.quantize(PAISE):
        raise ValueError("Enter a GST rate from 0 to 100, with at most 2 decimal places.")
    return int(value * 100)


def rate_text(rate):
    """Show a rate in hundredths of a per cent as a percentage, such as 18% or 2.5%."""
    value = Decimal(rate) / 100
    return f"{value.normalize():f}%"


def half_rate_text(rate):
    """Show the CGST or SGST rate, half the GST rate, such as 9%."""
    value = Decimal(rate) / 200
    return f"{value.normalize():f}%"


def split_gst(taxable, rate):
    """Return (CGST, SGST) in paise for one line: each is half the GST, rounded to the nearest
    paisa with a half rounded up (BR13). The quote and the bill both use this function."""
    half = (taxable * rate + 10000) // 20000
    return half, half


def line_amounts(quantity, unit_price, rate):
    """Return the taxable value, CGST, SGST and total of one line, all in paise."""
    taxable = quantity * unit_price
    cgst, sgst = split_gst(taxable, rate)
    return {"taxable": taxable, "cgst": cgst, "sgst": sgst, "total": taxable + cgst + sgst}


def totals(lines):
    """Add up lines, each a dict with quantity, unit_price and gst_rate (paise, hundredths).

    Returns the lines with their amounts added, and the taxable total, CGST, SGST and total.
    """
    out, sums = [], {"taxable": 0, "cgst": 0, "sgst": 0, "total": 0}
    for line in lines:
        amounts = line_amounts(line["quantity"], line["unit_price"], line["gst_rate"])
        out.append({**line, **amounts})
        for key in sums:
            sums[key] += amounts[key]
    return {"lines": out, **sums}


def rupees(paise):
    """Format whole paise the Indian way: 10000000 paise is \u20b91,00,000.00."""
    sign = "-" if paise < 0 else ""
    whole, part = divmod(abs(int(paise)), 100)
    digits = str(whole)
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        digits = ",".join(groups) + "," + tail
    return f"{sign}\u20b9{digits}.{part:02d}"
