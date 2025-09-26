# simple_fix.py
import sys

print("Simple script running")
print("Python version:", sys.version)

# Loop through each BMR and create a simple record
for bmr_num in ['BMR20250010', 'BMR20250011', 'BMR20250012']:
    print(f"Processing {bmr_num}")
    
    # Simulate some work
    for i in range(3):
        print(f"  Step {i+1} for {bmr_num}")
        
    print(f"Completed {bmr_num}")

print("Script finished")
