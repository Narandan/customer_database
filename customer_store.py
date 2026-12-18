"""
customer_store.py

The CustomerStore holds every Customer in a dict keyed by customer_id.
It is the one place that assigns IDs and checks for duplicate emails,
because it is the only thing that can see all the customers at once.

Saving and loading live in storage.py, so this file never touches disk.
"""

from customer import Customer
from validators import find_customer_errors


class CustomerStore:
    def __init__(self, next_id=1):
        # { customer_id: Customer }
        self.customers = {}

        # A counter that only ever goes up, so an ID is never reused,
        # even after a customer is deleted. storage.py saves it to the
        # file and passes it back in when loading.
        self.next_id = next_id

    def _next_id(self):
        # The leading underscore is a convention meaning "internal helper,
        # not meant to be called from outside this class".
        new_id = self.next_id
        self.next_id += 1
        return new_id

    def add_customer(self, email, first_name, last_name, **details):
        # **details collects any extra keyword arguments (phone, city, ...)
        # into a dict so we can pass them straight on to Customer.
        email = email.strip().lower()   # "John@Email.com " and "john@email.com" are the same person
        first_name = first_name.strip()
        last_name = last_name.strip()

        # Check every field BEFORE _next_id(), so rejected data doesn't use up an ID.
        # details.get("phone", "") means: the phone if one was given, otherwise "".
        errors = find_customer_errors(
            email, first_name, last_name,
            phone=details.get("phone", ""),
            postal_code=details.get("postal_code", ""),
            country=details.get("country", ""),
        )
        if errors:   # an empty list counts as False, a non-empty one as True
            raise ValueError("; ".join(errors))

        if self.find_by_email(email) is not None:
            raise ValueError(f"A customer with email {email} already exists")

        customer = Customer(self._next_id(), email, first_name, last_name, **details)
        self.customers[customer.customer_id] = customer
        return customer

    def get(self, customer_id):
        # dict.get returns None instead of crashing if the key isn't there.
        return self.customers.get(customer_id)

    def find_by_email(self, email):
        email = email.strip().lower()
        for customer in self.customers.values():
            if customer.email == email:
                return customer
        return None
