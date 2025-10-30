from database import get_connection

def user_menu():
    """User login and main dashboard."""
    conn = get_connection()
    cur = conn.cursor()

    print("\n--- USER LOGIN ---")
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    # Verify user credentials
    cur.execute("SELECT username, total_credits, used_credits FROM users WHERE username=? AND password=?", (username, password))
    user = cur.fetchone()

    if not user:
        print("❌ Invalid username or password.")
        conn.close()
        return

    print(f"\n✅ Welcome {username}!")

    while True:
        print("""
=== USER DASHBOARD ===
1. View Carbon Balance
2. Log Emission
3. Request to Buy Credits
4. Request to Sell Credits
5. View Current Carbon Credit Rate
6. Logout
""")

        choice = input("Select (1–6): ").strip()

        # 1. View Carbon Balance
        if choice == "1":
            cur.execute("SELECT total_credits, used_credits FROM users WHERE username=?", (username,))
            total, used = cur.fetchone()
            remaining = total - used
            print(f"\n🌿 Carbon Balance for {username}:")
            print(f"Total Credits: {total} kg CO₂")
            print(f"Used Credits: {used} kg CO₂")
            print(f"Remaining Credits: {remaining} kg CO₂\n")

        # 2. Log Emission
        elif choice == "2":
            try:
                emission = float(input("Enter emission amount (kg CO₂): "))
                if emission <= 0:
                    print("⚠️ Emission must be positive.")
                    continue
                cur.execute("SELECT used_credits, total_credits FROM users WHERE username=?", (username,))
                used, total = cur.fetchone()
                used += emission
                if used > total:
                    print("⚠️ Warning: You’ve exceeded your total carbon credits!")
                cur.execute("UPDATE users SET used_credits=? WHERE username=?", (used, username))
                conn.commit()
                print(f"✅ Emission of {emission} kg CO₂ logged successfully.")
            except ValueError:
                print("❌ Invalid input.")

        # 3. Request to Buy Credits
        elif choice == "3":
            seller = input("Enter seller username: ").strip()
            try:
                amount = float(input("Enter amount to buy (kg CO₂): "))
                cur.execute("INSERT INTO trade_requests (buyer, seller, amount, status) VALUES (?, ?, ?, 'pending')", (username, seller, amount))
                conn.commit()
                print(f"🛒 Buy request of {amount} kg CO₂ from {seller} sent for manager approval.")
            except ValueError:
                print("❌ Invalid amount.")

        # 4. Request to Sell Credits
        elif choice == "4":
            buyer = input("Enter buyer username: ").strip()
            try:
                amount = float(input("Enter amount to sell (kg CO₂): "))
                cur.execute("INSERT INTO trade_requests (buyer, seller, amount, status) VALUES (?, ?, ?, 'pending')", (buyer, username, amount))
                conn.commit()
                print(f"💰 Sell request of {amount} kg CO₂ to {buyer} sent for manager approval.")
            except ValueError:
                print("❌ Invalid amount.")

        # 5. View Current Carbon Credit Rate
        elif choice == "5":
            cur.execute("SELECT carbon_rate FROM settings ORDER BY id DESC LIMIT 1")
            rate = cur.fetchone()
            if rate:
                print(f"\n🌍 Current Carbon Credit Rate: {rate[0]} per kg CO₂\n")
            else:
                print("❌ Rate not set yet by admin.\n")

        # 6. Logout
        elif choice == "6":
            print("🔒 Logging out user...")
            break

        else:
            print("❌ Invalid option. Try again.")

    conn.close()
