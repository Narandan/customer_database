"""
customer_store.py

The CustomerStore holds every Customer in a dict keyed by customer_id.
It is the one place that assigns IDs and checks for duplicate emails,
because it is the only thing that can see all the customers at once.

Saving and loading live in storage.py, so this file never touches disk.
"""

from customer import Customer
from validators import is_valid_email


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

        # Check BEFORE _next_id(), so a rejected email doesn't use up an ID.
        if not is_valid_email(email):
            raise ValueError(f"'{email}' is not a valid email address")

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
