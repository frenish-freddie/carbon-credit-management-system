from database import get_connection

def admin_menu():
    """Admin dashboard with options to manage users and managers."""
    conn = get_connection()
    cur = conn.cursor()

    print("\n--- ADMIN LOGIN ---")
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    cur.execute("SELECT * FROM admins WHERE username=? AND password=?", (username, password))
    admin = cur.fetchone()

    if not admin:
        print("❌ Incorrect admin credentials.\n")
        conn.close()
        return

    print(f"\n--- ADMIN DASHBOARD ({username}) ---")
    
    while True:
        print("""
1. View All Users
2. Add User
3. Remove User
4. Add Manager
5. Remove Manager
6. View All Managers
7. Set Carbon Credit Rate
8. View Carbon Credit Rate
9. Logout
""")
        choice = input("Select (1–9): ").strip()

        # VIEW USERS
        if choice == "1":
            cur.execute("SELECT username, total_credits, used_credits FROM users")
            users = cur.fetchall()
            if users:
                print("\n--- All Users ---")
                for u in users:
                    rem = u[1] - u[2]
                    print(f"User: {u[0]} | Total: {u[1]} | Used: {u[2]} | Remaining: {rem}")
            else:
                print("No users found.")

        # ADD USER
        elif choice == "2":
            uname = input("New Username: ").strip()
            pwd = input("Password: ").strip()
            credits = float(input("Total Credits (kg CO₂): "))
            try:
                cur.execute("INSERT INTO users (username, password, total_credits, used_credits) VALUES (?, ?, ?, 0)", 
                            (uname, pwd, credits))
                conn.commit()
                print(f"✅ User '{uname}' added.")
            except:
                print("⚠️ User already exists!")

        # REMOVE USER
        elif choice == "3":
            uname = input("Username to remove: ").strip()
            cur.execute("DELETE FROM users WHERE username=?", (uname,))
            conn.commit()
            print(f"🗑️ User '{uname}' removed (if existed).")

        # ADD MANAGER
        elif choice == "4":
            mname = input("Manager Username: ").strip()
            mpwd = input("Password: ").strip()
            try:
                cur.execute("INSERT INTO managers (username, password) VALUES (?, ?)", (mname, mpwd))
                conn.commit()
                print(f"✅ Manager '{mname}' added successfully.")
            except:
                print("⚠️ Manager already exists!")

        # REMOVE MANAGER
        elif choice == "5":
            mname = input("Manager Username to remove: ").strip()
            cur.execute("DELETE FROM managers WHERE username=?", (mname,))
            conn.commit()
            print(f"🗑️ Manager '{mname}' removed (if existed).")

        # VIEW MANAGERS
        elif choice == "6":
            cur.execute("SELECT username FROM managers")
            managers = cur.fetchall()
            if managers:
                print("\n--- All Managers ---")
                for m in managers:
                    print(f"👤 Manager: {m[0]}")
            else:
                print("No managers found.")

        # SET RATE
        elif choice == "7":
            rate = float(input("Enter new carbon rate (per kg): "))
            cur.execute("DELETE FROM settings")
            cur.execute("INSERT INTO settings (carbon_rate) VALUES (?)", (rate,))
            conn.commit()
            print(f"✅ Carbon rate set to {rate} per kg.")

        # VIEW RATE
        elif choice == "8":
            cur.execute("SELECT carbon_rate FROM settings ORDER BY id DESC LIMIT 1")
            rate = cur.fetchone()
            if rate:
                print(f"🌿 Current Carbon Rate: {rate[0]} per kg")
            else:
                print("❌ No rate set yet.")

        # LOGOUT
        elif choice == "9":
            print("🔒 Logging out...\n")
            break

        else:
            print("❌ Invalid option. Try again.")

    conn.close()

    