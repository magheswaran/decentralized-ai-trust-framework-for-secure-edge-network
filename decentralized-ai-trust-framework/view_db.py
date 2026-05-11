import sqlite3
import os

def view_ledger(db_path="ledger.db"):
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found.")
        return

    print(f"\n--- VIEWING LEDGER: {db_path} ---\n")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get table info
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"Tables in database: {[t[0] for t in tables]}")
        
        # Get entries
        cursor.execute("SELECT * FROM ledger_entries ORDER BY id")
        rows = cursor.fetchall()
        
        # Get column names
        column_names = [description[0] for description in cursor.description]
        
        # Print header
        header = " | ".join(column_names)
        print("-" * len(header))
        print(header)
        print("-" * len(header))
        
        # Print rows
        for row in rows:
            print(" | ".join(str(val) for val in row))
            
        print("-" * len(header))
        print(f"\nTotal entries: {len(rows)}")
        
        conn.close()
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    view_ledger()
