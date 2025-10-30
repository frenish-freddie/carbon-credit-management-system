from database import get_connection

def manager_menu():
    """Manager login and transaction control dashboard."""
    conn = get_connection()
    cur = conn.cursor()

    print("\n--- MANAGER LOGIN ---")
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    # Verify manager credentials
    cur.execute("SELECT * FROM managers WHERE username=? AND password=?", (username, password))
    manager = cur.fetchone()

    if not manager:
        print("❌ Invalid manager credentials.")
        conn.close()
        return

    print(f"\n✅ Welcome Manager '{username}'")

    while True:
        print("""
--- MANAGER DASHBOARD ---
1. View Pending Transactions
2. Approve Transaction
3. Reject Transaction
4. View Approved Transactions
5. Logout
""")
        choice = input("Select (1–5): ").strip()

        # VIEW PENDING
        if choice == "1":
            cur.execute("SELECT id, buyer, seller, amount, status FROM trade_requests WHERE status='pending'")
            pending = cur.fetchall()
            if not pending:
                print("No pending transactions.")
            else:
                print("\n--- Pending Transactions ---")
                for t in pending:
                    print(f"ID: {t[0]} | Buyer: {t[1]} | Seller: {t[2]} | Amount: {t[3]} kg | Status: {t[4]}")

        # APPROVE TRANSACTION
        elif choice == "2":
            tid = input("Enter Transaction ID to approve: ").strip()
            cur.execute("SELECT buyer, seller, amount FROM trade_requests WHERE id=? AND status='pending'", (tid,))
            trade = cur.fetchone()

            if not trade:
                print("❌ Invalid or already processed transaction.")
                continue

            buyer, seller, amount = trade

            # Deduct credits from seller and add to buyer
            cur.execute("SELECT total_credits, used_credits FROM users WHERE username=?", (seller,))
            seller_data = cur.fetchone()
            cur.execute("SELECT total_credits, used_credits FROM users WHERE username=?", (buyer,))
            buyer_data = cur.fetchone()

            if not seller_data or not buyer_data:
                print("⚠️ Buyer or Seller not found.")
                continue

            seller_total, seller_used = seller_data
            buyer_total, buyer_used = buyer_data

            if seller_total - seller_used < amount:
                print("⚠️ Seller doesn't have enough available credits.")
                continue

            # Update credits
            seller_total -= amount
            buyer_total += amount

            cur.execute("UPDATE users SET total_credits=?, used_credits=? WHERE username=?", (seller_total, seller_used, seller))
            cur.execute("UPDATE users SET total_credits=?, used_credits=? WHERE username=?", (buyer_total, buyer_used, buyer))
            cur.execute("UPDATE trade_requests SET status='approved' WHERE id=?", (tid,))
            conn.commit()

            print(f"✅ Transaction {tid} approved successfully!")

        # REJECT TRANSACTION
        elif choice == "3":
            tid = input("Enter Transaction ID to reject: ").strip()
            cur.execute("UPDATE trade_requests SET status='rejected' WHERE id=? AND status='pending'", (tid,))
            conn.commit()
            print(f"🚫 Transaction {tid} rejected (if existed).")

        # VIEW APPROVED TRANSACTIONS
        elif choice == "4":
            cur.execute("SELECT id, buyer, seller, amount FROM trade_requests WHERE status='approved'")
            approved = cur.fetchall()
            if not approved:
                print("No approved transactions yet.")
            else:
                print("\n--- Approved Transactions ---")
                for t in approved:
                    print(f"ID: {t[0]} | Buyer: {t[1]} | Seller: {t[2]} | Amount: {t[3]} kg")

        # LOGOUT
        elif choice == "5":
            print("🔒 Logging out manager...")
            break

        else:
            print("❌ Invalid option. Try again.")

    conn.close()
