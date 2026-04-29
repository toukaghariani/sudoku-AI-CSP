#fih les connntraintes ta3 el lo3ba 

def placement_valide(grille, row, col, num):
    #3al ligne
    if num in grille.cells[row]:
        return False
    #3al colonne
    for r in range(9):
        if grille.cells[r][col] == num:
            return False
    #3al bloc
    br = (row // 3) * 3
    bc = (col // 3) * 3
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if grille.cells[r][c] == num:
                return False
    return True


def trouver_conflits(grille):
   #traja3 les cases li fehom conflits
    conflits = set()

    #tverifi les lignes
    for r in range(9):
        vus = {}
        for c in range(9):
            v = grille.cells[r][c]
            if v != 0:
                if v in vus:
                    conflits.add((r, c))
                    conflits.add((r, vus[v]))
                else:
                    vus[v] = c

    #tverifi les colonnes
    for c in range(9):
        vus = {}
        for r in range(9):
            v = grille.cells[r][c]
            if v != 0:
                if v in vus:
                    conflits.add((r, c))
                    conflits.add((vus[v], c))
                else:
                    vus[v] = r

    #tverifi les blocks
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            vus = {}
            for r in range(br, br + 3):
                for c in range(bc, bc + 3):
                    v = grille.cells[r][c]
                    if v != 0:
                        if v in vus:
                            conflits.add((r, c))
                            conflits.add(vus[v])
                        else:
                            vus[v] = (r, c)

    return conflits


def grille_initiale_valide(grille):
    #traja3 true ken ma fama hata conflit fl grille initiale
    return len(trouver_conflits(grille)) == 0
