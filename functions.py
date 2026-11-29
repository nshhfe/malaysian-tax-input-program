"""
functions.py
Malaysian Tax Input Program (YA 2026)
SQITK 3073 Business Analytics Programming - Individual Project

This file contains all the functions used by main.py:
  - input validation
  - user registration and authentication (users.csv)
  - tax calculation (progressive rates + RM400 rebate)
  - list -> dictionary -> pandas DataFrame processing
  - saving and retrieving tax records (tax_records.csv)
"""

import os
import pandas as pd

# ----------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------
USERS_FILE = "users.csv"
RECORDS_FILE = "tax_records.csv"
YEAR_OF_ASSESSMENT = 2026

USER_COLUMNS = ["User ID", "IC Number"]

RECORD_COLUMNS = [
    "User ID",
    "Test Case ID",
    "Year of Assessment",
    "Annual Income",
    "Total Tax Relief",
    "Chargeable Income",
    "Tax Before Rebate",
    "Tax Rebate",
    "Final Tax Payable",
]

# (upper limit of band, tax rate) - YA 2026 resident individual rates
TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30),
]

REBATE_AMOUNT = 400.00
REBATE_INCOME_LIMIT = 35000.00

# The five test cases: (Test Case ID, Annual Income, Total Tax Relief)
TEST_CASES = [
    ("T01", 9000, 9000),
    ("T02", 40000, 9000),
    ("T03", 65000, 14000),
    ("T04", 120000, 18000),
    ("T05", 83000, 12000),
]


# ----------------------------------------------------------------------
# Formatting helper
# ----------------------------------------------------------------------
def format_rm(amount):
    """Return a number formatted as RM with two decimal places."""
    return f"RM{amount:,.2f}"


# ----------------------------------------------------------------------
# Input validation
# ----------------------------------------------------------------------
def validate_user_id(user_id):
    """Check that a User ID is not empty, has no spaces and is 3-20 characters."""
    if not user_id:
        return False, "User ID cannot be empty."
    if " " in user_id:
        return False, "User ID cannot contain spaces."
    if len(user_id) < 3 or len(user_id) > 20:
        return False, "User ID must be between 3 and 20 characters."
    return True, ""


def validate_ic(ic_number):
    """Check that an IC number contains exactly 12 digits."""
    if not ic_number.isdigit():
        return False, "IC number must contain digits only (no dashes or spaces)."
    if len(ic_number) != 12:
        return False, "IC number must be exactly 12 digits."
    return True, ""


def get_float_input(prompt, allow_zero=True):
    """
    Keep asking the user until a valid non-negative number is entered.
    Returns the number as a float.
    """
    while True:
        try:
            value = float(input(prompt).replace(",", "").strip())
        except ValueError:
            print("Invalid input. Please enter a number (e.g. 50000).")
            continue
        if value < 0:
            print("Value cannot be negative. Please try again.")
        elif value == 0 and not allow_zero:
            print("Value must be greater than zero.")
        else:
            return value


# ----------------------------------------------------------------------
# User management (users.csv)
# ----------------------------------------------------------------------
def load_users():
    """
    Read users.csv into a DataFrame.
    If the file is missing or empty, return an empty DataFrame.
    IC numbers are read as text so leading zeros are not lost.
    """
    try:
        return pd.read_csv(USERS_FILE, dtype=str, keep_default_na=False)
    except FileNotFoundError:
        return pd.DataFrame(columns=USER_COLUMNS)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=USER_COLUMNS)
    except Exception as error:
        print(f"Error reading {USERS_FILE}: {error}")
        return pd.DataFrame(columns=USER_COLUMNS)


def user_exists(user_id):
    """Return True if the User ID is already registered."""
    users_df = load_users()
    return user_id in users_df["User ID"].values


def register_user(user_id, ic_number):
    """
    Register a new user.
    Steps: validate -> check duplicate -> list of dictionaries -> DataFrame -> CSV.
    Returns (success, message).
    """
    valid, message = validate_user_id(user_id)
    if not valid:
        return False, message

    valid, message = validate_ic(ic_number)
    if not valid:
        return False, message

    if user_exists(user_id):
        return False, "User ID already exists. Please choose another."

    users_df = load_users()
    new_user = [{"User ID": user_id, "IC Number": ic_number}]  # list of dicts
    new_df = pd.DataFrame(new_user)
    users_df = pd.concat([users_df, new_df], ignore_index=True)

    try:
        users_df.to_csv(USERS_FILE, index=False)
    except Exception as error:
        return False, f"Could not save user: {error}"

    return True, "Registration successful. Your password is the last 4 digits of your IC."


def authenticate_user(user_id, password):
    """
    Check login details. The password is the last four digits of the
    registered IC number. Returns True if the details are correct.
    """
    users_df = load_users()
    if users_df.empty:
        return False

    matched = users_df[users_df["User ID"] == user_id]
    if matched.empty:
        return False

    registered_ic = str(matched.iloc[0]["IC Number"])
    return password == registered_ic[-4:]


# ----------------------------------------------------------------------
# Tax calculation
# ----------------------------------------------------------------------
def calculate_chargeable_income(annual_income, total_relief):
    """Chargeable income = annual income - total relief (cannot be negative)."""
    return round(max(0.0, annual_income - total_relief), 2)


def calculate_tax_before_rebate(chargeable_income):
    """
    Apply the progressive tax rates. Each rate only applies to the part of
    the chargeable income that falls inside its own band.
    """
    tax = 0.0
    lower_limit = 0.0
    for upper_limit, rate in TAX_BANDS:
        if chargeable_income > lower_limit:
            taxable_in_band = min(chargeable_income, upper_limit) - lower_limit
            tax += taxable_in_band * rate
        lower_limit = upper_limit
    return round(tax, 2)


