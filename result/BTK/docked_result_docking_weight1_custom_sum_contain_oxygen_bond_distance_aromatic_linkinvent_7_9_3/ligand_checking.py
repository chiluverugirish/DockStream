from rdkit import Chem

sdf_path = "/home/protacinvent/Desktop/Getting Started/protac-invent/DockStream-master/result/BTK/docked_result_docking_weight1_custom_sum_contain_oxygen_bond_distance_aromatic_linkinvent_7_9_3/rearranged_h_mini.sdf"
supplier = Chem.SDMolSupplier(sdf_path, removeHs=False)

for i, mol in enumerate(supplier):
    if mol is None:
        print(f"❌ Molecule {i} could not be read!")
    else:
        print(f"✅ Molecule {i} loaded with {mol.GetNumAtoms()} atoms.")
