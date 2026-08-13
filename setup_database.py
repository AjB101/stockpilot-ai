"""
setup_database.py

Creates the fictional SQLite inventory database
used by the StockPilot AI agent.

All data is synthetic and created only for this project.
"""

import sqlite3


DATABASE_NAME = "inventory.db"


def create_database():
    """Create the inventory database and add sample products."""

    # Connect to SQLite.
    # If inventory.db does not exist, SQLite creates it automatically.
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    # Create the inventory table.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            current_stock INTEGER NOT NULL,
            minimum_stock INTEGER NOT NULL,
            target_stock INTEGER NOT NULL
        )
    """)

    # Fictional inventory data.
    products = [
        ("Wireless Keyboard", "Accessories", 8, 10, 25),
        ("Gaming Mouse", "Accessories", 18, 10, 30),
        ("USB-C Hub", "Accessories", 4, 12, 30),
        ("Laptop Stand", "Office", 15, 8, 20),
        ("Webcam", "Electronics", 6, 10, 25),
        ("Noise-Canceling Headphones", "Electronics", 22, 10, 30),
    ]

    # Insert sample products.
    # INSERT OR IGNORE prevents duplicates if this script runs again.
    cursor.executemany("""
        INSERT OR IGNORE INTO inventory
        (product_name, category, current_stock, minimum_stock, target_stock)
        VALUES (?, ?, ?, ?, ?)
    """, products)

    connection.commit()
    connection.close()

    print("✅ StockPilot inventory database created successfully.")


if __name__ == "__main__":
    create_database()