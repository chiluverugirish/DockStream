from rdkit import Chem
from rdkit.Chem import AllChem
import os

sdf_path = "ADV_ligands_docked.sdf"  # ← Change this if your SDF has a different name
output_dir = "docked_pdbs"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

suppl = Chem.SDMolSupplier(sdf_path, removeHs=False)

for i, mol in enumerate(suppl):
    if mol is None:
        print(f"⚠️ Warning: Molecule {i} could not be read. Skipping.")
        continue

    # Add hydrogens and generate conformers
    AllChem.EmbedMolecule(mol, AllChem.ETKDG())
    AllChem.UFFOptimizeMolecule(mol)

    filename = os.path.join(output_dir, f"docked_{i+1}.pdb")
    with open(filename, "w") as f:
        f.write(Chem.MolToPDBBlock(mol))

    print(f"✅ Saved: {filename}")
