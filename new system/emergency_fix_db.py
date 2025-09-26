"""
Emergency fix for corrupt decimal values in SQLite database.
Run this script with: pharma_env\Scripts\python.exe emergency_fix_db.py
"""

import os
import sys
import sqlite3

# Define the database path
db_path = "c:\\Users\\KPI-DvOps\\Desktop\\New folder\\new system\\db.sqlite3"

def emergency_fix():
    """
    Emergency fix for corrupt decimal values in SQLite database
    """
    print(f"Opening database at {db_path}")
    
    # Check if database exists
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        return
    
    # Connect to the database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        for table_name in [row[0] for row in tables]:
            # Skip django internal tables
            if table_name.startswith('sqlite_') or table_name.startswith('django_'):
                continue
                
            print(f"\nChecking table: {table_name}")
            
            # Get columns
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            for col in columns:
                col_name = col[1]
                col_type = col[2].lower()
                
                # Look for decimal/numeric columns
                if any(t in col_type for t in ['decimal', 'numeric', 'real', 'double', 'float']):
                    print(f"  Found numeric column: {col_name}")
                    
                    # Update any NULL or invalid values to 0
                    cursor.execute(f"""
                        UPDATE {table_name} 
                        SET {col_name} = 0 
                        WHERE {col_name} IS NULL 
                           OR typeof({col_name}) != 'real' 
                           OR typeof({col_name}) != 'integer'
                    """)
                    
                    # Get count of updated rows
                    changes = cursor.rowcount
                    if changes > 0:
                        print(f"    Updated {changes} rows in {col_name}")
                    
                    # Force convert all values to proper numeric format
                    cursor.execute(f"""
                        UPDATE {table_name} 
                        SET {col_name} = CAST({col_name} AS REAL)
                    """)
                    
                    print(f"    Converted all values in {col_name} to REAL type")
        
        # Specifically handle the problematic RawMaterialBatch table
        print("\nSpecifically fixing raw_materials_rawmaterialbatch table...")
        
        cursor.execute("""
            UPDATE raw_materials_rawmaterialbatch 
            SET quantity_received = 0 
            WHERE quantity_received IS NULL
        """)
        
        cursor.execute("""
            UPDATE raw_materials_rawmaterialbatch 
            SET quantity_remaining = 0 
            WHERE quantity_remaining IS NULL
        """)
        
        cursor.execute("""
            UPDATE raw_materials_rawmaterialbatch 
            SET quantity_received = CAST(quantity_received AS REAL)
        """)
        
        cursor.execute("""
            UPDATE raw_materials_rawmaterialbatch 
            SET quantity_remaining = CAST(quantity_remaining AS REAL)
        """)
        
        # Commit all changes
        conn.commit()
        print("\nAll changes committed to database.")
        
    except Exception as e:
        print(f"Error during database repair: {e}")
    finally:
        conn.close()
        print("Database connection closed.")
        print("Please restart your server now.")

if __name__ == "__main__":
    emergency_fix()