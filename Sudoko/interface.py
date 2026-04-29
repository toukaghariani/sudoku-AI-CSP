"""
Module 8 : Interface Utilisateur (Tkinter)
Point d'entrée principal de l'application.

Utilise les modules :
  grille        → SudokuGrille
  contraintes   → trouver_conflits, grille_initiale_valide
  csp           → get_domaine
  backtracking  → SolveurBacktracking
  heuristiques  → (utilisé via backtracking)
  statistiques  → AnalyseStatistique
  graphique     → GrilleWidget
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import time

from grille       import SudokuGrille
from contraintes  import trouver_conflits, grille_initiale_valide
from csp          import get_domaine
from backtracking import SolveurBacktracking
from statistiques import AnalyseStatistique
from graphique    import GrilleWidget


COULEUR_BTN = "#5c6bc0"   # tous les boutons ont la même couleur (indigo)
COULEUR_BTN_TEXTE = "white"

GRILLE_EXEMPLE = [
    [5,3,0,0,7,0,0,0,0],
    [6,0,0,1,9,5,0,0,0],
    [0,9,8,0,0,0,0,6,0],
    [8,0,0,0,6,0,0,0,3],
    [4,0,0,8,0,3,0,0,1],
    [7,0,0,0,2,0,0,0,6],
    [0,6,0,0,0,0,2,8,0],
    [0,0,0,4,1,9,0,0,5],
    [0,0,0,0,8,0,0,7,9],
]


class Application:

    def __init__(self):
        self.fenetre = tk.Tk()
        self.fenetre.title("Sudoku")
        self.fenetre.geometry("1040x720")
        self.fenetre.resizable(False, False)
        self.fenetre.config(bg="white")

        self.grille_modele = SudokuGrille()
        self.solveur       = None
        self._thread       = None
        self._anim_cell    = None
        self._mode_saisie  = True   # True = saisie initiale, False = après résolution

        self._creer_interface()
        # démarrer avec une grille vide prête à la saisie
        self._nouvelle_grille()

    # ==================================================================
    #  Construction de l'interface
    # ==================================================================

    def _creer_interface(self):

        # ---- Titre ----
        tk.Label(self.fenetre,
                 text="Résolution de Sudoku",
                 font=("Arial", 16, "bold"),
                 bg="white").pack(pady=(10, 10))

        # ---- Conteneur principal ----
        cadre_principal = tk.Frame(self.fenetre, bg="white")
        cadre_principal.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # ---- Colonne gauche : grille ----
        cadre_gauche = tk.Frame(cadre_principal, bg="white")
        cadre_gauche.pack(side="left", anchor="n", padx=(0, 10), pady=0)

        # ---- Colonne droite : contrôles ----
        cadre_droite = tk.Frame(cadre_principal, bg="white")
        cadre_droite.pack(side="left", anchor="n", fill="y")

        # ---- Widget grille ----
        self.widget_grille = GrilleWidget(cadre_gauche, self.grille_modele)
        validateur = self.fenetre.register(self._valider_saisie)
        self.widget_grille.activer_saisie(validateur)

        # ---- Indication validité grille initiale ----
        self.lbl_validite = tk.Label(cadre_gauche,
                                     text="",
                                     font=("Arial", 9, "italic"),
                                     bg="white")
        self.lbl_validite.pack(pady=(0, 4))

        # lier la vérification de validité à chaque frappe
        for r in range(9):
            for c in range(9):
                self.widget_grille.vars[r][c].trace_add(
                    "write", lambda *args: self.fenetre.after(50, self._verifier_validite_initiale)
                )

        # ---- Options méthode ----
        cadre_methode = tk.Frame(cadre_droite, bg="white")
        cadre_methode.pack(pady=4, fill="x")

        tk.Label(cadre_methode, text="Méthode de résolution :",
                 font=("Arial", 10), bg="white").pack(side="left", padx=6)

        self.methode = tk.StringVar(value="heuristique")
        tk.Radiobutton(cadre_methode, text="Backtracking simple",
                       variable=self.methode, value="simple",
                       font=("Arial", 10), bg="white").pack(side="left", padx=4)
        tk.Radiobutton(cadre_methode, text="Backtracking + Heuristiques",
                       variable=self.methode, value="heuristique",
                       font=("Arial", 10), bg="white").pack(side="left", padx=4)

        # ---- Option animation ----
        cadre_anim = tk.Frame(cadre_droite, bg="white")
        cadre_anim.pack(pady=3, fill="x")

        self.animation_on = tk.BooleanVar(value=False)
        tk.Checkbutton(cadre_anim, text="Activer l'animation",
                       variable=self.animation_on,
                       font=("Arial", 10), bg="white").pack(side="left", padx=6)

        tk.Label(cadre_anim, text="Délai (s) :",
                 font=("Arial", 10), bg="white").pack(side="left")

        self.delai = tk.DoubleVar(value=0.05)
        tk.Scale(cadre_anim, from_=0.0, to=0.5, resolution=0.01,
                 variable=self.delai, orient="horizontal",
                 length=140, bg="white").pack(side="left", padx=4)

        # ---- Mode Hint ----
        cadre_hint = tk.Frame(cadre_droite, bg="white")
        cadre_hint.pack(pady=3, fill="x")

        self.hint_on = tk.BooleanVar(value=False)
        tk.Checkbutton(cadre_hint, text="Mode Hint (afficher un indice au lieu de tout résoudre)",
                       variable=self.hint_on,
                       font=("Arial", 10), bg="white").pack(side="left", padx=6)

        self.lbl_hint = tk.Label(cadre_droite, text="",
                                 font=("Arial", 9, "italic"),
                                 bg="white", fg="#cc6600")
        self.lbl_hint.pack(pady=(0, 10), fill="x")

        # ---- Boutons ----
        cadre_boutons = tk.Frame(cadre_droite, bg="white")
        cadre_boutons.pack(pady=6, fill="x")

        boutons = [
            ("Nouvelle grille",  self._nouvelle_grille),
            ("Charger fichier",  self._charger_fichier),
            ("Valider saisie",   self._valider_grille_initiale),
            ("Résoudre",         self._resoudre),
            ("Vérifier",         self._verifier),
            ("Réinitialiser",    self._reinitialiser),
        ]

        for i, (texte, cmd) in enumerate(boutons):
            ligne = i // 3
            col   = i % 3
            tk.Button(cadre_boutons, text=texte, command=cmd,
                      font=("Arial", 11),
                      bg=COULEUR_BTN, fg=COULEUR_BTN_TEXTE,
                      activebackground="#3949ab",
                      activeforeground="white",
                      width=14, padx=4, pady=5).grid(
                          row=ligne, column=col, padx=5, pady=3)

        # ---- Statistiques ----
        cadre_stats = tk.LabelFrame(cadre_droite, text="Statistiques",
                                    font=("Arial", 10, "bold"),
                                    bg="white", padx=10, pady=6)
        cadre_stats.pack(padx=0, pady=6, fill="x")

        self.lbl_essais  = tk.Label(cadre_stats, text="Essais : —",
                                    font=("Arial", 10), bg="white")
        self.lbl_essais.grid(row=0, column=0, padx=15)

        self.lbl_retours = tk.Label(cadre_stats, text="Retours arrière : —",
                                    font=("Arial", 10), bg="white")
        self.lbl_retours.grid(row=0, column=1, padx=15)

        self.lbl_temps   = tk.Label(cadre_stats, text="Temps : —",
                                    font=("Arial", 10), bg="white")
        self.lbl_temps.grid(row=0, column=2, padx=15)

        # ---- Comparaison (toujours visible) ----
        cadre_comp = tk.LabelFrame(cadre_droite, text="Comparaison des deux méthodes",
                                   font=("Arial", 10, "bold"),
                                   bg="white", padx=10, pady=6)
        cadre_comp.pack(padx=0, pady=4, fill="x")

        entetes = ["Méthode", "Résolu ?", "Essais", "Retours", "Temps (s)"]
        for j, h in enumerate(entetes):
            tk.Label(cadre_comp, text=h,
                     font=("Arial", 9, "bold"),
                     bg="#e8eaf6", relief="groove",
                     padx=8, pady=3).grid(row=0, column=j, padx=2, pady=2, sticky="ew")

        self.lbl_comp = {}
        for i, nom in enumerate(["Simple", "Heuristique"]):
            couleur = "#fff9c4" if i == 0 else "#c8e6c9"
            self.lbl_comp[nom] = []
            for j in range(5):
                lbl = tk.Label(cadre_comp, text="—",
                               font=("Arial", 9),
                               bg=couleur, padx=8, pady=3)
                lbl.grid(row=i+1, column=j, padx=2, pady=1, sticky="ew")
                self.lbl_comp[nom].append(lbl)
            # pré-remplir le nom de méthode
            self.lbl_comp[nom][0].config(text=nom)

        self.lbl_gain = tk.Label(cadre_comp, text="",
                                 font=("Arial", 9, "italic"),
                                 bg="white", fg="#bf360c")
        self.lbl_gain.grid(row=3, column=0, columnspan=5, pady=4)

        # ---- Barre de statut ----
        self.lbl_statut = tk.Label(self.fenetre, text="Saisissez vos valeurs initiales puis cliquez sur 'Valider saisie'.",
                                   font=("Arial", 9, "italic"),
                                   bg="white", fg="gray")
        self.lbl_statut.pack(pady=(2, 10))

    # ==================================================================
    #  Validation de la saisie clavier (1-9 ou vide)
    # ==================================================================

    def _valider_saisie(self, valeur):
        if valeur == "":
            return True
        if valeur.isdigit() and 1 <= int(valeur) <= 9:
            return True
        return False

    # ==================================================================
    #  Vérification dynamique de la validité pendant la saisie
    # ==================================================================

    def _verifier_validite_initiale(self):
        if not self._mode_saisie:
            return
        # lire sans figer les initiales
        for r in range(9):
            for c in range(9):
                val = self.widget_grille.vars[r][c].get()
                self.grille_modele.cells[r][c] = int(val) if val.isdigit() else 0

        conflits = trouver_conflits(self.grille_modele)
        if conflits:
            self.lbl_validite.config(
                text=f"⚠  Grille invalide : {len(conflits)} conflit(s) détecté(s)",
                fg="red"
            )
            for r in range(9):
                for c in range(9):
                    if (r, c) in conflits:
                        self.widget_grille.colorier(r, c, "conflit")
                    else:
                        v = self.grille_modele.cells[r][c]
                        if v != 0:
                            self.widget_grille.colorier(r, c, "initial")
                        else:
                            self.widget_grille.colorier(r, c)
        else:
            nb = sum(1 for r in range(9) for c in range(9) if self.grille_modele.cells[r][c] != 0)
            if nb > 0:
                self.lbl_validite.config(text=f"✔  Grille valide ({nb} case(s) remplie(s))", fg="green")
            else:
                self.lbl_validite.config(text="", fg="gray")
            for r in range(9):
                for c in range(9):
                    v = self.grille_modele.cells[r][c]
                    if v != 0:
                        self.widget_grille.colorier(r, c, "initial")
                    else:
                        self.widget_grille.colorier(r, c)

    # ==================================================================
    #  Nouvelle grille vide
    # ==================================================================

    def _nouvelle_grille(self):
        self._arreter_thread()
        self.grille_modele = SudokuGrille()
        self.widget_grille.grille = self.grille_modele
        self._mode_saisie = True
        self.widget_grille.rafraichir()
        self.lbl_validite.config(text="", fg="gray")
        self.lbl_hint.config(text="")
        self._reset_stats()
        self._reset_comparaison()
        self.lbl_statut.config(
            text="Saisissez vos valeurs initiales puis cliquez sur 'Valider saisie'.",
            fg="gray"
        )

    # ==================================================================
    #  Charger depuis un fichier
    # ==================================================================

    def _charger_fichier(self):
        chemin = filedialog.askopenfilename(
            title="Charger une grille Sudoku",
            filetypes=[("Fichiers texte", "*.txt *.csv"), ("Tous", "*.*")]
        )
        if not chemin:
            return
        try:
            with open(chemin, "r") as f:
                lignes = [l.strip() for l in f if l.strip() and not l.startswith("#")]
            data = []
            for ligne in lignes[:9]:
                vals = ligne.replace(",", " ").split()
                data.append([int(v) for v in vals[:9]])
            if len(data) != 9 or any(len(r) != 9 for r in data):
                raise ValueError("Le fichier doit contenir exactement 9 lignes de 9 chiffres.")
            self.grille_modele = SudokuGrille()
            self.grille_modele.charger(data)
            self.widget_grille.grille = self.grille_modele
            self._mode_saisie = False
            self.widget_grille.rafraichir()
            self.lbl_validite.config(text="✔  Fichier chargé avec succès.", fg="green")
            self.lbl_statut.config(text=f"Fichier chargé : {chemin.split('/')[-1]}", fg="gray")
        except Exception as err:
            messagebox.showerror("Erreur", str(err))

    # ==================================================================
    #  Valider la saisie initiale (figer les cases)
    # ==================================================================

    def _valider_grille_initiale(self):
        # lire les entrées
        self.widget_grille.lire_vers_modele()

        conflits = trouver_conflits(self.grille_modele)
        if conflits:
            for r in range(9):
                for c in range(9):
                    self.widget_grille.colorier(r, c, "conflit" if (r,c) in conflits else None)
            self.lbl_validite.config(
                text=f"⚠  Grille invalide : {len(conflits)} conflit(s). Corrigez avant de continuer.",
                fg="red"
            )
            return

        # figer les cases initiales
        self.grille_modele.figer_initiales()
        self._mode_saisie = False
        self.widget_grille.rafraichir()
        nb = sum(1 for r in range(9) for c in range(9) if self.grille_modele.initial[r][c])
        self.lbl_validite.config(
            text=f"✔  Saisie validée : {nb} valeur(s) initiale(s) figée(s).",
            fg="green"
        )
        self.lbl_statut.config(text="Prêt. Cliquez sur 'Résoudre'.", fg="gray")

    # ==================================================================
    #  Résoudre
    # ==================================================================

    def _resoudre(self):
        if self._thread and self._thread.is_alive():
            return

        if self._mode_saisie:
            messagebox.showinfo("Info", "Cliquez d'abord sur 'Valider saisie'.")
            return

        # si mode hint activé → suggérer une case seulement
        if self.hint_on.get():
            self._appliquer_hint()
            return

        self.grille_modele.reinitialiser_solution()
        self.widget_grille.rafraichir()

        mode  = self.methode.get()
        delai = self.delai.get() if self.animation_on.get() else 0.0
        cb    = self._callback_animation if self.animation_on.get() else None

        self.solveur = SolveurBacktracking(self.grille_modele, mode=mode,
                                           callback=cb, delai=delai)

        nom = "simple" if mode == "simple" else "heuristique (MRV+LCV)"
        self.lbl_statut.config(text=f"Résolution en cours ({nom})...", fg="blue")

        self._thread = threading.Thread(target=self._lancer_resolution, daemon=True)
        self._thread.start()

        # lancer aussi la comparaison en arrière-plan
        self._thread_comp = threading.Thread(target=self._lancer_comparaison, daemon=True)
        self._thread_comp.start()

    def _lancer_resolution(self):
        resultat = self.solveur.resoudre()
        self.fenetre.after(0, self._fin_resolution, resultat)

    def _fin_resolution(self, resultat):
        if resultat:
            self.widget_grille.rafraichir()
            self.lbl_essais.config(text=f"Essais : {self.solveur.essais}")
            self.lbl_retours.config(text=f"Retours arrière : {self.solveur.retours}")
            self.lbl_temps.config(text=f"Temps : {self.solveur.temps:.4f} s")
            self.lbl_statut.config(text="✔  Solution trouvée !", fg="green")
        else:
            self.lbl_statut.config(text="✘  Aucune solution trouvée.", fg="red")

        if self._anim_cell:
            r, c = self._anim_cell
            self.widget_grille.colorier(r, c)
            self._anim_cell = None

    # ==================================================================
    #  Animation
    # ==================================================================

    def _callback_animation(self, row, col, val, essais, retours):
        def maj():
            if self._anim_cell and self._anim_cell != (row, col):
                pr, pc = self._anim_cell
                self.widget_grille.colorier(pr, pc)

            self.widget_grille.vars[row][col].set(str(val) if val != 0 else "")
            if val != 0:
                self.widget_grille.colorier(row, col, "animation")
                self._anim_cell = (row, col)
            else:
                self.widget_grille.colorier(row, col)

            self.lbl_essais.config(text=f"Essais : {essais}")
            self.lbl_retours.config(text=f"Retours arrière : {retours}")
            t = time.time() - self.solveur.debut if hasattr(self.solveur, 'debut') else 0
            self.lbl_temps.config(text=f"Temps : {self.solveur.temps:.3f} s")

        self.fenetre.after(0, maj)

    # ==================================================================
    #  Comparaison (lancée en arrière-plan)
    # ==================================================================

    def _lancer_comparaison(self):
        analyse = AnalyseStatistique()
        resultats = analyse.comparer(self.grille_modele)
        self.fenetre.after(0, self._afficher_comparaison, resultats, analyse)

    def _afficher_comparaison(self, resultats, analyse):
        for nom, data in resultats.items():
            vals = [
                nom,
                "Oui" if data["resolu"] else "Non",
                str(data["essais"]),
                str(data["retours"]),
                f"{data['temps']:.4f}",
            ]
            for j, v in enumerate(vals):
                self.lbl_comp[nom][j].config(text=v)

        gain = analyse.gain("Simple", "Heuristique")
        if gain:
            self.lbl_gain.config(
                text=(f"L'heuristique est {gain['gain_essais']:.1f}× moins d'essais "
                      f"et {gain['gain_temps']:.1f}× plus rapide.")
            )

    # ==================================================================
    #  Hint
    # ==================================================================

    def _appliquer_hint(self):
        meilleure = None
        taille_min = 10

        for r in range(9):
            for c in range(9):
                if self.grille_modele.cells[r][c] == 0:
                    dom = get_domaine(self.grille_modele, r, c)
                    if len(dom) < taille_min:
                        taille_min = len(dom)
                        meilleure  = (r, c, dom)

        if meilleure is None:
            messagebox.showinfo("Hint", "La grille est déjà complète !")
            return

        r, c, dom = meilleure
        if not dom:
            messagebox.showwarning("Hint", "Aucune valeur possible — grille bloquée ?")
            return

        val = min(dom)
        self.grille_modele.cells[r][c] = val
        self.widget_grille.vars[r][c].set(str(val))
        self.widget_grille.colorier(r, c, "hint")
        self.lbl_hint.config(
            text=f"💡 Indice : ligne {r+1}, colonne {c+1} ← {val}  "
                 f"({taille_min} valeur(s) possible(s) pour cette case)"
        )
        self.lbl_statut.config(text="Indice appliqué.", fg="orange")

    # ==================================================================
    #  Vérifier (sans modifier les initiales)
    # ==================================================================

    def _verifier(self):
        # lire les cases non-initiales sans figer
        for r in range(9):
            for c in range(9):
                if not self.grille_modele.initial[r][c]:
                    val = self.widget_grille.vars[r][c].get()
                    self.grille_modele.cells[r][c] = int(val) if val.isdigit() else 0

        conflits = trouver_conflits(self.grille_modele)

        # remettre les couleurs normales
        for r in range(9):
            for c in range(9):
                self.widget_grille.colorier(r, c)

        if conflits:
            for (r, c) in conflits:
                self.widget_grille.colorier(r, c, "conflit")
            self.lbl_statut.config(
                text=f"⚠  {len(conflits)} conflit(s) détecté(s) !",
                fg="red"
            )
        elif self.grille_modele.est_complete():
            self.lbl_statut.config(text="✔  Grille complète et correcte !", fg="green")
            messagebox.showinfo("Vérification", "Bravo ! La grille est correcte.")
        else:
            self.lbl_statut.config(
                text="Pas de conflits, mais la grille est incomplète.",
                fg="gray"
            )

    # ==================================================================
    #  Réinitialiser (effacer la solution, garder les initiales)
    # ==================================================================

    def _reinitialiser(self):
        self._arreter_thread()
        self.grille_modele.reinitialiser_solution()
        self.widget_grille.rafraichir()
        self.lbl_hint.config(text="")
        self._reset_stats()
        self.lbl_statut.config(text="Grille réinitialisée.", fg="gray")

    # ==================================================================
    #  Utilitaires
    # ==================================================================

    def _arreter_thread(self):
        if self.solveur:
            self.solveur.arreter()

    def _reset_stats(self):
        self.lbl_essais.config(text="Essais : —")
        self.lbl_retours.config(text="Retours arrière : —")
        self.lbl_temps.config(text="Temps : —")

    def _reset_comparaison(self):
        for nom in ["Simple", "Heuristique"]:
            for j in range(1, 5):
                self.lbl_comp[nom][j].config(text="—")
        self.lbl_gain.config(text="")

    def lancer(self):
        self.fenetre.mainloop()


# ==================================================================
#  Point d'entrée
# ==================================================================

if __name__ == "__main__":
    app = Application()
    app.lancer()
