"""
Simple additive score for a point mutation like 'D33E', based on the change
(new minus wild type) in side-chain hydropathy, volume and charge.
"""

# Residue properties: (volume in A^3 (Zamyatnin),
#                      Kyte-Doolittle hydropathy, formal charge)
PROPS = {
    "A": (88.6, 1.8, 0),
    "R": (173.4, -4.5, 1),
    "N": (114.1, -3.5, 0),
    "D": (111.1, -3.5, -1),
    "C": (108.5, 2.5, 0),
    "Q": (143.8, -3.5, 0),
    "E": (138.4, -3.5, -1),
    "G": (60.1, -0.4, 0),
    "H": (153.2, -3.2, 0),
    "I": (166.7, 4.5, 0),
    "L": (166.7, 3.8, 0),
    "K": (168.6, -3.9, 1),
    "M": (162.9, 1.9, 0),
    "F": (189.9, 2.8, 0),
    "P": (112.7, -1.6, 0),
    "S": (89.0, -0.8, 0),
    "T": (116.1, -0.7, 0),
    "W": (227.8, -0.9, 0),
    "Y": (193.6, -1.3, 0),
    "V": (140.0, 4.2, 0),
}

# Simple additive weights
W_HYDROPATHY = 1.0
W_VOLUME = -0.01
W_CHARGE = 0.5


def score_mutation(mutation):
    """Return the weighted property change for a mutation like 'D33E'."""
    wt, new = mutation[0].upper(), mutation[-1].upper()
    d_volume = PROPS[new][0] - PROPS[wt][0]
    d_hydropathy = PROPS[new][1] - PROPS[wt][1]
    d_charge = PROPS[new][2] - PROPS[wt][2]
    return float(
        W_HYDROPATHY * d_hydropathy
        + W_VOLUME * d_volume
        + W_CHARGE * d_charge
    )


if __name__ == "__main__":
    for m in ["Q25L", "D33E", "I36V", "E37K", "S39Y", "R41K", "R41L", "R41Q"]:
        print(score_mutation(m))
