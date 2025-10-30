from database import init_db
from carbonadmin import admin_menu
from carbonmanager import manager_menu
from carbonacc import user_menu


def main():
    """Main entry point for Carbon Credit Management System."""
    init_db()

    print("=== CARBON CREDIT MANAGEMENT SYSTEM ===")

    while True:
        print("\nLogin as:")
        print("1. Admin")
        print("2. Manager")
        print("3. User")
        print("4. Exit")

        choice = input("Select (1–4): ").strip()

        if choice == "1":
            admin_menu()
        elif choice == "2":
            manager_menu()
        elif choice == "3":
            user_menu()
        elif choice == "4":
            print("Exiting...")
            break
        else:
            print(" Invalid option. Try again.")

if __name__ == "__main__":
    main()
        