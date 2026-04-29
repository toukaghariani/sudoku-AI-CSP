"""
Module 4 : Heuristiques pour le backtracking
- MRV  (Minimum Remaining Values) : choisir la case la plus contrainte
- LCV  (Least Constraining Value) : choisir la valeur la moins restrictive
- Forward Checking                : filtrer les domaines des voisins
"""

from csp import get_domaine, get_voisins


def mrv(domaines):
    """
    MRV : retourne la case (r, c) dont le domaine est le plus petit.
    Choisir la variable la plus contrainte réduit l'arbre de recherche.
    """
    return min(domaines, key=lambda k: len(domaines[k]), default=None)


def lcv(grille, row, col, domaine, domaines):
    """
    LCV : trie les valeurs du domaine par ordre croissant de contrainte
    imposée aux voisins (valeur la moins restrictive en premier).
    """
    def score(val):
        count = 0
        for (nr, nc) in get_voisins(row, col):
            if (nr, nc) in domaines and val in domaines[(nr, nc)]:
                count += 1
        return count

    return sorted(domaine, key=score)


def forward_checking(row, col, val, domaines):
    """
    Forward Checking : après avoir assigné val à (row, col),
    retire val des domaines de tous les voisins.

    Retourne (True, liste_cases_modifiées) si tout est cohérent,
    ou (False, []) si un domaine devient vide (impasse détectée).
    """
    modifies = []

    for (nr, nc) in get_voisins(row, col):
        if (nr, nc) in domaines and val in domaines[(nr, nc)]:
            domaines[(nr, nc)].discard(val)
            modifies.append((nr, nc))
            if not domaines[(nr, nc)]:
                # domaine vide → impasse, on restaure avant de retourner
                for (rr, rc) in modifies:
                    domaines[(rr, rc)].add(val)
                return False, []

    return True, modifies
