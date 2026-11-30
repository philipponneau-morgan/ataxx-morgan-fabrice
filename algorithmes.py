from random import choice, randint

class Algorithmes:
    VIDE = 0
    JOUEUR_1 = 1
    JOUEUR_2 = -1
    REMPLI = 3

    def __init__(self, fichier_config=None):
        """Initialise les attributs privés de la partie et charge le plateau initial."""
        self.__taille = 7
        self.__plateau = []
        self.__joueur_actuel = self.JOUEUR_1
        self.__pion_selectionne = None # C'est un Tuple (ligne, colonne).
        if fichier_config:
            self.charger_configuration(fichier_config)
        else:
            self.initialiser_plateau_classique()

    def get_plateau(self):
        return self.__plateau

    def get_taille(self):
        """Retourne la dimension n du plateau carré."""
        return self.__taille

    def get_case(self, ligne, colonne):
        """Retourne l'état de la case située aux coordonnées (ligne, colonne)."""
        return self.__plateau[ligne][colonne]

    def get_joueur_actuel(self):
        """Retourne l'identifiant du joueur dont c'est le tour (1 ou -1)."""
        return self.__joueur_actuel

    def get_pion_selectionne(self):
        """Retourne les coordonnées (ligne, colonne) du pion sélectionné, ou None."""
        return self.__pion_selectionne

    def reset_plateau(self):
        self.__plateau = []

    def set_pion_selectionne(self, coordonnees):
        """Définit les coordonnées du pion actuellement sélectionné."""
        self.__pion_selectionne = coordonnees

    def initialiser_plateau_classique(self):
        """Crée une grille vide de taille n x n et place les quatre pions dans les coins."""
        self.__plateau = [[self.VIDE for _ in range(self.get_taille())] for _ in range(self.get_taille())]
        self.__plateau[self.__taille - 1][0], self.__plateau[0][self.__taille - 1] = self.JOUEUR_1, self.JOUEUR_1
        self.__plateau[0][0], self.__plateau[self.__taille - 1][self.__taille - 1] = self.JOUEUR_2, self.JOUEUR_2

    def charger_configuration(self, chemin_fichier):
        """Remplit le plateau et met à jour sa taille à partir d'un fichier texte."""
        self.__plateau = []
        ligne_plateau = 0
        with open(chemin_fichier, "r", encoding="utf-8") as fichier:
            for ligne in fichier:
                self.__plateau.append([])
                for case in ligne:
                    if case == "0":
                        self.__plateau[ligne_plateau].append(self.VIDE)
                    elif case == "1":
                        self.__plateau[ligne_plateau].append(self.JOUEUR_1)
                    elif case == "2":
                        self.__plateau[ligne_plateau].append(self.JOUEUR_2)
                    elif case == "3":
                        self.__plateau[ligne_plateau].append(self.REMPLI)
                ligne_plateau += 1
        self.__taille = len(self.__plateau)

    def est_dans_plateau(self, ligne, colonne):
        """Vérifie que les coordonnées (ligne, colonne) se trouvent bien dans les limites de la grille."""
        return 0 <= ligne < self.__taille and 0 <= colonne < self.__taille

    def calculer_distance(self, lig_dep, col_dep, lig_arr, col_arr):
        """Calcule la distance maximale en ligne ou en colonne entre deux cases (1 = duplication, 2 = saut)."""
        return max(abs(lig_arr - lig_dep), abs(col_arr - col_dep))

    def get_coups_valides(self, ligne, colonne):
        """Retourne la liste des coordonnées (lig, col) vides atteignables à distance 1 ou 2 depuis (ligne, colonne)."""
        coups_valides = []
        for lig in range(ligne - 2, ligne + 3):
            for col in range(colonne - 2, colonne + 3):
                if self.est_dans_plateau(lig, col):
                    if self.calculer_distance(ligne, colonne, lig, col) in (1, 2):
                        if self.__plateau[lig][col] == self.VIDE:
                            coups_valides.append((lig, col))
        return coups_valides # [(lig, col), (lig, col)

    def get_coups_valides_joueur(self, joueur):
        """Retourne tous les coups valides du joueur avec les coordonnées de départ et d'arrivée."""
        coups_valides = []
        for ligne in range(self.__taille):
            for colonne in range(self.__taille):
                if self.__plateau[ligne][colonne] == joueur:
                    for coup in self.get_coups_valides(ligne, colonne):
                        coups_valides.append(((ligne, colonne), coup))

        return coups_valides

    def peut_selectionner_pion(self, ligne, colonne):
        """Vérifie que la case contient un pion du joueur actif possédant au moins un déplacement valide."""
        if not self.est_dans_plateau(ligne, colonne):
            return False
        if self.__plateau[ligne][colonne] != self.__joueur_actuel:
            return False
        return len(self.get_coups_valides(ligne, colonne)) > 0

    def deplacement_valide(self, lig_dep, col_dep, lig_arr, col_arr):
        """Vérifie si le déplacement du pion de départ vers la case d'arrivée est autorisé par les règles."""
        if not self.est_dans_plateau(lig_dep, col_dep):
            return False
        if self.__plateau[lig_dep][col_dep] != self.__joueur_actuel:
            return False
        return (lig_arr, col_arr) in self.get_coups_valides(lig_dep, col_dep)

    def capturer_pions_adjacents(self, ligne, colonne):
        """Convertit tous les pions adverses situés sur les 8 cases voisines de (ligne, colonne)."""
        for lig in range(ligne - 1, ligne + 2):
            for col in range(colonne - 1, colonne + 2):
                if self.est_dans_plateau(lig, col) and self.__plateau[lig][col] == -self.__joueur_actuel:
                    self.__plateau[lig][col] = self.__joueur_actuel

    def deplacer_pion(self, lig_dep, col_dep, lig_arr, col_arr):
        """Exécute le déplacement (duplication ou saut), déclenche les captures et réinitialise la sélection."""
        if not self.deplacement_valide(lig_dep, col_dep, lig_arr, col_arr):
            return False

        distance = self.calculer_distance(lig_dep, col_dep, lig_arr, col_arr)
        self.__plateau[lig_arr][col_arr] = self.__joueur_actuel

        if distance == 2:
            self.__plateau[lig_dep][col_dep] = self.VIDE

        self.capturer_pions_adjacents(lig_arr, col_arr)
        self.__pion_selectionne = None
        return True

    def joueur_peut_jouer(self, joueur):
        """Vérifie si le joueur passé en paramètre dispose d'au moins un coup légal sur le plateau."""
        for ligne in range(self.__taille):
            for colonne in range(self.__taille):
                if self.__plateau[ligne][colonne] == joueur and len(self.get_coups_valides(ligne, colonne)) > 0:
                    return True
        return False

    def changer_tour(self):
        """Passe le tour à l'adversaire s'il peut jouer, sinon laisse la main au joueur actuel."""
        adversaire = -self.__joueur_actuel
        if self.joueur_peut_jouer(adversaire):
            self.__joueur_actuel = adversaire

    def partie_est_finie(self):
        """Retourne True lorsque plus aucun des deux joueurs ne peut effectuer de déplacement."""
        return not self.joueur_peut_jouer(self.JOUEUR_1) and not self.joueur_peut_jouer(self.JOUEUR_2) or self.compter_pions()[0] == 0 or self.compter_pions()[1] == 0

    def compter_pions(self): # Morgan - pour le score
        """Compte et retourne le nombre de pions de chaque joueur sous forme de tuple (score_j1, score_j2)."""
        pions_joueur_1 = 0
        pions_joueur_2 = 0
        for ligne in range(self.__taille):
            for colonne in range(self.__taille):
                if self.__plateau[ligne][colonne] == self.JOUEUR_1:
                    pions_joueur_1 += 1
                elif self.__plateau[ligne][colonne] == self.JOUEUR_2:
                    pions_joueur_2 += 1
        return (pions_joueur_1, pions_joueur_2)

    def ordi(self, joueur):
        coups_possible = {}
        meilleur_coup_possible = []
        # Parcourt tous les coups possibles du joueur
        for coup in self.get_coups_valides_joueur(joueur):
            pions_adjacents = 0
            # Parcourt les 8 cases autour de la destination du coup
            for ligne in range(coup[1][0] - 1, coup[1][0] + 2):
                for colonne in range(coup[1][1] - 1, coup[1][1] + 2):
                    # Vérifie que les coordonnées sont dans le plateau
                    if self.est_dans_plateau(ligne, colonne):
                        # Compte les pions appartenant à l'adversaire
                        if self.__plateau[ligne][colonne] == -joueur:
                            pions_adjacents += 1
            # Enregistre le coup s'il permet de capturer au moins un pion
            if pions_adjacents > 0:
                coups_possible[coup] = pions_adjacents
        # Vérifie si au moins un coup permet de capturer des pions
        if coups_possible:
            # Récupère le nombre maximal de pions capturables
            pions_adjacents_max = max(coups_possible.values())
            # Récupère tous les coups ayant le meilleur résultat
            for coup, pions_proche in coups_possible.items():
                if pions_proche == pions_adjacents_max:
                    meilleur_coup_possible.append(coup)
            # Choisit aléatoirement parmi les meilleurs coups
            return choice(meilleur_coup_possible)
        else:
            # Si aucune capture n'est possible, choisit un coup au hasard
            return choice(self.get_coups_valides_joueur(joueur))

    def règle_de_la_répétition_triple(self, joueur):
        tuple_plateau = tuple(tuple(ligne) for ligne in self.__plateau)
        if joueur == 1:
            if tuple_plateau in self.__plateau_joueur_1:
                self.__plateau_joueur_1[tuple_plateau] += 1
            else:
                self.__plateau_joueur_1[tuple_plateau] = 1

            if self.__plateau_joueur_1[tuple_plateau] >= 3:
                return True
        elif joueur == -1:
            if tuple_plateau in self.__plateau_joueur_2:
                self.__plateau_joueur_2[tuple_plateau] += 1
            else:
                self.__plateau_joueur_2[tuple_plateau] = 1

            if self.__plateau_joueur_2[tuple_plateau] >= 3:
                return True
        return False

    def get_vainqueur(self):
        """Retourne l'identifiant du joueur gagnant (JOUEUR_1 ou JOUEUR_2), ou 0 en cas d'égalité."""
        score_j1, score_j2 = self.compter_pions()
        if score_j1 > score_j2:
            return self.JOUEUR_1
        elif score_j2 > score_j1:
            return self.JOUEUR_2
        return 0