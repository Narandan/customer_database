"""
demo.py

A walkthrough you can run to watch the database in action:
    python demo.py

Unlike the tests, this just prints what happens so you can read it.
It uses its own file (demo_customers.json) and starts fresh each run.
"""

import json
import os

from storage import load_store, save_store

DEMO_FILE = "demo_customers.json"


def section(title):
    print()
    print(f"=== {title} ===")


# Start fresh every time the demo runs.
if os.path.exists(DEMO_FILE):
    os.remove(DEMO_FILE)


section("1. Creating customers")
store = load_store(DEMO_FILE)   # no file yet, so this is an empty store
john = store.add_customer("JohnDoe@email.com", "John", "Doe",
                          phone="555-0101", city="Boston", state="MA",
                          postal_code="02134", country="USA")
jane = store.add_customer("janedoe@email.com", "Jane", "Doe")
print("Created:", john)
print("Created:", jane)
print("Note John's email was lowercased:", john.email)


section("2. Looking customers up")
print("get(1):", store.get(1))
print("find_by_email('JANEDOE@email.com'):", store.find_by_email("JANEDOE@email.com"))
print("get(99):", store.get(99), "  <- not an error, just None")


section("3. ERROR: duplicate email")
try:
    store.add_customer("johndoe@email.com", "Johnny", "Imposter")
except ValueError as e:
    # try/except catches the error so the program keeps running.
    # Without it, the program would crash here.
    print("Caught ValueError:", e)


section("4. ERROR: missing a required field")
try:
    store.add_customer("noname@email.com", "OnlyFirstName")   # no last_name
except TypeError as e:
    print("Caught TypeError:", e)


section("5. ERROR: misspelled field name")
try:
    store.add_customer("typo@email.com", "Tia", "Po", phon="555-0199")   # "phon"
except TypeError as e:
    print("Caught TypeError:", e)


section("6. ERROR: invalid emails are rejected")
for attempt in ["not-an-email", "two@@email.com", "@email.com",
                "john@email", "john@email..com", "john doe@email.com"]:
    try:
        store.add_customer(attempt, "Bad", "Data")
    except ValueError as e:
        print("Caught ValueError:", e)


section("7. Delete, save, load: IDs are never reused")
bad = store.add_customer("temp@email.com", "Temp", "Customer")
print("Created:", bad)
del store.customers[bad.customer_id]
save_store(store, DEMO_FILE)
print(f"Deleted #{bad.customer_id} and saved to {DEMO_FILE}")

store = load_store(DEMO_FILE)
print("Loaded back:", [str(c) for c in store.customers.values()])
new = store.add_customer("sam@email.com", "Sam", "Lee")
print("New customer after reload:", new, f"  <- #{bad.customer_id} was skipped")
save_store(store, DEMO_FILE)


section("8. ERROR: corrupted save file")
with open(DEMO_FILE, "w") as f:
    f.write('{"next_id": 5, "customers": [ {"customer_id": 1,')   # cut off mid-write
try:
    load_store(DEMO_FILE)
except json.JSONDecodeError as e:
    print("Caught JSONDecodeError:", e)
    print("This is the kind of damage the temp-file trick in save_store prevents.")

os.remove(DEMO_FILE)
print()
