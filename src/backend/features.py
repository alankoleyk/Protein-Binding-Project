import pandas as pd
 
AA = list("ACDEFGHIKLMNPQRSTVWY")
 
# Residue volume (A^3, Zamyatnin), Kyte-Doolittle hydropathy, formal charge,
# and side-chain H-bond donor / acceptor counts.
PROPS = pd.DataFrame(
    {
        #      volume  hydropathy  charge  donors  acceptors
        "A": (  88.6,   1.8,  0, 0, 0),
        "R": ( 173.4,  -4.5, +1, 3, 0),
        "N": ( 114.1,  -3.5,  0, 1, 1),
        "D": ( 111.1,  -3.5, -1, 0, 2),
        "C": ( 108.5,   2.5,  0, 0, 0),
        "Q": ( 143.8,  -3.5,  0, 1, 1),
        "E": ( 138.4,  -3.5, -1, 0, 2),
        "G": (  60.1,  -0.4,  0, 0, 0),
        "H": ( 153.2,  -3.2,  0, 1, 1),
        "I": ( 166.7,   4.5,  0, 0, 0),
        "L": ( 166.7,   3.8,  0, 0, 0),
        "K": ( 168.6,  -3.9, +1, 1, 0),
        "M": ( 162.9,   1.9,  0, 0, 0),
        "F": ( 189.9,   2.8,  0, 0, 0),
        "P": ( 112.7,  -1.6,  0, 0, 0),
        "S": (  89.0,  -0.8,  0, 1, 1),
        "T": ( 116.1,  -0.7,  0, 1, 1),
        "W": ( 227.8,  -0.9,  0, 1, 0),
        "Y": ( 193.6,  -1.3,  0, 1, 1),
        "V": ( 140.0,   4.2,  0, 0, 0),
    },
    index=["volume", "hydropathy", "charge", "donors", "acceptors"],
).T.loc[AA]
 
 
def mutation_features(mutation):
    """
    Return the change (new minus wild type) in volume, hydropathy, charge and
    H-bond donor/acceptor counts for a mutation like 'D33E'.
    """
    wt, new = mutation[0].upper(), mutation[-1].upper()
    d = PROPS.loc[new] - PROPS.loc[wt]
    return {"mutation": mutation, "d_volume": d["volume"],
            "d_hydropathy": d["hydropathy"], "d_charge": d["charge"],
            "d_donors": d["donors"], "d_acceptors": d["acceptors"]}
 
#print(mutation_features("Q25L"))
