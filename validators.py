"""
validators.py

Checks that input data looks right before it goes into the database.

Why a separate file? Validation rules tend to grow (phone numbers,
postal codes, ...). Keeping them here means customer_store.py stays
about storing customers, and each rule is easy to find and test.
"""


def is_valid_email(email):
    """
    Return True if email LOOKS like an email.

    This catches obvious mistakes. It can't tell whether the address
    really exists; real sites send a confirmation link for that.

    Rules:
      - no spaces
      - exactly one "@"
      - something before the "@"
      - after the "@", a domain like "email.com": at least one dot,
        and no empty parts (so "x.", ".com" and "x..com" are rejected)
    """
    if " " in email:
        return False

    if email.count("@") != 1:
        return False

    # split("@") on "john@email.com" gives ["john", "email.com"]
    local_part, domain = email.split("@")

    if local_part == "":
        return False

    # "email.com".split(".") gives ["email", "com"]
    # "email..com" gives ["email", "", "com"]   <- the "" means an empty part
    domain_parts = domain.split(".")
    if len(domain_parts) < 2:
        return False   # no dot at all, e.g. "john@email"
    if "" in domain_parts:
        return False   # empty part, e.g. "john@.com" or "john@email."

    return True


MAX_NAME_LENGTH = 50


def is_valid_name(name):
    """
    A name just has to be present and not absurdly long.

    We deliberately do NOT limit which characters are allowed. Real names
    include O'Brien, Jean-Luc, José, 李, and people with one-word names.
    Strict name rules end up rejecting real customers.
    """
    name = name.strip()
    return 0 < len(name) <= MAX_NAME_LENGTH


def is_valid_phone(phone):
    """
    Phone is optional, so an empty string is fine.

    Otherwise people type phones many ways: "555-0101", "(617) 555-0101",
    "+44 20 7946 0958". So we allow digits plus common separators, and
    count only the digits. The shortest local numbers have 7 digits; the
    international maximum is 15.
    """
    if phone == "":
        return True

    allowed = "0123456789 -().+"
    for char in phone:
        if char not in allowed:
            return False

    # "+" only makes sense at the very start: "+1 617...".
    if "+" in phone[1:]:
        return False

    digit_count = sum(1 for char in phone if char.isdigit())
    return 7 <= digit_count <= 15


US_NAMES = {"US", "USA", "UNITED STATES"}


def is_valid_postal_code(postal_code, country):
    """
    Postal code is optional. When given, the rules depend on the country:
    the US uses "02134" or "02134-1234", Canada uses "K1A 0B1", the UK
    uses "SW1A 1AA", and some countries have none at all.

    We only check the US format strictly. For any other country we just
    allow letters, digits, spaces and hyphens, up to 10 characters.
    """
    if postal_code == "":
        return True

    if country.strip().upper() in US_NAMES:
        if len(postal_code) == 5:
            return postal_code.isdigit()
        if len(postal_code) == 10:   # ZIP+4: "02134-1234"
            return (postal_code[:5].isdigit()
                    and postal_code[5] == "-"
                    and postal_code[6:].isdigit())
        return False

    if len(postal_code) > 10:
        return False
    for char in postal_code:
        if not (char.isalnum() or char in " -"):
            return False
    return True


def find_customer_errors(email, first_name, last_name,
                         phone="", postal_code="", country=""):
    """
    Check every field and return a list of ALL the problems found.

    An empty list means everything is valid. Collecting every problem,
    rather than stopping at the first one, lets someone filling in a
    form fix everything in one go.
    """
    errors = []
    if not is_valid_email(email):
        errors.append(f"'{email}' is not a valid email address")
    if not is_valid_name(first_name):
        errors.append(f"First name must be 1 to {MAX_NAME_LENGTH} characters")
    if not is_valid_name(last_name):
        errors.append(f"Last name must be 1 to {MAX_NAME_LENGTH} characters")
    if not is_valid_phone(phone):
        errors.append(f"'{phone}' is not a valid phone number")
    if not is_valid_postal_code(postal_code, country):
        errors.append(f"'{postal_code}' is not a valid postal code for '{country}'")
    return errors
