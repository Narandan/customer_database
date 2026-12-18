"""
storage.py

Reads and writes a CustomerStore to a JSON file.

This is the only file that knows the data lives in JSON. If you later
switch to a real database, you rewrite this file and nothing else.

The file looks like this:

{
  "next_id": 3,
  "customers": [
    {"customer_id": 1, "email": "johndoe@email.com", ...},
    {"customer_id": 2, "email": "janedoe@email.com", ...}
  ]
}
"""

import json
import os

from customer import Customer
from customer_store import CustomerStore


def save_store(store, path):
    data = {
        "next_id": store.next_id,
        # Saved as a list, not a dict: JSON keys must be strings, so the
        # int key 1 would come back as "1". Each customer already holds
        # its own customer_id, so the list loses nothing.
        "customers": [c.to_dict() for c in store.customers.values()],
    }

    # Write to a temporary file first, then swap it into place.
    # If the program crashes halfway through writing, the temp file is
    # broken but your real file is untouched. os.replace() is a single
    # step: the file is either fully old or fully new, never half of each.
    temp_path = path + ".tmp"
    with open(temp_path, "w") as f:
        json.dump(data, f, indent=2)   # indent=2 makes the file readable by humans
    os.replace(temp_path, path)


def load_store(path):
    # First run: no file yet, so start with an empty store.
    if not os.path.exists(path):
        return CustomerStore()

    with open(path) as f:
        data = json.load(f)

    store = CustomerStore(next_id=data["next_id"])
    for customer_data in data["customers"]:
        customer = Customer.from_dict(customer_data)
        store.customers[customer.customer_id] = customer
    return store
