"""
Module 7 : Widget graphique de la grille Sudoku (Tkinter)
"""

import tkinter as tk


COULEUR_INITIALE  = "#d0e8ff"   # bleu clair  → valeur saisie par l'utilisateur
COULEUR_CALCULEE  = "white"     # blanc       → valeur trouvée par le solveur
COULEUR_ANIMATION = "#ffe066"   # jaune       → case en cours de traitement
COULEUR_CONFLIT   = "#ff6b6b"   # rouge       → case en conflit
COULEUR_HINT      = "#ffa040"   # orange      → indice suggéré

TEXTE_INITIAL  = "black"
TEXTE_CALCULE  = "#0055aa"
TEXTE_ANIM     = "black"
TEXTE_CONFLIT  = "white"
TEXTE_HINT     = "white"


class GrilleWidget:
    """
    Construit et gère l'affichage de la grille Sudoku 9x9
    dans un Frame Tkinter.
    """

    def __init__(self, parent, grille_modele):
        self.grille = grille_modele
        self.entries = [[None] * 9 for _ in range(9)]
        self.vars    = [[tk.StringVar() for _ in range(9)] for _ in range(9)]
        self._creer(parent)

    def _creer(self, parent):
        cadre = tk.Frame(parent, bg="black", bd=2, relief="solid")
        cadre.pack(padx=20, pady=10)

        for r in range(9):
            for c in range(9):
                pt = 3 if r % 3 == 0 else 1
                pl = 3 if c % 3 == 0 else 1
                pb = 3 if r == 8   else 1
                pr = 3 if c == 8   else 1

                e = tk.Entry(cadre,
                             textvariable=self.vars[r][c],
                             width=2,
                             font=("Arial", 14, "bold"),
                             justify="center",
                             relief="flat",
                             bg="white",
                             fg="black")
                e.grid(row=r, column=c,
                       padx=(pl, pr), pady=(pt, pb),
                       ipady=4)
                self.entries[r][c] = e

    def activer_saisie(self, validateur):
        """Active la saisie manuelle avec une fonction de validation."""
        for r in range(9):
            for c in range(9):
                self.entries[r][c].config(
                    validate="key",
                    validatecommand=(validateur, "%P")
                )

    def colorier(self, r, c, style=None):
        """Applique une couleur à la case (r, c)."""
        e = self.entries[r][c]
        if style == "initial":
            e.config(bg=COULEUR_INITIALE,  fg=TEXTE_INITIAL)
        elif style == "calcule":
            e.config(bg=COULEUR_CALCULEE,  fg=TEXTE_CALCULE)
        elif style == "animation":
            e.config(bg=COULEUR_ANIMATION, fg=TEXTE_ANIM)
        elif style == "conflit":
            e.config(bg=COULEUR_CONFLIT,   fg=TEXTE_CONFLIT)
        elif style == "hint":
            e.config(bg=COULEUR_HINT,      fg=TEXTE_HINT)
        else:
            # couleur par défaut selon l'état du modèle
            if self.grille.initial[r][c]:
                e.config(bg=COULEUR_INITIALE, fg=TEXTE_INITIAL)
            elif self.grille.cells[r][c] != 0:
                e.config(bg=COULEUR_CALCULEE, fg=TEXTE_CALCULE)
            else:
                e.config(bg="white", fg="black")

    def rafraichir(self):
        """Synchronise l'affichage depuis le modèle."""
        for r in range(9):
            for c in range(9):
                v = self.grille.cells[r][c]
                self.vars[r][c].set(str(v) if v != 0 else "")
                self.colorier(r, c)

    def lire_vers_modele(self):
        """Lit les valeurs des Entry et met à jour le modèle."""
        for r in range(9):
            for c in range(9):
                val = self.vars[r][c].get()
                self.grille.cells[r][c] = int(val) if val.isdigit() else 0
