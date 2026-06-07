"""
Run this script to populate the database with sample demo data.
Usage: python sample_data.py
"""
from utils.database import init_database, save_user, save_expenses, save_goal

def load_sample():
    init_database()
    print("Creating sample user profiles...")

    # User 1 – good financial health
    uid1 = save_user("Ahmed Ali", 28, "Software Engineer", 120000, "Car", 2500000)
    save_expenses(uid1, {
        "Rent": 25000, "Food": 15000, "Transport": 8000,
        "Shopping": 10000, "Entertainment": 5000, "Bills": 7000, "Other": 5000
    })
    save_goal(uid1, "Car", 2500000, 150000)
    print(f"  Created user: Ahmed Ali (ID {uid1})")

    # User 2 – warning level
    uid2 = save_user("Sara Khan", 24, "Marketing Executive", 60000, "Laptop", 150000)
    save_expenses(uid2, {
        "Rent": 18000, "Food": 12000, "Transport": 5000,
        "Shopping": 15000, "Entertainment": 8000, "Bills": 4000, "Other": 3000
    })
    save_goal(uid2, "Laptop", 150000, 20000)
    print(f"  Created user: Sara Khan (ID {uid2})")

    # User 3 – excellent saver
    uid3 = save_user("Bilal Hassan", 35, "Business Owner", 250000, "Home", 8000000)
    save_expenses(uid3, {
        "Rent": 40000, "Food": 20000, "Transport": 15000,
        "Shopping": 15000, "Entertainment": 10000, "Bills": 12000, "Other": 8000
    })
    save_goal(uid3, "Home", 8000000, 2000000)
    print(f"  Created user: Bilal Hassan (ID {uid3})")

    print("\n✅ Sample data loaded! Launch the app and select a profile.")

if __name__ == "__main__":
    load_sample()
