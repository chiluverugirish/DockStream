import os
import subprocess

# ✅ Full path to USalign binary
usalign_path = "/home/protacinvent/Desktop/USalign/USalign"

# ✅ Full path to reference protein–PROTAC complex
reference_pdb = "/home/protacinvent/Desktop/Getting-Started/protac-invent/DockStream-master/result/BTK/docked_result_docking_weight1_custom_sum_contain_oxygen_bond_distance_aromatic_linkinvent_7_9_3/reference_pts.pdb"

# ✅ Full path to folder containing docked .pdb files
input_folder = "/home/protacinvent/Desktop/Getting-Started/protac-invent/DockStream-master/result/BTK/docked_result_docking_weight1_custom_sum_contain_oxygen_bond_distance_aromatic_linkinvent_7_9_3/docked_pdbs"

# ✅ Output file path
output_file = "/home/protacinvent/Desktop/Getting-Started/protac-invent/DockStream-master/result/BTK/docked_result_docking_weight1_custom_sum_contain_oxygen_bond_distance_aromatic_linkinvent_7_9_3/usalign_results.csv"

# Write CSV header
with open(output_file, "w") as f:
    f.write("Filename,TM-score,RMSD\n")

# Process each .pdb file in the input folder
for file in os.listdir(input_folder):
    if file.endswith(".pdb"):
        pdb_path = os.path.join(input_folder, file)
        cmd = [usalign_path, pdb_path, reference_pdb]

        result = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)

        tm_score = rmsd = "NA"
        for line in result.stdout.splitlines():
            if "TM-score=" in line and "Chain_1" in line:
                tm_score = line.split("TM-score=")[1].split()[0]
            if "RMSD=" in line:
                rmsd = line.split("RMSD=")[1].split()[0]

        with open(output_file, "a") as f:
            f.write(f"{file},{tm_score},{rmsd}\n")

        print(f"✅ Processed {file}: TM-score={tm_score}, RMSD={rmsd}")
