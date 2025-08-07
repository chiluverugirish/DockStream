from rdkit import Chem

sdf_path = "/home/protacinvent/Desktop/Getting_Started/protac-invent/DockStream-master/result/BTK/docked_result_docking_weight1_custom_sum_contain_oxygen_bond_distance_aromatic_linkinvent_7_9_3/rearranged_h_mini.sdf"
supplier = Chem.SDMolSupplier(sdf_path, removeHs=False)

valid_mols = [mol for mol in supplier if mol is not None]

print(f"Number of valid molecules: {len(valid_mols)}")
if len(valid_mols) == 0:
    print("❌ SDF file is empty or contains only invalid molecules.")
else:
    print("✅ SDF file is valid.")
