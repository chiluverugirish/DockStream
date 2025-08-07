from rdkit import Chem
from rdkit.Chem import AllChem
import os

# Input SDF file
sdf_path = "Desktop/Getting-Started/protac-invent/DockStream-master/result/BTK/docked_result_docking_weight1_custom_sum_contain_oxygen_bond_distance_aromatic_linkinvent_7_9_3/ADV_ligands_docked.sdf"

# Output directory for PDB files
output_dir = "docked_pdbs"
os.makedirs(output_dir, exist_ok=True)

# Load molecules from SDF
suppl = Chem.SDMolSupplier(sdf_path, removeHs=False)

# Convert each molecule to PDB
for i, mol in enumerate(suppl):
    if mol is None:
        continue
    AllChem.EmbedMolecule(mol)
    AllChem.UFFOptimizeMolecule(mol)
    pdb_filename = os.path.join(output_dir, f"docked_{i+1}.pdb")
    Chem.MolToPDBFile(mol, pdb_filename)
    print(f"✅ Saved: {pdb_filename}")
