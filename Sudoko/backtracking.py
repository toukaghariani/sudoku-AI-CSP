import time
from csp import get_tous_domaines, get_domaine
from heuristiques import mrv, lcv, forward_checking


class SolveurBacktracking:

    def __init__(self, grille, mode='heuristique', callback=None, delai=0.0):

        self.grille   = grille
        self.mode     = mode
        self.callback = callback
        self.delai    = delai
        self._stop    = False

        #statistiques
        self.essais   = 0
        self.retours  = 0
        self.temps    = 0.0

    def resoudre(self):
        #ylanci el resolution w ybda ykhdem ala backtracking w y7seb les statistiques
        self._stop   = False
        self.essais  = 0
        self.retours = 0
        debut = time.time()

        if self.mode == 'simple':
            resultat = self._backtrack_simple()
        else:
            domaines = get_tous_domaines(self.grille)
            resultat = self._backtrack_heuristique(domaines)

        self.temps = time.time() - debut
        return resultat #true ken solution trouvé makench false

    def arreter(self):
        self._stop = True

   #hetha el backtracking el simple li ma fihach heuristiques
    '''ykhdem ala la recherche de la première case vide w yjareb les valeurs de 1 a 9 w ychouf 
    si placement valide w y3ayet lel backtrack recursively w ken famech solution y3ayet lel backtrack 
    w y7awel valeur okhra ''' 
    def _backtrack_simple(self):
        if self._stop:
            return False

        # chercher la première case vide
        row, col = -1, -1
        for r in range(9):
            for c in range(9):
                if self.grille.cells[r][c] == 0:
                    row, col = r, c
                    break
            if row != -1:
                break

        if row == -1:
            return True  #grille kemla

        for val in range(1, 10):
            if self._stop:
                return False

            #yverifi l contrainte 9bal tafsi5
            from contraintes import placement_valide
            if placement_valide(self.grille, row, col, val):
                self.essais += 1
                self.grille.cells[row][col] = val
                self._notifier(row, col, val)

                if self._backtrack_simple():
                    return True

                self.retours += 1
                self.grille.cells[row][col] = 0
                self._notifier(row, col, 0)

        return False

    '''backtrack bl heuristique (mrv , lcv w forward checking): ykhdem ala la recherche de la variable 
    la plus contrainte (MRV) w yordonne les valeurs selon le nombre de conflits (LCV) w y3ayet 
    lel forward checking ba3d ma y3ayet lel backtrack recursively w ken famech solution y3ayet 
    lel backtrack w y7awel valeur okhra'''
    def _backtrack_heuristique(self, domaines):
        if self._stop:
            return False

        if not domaines:
            return True  #les cases lkol m3ebbin

        # MRVya5tar l var la plus contrainte (li 3andha a9al domaines) w y3ayetlha
        var = mrv(domaines)
        row, col = var

        # LCV : ynathm les valeurs selon le nombre de conflits qu'elles génèrent
        valeurs_ordonnees = lcv(self.grille, row, col, set(domaines[var]), domaines)
        del domaines[var]

        for val in valeurs_ordonnees:
            if self._stop:
                return False

            self.essais += 1
            self.grille.cells[row][col] = val
            self._notifier(row, col, val)

            ok, modifies = forward_checking(row, col, val, domaines)

            if ok and self._backtrack_heuristique(domaines):
                return True

            self.retours += 1
            self.grille.cells[row][col] = 0
            for (nr, nc) in modifies:
                domaines[(nr, nc)].add(val)
            self._notifier(row, col, 0)

        # restaurer le domaine de la variable
        domaines[var] = get_domaine(self.grille, row, col)
        return False

  #notif lel animation
    def _notifier(self, row, col, val):
        if self.callback:
            self.callback(row, col, val, self.essais, self.retours)
            time.sleep(self.delai)
