from rdkit import Chem
from rdkit.Chem import AllChem
from openbabel import pybel  # Open Babel for PDBQT conversion
from copy import deepcopy
from typing import List
from dockstream.core.ligand.ligand import Ligand
from dockstream.utils.dockstream_exceptions import LigandPreparationFailed

class AutodockVinaLigandPreparator:
    """Handles ligand preparation for AutoDock Vina using RDKit and Open Babel."""

    def __init__(self, preparator_config):
        self.preparator_config = preparator_config

    def prepare_ligand(self, smiles: str) -> Chem.Mol:
        """Converts SMILES to RDKit molecule and prepares it for AutoDock Vina docking."""
        # Step 1: Convert SMILES to RDKit molecule
        mol = Chem.MolFromSmiles(smiles)

        if mol is None:
            raise LigandPreparationFailed(f"Invalid SMILES string: {smiles}")

        # Step 2: Add hydrogens to the molecule (important for docking)
        mol = Chem.AddHs(mol)

        # Step 3: Generate 3D conformation for the ligand
        embed_status = AllChem.EmbedMolecule(mol)
        if embed_status != 0:  # If embedding fails
            raise LigandPreparationFailed(f"Failed to generate 3D coordinates for ligand: {smiles}")

        # Step 4: Perform energy minimization (UFF/MMFF94)
        minimization_status = AllChem.UFFOptimizeMolecule(mol)
        if minimization_status != 0:  # If minimization fails
            raise LigandPreparationFailed(f"Energy minimization failed for ligand: {smiles}")

        return mol

    def convert_to_pdbqt(self, mol: Chem.Mol) -> str:
        """Converts the RDKit molecule into PDBQT format for AutoDock Vina."""
        # Convert RDKit molecule to PDB format (standard RDKit function)
        pdb_block = Chem.MolToPDBBlock(mol)

        # Use Open Babel to convert PDB to PDBQT (with atomic charges and rotatable bonds)
        obmol = pybel.readstring("pdb", pdb_block)
        
        # Assign hydrogens if not done yet
        obmol.addh()  # Add hydrogens

        # Calculate partial charges using Open Babel (Gasteiger charges are common for AutoDock Vina)
        obmol.calculatecharges()

        # Convert to PDBQT format
        pdbqt_str = obmol.write("pdbqt")  # This will return the PDBQT format as a string

        return pdbqt_str

    def transform(self, ligands: List[Ligand]) -> list:
        """Transform a list of ligands into 3D and prepare them for AutoDock Vina docking."""
        number_input = len(ligands)
        failed_indices = []

        for ligand_number, ligand in enumerate(ligands):
            try:
                # Step 1: Convert SMILES to RDKit molecule and prepare the ligand
                mol = self.prepare_ligand(ligand.get_smile())

                # Step 2: Convert to PDBQT format
                pdbqt_str = self.convert_to_pdbqt(mol)

                # Update ligand with the prepared 3D structure (in SMILES or other format)
                ligand.set_smile(Chem.MolToSmiles(mol))
                ligand.set_conformer(pdbqt_str)

            except Exception as e:
                failed_indices.append(ligand_number)
                self._logger.log(f"Failed to process ligand {ligand.get_smile()} due to: {e}", _LE.WARNING)

        # Log the results
        self._logger.log(f"Of {number_input} input ligands, {len(ligands)} were successfully transformed.", self._LE.DEBUG)
        return ligands








# from rdkit import Chem
# from rdkit.Chem import AllChem
# from openbabel import pybel  # Open Babel for PDBQT conversion

# class AutodockVinaTransformator:
#     """Handles ligand preparation and transformations for AutoDock Vina."""

#     def __init__(self, transformation_config):
#         self.transformation_config = transformation_config

#     def transform(self, ligands) -> list:
#         """Transform a list of ligands into 3D and prepare them for AutoDock Vina docking."""
#         number_input = len(ligands)
#         failed_indices = []

#         for ligand_number, ligand in enumerate(ligands):
#             try:
#                 # Step 1: Convert SMILES to RDKit molecule
#                 mol = Chem.MolFromSmiles(ligand.get_smile())

#                 # Step 2: Add hydrogens to the molecule
#                 mol = Chem.AddHs(mol)

#                 # Step 3: Generate 3D conformation for the ligand
#                 AllChem.EmbedMolecule(mol)
                
#                 # Step 4: Perform energy minimization (using UFF/MMFF94)
#                 AllChem.UFFOptimizeMolecule(mol)

#                 # Step 5: Convert to PDBQT format (requires Open Babel for conversion)
#                 pdbqt_str = self.convert_to_pdbqt(mol)

#                 # Update ligand with the prepared 3D structure (in SMILES or other format)
#                 ligand.set_smile(Chem.MolToSmiles(mol))
#                 ligand.set_conformer(pdbqt_str)

#             except Exception as e:
#                 failed_indices.append(ligand_number)

#         # Log the results
#         self._logger.log(f"Of {number_input} input ligands, {len(ligands)} were successfully transformed.", self._LE.DEBUG)
#         return ligands

#     def convert_to_pdbqt(self, mol: Chem.Mol) -> str:
#         """Convert the RDKit molecule into PDBQT format for AutoDock Vina."""
#         # Convert RDKit molecule to PDB format (standard RDKit function)
#         pdb_block = Chem.MolToPDBBlock(mol)

#         # Use Open Babel to convert PDB to PDBQT (with atomic charges and rotatable bonds)
#         obmol = pybel.readstring("pdb", pdb_block)

#         # Assign hydrogens, if not done yet
#         obmol.addh()  # Add hydrogens

#         # You can use Open Babel to calculate the partial charges (typically Gasteiger charges)
#         obmol.calculatecharges()

#         # Now convert to PDBQT (AutoDock Vina format)
#         pdbqt_str = obmol.write("pdbqt")  # This will return the PDBQT format as a string

#         return pdbqt_str        
