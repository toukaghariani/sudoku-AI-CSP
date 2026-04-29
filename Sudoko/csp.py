
def get_domaine(grille, row, col):
    #yraja3 les valeurs possibles l case mou3yna
    possible = set(range(1, 10))

    for v in grille.cells[row]:
        possible.discard(v)

    for r in range(9):
        possible.discard(grille.cells[r][col])

    br = (row // 3) * 3
    bc = (col // 3) * 3
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            possible.discard(grille.cells[r][c])

    return possible


def get_tous_domaines(grille):
    #nafs li lfou9 ama lel les cases li ma fihach valeur initiale w ybda y7seb les domaines ta3hom  
    domaines = {}
    for r in range(9):
        for c in range(9):
            if grille.cells[r][c] == 0:
                domaines[(r, c)] = get_domaine(grille, r, c)
    return domaines


def get_voisins(row, col):
    #les cases eli andhom nafs les contraintes ta3 l case te3na
    voisins = set()

    for c in range(9):
        if c != col:
            voisins.add((row, c))

    for r in range(9):
        if r != row:
            voisins.add((r, col))

    br = (row // 3) * 3
    bc = (col // 3) * 3
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if (r, c) != (row, col):
                voisins.add((r, c))

    return voisins
