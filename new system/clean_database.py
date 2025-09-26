"""
Direct SQLite fix for invalid decimal values.
Run this script with: pharma_env\Scripts\python.exe clean_database.py
"""

import os
import sys
import sqlite3
import django

# Set up Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from django.conf import settings

def clean_database():
    """
    Direct SQLite database cleanup for invalid decimal values
    """
    print("Starting SQLite database cleanup...")
    
    # Get database path
    db_path = settings.DATABASES['default']['NAME']
    
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        return
    
    print(f"Opening database at {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. First fix raw_materials_rawmaterialbatch table directly
    print("\nFixing raw_materials_rawmaterialbatch table...")
    
    # Get all rows with quantity fields
    cursor.execute("""
        SELECT id, quantity_received, quantity_remaining 
        FROM raw_materials_rawmaterialbatch
    """)
    
    rows = cursor.fetchall()
    fixed_count = 0
    
    for row in rows:
        row_id = row[0]
        qty_received = row[1]
        qty_remaining = row[2]
        
        # Flag to track if this row needs updating
        needs_update = False
        new_qty_received = qty_received
        new_qty_remaining = qty_remaining
        
        # Try to clean quantity_received
        try:
            # Skip if it's a valid number
            float(qty_received)
        except (ValueError, TypeError):
            # Not a valid number, clean it
            try:
                if isinstance(qty_received, str):
                    qty_received = qty_received.replace(',', '.').strip()
                    qty_received = ''.join([c for c in qty_received if c.isdigit() or c == '.'])
                    if qty_received.count('.') > 1:
                        parts = qty_received.split('.')
                        qty_received = parts[0] + '.' + ''.join(parts[1:])
                    if not qty_received:
                        qty_received = '0.0'
                
                new_qty_received = float(qty_received)
            except:
                new_qty_received = 0.0
            
            needs_update = True
            print(f"  Fixing row {row_id} quantity_received: {qty_received} → {new_qty_received}")
        
        # Try to clean quantity_remaining
        try:
            # Skip if it's a valid number
            float(qty_remaining)
        except (ValueError, TypeError):
            # Not a valid number, clean it
            try:
                if isinstance(qty_remaining, str):
                    qty_remaining = qty_remaining.replace(',', '.').strip()
                    qty_remaining = ''.join([c for c in qty_remaining if c.isdigit() or c == '.'])
                    if qty_remaining.count('.') > 1:
                        parts = qty_remaining.split('.')
                        qty_remaining = parts[0] + '.' + ''.join(parts[1:])
                    if not qty_remaining:
                        qty_remaining = '0.0'
                
                new_qty_remaining = float(qty_remaining)
            except:
                new_qty_remaining = 0.0
            
            needs_update = True
            print(f"  Fixing row {row_id} quantity_remaining: {qty_remaining} → {new_qty_remaining}")
        
        # Ensure quantity_remaining <= quantity_received
        if new_qty_remaining > new_qty_received:
            new_qty_remaining = new_qty_received
            needs_update = True
            print(f"  Adjusting row {row_id} quantity_remaining to match quantity_received: {new_qty_remaining}")
        
        # Update the row if needed
        if needs_update:
            cursor.execute("""
                UPDATE raw_materials_rawmaterialbatch 
                SET quantity_received = ?, quantity_remaining = ? 
                WHERE id = ?
            """, (new_qty_received, new_qty_remaining, row_id))
            fixed_count += 1
    
    # 2. Check other tables with decimal fields
    tables_to_check = [
        "raw_materials_rawmaterial",
        "products_product",
        "raw_materials_materialdispensingitem"
    ]
    
    for table in tables_to_check:
        try:
            # Check if table exists
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            if not cursor.fetchone():
                print(f"\nTable {table} not found, skipping")
                continue
            
            print(f"\nChecking table: {table}")
            
            # Get column info
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            
            for col in columns:
                col_name = col[1]
                col_type = col[2].lower()
                
                # Look for decimal/numeric columns
                if 'decimal' in col_type or 'numeric' in col_type or 'real' in col_type or 'double' in col_type or 'float' in col_type:
                    print(f"  Checking decimal column: {col_name}")
                    
                    # Find rows with this column
                    cursor.execute(f"SELECT id, {col_name} FROM {table}")
                    rows = cursor.fetchall()
                    fixed = 0
                    
                    for row in rows:
                        row_id = row[0]
                        value = row[1]
                        
                        # Skip NULL values
                        if value is None:
                            continue
                        
                        # Try to clean the value
                        try:
                            # Skip if already a valid number
                            float(value)
                        except (ValueError, TypeError):
                            # Not a valid number, clean it
                            try:
                                if isinstance(value, str):
                                    value = value.replace(',', '.').strip()
                                    value = ''.join([c for c in value if c.isdigit() or c == '.'])
                                    if value.count('.') > 1:
                                        parts = value.split('.')
                                        value = parts[0] + '.' + ''.join(parts[1:])
                                    if not value:
                                        value = '0.0'
                                
                                new_value = float(value)
                            except:
                                new_value = 0.0
                            
                            # Update the record
                            cursor.execute(f"UPDATE {table} SET {col_name} = ? WHERE id = ?", 
                                          (new_value, row_id))
                            fixed += 1
                            print(f"    Fixed row {row_id}: {value} → {new_value}")
                    
                    print(f"  Fixed {fixed} values in {col_name} column")
        
        except Exception as table_error:
            print(f"Error processing table {table}: {table_error}")
    
    # Commit changes
    conn.commit()
    conn.close()
    
    print(f"\nDatabase cleanup completed. Fixed {fixed_count} rows in raw_materials_rawmaterialbatch table.")
    print("Please restart the server and try again.")

if __name__ == "__main__":
    clean_database()