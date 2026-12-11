import gufe
import openfe
import pathlib
from openff.units import unit
from openfe.protocols.openmm_rfe import RelativeHybridTopologyProtocol

from openfe.protocols.openmm_utils.omm_settings import OpenFFPartialChargeSettings
from openfe.protocols.openmm_utils.charge_generation import bulk_assign_partial_charges

from rdkit import Chem
supp = Chem.SDMolSupplier("tyk2_ligands.sdf", removeHs=False)
ligands = [openfe.SmallMoleculeComponent.from_rdkit(mol) for mol in supp]

nagl_settings = OpenFFPartialChargeSettings(partial_charge_method="nagl")

nagl_charged_ligands = bulk_assign_partial_charges(
    molecules=ligands,
    overwrite=False,
    method=nagl_settings.partial_charge_method,
    toolkit_backend=nagl_settings.off_toolkit_backend,
    generate_n_conformers=nagl_settings.number_of_conformers,
    nagl_model=nagl_settings.nagl_model,  # None uses the latest NAGL model
    processors=1,
)

mapper = openfe.KartografAtomMapper()
scorer = openfe.lomap_scorers.default_lomap_score
network_planner = openfe.ligand_network_planning.generate_minimal_spanning_network


ligand_network = network_planner(
    ligands=nagl_charged_ligands,
    mappers=[mapper],
    scorer=scorer
)

solvent = openfe.SolventComponent()
protein = openfe.ProteinComponent.from_pdb_file("tyk2_protein.pdb")

# get the first edge
mapping = next(iter(ligand_network.edges))


systemA = openfe.ChemicalSystem({
    'ligand': mapping.componentA,
    'solvent': solvent,
    'protein': protein
})
systemB = openfe.ChemicalSystem({
    'ligand': mapping.componentB,
    'solvent': solvent,
    'protein': protein
})
settings = RelativeHybridTopologyProtocol.default_settings()
settings.forcefield_settings.small_molecule_forcefield = "openff-2.3.0"
settings.protocol_repeats = 1

settings.simulation_settings.production_length = 0.1 * unit.picosecond
settings.simulation_settings.equilibration_length = 0.1 * unit.picosecond
settings.simulation_settings.time_per_iteration = 20 * unit.femtosecond
settings.output_settings.checkpoint_interval = 20 * unit.femtosecond
settings.output_settings.positions_write_frequency = 20 * unit.femtosecond

protocol = RelativeHybridTopologyProtocol(settings)
dag = protocol.create(stateA=systemA,
                      stateB=systemB,
                      mapping=mapping,
                      )
workdir = pathlib.Path('workdir')
workdir.mkdir()
gufe.protocols.execute_DAG(
   dag,
   shared_basedir=workdir,
   scratch_basedir=workdir,
   keep_shared=True, # set this to True to save the outputs
   n_retries=0
)