def calculate_rebate(chargeable_income, tax_before_rebate):
    """
    RM400 rebate if chargeable income does not exceed RM35,000.
    The rebate cannot be more than the tax (unused rebate is not refundable).
    """
    if chargeable_income <= REBATE_INCOME_LIMIT:
        return round(min(REBATE_AMOUNT, tax_before_rebate), 2)
    return 0.00


def calculate_final_tax(tax_before_rebate, rebate):
    """Final tax payable = tax before rebate - rebate (cannot be negative)."""
    return round(max(0.0, tax_before_rebate - rebate), 2)


# ----------------------------------------------------------------------
# Data structures: list -> dictionary -> DataFrame
# ----------------------------------------------------------------------
def build_record(user_id, test_case_id, annual_income, total_relief):
    """
    Perform the full calculation and organise the results.
    Returns:
        record_list - results stored in a Python list
        record_dict - the same results converted to a dictionary with keys
    """
    chargeable = calculate_chargeable_income(annual_income, total_relief)
    tax_before = calculate_tax_before_rebate(chargeable)
    rebate = calculate_rebate(chargeable, tax_before)
    final_tax = calculate_final_tax(tax_before, rebate)

    record_list = [
        user_id,
        test_case_id,
        YEAR_OF_ASSESSMENT,
        round(annual_income, 2),
        round(total_relief, 2),
        chargeable,
        tax_before,
        rebate,
        final_tax,
    ]
    record_dict = dict(zip(RECORD_COLUMNS, record_list))
    return record_list, record_dict


def records_to_dataframe(list_of_dicts):
    """Convert a list of dictionaries into a pandas DataFrame."""
    return pd.DataFrame(list_of_dicts, columns=RECORD_COLUMNS)


def process_test_cases(user_id):
    """
    Run the five test cases. Returns:
        all_lists  - list of lists (one list per test case)
        all_dicts  - list of dictionaries
        df         - DataFrame created from the list of dictionaries
    """
    all_lists = []
    all_dicts = []
    for test_id, income, relief in TEST_CASES:
        record_list, record_dict = build_record(user_id, test_id, income, relief)
        all_lists.append(record_list)
        all_dicts.append(record_dict)
    df = records_to_dataframe(all_dicts)
    return all_lists, all_dicts, df


# ----------------------------------------------------------------------
# Saving and retrieving records (tax_records.csv)
# ----------------------------------------------------------------------
def load_records(user_id=None):
    """
    Read tax_records.csv into a DataFrame. If user_id is given, only that
    user's records are returned. A missing file returns an empty DataFrame.
    """
    try:
        df = pd.read_csv(
            RECORDS_FILE,
            dtype={"User ID": str, "Test Case ID": str},
            keep_default_na=False,
        )
    except FileNotFoundError:
        return pd.DataFrame(columns=RECORD_COLUMNS)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=RECORD_COLUMNS)
    except Exception as error:
        print(f"Error reading {RECORDS_FILE}: {error}")
        return pd.DataFrame(columns=RECORD_COLUMNS)

    if user_id is not None:
        df = df[df["User ID"] == user_id]
    return df


def save_records(list_of_dicts):
    """
    Save a list of record dictionaries to tax_records.csv while keeping
    the records that were saved before.
    If a test case (e.g. T01) for the same user already exists, it is
    replaced so the file never contains duplicate test cases.
    Returns True if saved successfully.
    """
    new_df = records_to_dataframe(list_of_dicts)
    old_df = load_records()

    # Remove older copies of the same test case for the same user
    for record in list_of_dicts:
        if record["Test Case ID"] != "N/A":
            same_case = (old_df["User ID"] == record["User ID"]) & (
                old_df["Test Case ID"] == record["Test Case ID"]
            )
            old_df = old_df[~same_case]

    combined_df = pd.concat([old_df, new_df], ignore_index=True)

    try:
        combined_df.to_csv(RECORDS_FILE, index=False)
        return True
    except PermissionError:
        print(f"Cannot write to {RECORDS_FILE}. Close it if it is open in Excel.")
    except Exception as error:
        print(f"Could not save records: {error}")
    return False


def display_records(df):
    """Print a DataFrame of tax records in a readable format."""
    if df.empty:
        print("No tax records found.")
        return
    show_df = df.copy()
    money_columns = [
        "Annual Income",
        "Total Tax Relief",
        "Chargeable Income",
        "Tax Before Rebate",
        "Tax Rebate",
        "Final Tax Payable",
    ]
    for column in money_columns:
        show_df[column] = show_df[column].astype(float).map("{:,.2f}".format)
    print(show_df.to_string(index=False))


def display_result(record_dict):
    """Show one tax calculation result clearly."""
    print("\n" + "=" * 45)
    print(f"  TAX CALCULATION RESULT (YA {record_dict['Year of Assessment']})")
    print("=" * 45)
    print(f"  Annual Income      : {format_rm(record_dict['Annual Income'])}")
    print(f"  Total Tax Relief   : {format_rm(record_dict['Total Tax Relief'])}")
    print(f"  Chargeable Income  : {format_rm(record_dict['Chargeable Income'])}")
    print(f"  Tax Before Rebate  : {format_rm(record_dict['Tax Before Rebate'])}")
    print(f"  Tax Rebate         : {format_rm(record_dict['Tax Rebate'])}")
    print("-" * 45)
    print(f"  FINAL TAX PAYABLE  : {format_rm(record_dict['Final Tax Payable'])}")
    print("=" * 45)