"""
test_customers.py

Automated tests for the customer database.

Run all tests from the project folder:
    python -m unittest -v

Each method whose name starts with "test_" is one test. unittest finds
them automatically, runs each one, and reports pass or fail.
"""

import os
import tempfile
import unittest

from customer import Customer
from customer_store import CustomerStore
from storage import load_store, save_store


class TestCustomerStore(unittest.TestCase):

    def setUp(self):
        # setUp runs before EVERY test, so each test starts with a fresh,
        # empty store. Tests should never depend on each other.
        self.store = CustomerStore()

    def test_ids_start_at_1_and_count_up(self):
        a = self.store.add_customer("a@x.com", "Ann", "Lee")
        b = self.store.add_customer("b@x.com", "Bob", "Ray")
        self.assertEqual(a.customer_id, 1)
        self.assertEqual(b.customer_id, 2)

    def test_email_is_cleaned_up(self):
        c = self.store.add_customer("  Ann@X.com ", "Ann", "Lee")
        self.assertEqual(c.email, "ann@x.com")

    def test_duplicate_email_is_rejected(self):
        self.store.add_customer("a@x.com", "Ann", "Lee")
        # assertRaises checks that the code inside the "with" block
        # raises this error. If it doesn't, the test fails.
        with self.assertRaises(ValueError):
            self.store.add_customer("A@X.COM", "Someone", "Else")

    def test_deleted_id_is_never_reused(self):
        self.store.add_customer("a@x.com", "Ann", "Lee")
        self.store.add_customer("b@x.com", "Bob", "Ray")
        del self.store.customers[2]
        c = self.store.add_customer("c@x.com", "Cat", "Kim")
        self.assertEqual(c.customer_id, 3)   # not 2


class TestCustomer(unittest.TestCase):

    def test_to_dict_and_back_gives_same_customer(self):
        original = Customer(1, "a@x.com", "Ann", "Lee", postal_code="02134")
        copy = Customer.from_dict(original.to_dict())
        self.assertEqual(copy.to_dict(), original.to_dict())
        self.assertEqual(copy.postal_code, "02134")   # leading 0 kept


class TestStorage(unittest.TestCase):

    def setUp(self):
        # Use a throwaway folder so tests never touch your real data file.
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "customers.json")

    def tearDown(self):
        # tearDown runs after every test: clean up the throwaway folder.
        self.temp_dir.cleanup()

    def test_missing_file_gives_empty_store(self):
        store = load_store(self.path)
        self.assertEqual(len(store.customers), 0)
        self.assertEqual(store.next_id, 1)

    def test_save_then_load_keeps_customers_and_counter(self):
        store = CustomerStore()
        store.add_customer("a@x.com", "Ann", "Lee")
        store.add_customer("b@x.com", "Bob", "Ray")
        del store.customers[2]
        save_store(store, self.path)

        loaded = load_store(self.path)
        self.assertEqual(loaded.get(1).full_name, "Ann Lee")
        self.assertIsNone(loaded.get(2))
        # The counter survived the save, so the next ID is 3, not 2.
        self.assertEqual(loaded.add_customer("c@x.com", "Cat", "Kim").customer_id, 3)


if __name__ == "__main__":
    unittest.main()
