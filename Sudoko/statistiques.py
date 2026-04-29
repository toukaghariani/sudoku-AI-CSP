
class AnalyseStatistique:

    def __init__(self):
        self.resultats = {}   # {nom_methode: {essais, retours, temps, resolu}}

    def enregistrer(self, nom, essais, retours, temps, resolu):
        self.resultats[nom] = {
            "essais":  essais,
            "retours": retours,
            "temps":   temps,
            "resolu":  resolu,
        }

    def gain(self, nom_ref, nom_opt):
    
        if nom_ref not in self.resultats or nom_opt not in self.resultats:
            return None
        r = self.resultats[nom_ref]
        o = self.resultats[nom_opt]
        return {
            "gain_essais": r["essais"]  / max(o["essais"],  1),
            "gain_temps":  r["temps"]   / max(o["temps"],   1e-9),
        }

    def comparer(self, grille):
    
        from backtracking import SolveurBacktracking

        for mode, nom in [("simple", "Simple"), ("heuristique", "Heuristique")]:
            copie = grille.copie()
            copie.reinitialiser_solution()
            solveur = SolveurBacktracking(copie, mode=mode)
            ok = solveur.resoudre()
            self.enregistrer(nom, solveur.essais, solveur.retours, solveur.temps, ok)

        return self.resultats
