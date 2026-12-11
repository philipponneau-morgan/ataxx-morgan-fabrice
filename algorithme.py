from datetime import datetime  # Permet de récupérer la date et l'heure actuelles pour les sauvegardes
import json  # Permet de lire et d'écrire les parties sauvegardées au format JSON
from pathlib import Path  # Permet de manipuler les chemins de fichiers
from random import choice  # Permet à l'IA de choisir aléatoirement parmi ses meilleurs coups


class Algorithmes:
    # Constantes représentant les différents états possibles d'une case du plateau
    VIDE = 0
    JOUEUR_1 = 1
    JOUEUR_2 = -1
    REMPLI = 3

    def __init__(self, fichier_config=None):
        """Initialise les attributs privés de la partie et charge le plateau initial."""
        self.__taille = 7  # Taille par défaut du plateau carré (7x7)
        self.__plateau = []  # Grille bidimensionnelle qui stockera l'état de chaque case
        self.__joueur_actuel = self.JOUEUR_1  # Le joueur 1 commence toujours par défaut
        self.__pion_selectionne = None  # Stocke les coordonnées (ligne, colonne) du pion sélectionné
        self.__plateau_joueur_1 = {}  # Historique des configurations de plateau rencontrées par le joueur 1
        self.__plateau_joueur_2 = {}  # Historique des configurations de plateau rencontrées par le joueur 2

        # Vérifie l'existence du fichier de sauvegardes JSON et le crée vide si nécessaire
        self.__save_file = Path("saves.json")
        if not self.__save_file.exists():
            self.__save_file.write_text("{}", encoding="utf-8")

        # Si un fichier de configuration TXT est fourni, on le charge, sinon on crée le plateau classique
        if fichier_config:
            self.charger_configuration(fichier_config)
        else:
            self.initialiser_plateau_classique()

    def get_plateau(self):
        """Retourne la liste de listes représentant l'état actuel du plateau."""
        return self.__plateau

    def get_taille(self):
        """Retourne la dimension n du plateau carré."""
        return self.__taille

    def get_joueur_actuel(self):
        """Retourne l'identifiant du joueur dont c'est le tour (1 ou -1)."""
        return self.__joueur_actuel

    def get_pion_selectionne(self):
        """Retourne les coordonnées (ligne, colonne) du pion sélectionné, ou None."""
        return self.__pion_selectionne

    def set_pion_selectionne(self, coordonnees):
        """Enregistre les coordonnées du pion actuellement sélectionné par le joueur."""
        self.__pion_selectionne = coordonnees

    def set_new_board(self, new_board):
        """Met à jour le plateau et réinitialise l'historique lors du chargement d'une partie."""
        self.__plateau = new_board # Remplace la grille actuelle par la nouvelle grille chargée
        self.__taille = len(self.__plateau) # Adapte la dimension du plateau à la grille chargée
        self.__pion_selectionne = None # Réinitialise toute sélection qui est en cours
        self.__plateau_joueur_1 = {} # Vide l'historique de répétition triple du joueur 1
        self.__plateau_joueur_2 = {} # Vide l'historique de répétition triple du joueur 2

    def set_current_player(self, num_player):
        """Définit manuellement le joueur dont c'est le tour (1 ou -1)."""
        self.__joueur_actuel = num_player

    def initialiser_plateau_classique(self):
        """Crée une grille vide de taille n x n et place les quatre pions dans les coins."""
        # Génère un tableau bidimensionnel rempli de cases vides (0)
        self.__plateau = [[self.VIDE for _ in range(self.__taille)] for _ in range(self.__taille)]
        # Place les deux pions du joueur 1 dans les coins bas-gauche et haut-droit
        self.__plateau[self.__taille - 1][0], self.__plateau[0][self.__taille - 1] = self.JOUEUR_1, self.JOUEUR_1
        # Place les deux pions du joueur 2 dans les coins haut-gauche et bas-droit
        self.__plateau[0][0], self.__plateau[self.__taille - 1][self.__taille - 1] = self.JOUEUR_2, self.JOUEUR_2

    def texte_vers_plateau(self, texte_plateau):
        """Convertit une chaîne de caractères représentant un plateau en liste de listes."""
        # Associe chaque caractère du fichier texte à sa valeur numérique
        correspondance = {"0": self.VIDE, "1": self.JOUEUR_1, "2": self.JOUEUR_2, "3": self.REMPLI}
        nouveau_plateau = []
        for ligne in texte_plateau.splitlines(): # Découpe le texte ligne par ligne à chaque saut de ligne, c'est plus pratique
            ligne_propre = ligne.strip() # Supprime les espaces
            if ligne_propre: # Ignore les lignes vides si y en a
                nouveau_plateau.append([correspondance[c] for c in ligne_propre if c in correspondance])
        return nouveau_plateau

    def plateau_vers_texte(self):
        """Convertit le plateau interne en chaîne de caractères pour la sauvegarde."""
        # Associe chaque constante au chiffre correspondant dans le fichier texte
        correspondance = {self.VIDE: "0", self.JOUEUR_1: "1", self.JOUEUR_2: "2", self.REMPLI: "3"}
        board_to_txt = ""
        for ligne in self.__plateau: # Parcourt chaque rangée du plateau
            for case in ligne: # Convertit chaque case en caractère ("0", "1", "2" ou "3")
                board_to_txt += correspondance[case]
            board_to_txt += "\n" # Passe à la ligne suivante après chaque rangée parcourue
        return board_to_txt

    def charger_configuration(self, chemin_fichier):
        """Remplit le plateau et le joueur actif depuis un fichier texte (ancien et nouveau format)."""
        # Lit toutes les lignes non vides du fichier texte sélectionné
        with open(chemin_fichier, "r", encoding="utf-8") as fichier:
            lignes = [ligne.strip() for ligne in fichier if ligne.strip()] # if ligne.strip() = si la ligne contient quelque chose

        # Si le fichier est complètement vide, c'est logique, on revient au plateau classique
        if not lignes:
            self.initialiser_plateau_classique()
            return

        # Si la première ligne vaut "1" ou "2", elle indique à quel joueur revient le tour
        if lignes[0] in ("1", "2"):
            self.__joueur_actuel = self.JOUEUR_1 if lignes[0] == "1" else self.JOUEUR_2
            texte_plateau = "\n".join(lignes[1:]) # Le plateau commence donc à partir de la deuxième ligne
        else:
            # Si il n'y a pas d'indications concernant le joueur qui doit jouer sur la première ligne alors joueur 1 par défaut dès la ligne 1
            self.__joueur_actuel = self.JOUEUR_1
            texte_plateau = "\n".join(lignes)

        # Convertit le texte en tableau bidimensionnel et met à jour le plateau interne
        self.set_new_board(self.texte_vers_plateau(texte_plateau))

    def read_all_saves(self):
        """Lit et retourne le dictionnaire de toutes les parties sauvegardées dans saves.json."""
        # Recrée le fichier JSON s'il a été supprimé entre-temps
        if not self.__save_file.exists(): # Si le fichier n'existe pas
            self.__save_file.write_text("{}", encoding="utf-8") # On le créé
            return {} # Pratique pour savoir si on a des sauvegardes dans le fichier ou pas
        text_in_file = self.__save_file.read_text(encoding="utf-8") # Lit le contenu brut du fichier
        return json.loads(text_in_file) if text_in_file else {} # Convertit le JSON en dictionnaire Python

    def save_game(self, nom, game_mode):
        """Sauvegarde la partie dans saves.json et crée le fichier <nom>.txt dans le projet."""
        all_games = self.read_all_saves() # Récupère les sauvegardes existantes pour ne pas les écraser
        board_to_txt = self.plateau_vers_texte() # Convertit la grille actuelle en texte
        joueur = 1 if self.__joueur_actuel == self.JOUEUR_1 else 2 # Convertit -1 en 2 pour le stockage externe

        # Ajoute ou met à jour l'entrée correspondant au nom choisi par l'utilisateur
        all_games[nom] = {
            "date": str(datetime.now()),
            "name": nom,
            "player_turn": joueur,
            "game_mode": game_mode,
            "board": board_to_txt
        }
        # Réécrit l'ensemble des sauvegardes dans saves.json avec des indentations pour la lisibilité
        self.__save_file.write_text(json.dumps(all_games, indent=4, ensure_ascii=False), encoding="utf-8")

        # Crée aussi le fichier <nom>.txt dans le dossier Configs dans le format V2 (1ère ligne = joueur courant, puis grille)
        (Path("Configs") / f"{nom}.txt").write_text(f"{joueur}\n{board_to_txt}", encoding="utf-8")

    def charger_partie_sauvegardee(self, nom):
        """Charge une sauvegarde depuis saves.json, restaure l'état du jeu et retourne le mode de jeu."""
        all_games = self.read_all_saves() # Charge toutes les parties enregistrées
        game_data = None
        # Recherche la sauvegarde correspondant au nom cliqué
        for data in all_games.values():
            if data["name"] == nom:
                game_data = data

        # Si la sauvegarde n'existe pas, on retourne None pour signaler l'erreur à l'interface
        if game_data is None:
            return None

        # Restaure le plateau et le joueur courant à partir des données enregistrées
        self.set_new_board(self.texte_vers_plateau(game_data["board"]))
        self.__joueur_actuel = self.JOUEUR_2 if game_data["player_turn"] == 2 else self.JOUEUR_1
        return game_data["game_mode"] # Retourne le mode ("two players" ou "IA") à l'interface

    def est_dans_plateau(self, ligne, colonne):
        """Vérifie que les coordonnées (ligne, colonne) se trouvent bien à l'intérieur de la grille."""
        return 0 <= ligne < self.__taille and 0 <= colonne < self.__taille

    def calculer_distance(self, lig_dep, col_dep, lig_arr, col_arr):
        """Calcule la distance maximale en ligne ou en colonne entre deux cases (1 = duplication, 2 = saut)."""
        return max(abs(lig_arr - lig_dep), abs(col_arr - col_dep))

    def get_coups_valides(self, ligne, colonne):
        """Retourne la liste des coordonnées (lig, col) vides atteignables à distance 1 ou 2."""
        coups_valides = []
        # Parcourt le carré de 5x5 autour du pion (distances 1 et 2 dans toutes les directions)
        for lig in range(ligne - 2, ligne + 3):
            for col in range(colonne - 2, colonne + 3):
                # Vérifie que la case est dans le plateau, à distance 1 ou 2, et libre
                if (
                    self.est_dans_plateau(lig, col)
                    and self.calculer_distance(ligne, colonne, lig, col) in (1, 2)
                    and self.__plateau[lig][col] == self.VIDE
                ):
                    coups_valides.append((lig, col))
        return coups_valides

    def get_coups_valides_joueur(self, joueur):
        """Retourne tous les coups valides du joueur sous la forme ((lig_dep, col_dep), (lig_arr, col_arr))."""
        coups_valides = []
        # Parcourt toutes les cases du plateau pour trouver les pions appartenant au joueur
        for ligne in range(self.__taille):
            for colonne in range(self.__taille):
                if self.__plateau[ligne][colonne] == joueur:
                    # Ajoute chaque destination valide associée aux coordonnées de départ de ce pion
                    for coup in self.get_coups_valides(ligne, colonne):
                        coups_valides.append(((ligne, colonne), coup))
        return coups_valides

    def peut_selectionner_pion(self, ligne, colonne):
        """Vérifie que la case contient un pion du joueur actif possédant au moins un coup possible."""
        return (
            self.est_dans_plateau(ligne, colonne)
            and self.__plateau[ligne][colonne] == self.__joueur_actuel
            and len(self.get_coups_valides(ligne, colonne)) > 0
        )

    def deplacement_valide(self, lig_dep, col_dep, lig_arr, col_arr):
        """Vérifie si le déplacement du pion de départ vers la case d'arrivée est autorisé par les règles."""
        return (
            self.est_dans_plateau(lig_dep, col_dep)
            and self.__plateau[lig_dep][col_dep] == self.__joueur_actuel
            and (lig_arr, col_arr) in self.get_coups_valides(lig_dep, col_dep)
        )

    def capturer_pions_adjacents(self, ligne, colonne):
        """Convertit tous les pions adverses situés sur les 8 cases voisines de la case d'arrivée."""
        # Parcourt le voisinage 3x3 autour de la case d'arrivée
        for lig in range(ligne - 1, ligne + 2):
            for col in range(colonne - 1, colonne + 2):
                # Si la case voisine contient un pion adverse, il passe dans le camp du joueur actif
                if self.est_dans_plateau(lig, col) and self.__plateau[lig][col] == -self.__joueur_actuel:
                    self.__plateau[lig][col] = self.__joueur_actuel

    def deplacer_pion(self, lig_dep, col_dep, lig_arr, col_arr):
        """Exécute le déplacement (duplication ou saut), déclenche les captures et réinitialise la sélection."""
        # Refuse le mouvement s'il ne respecte pas les règles du jeu
        if not self.deplacement_valide(lig_dep, col_dep, lig_arr, col_arr):
            return False

        distance = self.calculer_distance(lig_dep, col_dep, lig_arr, col_arr) # Détermine s'il s'agit d'un saut (2) ou d'une duplication (1)
        self.__plateau[lig_arr][col_arr] = self.__joueur_actuel # Place le pion du joueur sur la case d'arrivée
        if distance == 2:
            self.__plateau[lig_dep][col_dep] = self.VIDE # En cas de saut, vide la case de départ

        self.capturer_pions_adjacents(lig_arr, col_arr) # Contamine tous les pions adverses adjacents
        self.__pion_selectionne = None  # Réinitialise le pion sélectionné après le coup
        return True

    def joueur_peut_jouer(self, joueur):
        """Vérifie si le joueur passé en paramètre dispose d'au moins un déplacement légal."""
        for ligne in range(self.__taille):
            for colonne in range(self.__taille):
                # Dès qu'un pion du joueur possède au moins une destination valide, il peut jouer
                if self.__plateau[ligne][colonne] == joueur and len(self.get_coups_valides(ligne, colonne)) > 0:
                    return True
        return False

    def changer_tour(self):
        """Passe le tour à l'adversaire s'il peut jouer, sinon laisse la main au joueur actuel."""
        adversaire = -self.__joueur_actuel # Identifie l'adversaire (1 devient -1, -1 devient 1)
        if self.joueur_peut_jouer(adversaire): # L'adversaire ne reçoit le tour que s'il n'est pas bloqué
            self.__joueur_actuel = adversaire

    def compter_pions(self):
        """Compte et retourne le nombre de pions de chaque joueur sous la forme (score_j1, score_j2)."""
        pions_joueur_1 = 0
        pions_joueur_2 = 0
        # Parcourt toute la grille pour totaliser les pions de chaque camp
        for ligne in range(self.__taille):
            for colonne in range(self.__taille):
                if self.__plateau[ligne][colonne] == self.JOUEUR_1:
                    pions_joueur_1 += 1
                elif self.__plateau[ligne][colonne] == self.JOUEUR_2:
                    pions_joueur_2 += 1
        return (pions_joueur_1, pions_joueur_2)

    def partie_est_finie(self):
        """Retourne True lorsque plus aucun des deux joueurs ne peut jouer ou qu'un joueur n'a plus de pions."""
        score_j1, score_j2 = self.compter_pions()
        return (
            (not self.joueur_peut_jouer(self.JOUEUR_1) and not self.joueur_peut_jouer(self.JOUEUR_2))
            or score_j1 == 0
            or score_j2 == 0
        )

    def ordi(self, joueur):
        """Choisit le coup capturant le maximum de pions adverses, ou un coup aléatoire, sinon None."""
        coups_valides = self.get_coups_valides_joueur(joueur)
        # Evite IndexError si l'IA est bloquée et n'a aucun coup disponible
        if not coups_valides:
            return None

        coups_possible = {}
        # Évalue chaque coup possible en comptant combien de pions adverses il capture à l'arrivée
        for coup in coups_valides:
            pions_adjacents = 0
            for ligne in range(coup[1][0] - 1, coup[1][0] + 2):
                for colonne in range(coup[1][1] - 1, coup[1][1] + 2):
                    if self.est_dans_plateau(ligne, colonne) and self.__plateau[ligne][colonne] == -joueur:
                        pions_adjacents += 1
            if pions_adjacents > 0:
                coups_possible[coup] = pions_adjacents

        # Si au moins un coup permet de capturer des pions, on choisit parmi ceux qui en capturent le plus
        if coups_possible:
            pions_adjacents_max = max(coups_possible.values())
            meilleur_coup_possible = [
                coup for coup, pions_proche in coups_possible.items() if pions_proche == pions_adjacents_max
            ]
            return choice(meilleur_coup_possible)

        # Sinon, on choisit un déplacement légal au hasard
        return choice(coups_valides)

    def règle_de_la_répétition_triple(self):
        """Vérifie si la même position (plateau + joueur courant) s'est produite au moins 3 fois."""
        # Convertit la grille en tuple immuable pour pouvoir l'utiliser comme clé de dictionnaire
        tuple_plateau = tuple(tuple(ligne) for ligne in self.__plateau) # on ne peut pas utiliser une liste comme clé de dictionnaire, 
        # donc on convertit en tuple
        # Sélectionne l'historique correspondant au joueur dont c'est actuellement le tour
        historique = self.__plateau_joueur_1 if self.__joueur_actuel == self.JOUEUR_1 else self.__plateau_joueur_2
        # Incrémente le compteur d'apparition de cette configuration précise
        historique[tuple_plateau] = historique.get(tuple_plateau, 0) + 1
        return historique[tuple_plateau] >= 3

    def get_vainqueur(self):
        """Retourne l'identifiant du joueur gagnant (JOUEUR_1 ou JOUEUR_2), ou 0 en cas d'égalité."""
        score_j1, score_j2 = self.compter_pions()
        if score_j1 > score_j2:
            return self.JOUEUR_1
        if score_j2 > score_j1:
            return self.JOUEUR_2
        return 0