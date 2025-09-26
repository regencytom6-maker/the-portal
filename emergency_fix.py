# Emergency fix for phantom BMR references
import os
import django
import sys

# Set up Django environment
sys.path.append('.')  # Add current directory to path
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from django.db import connection

def emergency_fix():
    print("Starting emergency fix for phantom BMR references...")
    
    # The specific BMR number causing issues
    phantom_bmr_number = "BMR20250001"
    
    # Try direct SQL to find the problem
    with connection.cursor() as cursor:
        # First, try to find if this BMR even exists
        cursor.execute("SELECT id, bmr_number, batch_number FROM bmr_bmr WHERE bmr_number = %s", [phantom_bmr_number])
        bmrs = cursor.fetchall()
        
        if bmrs:
            print(f"Found {len(bmrs)} BMR entries with number {phantom_bmr_number}:")
            for bmr in bmrs:
                print(f"  - ID: {bmr[0]}, BMR Number: {bmr[1]}, Batch Number: {bmr[2]}")
            
            # Delete BMR and all dependent records
            for bmr in bmrs:
                bmr_id = bmr[0]
                print(f"Deleting all phases for BMR ID {bmr_id}...")
                cursor.execute("DELETE FROM workflow_batchphaseexecution WHERE bmr_id = %s", [bmr_id])
                phase_count = cursor.rowcount
                print(f"Deleted {phase_count} phase executions")
                
                print(f"Deleting BMR record with ID {bmr_id}...")
                cursor.execute("DELETE FROM bmr_bmr WHERE id = %s", [bmr_id])
                print(f"Deleted BMR record: {cursor.rowcount}")
        else:
            print(f"No BMR record found with number {phantom_bmr_number}")
            
        # Look for phases referencing non-existent BMRs
        cursor.execute("""
            SELECT bpe.id, bpe.bmr_id, pp.phase_name, bpe.status 
            FROM workflow_batchphaseexecution bpe
            JOIN workflow_productionphase pp ON bpe.phase_id = pp.id
            LEFT JOIN bmr_bmr bmr ON bpe.bmr_id = bmr.id
            WHERE bmr.id IS NULL
        """)
        
        orphaned_phases = cursor.fetchall()
        
        if orphaned_phases:
            print(f"\nFound {len(orphaned_phases)} orphaned phase executions:")
            for phase in orphaned_phases:
                print(f"  - Phase ID: {phase[0]}, BMR ID: {phase[1]}, Phase: {phase[2]}, Status: {phase[3]}")
            
            print("\nDeleting orphaned phases...")
            cursor.execute("""
                DELETE FROM workflow_batchphaseexecution 
                WHERE bmr_id NOT IN (SELECT id FROM bmr_bmr)
            """)
            print(f"Deleted {cursor.rowcount} orphaned phase executions")
        else:
            print("\nNo orphaned phase executions found")
        
        # Look for phases with comments containing the phantom BMR number
        cursor.execute("""
            SELECT bpe.id, bpe.bmr_id, pp.phase_name, bpe.status 
            FROM workflow_batchphaseexecution bpe
            JOIN workflow_productionphase pp ON bpe.phase_id = pp.id
            WHERE bpe.operator_comments LIKE %s
        """, [f'%{phantom_bmr_number}%'])
        
        comment_phases = cursor.fetchall()
        
        if comment_phases:
            print(f"\nFound {len(comment_phases)} phases with comments referencing {phantom_bmr_number}:")
            for phase in comment_phases:
                print(f"  - Phase ID: {phase[0]}, BMR ID: {phase[1]}, Phase: {phase[2]}, Status: {phase[3]}")
            
            print("\nDeleting phases with comments referencing the phantom BMR...")
            cursor.execute("""
                DELETE FROM workflow_batchphaseexecution 
                WHERE operator_comments LIKE %s
            """, [f'%{phantom_bmr_number}%'])
            print(f"Deleted {cursor.rowcount} phases with references in comments")
        else:
            print(f"\nNo phases found with comments referencing {phantom_bmr_number}")
        
    print("\nEmergency fix completed!")
    print("Please restart the server.")

if __name__ == "__main__":
    emergency_fix()