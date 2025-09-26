import os
import shutil

# Define source and destination paths
source_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fix_qc_buttons.js')
dest_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'new system', 'static', 'js')
dest_file = os.path.join(dest_dir, 'fix_qc_buttons.js')

# Make sure destination directory exists
if not os.path.exists(dest_dir):
    os.makedirs(dest_dir)

# Copy the file
shutil.copy2(source_file, dest_file)
print(f"Copied {source_file} to {dest_file}")

# Update the template to include this script
template_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 
                           'new system', 'templates', 'dashboards', 'qc_dashboard.html')

with open(template_path, 'r') as file:
    content = file.read()

# Add the script to the end of the head_scripts block
script_tag = "{% endblock head_scripts %}"
script_include = '<script src="{% static \'js/fix_qc_buttons.js\' %}"></script>\n{% endblock head_scripts %}'

if script_tag in content:
    content = content.replace(script_tag, script_include)

    with open(template_path, 'w') as file:
        file.write(content)
    print(f"Added script tag to {template_path}")
else:
    print(f"Could not find {script_tag} in {template_path}")

print("Done!")