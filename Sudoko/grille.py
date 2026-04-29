import copy

class SudokuGrille:

    def __init__(self):
        self.cells   = [[0] * 9 for _ in range(9)]
        self.initial = [[False] * 9 for _ in range(9)]

    def charger(self, data):
       #ychargi lgille mn lista
        for r in range(9):
            for c in range(9):
                v = int(data[r][c])
                self.cells[r][c]   = v
                self.initial[r][c] = (v != 0)

    def figer_initiales(self):
        //ymarki les cases vides comme initiales
        for r in range(9):
            for c in range(9):
                self.initial[r][c] = (self.cells[r][c] != 0)

    def reinitialiser_solution(self):
        #yfasa5 ken les valeurs calculées w y5alli les initiales    
        for r in range(9):
            for c in range(9):
                if not self.initial[r][c]:
                    self.cells[r][c] = 0

    def est_complete(self):
        for r in range(9):
            for c in range(9):
                if self.cells[r][c] == 0:
                    return False
        return True

    def copie(self):
        g = SudokuGrille()
        g.cells   = copy.deepcopy(self.cells)
        g.initial = copy.deepcopy(self.initial)
        return g
