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
from validators import (find_customer_errors, is_valid_email, is_valid_name,
                        is_valid_phone, is_valid_postal_code)


class TestOtherValidation(unittest.TestCase):

    def test_names(self):
        for name in ["Ann", "O'Brien", "Jean-Luc", "José", "李"]:
            with self.subTest(name=name):
                self.assertTrue(is_valid_name(name))
        for name in ["", "   ", "x" * 51]:
            with self.subTest(name=name):
                self.assertFalse(is_valid_name(name))

    def test_phones(self):
        for phone in ["", "555-0101", "(617) 555-0101", "+44 20 7946 0958"]:
            with self.subTest(phone=phone):
                self.assertTrue(is_valid_phone(phone))
        for phone in ["123", "555-CALL-NOW", "617+5550101", "1" * 16]:
            with self.subTest(phone=phone):
                self.assertFalse(is_valid_phone(phone))

    def test_us_postal_codes(self):
        for code in ["", "02134", "02134-1234"]:
            with self.subTest(code=code):
                self.assertTrue(is_valid_postal_code(code, "USA"))
        for code in ["2134", "021345", "ABCDE", "02134 1234"]:
            with self.subTest(code=code):
                self.assertFalse(is_valid_postal_code(code, "usa"))

    def test_other_country_postal_codes(self):
        self.assertTrue(is_valid_postal_code("K1A 0B1", "Canada"))
        self.assertTrue(is_valid_postal_code("SW1A 1AA", "UK"))
        self.assertFalse(is_valid_postal_code("K1A@0B1", "Canada"))

    def test_all_errors_are_reported_together(self):
        errors = find_customer_errors("bad", "", "Lee", phone="12")
        self.assertEqual(len(errors), 3)   # email, first name, phone


class TestEmailValidation(unittest.TestCase):

    def test_good_emails(self):
        for email in ["john@email.com", "j.doe@mail.co.uk", "a+shop@x.io"]:
            # subTest labels each case, so a failure tells you WHICH email broke.
            with self.subTest(email=email):
                self.assertTrue(is_valid_email(email))

    def test_bad_emails(self):
        for email in ["not-an-email", "two@@email.com", "@email.com",
                      "john@email", "john@.com", "john@email.",
                      "john@email..com", "john doe@email.com", ""]:
            with self.subTest(email=email):
                self.assertFalse(is_valid_email(email))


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

    def test_invalid_email_is_rejected_without_using_an_id(self):
        with self.assertRaises(ValueError):
            self.store.add_customer("not-an-email", "Bad", "Data")
        c = self.store.add_customer("a@x.com", "Ann", "Lee")
        self.assertEqual(c.customer_id, 1)   # the failed attempt didn't use up #1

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
