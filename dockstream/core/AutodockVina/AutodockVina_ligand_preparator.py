from rdkit import Chem
from rdkit.Chem import AllChem
from openbabel import pybel  # Open Babel for PDBQT conversion

class AutodockVinaLigandPreparator:
    """Handles ligand preparation for AutoDock Vina using RDKit and Open Babel."""

    def __init__(self, preparator_config):
        self.preparator_config = preparator_config

    def prepare_ligand(self, smiles: str) -> Chem.Mol:
        """Convert SMILES to RDKit molecule and prepare it for AutoDock Vina docking."""
        # Step 1: Convert SMILES to RDKit molecule
        mol = Chem.MolFromSmiles(smiles)

        # Step 2: Add hydrogens to the molecule (important for docking)
        mol = Chem.AddHs(mol)

        # Step 3: Generate 3D conformation for the ligand
        AllChem.EmbedMolecule(mol)

        # Step 4: Perform energy minimization (UFF/MMFF94)
        AllChem.UFFOptimizeMolecule(mol)

        return mol

    def convert_to_pdbqt(self, mol: Chem.Mol) -> str:
        """Convert the RDKit molecule into PDBQT format for AutoDock Vina."""
        # Convert RDKit molecule to PDB format (standard RDKit function)
        pdb_block = Chem.MolToPDBBlock(mol)

        # Use Open Babel to convert PDB to PDBQT (with atomic charges and rotatable bonds)
        obmol = pybel.readstring("pdb", pdb_block)
        
        # Add hydrogens, if not already done
        obmol.addh()  # Add hydrogens explicitly

        # You can use Open Babel to calculate the partial charges (typically Gasteiger charges)
        obmol.calculatecharges()

        # Now convert to PDBQT (AutoDock Vina format)
        pdbqt_str = obmol.write("pdbqt")  # This will return the PDBQT format as a string

        return pdbqt_str

    def align_ligands(self, ligands):
        """This function handles the alignment of ligands (if needed)"""
        # Implement ligand alignment if necessary (in case you need to align to reference molecules)
        pass

    def generate3Dcoordinates(self, ligands):
        """Method to generate 3D coordinates for ligands."""
        failed = 0
        succeeded = 0

        for ligand in ligands:
            try:
                mol = Chem.MolFromSmiles(ligand.get_smile())
                mol = Chem.AddHs(mol)  # Add hydrogens
                AllChem.EmbedMolecule(mol)  # Generate 3D conformation
                AllChem.UFFOptimizeMolecule(mol)  # Minimize energy

                # Store the prepared molecule
                ligand.set_molecule(mol)
                ligand.set_mol_type("RDKit")

                succeeded += 1
            except Exception as e:
                failed += 1
                self._logger.log(f"Failed to process ligand {ligand.get_smile()}", _LE.WARNING)

        self._logger.log(f"In total, {succeeded} ligands were successfully embedded (RDKit).", _LE.DEBUG)
        if failed > 0:
            self._logger.log(f"Of {len(ligands)}, {failed} failed to embed.", _LE.WARNING)

    def write_ligands(self, ligands, path):
        """Method to write out the ligands after preparation to an output file."""
        # Use Open Babel to convert to PDBQT format and save
        for ligand in ligands:
            pdbqt_str = self.convert_to_pdbqt(ligand.get_molecule())
            with open(path, 'w') as f:
                f.write(pdbqt_str)
        self._logger.log(f"Wrote {len(ligands)} ligands to {path}.", _LE.DEBUG)

# ***


# import os
# from copy import deepcopy
# from typing import List, Optional
# from pydantic import BaseModel
# from rdkit import Chem
# from rdkit.Chem import AllChem
# from subprocess import run
# from dockstream.utils.dockstream_exceptions import LigandPreparationFailed
# from dockstream.core.ligand_preparator import LigandPreparator, _LE
# from dockstream.utils.smiles import to_mol
# from dockstream.core.ligand.ligand import Ligand

# class ParametersCoordinateGeneration(BaseModel):
#     method: str = "UFF"  # Default to UFF for minimization
#     maximum_iterations: Optional[int] = 600

# class AutodockVinaLigandPreparatorParameters(BaseModel):
#     protonate: Optional[bool] = True
#     coordinate_generation: ParametersCoordinateGeneration = ParametersCoordinateGeneration()

# class AutodockVinaLigandPreparator(LigandPreparator, BaseModel):
#     """Class that prepares ligands for docking with AutoDock Vina using RDKit."""
    
#     type: Literal["AutodockVina"] = "AutodockVina"
#     parameters: AutodockVinaLigandPreparatorParameters = AutodockVinaLigandPreparatorParameters()

#     class Config:
#         underscore_attrs_are_private = True

#     def __init__(self, **data):
#         super().__init__(**data)

