
import copy
import json

users = [
    {
        "id": 1,
        "profile": {
            "name": "Ahmed",
            "phone": "01012345678",
            "email": "ahmed@gmail.com",
            "gender": "Male",
            "age": "25",
            "city": "Alexandria",
            "account_type": "Savings"
        },
        "login": {
            "password": "1234"
        },
        "wallet": {
            "balance": 5000,
            "currency": "EGP"
        },
        "settings": {
            "notifications": True,
            "language": "English"
        },
        "transactions": []
    },

    {
        "id": 2,
        "profile": {
            "name": "Manar",
            "phone": "01123456789",
            "email": "manar@gmail.com",
            "gender": "Female",
            "age": "23",
            "city": "Cairo",
            "account_type": "Current"
        },
        "login": {
            "password": "5678"
        },
        "wallet": {
            "balance": 8500,
            "currency": "EGP"
        },
        "settings": {
            "notifications": True,
            "language": "English"
        },
        "transactions": []
    },

    {
        "id": 3,
        "profile": {
            "name": "Abdelrahman",
            "phone": "01234567890",
            "email": "abdelrahman@gmail.com",
            "gender": "Male",
            "age": "30",
            "city": "Giza",
            "account_type": "Savings"
        },
        "login": {
            "password": "9999"
        },
        "wallet": {
            "balance": 12000,
            "currency": "EGP"
        },
        "settings": {
            "notifications": True,
            "language": "English"
        },
        "transactions": []
    }
]

users.append({
    "id": 4,
    "role": "admin",
    "profile": {
        "name": "Admin",
        "phone": "01000000000",
        "email": "admin@sicbank.com",
        "gender": "Male",
        "age": "35",
        "city": "Cairo",
        "account_type": "Current"
    },
    "login": {
        "password": "admin123"
    },
    "wallet": {
        "balance": 0,
        "currency": "EGP"
    },
    "settings": {
        "notifications": True,
        "language": "English"
    },
    "transactions": []
})

next_id = 5   # ID 4 is the admin
currencies = {"EGP": 1, "USD": 30, "SAR": 9}

atm = [
    [1, 0, 1, 1],
    [1, 1, 0, 1],
    [0, 1, 1, 0],
    [1, 0, 1, 1]]

VIP_LIMIT = 8000
logged_in_ids = set()
failed_login_ids = set()
snapshots = {}

DATA_FILE = "bank_data.json"

file = open(DATA_FILE, "a")
file.close()

file = open(DATA_FILE, "r")
text = file.read()
file.close()

if text != "":
    saved = json.loads(text)
    users = saved["users"]
    next_id = saved["next_id"]
    atm = saved["atm"]

