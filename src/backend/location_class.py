"""
Classify each HRas residue as 'interface', 'buried' or 'exposed' using
solvent-accessible surface area (SASA) in the template complex (1HE8).

interface : SASA drops by >= DELTA_MIN when PI3K is present (PI3K covers it)
buried    : not interface, and low relative SASA in isolated HRas
exposed   : not interface and not buried (e.g. a distal residue like G13)
Requires: biopython
"""

from pathlib import Path

from Bio.Data.IUPACData import protein_letters_3to1
from Bio.PDB import MMCIFParser, PDBParser
from Bio.PDB.SASA import ShrakeRupley

# ---- settings -------------------------------------------------------------
TEMPLATE_FILE = Path(__file__).resolve().parent / "data" / "1HE8.cif"
RAS_CHAIN, PI3K_CHAIN = "B", "A"
DELTA_MIN = 1.0       # A^2 of SASA lost on binding to count as interface
RSA_BURIED = 0.20     # relative SASA below this (isolated HRas) = buried
# ---------------------------------------------------------------------------

# Approximate max SASA per residue type (A^2, Tien et al. 2013 theoretical)
MAX_SASA = {"A": 129, "R": 274, "N": 195, "D": 193, "C": 167, "E": 223,
            "Q": 225, "G": 104, "H": 224, "I": 197, "L": 201, "K": 236,
            "M": 224, "F": 240, "P": 159, "S": 155, "T": 172, "W": 285,
            "Y": 263, "V": 174}


def load_model(path, keep_chains):
    """Parse a .cif/.pdb file (by extension) and return its first model with
    only the chains in `keep_chains` kept (others are detached)."""
    path = str(path)
    parser = PDBParser(QUIET=True) if path.lower().endswith(".pdb") else MMCIFParser(QUIET=True)
    model = parser.get_structure("s", path)[0]
    for chain in list(model):
        if chain.id not in keep_chains:
            model.detach_child(chain.id)
    return model


def residue_sasa(model, chain_id):
    """Return {resnum: (one_letter, sasa)} for the standard residues of one
    chain, with SASA computed in the context of everything left in `model`."""
    ShrakeRupley().compute(model, level="R")
    out = {}
    for res in model[chain_id]:
        if res.id[0] == " ":
            letter = protein_letters_3to1.get(res.get_resname().title(), "X")
            out[res.id[1]] = (letter, res.sasa)
    return out


def classify_locations(template_file=TEMPLATE_FILE, ras_chain=RAS_CHAIN,
                       pi3k_chain=PI3K_CHAIN):
    """
    Return {resnum: {"aa", "class", "delta_sasa", "rsa"}} for every HRas
    residue in the template. delta_sasa = SASA(isolated) - SASA(in complex);
    rsa = SASA(isolated) / max SASA for that residue type.
    """
    bound = residue_sasa(load_model(template_file, {ras_chain, pi3k_chain}), ras_chain)
    free = residue_sasa(load_model(template_file, {ras_chain}), ras_chain)

    result = {}
    for pos, (aa, free_sasa) in free.items():
        delta = float(free_sasa - bound[pos][1])
        rsa = float(free_sasa / MAX_SASA.get(aa, 200))
        if delta >= DELTA_MIN:
            cls = "interface"
        elif rsa < RSA_BURIED:
            cls = "buried"
        else:
            cls = "exposed"
        result[pos] = {"aa": aa, "class": cls, "delta_sasa": round(delta, 1),
                       "rsa": round(rsa, 2)}
    return result


def location_of(mutation, locations):
    """Location class for a mutation like 'D33E' given classify_locations()
    output. Raises if the wild-type letter does not match the template."""
    wt, pos = mutation[0].upper(), int(mutation[1:-1])
    info = locations[pos]
    if info["aa"] != wt:
        raise ValueError(f"{mutation}: residue {pos} is {info['aa']} in the template")
    return info["class"]


if __name__ == "__main__":
    locs = classify_locations()
    for m in ["G13R", "Q25L", "D33E", "I36V", "E37K", "S39Y", "R41K", "R41L", "R41Q"]:
        pos = int(m[1:-1])
        print(f"{m}: {locs[pos]['class']:9s} dSASA={locs[pos]['delta_sasa']:6.1f}  rsa={locs[pos]['rsa']}")
