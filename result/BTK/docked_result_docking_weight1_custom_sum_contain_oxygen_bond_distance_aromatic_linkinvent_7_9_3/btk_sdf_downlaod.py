import os
import requests

# Destination directory
dest_folder = "/home/protacinvent/Desktop/Getting Started/protac-invent/DockStream-master/result/BTK/docked_result_docking_weight1_custom_sum_contain_oxygen_bond_distance_aromatic_linkinvent_7_9_3"
os.makedirs(dest_folder, exist_ok=True)

# Use a known good CID for Ibrutinib that has 3D
cid = "24821094"
sdf_url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/CID/{cid}/record/SDF?record_type=3d"

# Output path
output_path = os.path.join(dest_folder, "rearranged_h_mini.sdf")

# Download
response = requests.get(sdf_url)
if response.status_code == 200:
    with open(output_path, "wb") as f:
        f.write(response.content)
    print(f"✅ Downloaded 3D SDF to: {output_path}")
else:
    print(f"❌ Failed to download SDF: {response.status_code}")