while True:

    file = open(DATA_FILE, "w")
    json.dump({"users": users, "next_id": next_id, "atm": atm}, file, indent=4)
    file.close()

    print("\n WELCOME TO OUR SIC SMART BANK SYSTEM ")
    print("If you already have an account, enter login")
    print("If you do not have an account, enter register")
    print("To close the system, enter exit")

    choice = input("\nEnter your choice: ").strip().lower()

    if choice == "register":

        print("\n--- Registration ---")

        name = input("Please enter your name: ").strip().capitalize()
        password = input("Please enter your password (min 4 characters): ").strip()
        phone = input("Please enter your phone number: ").strip()
        email = input("Please enter your email: ").strip()
        gender = input("Please enter your gender (Male / Female): ").strip().capitalize()
        age = input("Please enter your age: ").strip()
        city = input("Please enter your city: ").strip()
        account_type = input("Please enter your account type (Savings / Current): ").strip().capitalize()

        if (name == "" or password == "" or phone == ""
                or email == "" or gender == "" or age == ""
                or city == "" or account_type == ""):
            print("All fields are required!")

        elif len(password) < 4:
            print("Password must be at least 4 characters.")

        elif len(phone) != 11 or not phone.isdigit():
            print("Invalid phone. It must be 11 digits.")

        elif "@" not in email or "." not in email:
            print("Invalid email.")

        elif gender not in ["Male", "Female"]:
            print("Gender must be Male or Female.")

        elif not age.isdigit() or int(age) < 18 or int(age) > 100:
            print("Age must be a number between 18 and 100.")

        elif account_type not in ["Savings", "Current"]:
            print("Account type must be Savings or Current.")

        else:
            for user in users:
                if (user["profile"]["phone"] == phone
                        or user["profile"]["email"] == email):
                    print("Phone number or email already exists!")
                    break
            else:
                new_user = {
                    "id": next_id,
                    "profile": {
                        "name": name,
                        "phone": phone,
                        "email": email,
                        "gender": gender,
                        "age": age,
                        "city": city,
                        "account_type": account_type
                    },
                    "login": {
                        "password": password
                    },
                    "wallet": {
                        "balance": 0,
                        "currency": "EGP"
                    },
                    "settings": {
                        "notifications": True,
                        "language": "English"
                    },
                    "transactions": []
                }

                users.append(new_user)
                print("\nSign up successful!")
                print("Your ID is:", next_id)
                next_id += 1


    elif choice == "login":

        print("\n--- Login ---")

        attempts = 0
        current_user = None

        while attempts < 3:

            user_id = input("Please enter your ID: ").strip()
            password = input("Please enter your password: ").strip()

            for user in users:
                if str(user["id"]) == user_id and user["login"]["password"] == password:
                    current_user = user

            if current_user is not None:
                break

            attempts = attempts + 1

            for user in users:
                if str(user["id"]) == user_id:
                    failed_login_ids.add(int(user_id))

            print("Invalid ID or password!")

            if attempts < 3:
                print("Attempts remaining:", 3 - attempts)

        if current_user is None:
            print("You have used all 3 attempts!")

        else:

            current_id = int(user_id)
            logged_in_ids.add(current_id)

            # ================== ADMIN MENU ==================
            if current_user.get("role") == "admin":

                while True:

                    active_users = set()
                    vip_users = set()
                    failed_users = set()
                    transfer_users = set()

                    for user in users:
                        if user.get("role") == "admin":
                            continue
                        uid = int(str(user["id"]))   # this user's ID as a number
                        if len(user["transactions"]) > 0 or uid in logged_in_ids:
                            active_users.add(uid)
                        if user["wallet"]["balance"] >= VIP_LIMIT:
                            vip_users.add(uid)
                        if uid in failed_login_ids:
                            failed_users.add(uid)
                        for tx in user["transactions"]:

                            if tx.split()[0] in ("Transfer", "Received"):
                                transfer_users.add(uid)

                    print("\n**************** Admin Reports ****************")
                    print("[0] Duplicate phone/email check")
                    print("[1] Transaction frequency report")
                    print("[2] User segment report")
                    print("[3] VIP vs active users analysis")
                    print("[4] All users (IDs and names)")
                    print("[5] ATM status / update ATM")
                    print("[6] Exit")
                    admin_option = input("Enter your choice [0-6]: ").strip()

                    if admin_option == "0":
                        print("\n--- Duplicate phone/email check ---")
                        phones = {}
                        emails = {}
                        for user in users:
                            uid = int(str(user["id"]))
                            phones.setdefault(str(user["profile"]["phone"]), []).append(uid)
                            emails.setdefault(str(user["profile"]["email"]), []).append(uid)

                        found = False
                        for phone_value, ids in phones.items():
                            if len(ids) > 1:
                                print("Duplicate phone:", phone_value, "-> user IDs", ids)
                                found = True
                        for email_value, ids in emails.items():
                            if len(ids) > 1:
                                print("Duplicate email:", email_value, "-> user IDs", ids)
                                found = True
                        if not found:
                            print("No duplicate phones or emails found.")

                    elif admin_option == "1":
                        print("\n--- Transaction frequency report ---")
                        target_id = input("Enter user ID for the per-user count: ").strip()
                        target = None
                        for user in users:
                            if str(user["id"]) == target_id:
                                target = user

                        if target is None:
                            print("User not found.")
                        else:
                            types = []
                            for tx in target["transactions"]:
                                types.append(tx.split()[0])
                            print("Operations of", target["profile"]["name"], ":", len(types))
                            for kind in sorted(set(types)):
                                print("  ", kind, ":", types.count(kind))
                        category_of = {"Deposit": "Income", "Received": "Income",
                                       "Withdraw": "Spending", "Transfer": "Spending"}
                        type_frequency = dict.fromkeys(category_of.keys(), 0)
                        category_frequency = dict.fromkeys(["Income", "Spending"], 0)

                        for user in users:
                            for tx in user["transactions"]:
                                kind = tx.split()[0]
                                type_frequency[kind] += 1
                                category_frequency[category_of[kind]] += 1

                        print("\nOperation types (all users):")
                        for kind, count in type_frequency.items():
                            print("  ", kind, count, "*" * count)
                        print("Categories (all users):")
                        for category, count in category_frequency.items():
                            print("  ", category, count, "*" * count)

                    elif admin_option == "2":
                        print("\n--- User segment report ---")
                        segments = {"active": active_users, "vip": vip_users,
                                    "failed login": failed_users, "transfers": transfer_users}
                        print("Active users:", active_users)
                        print("VIP users:", vip_users)
                        print("Users with failed login:", failed_users)
                        print("Users with transfers:", transfer_users)

                        check_id = input("\nCheck a user ID: ").strip()
                        segment = input("Segment (Active / VIP / Failed login / Transfers): ").strip().lower()

                        exists = False
                        for user in users:
                            if str(user["id"]) == check_id and user.get("role") != "admin":
                                exists = True

                        if not exists or segment not in segments:
                            print("Unknown user ID or segment.")
                        elif int(check_id) in segments[segment]:
                            print("User", check_id, "IS in the", segment, "segment.")
                        else:
                            print("User", check_id, "is NOT in the", segment, "segment.")

                    elif admin_option == "3":
                        print("\n--- VIP vs active users analysis ---")
                        print("Active users:", active_users)
                        print("VIP users:", vip_users)
                        print("Union (all active or VIP):", active_users | vip_users)
                        print("Intersection (active VIP users):", active_users & vip_users)
                        print("Active but not VIP:", active_users - vip_users)
                        print("VIP but not active:", vip_users - active_users)
                        print("Symmetric difference (only one of them):", active_users ^ vip_users)
                        print("Transfers and failed login:", transfer_users & failed_users)

                    elif admin_option == "4":
                        print("\n--- All users (ID -> name) ---")
                        directory = {}
                        for user in users:
                            directory.update({int(str(user["id"])): user["profile"]["name"]})
                        for user_id_key, user_name in directory.items():
                            print("ID", user_id_key, ":", user_name)

                    elif admin_option == "5":
                        # round 0 = show the matrix and ask for an update
                        # round 1 = show the matrix again after the update
                        for round_number in range(2):
                            print("\n*************** ATM Availability ***************")
                            biggest = 0
                            for row in atm:
                                if len(row) > biggest:
                                    biggest = len(row)
                            print("         ", end="")
                            for c in range(biggest):
                                print("C" + str(c), end="   ")
                            print()
                            for i in range(len(atm)):
                                print("Row", i, end="    ")
                                for j in range(len(atm[i])):
                                    print(atm[i][j], end="    ")
                                print()

                            available = 0
                            out_of_service = 0
                            for i in range(len(atm)):
                                for j in range(len(atm[i])):
                                    if atm[i][j] == 1:
                                        available = available + 1
                                    else:
                                        out_of_service = out_of_service + 1
                            print()
                            print("Available ATMs:", available)
                            print("Out of service:", out_of_service)

                            if round_number == 0:
                                print()
                                row_text = input("Update ATM? row=").strip()
                                col_text = input("col=").strip()
                                status_text = input("new status=").strip()

                                if not (row_text.isdigit() and col_text.isdigit() and status_text.isdigit()):
                                    print("Row, column and status must be numbers.")
                                    break

                                r = int(row_text)
                                col = int(col_text)
                                new_status = int(status_text)

                                if r < len(atm) and col < len(atm[r]) and (new_status == 0 or new_status == 1):
                                    atm[r][col] = new_status
                                    print("ATM updated!")
                                else:
                                    print("Wrong row, column or status!")

                    elif admin_option == "6":
                        print("Admin logged out.")
                        break

                    else:
                        print("Invalid choice. Enter a number from 0 to 6.")

                continue

            # ================== CUSTOMER MENU ==================
            print("\n Welcome back", current_user["profile"]["name"], "*")
            print("Your balance is:", current_user["wallet"]["balance"], current_user["wallet"]["currency"])

            #UserMenu

            while True:
                print("\n[0] Deposit")
                print("[1] Withdraw")
                print("[2] Transfer")
                print("[3] Transaction history")
                print("[4] Reports")
                print("[5] Branch/ATM status")
                print("[6] Update personal info")
                print("[7] Exit")
                option = input("Enter your choice [0-7]: ").strip()

                if option == "0":
                    currency = input("Choose currency (EGP / USD / SAR): ").strip().upper()
                    amount_text = input("Enter the amount to deposit: ").strip()
                    if currency not in currencies:
                        print("Unsupported currency. Use EGP, USD or SAR.")
                    elif not amount_text.replace(".", "", 1).isdigit():
                        print("Invalid amount. Enter a positive number.")
                    elif float(amount_text) <= 0:
                        print("Amount must be positive.")
                    else:
                        amount = float(amount_text)
                        amount_in_egp = amount * currencies[currency]
                        current_user["wallet"]["balance"] += amount_in_egp
                        current_user["transactions"].append(f"Deposit {amount} {currency} = {amount_in_egp} EGP")
                        print("Deposit successful. Your balance is", current_user["wallet"]["balance"], "EGP")
                elif option == "1":
                    currency = input("Choose currency (EGP / USD / SAR): ").strip().upper()
                    amount_text = input("Enter the amount to withdraw: ").strip()
                    if currency not in currencies:
                        print("Unsupported currency. Use EGP, USD or SAR.")
                    elif not amount_text.replace(".", "", 1).isdigit():
                        print("Invalid amount. Enter a positive number.")
                    elif float(amount_text) <= 0:
                        print("Amount must be positive.")
                    else:
                        amount = float(amount_text)
                        amount_in_egp = amount * currencies[currency]
                        if amount_in_egp > current_user["wallet"]["balance"]:
                            print("Insufficient balance.")
                        else:
                            current_user["wallet"]["balance"] -= amount_in_egp
                            current_user["transactions"].append(f"Withdraw {amount} {currency} = {amount_in_egp} EGP")
                            print("Withdraw successful. Your balance is", current_user["wallet"]["balance"], "EGP")
                elif option == "2":
                    receiver_phone = input("Transfer to (phone): ").strip()
                    receiver = None
                    for user in users:
                        if user["profile"]["phone"] == receiver_phone:
                            receiver = user
                    if receiver is None or receiver.get("role") == "admin":
                        print("User not found.")
                    elif receiver is current_user:
                        print("You can't transfer to yourself.")
                    else:
                        currency = input("Choose currency (EGP / USD / SAR): ").strip().upper()
                        amount_text = input("Enter the amount to transfer: ").strip()
                        if currency not in currencies:
                            print("Unsupported currency. Use EGP, USD or SAR.")
                        elif not amount_text.replace(".", "", 1).isdigit():
                            print("Invalid amount. Enter a positive number.")
                        elif float(amount_text) <= 0:
                            print("Amount must be positive.")
                        else:
                            amount = float(amount_text)
                            amount_in_egp = amount * currencies[currency]
                            if amount_in_egp > current_user["wallet"]["balance"]:
                                print("Insufficient balance.")
                            else:
                                current_user["wallet"]["balance"] -= amount_in_egp
                                receiver["wallet"]["balance"] += amount_in_egp
                                current_user["transactions"].append(
                                    f"Transfer to {receiver['profile']['name']}: {amount} {currency} = {amount_in_egp} EGP")
                                receiver["transactions"].append(
                                    f"Received from {current_user['profile']['name']}: {amount} {currency} = {amount_in_egp} EGP")
                                print("Transfer successful. Your balance is", current_user["wallet"]["balance"], "EGP")
                elif option == "3":
                    history = current_user["transactions"]
                    if len(history) == 0:
                        print("No transactions yet.")
                    else:
                        print("[0] First operation")
                        print("[1] Last operation")
                        print("[2] Last 5 operations")
                        choice = input("Enter choice: ")
                        if choice == "0":
                            print(history[0])
                        elif choice == "1":
                            print(history[-1])
                        elif choice == "2":
                            for i in history[-5:]:
                                print(i)
                        else:
                            print("Invalid choice.")
                elif option == "4":
                    history = current_user["transactions"]
                    print("----- Report -----")
                    print("Name:", current_user["profile"]["name"])
                    if len(history) == 0:
                        print("Last operation: No operations yet.")
                    else:
                        print("Last operation:", history[-1])
                    print("Balance:", current_user["wallet"]["balance"], "EGP")
                elif option == "5":
                    print(" ATM Availability")
                    biggest = 0
                    for row in atm:
                        if len(row) > biggest:
                            biggest = len(row)
                    print("         ", end="")
                    for c in range(biggest):
                        print("C" + str(c), end="   ")
                    print()
                    for i in range(len(atm)):
                        print("Row", i, end="    ")
                        for j in range(len(atm[i])):
                            print(atm[i][j], end="    ")
                        print()
                    available = 0
                    out_of_service = 0

                    for i in range(len(atm)):
                        for j in range(len(atm[i])):
                            if atm[i][j] == 1:
                                available = available + 1
                            else:
                                out_of_service = out_of_service + 1

                    print()
                    print("Available ATMs:", available)
                    print("Out of service:", out_of_service)

                elif option == "6":
                    snapshot = copy.deepcopy(current_user)
                    changed = False

                    print("************* Update Personal Information *************")
                    print("[0] Change city")
                    print("[1] Change phone number")
                    print("[2] Change password")
                    print("[3] Add emergency contact")
                    print("[4] Remove optional field")
                    print("[5] Change email")
                    print("[6] View profile")
                    print("[7] Undo last profile update")

                    sub_choice = input("> ").strip()

                    if sub_choice == "0":
                        new_city = input("Enter new city: ").strip()
                        if new_city == "":
                            print("City cannot be empty.")
                        else:
                            current_user["profile"].update({"city": new_city})
                            print("City updated.")
                            changed = True

                    elif sub_choice == "1":
                        new_phone = input("Enter new phone number: ").strip()
                        phone_taken = False
                        for user in users:
                            if user["profile"]["phone"] == new_phone and user is not current_user:
                                phone_taken = True
                        if len(new_phone) != 11 or not new_phone.isdigit():
                            print("Invalid phone. It must be 11 digits.")
                        elif phone_taken:
                            print("Phone number already exists!")
                        else:
                            current_user["profile"].update({"phone": new_phone})
                            print("Phone number updated.")
                            changed = True

                    elif sub_choice == "2":
                        new_password = input("Enter new password: ").strip()
                        if len(new_password) < 4:
                            print("Password must be at least 4 characters.")
                        else:
                            current_user["login"].update({"password": new_password})
                            print("Password updated.")
                            changed = True

                    elif sub_choice == "3":
                        contact_name = input("Enter emergency contact name: ").strip()
                        contact_phone = input("Enter emergency contact phone: ").strip()
                        if contact_name == "" or len(contact_phone) != 11 or not contact_phone.isdigit():
                            print("Invalid contact. Name is required and phone must be 11 digits.")
                        else:
                            contacts = current_user.get("emergency_contacts", [])
                            contacts.append({"name": contact_name, "phone": contact_phone})
                            current_user.update({"emergency_contacts": contacts})
                            print("Emergency contact added successfully.")
                            changed = True

                    elif sub_choice == "4":
                        print("Available fields:", list(current_user.keys()))
                        field_to_remove = input("Enter optional field name to remove: ").strip()
                        protected_fields = {"id", "role", "profile", "login", "wallet", "settings", "transactions"}
                        if field_to_remove in protected_fields:
                            print("Cannot remove core account field.")
                        else:
                            removed = current_user.pop(field_to_remove, None)
                            if removed is not None:
                                print(f"Field '{field_to_remove}' removed.")
                                changed = True
                            else:
                                print("Field not found.")

                    elif sub_choice == "5":
                        new_email = input("Enter new email: ").strip()
                        email_taken = False
                        for user in users:
                            if user["profile"]["email"] == new_email and user is not current_user:
                                email_taken = True
                        if "@" not in new_email or "." not in new_email:
                            print("Invalid email.")
                        elif email_taken:
                            print("Email already exists!")
                        else:
                            current_user["profile"].update({"email": new_email})
                            print("Email updated.")
                            changed = True

                    elif sub_choice == "6":
                        print("\n--- Profile ---")
                        for key, value in current_user["profile"].items():
                            print(key, ":", value)
                        print("Fields:", list(current_user["profile"].keys()))
                        print("Values:", list(current_user["profile"].values()))

                    elif sub_choice == "7":
                        if current_id in snapshots:
                            old = snapshots.pop(current_id)
                            current_user["profile"] = old["profile"]
                            current_user["login"] = old["login"]
                            if "emergency_contacts" in old:
                                current_user["emergency_contacts"] = old["emergency_contacts"]
                            else:
                                current_user.pop("emergency_contacts", None)
                            print("Last profile update was undone.")
                        else:
                            print("Nothing to undo.")

                    else:
                        print("Invalid choice.")

                    if changed:
                        snapshots.update({current_id: snapshot})
                        print("Profile updated. Snapshot saved before changes.")

                elif option == "7":
                    print("See you soon!")
                    break

                else:
                    print("Invalid choice. Enter a number from 0 to 7.")


    elif choice == "exit":

        print("\nThank you for using SIC Smart Bank!")

        # Save one last time before closing
        file = open(DATA_FILE, "w")
        json.dump({"users": users, "next_id": next_id, "atm": atm}, file, indent=4)
        file.close()

        break

    else:

        print("Invalid choice! Please enter login, register, or exit.")