#     def _smiles_to_molecules(self, ligands: List[Ligand]) -> List[Ligand]:
#         """Convert SMILES to RDKit molecules."""
#         for lig in ligands:
#             mol = to_mol(lig.get_smile())
#             lig.set_molecule(mol)
#             lig.set_mol_type("RDKit")
#         return ligands

#     def generate3Dcoordinates(self):
#         """Generate 3D coordinates using RDKit."""
#         for lig in self.ligands:
#             lig.set_molecule(None)
#             lig.set_mol_type(None)
#         ligand_list = self._smiles_to_molecules(deepcopy(self.ligands))

#         failed = 0
#         succeeded = 0
#         for idx, ligand in enumerate(ligand_list):
#             inp_mol = ligand.get_molecule()
#             if inp_mol is None:
#                 continue

#             # Generate 3D coordinates using RDKit
#             embed_code = AllChem.EmbedMolecule(inp_mol, randomSeed=42, useRandomCoords=True)
#             if embed_code != 0:
#                 failed += 1
#                 self._logger.log(f"Failed to generate 3D coordinates for {ligand.get_smile()}.", _LE.DEBUG)
#                 continue

#             self.ligands[idx] = Ligand(
#                 smile=ligand.get_smile(),
#                 original_smile=ligand.get_original_smile(),
#                 ligand_number=ligand.get_ligand_number(),
#                 enumeration=ligand.get_enumeration(),
#                 molecule=inp_mol,
#                 mol_type="RDKit",
#                 name=ligand.get_name()
#             )
#             succeeded += 1

#         if failed > 0:
#             self._logger.log(f"Failed to generate 3D coordinates for {failed} ligands.", _LE.WARNING)
#         self._logger.log(f"Successfully generated 3D coordinates for {succeeded} ligands.", _LE.DEBUG)

#     def add_hydrogens(self):
#         """Add hydrogens to the ligand molecules."""
#         for lig in self.ligands:
#             mol = lig.get_molecule()
#             mol = Chem.AddHs(mol, addCoords=True)
#             lig.set_molecule(mol)
#         self._logger.log("Hydrogens added to ligands.", _LE.DEBUG)

#     def energy_minimization(self):
#         """Minimize ligand energy using UFF or MMFF94."""
#         for lig in self.ligands:
#             mol = lig.get_molecule()
#             # Minimize energy using UFF force field
#             status = AllChem.UFFOptimizeMolecule(mol, maxIters=self.parameters.coordinate_generation.maximum_iterations)
#             if status != 1:
#                 self._logger.log(f"Energy minimization failed for {lig.get_smile()}", _LE.WARNING)
#             else:
#                 self._logger.log(f"Energy minimization successful for {lig.get_smile()}", _LE.DEBUG)

#     def convert_to_pdbqt(self):
#         """Convert molecules to PDBQT format required for AutoDock Vina."""
#         for lig in self.ligands:
#             mol = lig.get_molecule()

#             # Writing out PDBQT format using RDKit
#             pdbqt_path = f"{lig.get_name()}.pdbqt"
#             self._write_pdbqt(mol, pdbqt_path)

#             self._logger.log(f"Converted {lig.get_name()} to PDBQT format at {pdbqt_path}.", _LE.DEBUG)

#     def _write_pdbqt(self, mol, pdbqt_path):
#         """Write RDKit molecule to PDBQT format using Open Babel or AutoDockTools (ADT)."""
        
#         # Use Open Babel or AutoDockTools to write PDBQT format
#         obabel_command = [
#             'obabel', '-', '-O', pdbqt_path, '--gen3d', '--addhydrogens', '--pdbqt'
#         ]

#         # Write molecule to stdin and convert using Open Babel or similar
#         process = run(obabel_command, input=Chem.MolToMolBlock(mol), text=True, capture_output=True)

#         if process.returncode != 0:
#             raise LigandPreparationFailed(f"Failed to write PDBQT file: {process.stderr}")

#     def align_ligands(self):
#         """Align ligands if necessary."""
#         if self.align.mode != "internal":
#             raise LigandPreparationFailed("Only internal alignment supported.")
#         # Alignment is handled by AutoDock Vina (if needed)
#         self._logger.log("Ligands aligned.", _LE.DEBUG)

#     def write_ligands(self, path, format):
#         """Write ligands to specified file."""
#         # Check and specify format of file
#         if format.upper() != "PDBQT":
#             raise LigandPreparationFailed(f"Unknown format: {format}")

#         # Write ligands to PDBQT format
#         self._write_ligands_to_pdbqt(path)

#     def _write_ligands_to_pdbqt(self, path):
#         """Write ligands to PDBQT file."""
#         with open(path, "w") as f:
#             for lig in self.ligands:
#                 mol = lig.get_molecule()
#                 pdbqt_str = Chem.MolToPDBBlock(mol)
#                 f.write(pdbqt_str)
#                 self._logger.log(f"Wrote ligand {lig.get_name()} to {path}.", _LE.DEBUG)
