import os
import requests

# Define output directory
output_dir = "/home/protacinvent/Desktop/Getting Started/protac-invent/DockStream-master/result/BTK"
os.makedirs(output_dir, exist_ok=True)

# Download PDB file
pdb_id = "6w8i"
url = f"https://files.rcsb.org/download/{pdb_id.upper()}.pdb"
output_pdb = os.path.join(output_dir, f"{pdb_id}.pdb")

response = requests.get(url)
with open(output_pdb, "wb") as f:
    f.write(response.content)

print(f"✅ Downloaded {pdb_id.upper()} to {output_pdb}")
