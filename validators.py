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
