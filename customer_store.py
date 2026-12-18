"""
customer_store.py

The CustomerStore holds every Customer in a dict keyed by customer_id.
It is the one place that assigns IDs and checks for duplicate emails,
because it is the only thing that can see all the customers at once.

Saving to and loading from a file comes in the next chunk.
"""

from customer import Customer


class CustomerStore:
    def __init__(self):
        # { customer_id: Customer }
        self.customers = {}

    def _next_id(self):
        # The leading underscore is a convention meaning "internal helper,
        # not meant to be called from outside this class".
        #
        # The next ID is worked out from the IDs we already have, so it
        # still works after loading customers from a file.
        if not self.customers:
            return 1
        return max(self.customers) + 1   # max() of a dict looks at its keys

    def add_customer(self, email, first_name, last_name, **details):
        # **details collects any extra keyword arguments (phone, city, ...)
        # into a dict so we can pass them straight on to Customer.
        email = email.strip().lower()   # "John@Email.com " and "john@email.com" are the same person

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
