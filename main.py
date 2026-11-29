"""
main.py
Malaysian Tax Input Program (YA 2026)
SQITK 3073 Business Analytics Programming - Individual Project

Main program flow: register / login -> calculate tax -> save and view records.
All logic is in functions.py.
"""

import functions as fn


def register_menu():
    """Ask for a User ID and IC number and register a new user."""
    print("\n--- REGISTER NEW USER ---")
    user_id = input("Enter new User ID: ").strip()
    ic_number = input("Enter 12-digit IC number (digits only): ").strip()

    success, message = fn.register_user(user_id, ic_number)
    print(message)


def login_menu():
    """
    Ask for login details (max 3 attempts).
    Returns the User ID if login is successful, otherwise None.
    """
    print("\n--- LOGIN ---")
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        user_id = input("User ID: ").strip()
        password = input("Password (last 4 digits of IC): ").strip()

        if fn.authenticate_user(user_id, password):
            print(f"Login successful. Welcome, {user_id}!")
            return user_id

        remaining = max_attempts - attempt
        print(f"Incorrect User ID or password. Attempts left: {remaining}")

    print("Too many failed attempts. Returning to main menu.")
    return None


def calculate_tax_menu(user_id):
    """Get income and relief, calculate tax, show the result and optionally save."""
    print("\n--- CALCULATE INCOME TAX ---")
    print("Note: enter the TOTAL tax relief, including the RM9,000 individual relief.")

    annual_income = fn.get_float_input("Annual income (RM): ")
    total_relief = fn.get_float_input("Total tax relief (RM): ")

    # Process: list -> dictionary
    record_list, record_dict = fn.build_record(user_id, "N/A", annual_income, total_relief)
    fn.display_result(record_dict)

    # Show the data processing sequence
    print("\nStep 1 - Record stored in a Python list:")
    print(record_list)
    print("\nStep 2 - List converted into a dictionary:")
    print(record_dict)

    # Dictionary -> DataFrame
    df = fn.records_to_dataframe([record_dict])
    print("\nStep 3 - Dictionary converted into a pandas DataFrame:")
    print(df.to_string(index=False))

    while True:
        choice = input("\nSave this record to tax_records.csv? (y/n): ").strip().lower()
        if choice == "y":
            if fn.save_records([record_dict]):
                print("Record saved successfully.")
            break
        elif choice == "n":
            print("Record not saved.")
            break
        else:
            print("Please enter 'y' or 'n'.")


def view_records_menu(user_id):
    """Retrieve and display the logged-in user's saved records."""
    print(f"\n--- SAVED TAX RECORDS FOR {user_id} ---")
    df = fn.load_records(user_id)
    fn.display_records(df)


def run_test_cases_menu(user_id):
    """Run the five test cases T01-T05, save them and display the saved records."""
    print("\n--- RUN TAX CALCULATION TEST CASES (T01 - T05) ---")
    all_lists, all_dicts, df = fn.process_test_cases(user_id)

    print("\nStep 1 - Each test case stored as a list:")
    for row in all_lists:
        print(row)

    print("\nStep 2 - Lists converted into a list of dictionaries:")
    for row in all_dicts:
        print(row)

    print("\nStep 3 - List of dictionaries converted into a pandas DataFrame:")
    print(df.to_string(index=False))

    if fn.save_records(all_dicts):
        print("\nStep 4 - All five test cases saved to tax_records.csv.")
        print("\nStep 5 - Records retrieved from tax_records.csv:")
        fn.display_records(fn.load_records(user_id))


def user_menu(user_id):
    """Menu shown after a successful login."""
    while True:
        print(f"\n===== TAX MENU (User: {user_id}) =====")
        print("1. Calculate income tax")
        print("2. View my saved tax records")
        print("3. Run test cases (T01 - T05)")
        print("4. Logout")
        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            calculate_tax_menu(user_id)
        elif choice == "2":
            view_records_menu(user_id)
        elif choice == "3":
            run_test_cases_menu(user_id)
        elif choice == "4":
            print("Logged out.")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3 or 4.")


def main():
    """Main menu: only registered users can reach the tax system."""
    print("=" * 45)
    print("   MALAYSIAN TAX INPUT PROGRAM (YA 2026)")
    print("=" * 45)

    while True:
        print("\n===== MAIN MENU =====")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        choice = input("Enter your choice (1-3): ").strip()

        if choice == "1":
            register_menu()
        elif choice == "2":
            user_id = login_menu()
            if user_id is not None:
                user_menu(user_id)
        elif choice == "3":
            print("Thank you. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2 or 3.")


if __name__ == "__main__":
    main()