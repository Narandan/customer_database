"""
customer.py

One Customer object = one customer's profile.

Design decision: a Customer does NOT hand out its own ID. The store
(customer_store.py) does that, because only the store can see every
customer. The Customer just receives its ID and keeps it.
"""

from datetime import datetime


class Customer:
    def __init__(
        self,
        customer_id,
        email,
        first_name,
        last_name,
        phone="",
        street="",
        city="",
        state="",
        postal_code="",
        country="",
        created_at=None,
        is_active=True,
    ):
        # Identity
        self.customer_id = customer_id   # not "id": that name is a Python built-in
        self.email = email

        # Personal info
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone

        # Default shipping address (one address for now; see notes in chat)
        self.street = street
        self.city = city
        self.state = state
        self.postal_code = postal_code   # string, not int: "02134" must keep its 0
        self.country = country

        # Account bookkeeping
        # If no date is given, this is a brand-new customer, so stamp it now.
        # When loading from a file, the saved date is passed in instead.
        self.created_at = created_at or datetime.now().isoformat(timespec="seconds")
        self.is_active = is_active

    @property
    def full_name(self):
        # A property is computed when you ask for it, so it can never
        # get out of sync with first_name and last_name.
        return f"{self.first_name} {self.last_name}"

    def to_dict(self):
        """Turn this Customer into a plain dict, ready to save as JSON."""
        return {
            "customer_id": self.customer_id,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "phone": self.phone,
            "street": self.street,
            "city": self.city,
            "state": self.state,
            "postal_code": self.postal_code,
            "country": self.country,
            "created_at": self.created_at,
            "is_active": self.is_active,
        }

    @classmethod
    def from_dict(cls, data):
        """Build a Customer back from a dict (the reverse of to_dict)."""
        # **data unpacks the dict into keyword arguments:
        # {"email": "a@b.com"} becomes email="a@b.com"
        return cls(**data)

    def __str__(self):
        return f"Customer #{self.customer_id}: {self.full_name} <{self.email}>"
