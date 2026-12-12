import os  # Permet d'extraire uniquement le nom du fichier choisi sans son chemin complet
from tkinter import Button, Canvas, Frame, Label, Radiobutton, StringVar, Tk, messagebox, simpledialog  # Widgets et fenêtres de dialogue Tkinter
from tkinter.filedialog import askopenfilename  # Boîte de dialogue pour sélectionner un fichier .txt
from customtkinter import CTkButton  # Boutons stylisés avec bords arrondis de CustomTkinter
from PIL import Image, ImageOps, ImageSequence, ImageTk  # Chargement, redimensionnement et animation des images et GIFs

from algorithme import Algorithmes  # Importation de la classe gérant toute la logique du jeu

import sys

if sys.platform == "win32":
    import winsound # Module Windows permettant de jouer les sons WAV
else:
    import subprocess
    import shutil
class Jeu:
    def __init__(self):
        """Initialise la fenêtre principale, les variables et l'interface du menu."""
        self.__root = Tk() # Crée la fenêtre principale de l'application
        self.__score_frame = Frame(self.__root, bg="#080D20") # Frame du haut pour afficher les scores des deux joueurs
        self.__board = Algorithmes() # Instancie le moteur logique du jeu Ataxx
        self.__taille_case = 60 # Taille par défaut d'une case du plateau en pixels
        self.__frames = [] # Liste des images extraites pour le GIF d'introduction
        self.__frames_selection = [] # Liste des images extraites pour le GIF du pion sélectionné
        self.__pawn_label_gif = None # Label temporaire affichant le GIF autour du pion sélectionné
        self.__current_blue_score = StringVar() # Variable liée au score du joueur 1
        self.__current_orange_score = StringVar() # Variable liée au score du joueur 2
        self.__after_jobs = [] # Liste des identifiants after() actifs pour pouvoir les annuler facilement
        self.__fenetre_active = True # Indique si la fenêtre est ouverte (pour éviter les erreurs sur tâches planifiées)
        self.__ia_en_cours = False # Empêcher l'humain de cliquer quand l'IA est en train de jouer

        # Configuration visuelle et dimensions de la fenêtre du menu
        self.__root.configure(bg="#080D20")
        self.__root.title("Menu de Configuration")
        self.__root.resizable(False, False)
        self.__root.geometry("560x900")

        self.__game_mode = StringVar(value="None") # Stocke le mode choisi ("two players" ou "IA")
        self.__logo_attax = ImageTk.PhotoImage(Image.open("images/logo_ataxx.png").resize((350, 190)))
        self.__file_chosen = False # Indique si une disposition personnalisée (.txt) a été chargée

        # Frame principal regroupant tous les éléments du menu de démarrage
        self.__frame1 = Frame(self.__root, bg="#080D20")
        self.__frame1.pack()

        # Titre et sous-titre en haut du menu
        self.__menu_label_1 = StringVar(value="Menu Principal")
        self.__menu_label_2 = StringVar(value="Ecran de configuration")
        Label(self.__frame1, textvariable=self.__menu_label_1, width=50, bg="#080D20", fg="#FFFFFF", font=("Arial", 28, "bold")).pack(pady=(10, 5))
        Label(self.__frame1, textvariable=self.__menu_label_2, width=30, bg="#080D20", fg="#FFFFFF", font=("Arial", 14, "bold")).pack(pady=(0, 10))

        # Crée les labels de score et le bouton de sauvegarde une seule fois pour pouvoir les réutiliser
        self.__current_blue_score_label = Label(self.__score_frame, textvariable=self.__current_blue_score, width=30, bg="#080D20", fg="aqua", font=("Arial", 16, "bold"))
        self.__current_orange_score_label = Label(self.__score_frame, textvariable=self.__current_orange_score, width=30, bg="#080D20", fg="#FF5100", font=("Arial", 16, "bold"))
        self.__save_button = Button(
            self.__root, text="Sauvegarder", command=self.demander_nom_sauvegarde,
            font=("Times New Roman", 13, "bold"), fg="aqua", bg="#080D20"
        )

        # Bouton caché au départ, affiché uniquement lorsqu'une répétition triple se passe pour proposer le match nul
        self.__draw_button = Button(
            self.__root, text="DEMANDER MATCH NUL", command=self.demander_match_nul,
            font=("Times New Roman", 13, "bold"), fg="aqua", bg="#080D20"
        )

        self.__all_saves_labels = [] # Stocke les labels cliquables affichés dans le menu de chargement pour les sauvegardes

        # Affichage du logo et du titre de sélection du mode de jeu
        Label(self.__frame1, image=self.__logo_attax, bg="#080D20").pack(pady=(0, 20))
        Label(self.__frame1, text="Mode de Jeu :", bg="#080D20", fg="#FFFFFF", font=("Times New Roman", 18, "bold")).pack(padx=(15, 0), pady=(0, 18))

        # Frame horizontal pour aligner les deux boutons de mode de jeu côte à côte
        self.__radio_frame = Frame(self.__frame1, bg="#080D20")
        self.__radio_frame.pack()

        # Chargement des icônes utilisées dans le menu et sur le plateau
        self.__layout_grid_circles_image = ImageTk.PhotoImage(
            ImageOps.expand(
                Image.open("images/layout_grid_circles.png").resize((32, 38)).convert("RGBA"),
                border=10,
                fill=(0, 0, 0, 0)
            )
        )
        self.__image_joueurs = ImageTk.PhotoImage(Image.open("images/users.png").resize((32, 32)))
        self.__image_ia = ImageTk.PhotoImage(Image.open("images/ia.png").resize((32, 32)))
        self.__blue_pawn_img = ImageTk.PhotoImage(Image.open("images/pion_bleu.png").resize((60, 60)))
        self.__orange_pawn_img = ImageTk.PhotoImage(Image.open("images/pion_orange.png").resize((60, 60)))

        # Bouton radio pour le mode 2 joueurs
        self.__game_mode_two_players_choice = Radiobutton(
            self.__radio_frame, image=self.__image_joueurs, variable=self.__game_mode, text="2 JOUEURS",
            value="two players", compound="top", command=self.game_mode_update, padx=20, pady=15,
            indicatoron=False, fg="#FFA028", font=("Times New Roman", 13, "bold"), selectcolor="#374047"
        )
        self.__game_mode_two_players_choice.pack(pady=(0, 10), side="left")

        # Bouton radio pour le mode joueur contre intelligence artificielle
        self.__game_mode_ia_choice = Radiobutton(
            self.__radio_frame, image=self.__image_ia, variable=self.__game_mode, text="JOUEUR VS IA",
            value="IA", compound="top", command=self.game_mode_update, padx=20, pady=15,
            indicatoron=False, fg="blue", font=("Times New Roman", 12, "bold"), selectcolor="#374047"
        )
        self.__game_mode_ia_choice.pack(padx=(10, 0), pady=(0, 10), side="left")

        # Section de choix de la configuration initiale du plateau
        Label(
            self.__frame1, text="Choisissez la disposition de départ du plateau :",
            bg="#080D20", fg="#FFFFFF", font=("Times New Roman", 18, "bold")
        ).pack(pady=(20, 30))

        self.__classic_board_chosen_frame = Frame(self.__frame1, bg="#080D20")
        self.__classic_board_chosen_frame.pack(pady=(0, 10))
        Label(
            self.__classic_board_chosen_frame, text="Plateau Classique", image=self.__layout_grid_circles_image,
            compound="left", bg="#080D20", fg="#FFFFFF", font=("Times New Roman", 15, "bold")
        ).pack(padx=20, pady=(15, 5), side="left")

        # Bandeau permettant de revenir au plateau classique 7x7 après avoir choisi un fichier
        self.__classic_board_chosen_information = StringVar(value="Sélectionné")
        self.__classic_board_chosen_information_label = CTkButton(
            self.__classic_board_chosen_frame, textvariable=self.__classic_board_chosen_information,
            fg_color="#080D20", hover=False, border_color="aqua", border_width=2, corner_radius=12,
            text_color="aqua", font=("Times New Roman", 13, "bold"), state="normal",
            command=self.revenir_mode_classique, width=10
        )
        self.__classic_board_chosen_information_label.pack(padx=20, pady=(20, 5), side="right")

        # Zone d'affichage du fichier texte personnalisé sélectionné
        self.__file_choice_frame = Frame(self.__frame1, bg="#080D20")
        self.__file_choice_frame.pack(pady=(0, 10))

        self.__file_chosen_text = StringVar(value="Aucun fichier texte sélectionné")
        self.__file_chosen_label = CTkButton(
            self.__file_choice_frame, textvariable=self.__file_chosen_text, fg_color="#080D20",
            border_width=2, corner_radius=5, text_color_disabled="grey",
            font=("Times New Roman", 14, "bold"), state="disabled", width=190, height=35
        )
        self.__file_chosen_label.pack(pady=10)

        # Bouton pour ouvrir l'explorateur de fichiers et importer un plateau .txt
        Button(
            self.__file_choice_frame, text="Choisir une configuration", command=self.file_choice_board_disposition,
            font=("Times New Roman", 15, "bold"), width=20, fg="aqua", bg="#080D20"
        ).pack(pady=10)

        # Bouton pour accéder à la liste des parties précédemment sauvegardées
        Button(
            self.__frame1, text="Charger une ancienne partie", command=self.load_game_menu,
            font=("Times New Roman", 15, "bold"), width=20, fg="aqua", bg="#080D20"
        ).pack()

        # Bouton principal pour démarrer la partie avec les paramètres choisis
        Button(
            self.__frame1, text="Jouer", command=self.start_game,
            font=("Times New Roman", 15, "bold"), width=10, fg="white", bg="#080D20"
        ).pack(pady=10)

        # Préparation du canvas du plateau et des variables d'interaction souris
        self.__canvas = Canvas(self.__root, bg="#080D20")
        self.__pion_deja_clique = False # Indique si un pion est actuellement sélectionné
        self.__ovals_deplacement = [] # Liste des identifiants des cercles indiquant les coups possibles

        # Label indiquant à quel joueur revient le tour
        self.__turn_label_text = StringVar(value="Tour du joueur 1")
        self.__turn_label = Label(self.__root, textvariable=self.__turn_label_text, bg="#080D20", fg="aqua", font=("Times New Roman", 18, "bold"))
        self.__root.mainloop() # Lance la boucle principale d'événements Tkinter

    def annuler_after_en_cours(self):
        """Annule tous les appels after() programmés pour éviter les erreurs lors de la fermeture."""
        self.__fenetre_active = False # Au cas où, ça sert à bloquer toute relance future d'animation ou de tour de  l IA
        for job_id in self.__after_jobs:
            try:
                self.__root.after_cancel(job_id) # Annule chaque tâche planifiée encore en attente
            except Exception: # si on a une erreur on passe ça veut dire que la tâche n'est pas en attente
                pass # passer au prochain job_id
        self.__after_jobs.clear() # nettoie complet la liste

    def fermer_fenetre(self):
        """Annule les tâches planifiées et quitte proprement la boucle Tkinter sans détruire la fenêtre."""
        self.annuler_after_en_cours()
        self.__root.quit() # Sort proprement de mainloop() pour éviter les erreurs internes de CustomTkinter parce que 
        # customtkinter n'aime pas qu'on ferme la fenêtre avec destroy() directement, il a de son côté aussi des tâches en cours et ça fait des erreurs.

    def retour_menu_principal(self):
        """Réinitialise la partie et réaffiche le menu de configuration sans recréer une fenêtre Tk."""
        self.annuler_after_en_cours()
        self.delete_visu_ovals_deplacement()

        # Masque tous les widgets de l'écran du jeu
        self.__score_frame.pack_forget()
        self.__save_button.pack_forget()
        self.__draw_button.pack_forget()
        self.__canvas.pack_forget()
        self.__turn_label.pack_forget()

        # Réinitialise l'état logique et l'affichage du menu
        self.__fenetre_active = True
        self.__ia_en_cours = False
        self.__board = Algorithmes()
        self.__file_chosen = False
        self.__file_chosen_text.set("Aucun fichier texte sélectionné")
        self.__file_chosen_label.configure(border_color="grey", text_color_disabled="grey")
        self.__classic_board_chosen_information.set("Sélectionné")
        self.__classic_board_chosen_information_label.configure(text_color="aqua", border_color="aqua")

        self.__root.title("Menu de Configuration")
        self.__root.geometry("560x900")
        self.__frame1.pack()

    def update_score_label(self):
        """Actualise les textes affichant le score de chaque joueur."""
        score_j1, score_j2 = self.__board.compter_pions() # Récupère les scores calculés par Algorithmes
        self.__current_blue_score.set(f"Score j1 : {score_j1}")
        self.__current_orange_score.set(f"Score j2 : {score_j2}")

    def load_game_menu(self):
        """Affiche la liste cliquable des sauvegardes enregistrées."""
        sauvegardes = self.__board.read_all_saves() # Demande la liste des sauvegardes à Algorithmes
        if not sauvegardes:
            messagebox.showinfo("Aucune sauvegarde", "Aucune sauvegarde disponible.")
            return

        self.__root.title("Ataxx - Menu de chargement d'une ancienne partie")
        self.__frame1.pack_forget() # Masque le menu principal

        # Nettoie les anciens labels de sauvegarde s'ils existaient déjà
        for label in self.__all_saves_labels:
            label.destroy()
        self.__all_saves_labels.clear()

        # Crée un label cliquable pour chaque partie sauvegardée
        for cle in sauvegardes:
            game_label = Label(
                self.__root, text=sauvegardes[cle]["name"], bg="#080D20", fg="lightgrey",
                font=("Times New Roman", 14, "bold"), highlightbackground="aqua",
                highlightthickness=3, highlightcolor="aqua", cursor="hand2"# petit détail, je mets un curseur main pour indiquer que c'est cliquable
            )
            game_label.bind("<Button-1>", self.load_previous_game) # Associe le clic gauche au chargement de cette partie
            game_label.pack(pady=10)
            self.__all_saves_labels.append(game_label)

    def game_mode_update(self):
        """Met en évidence la bordure du mode de jeu sélectionné par l'utilisateur."""
        mode = self.__game_mode.get()
        self.__game_mode_two_players_choice.config(highlightbackground="#3B82F6" if mode == "two players" else "#080D20", highlightthickness=3)
        self.__game_mode_ia_choice.config(highlightbackground="#3B82F6" if mode == "IA" else "#080D20", highlightthickness=3)

    def demander_nom_sauvegarde(self):
        """Demande un nom de sauvegarde à l'utilisateur et donne l'enregistrement à Algorithmes."""
        nom = simpledialog.askstring("Sauvegarder la partie", "Entrez le nom de votre sauvegarde :", parent=self.__root)
        if nom is None or not nom.strip(): # Annule si l'utilisateur ferme la boîte ou laisse le champ vide
            return # juste ça annule
        nom = nom.strip()

        # Demande confirmation avant d'écraser une sauvegarde portant déjà le même nom
        if nom in self.__board.read_all_saves():
            if not messagebox.askyesno("Sauvegarde existante", "Une sauvegarde porte déjà ce nom. Voulez-vous la remplacer ?"):
                return # juste ça annule aussi

        self.__board.save_game(nom, self.__game_mode.get()) # Enregistre le JSON et le fichier TXT via Algorithmes
        messagebox.showinfo("La sauvegarde est un succès !", f"La partie « {nom} » a bien été sauvegardée !")
        self.fermer_fenetre()

    def load_previous_game(self, event):
        """Demande à Algorithmes de charger la sauvegarde cliquée et lance l'écran de jeu."""
        name = event.widget["text"] # Récupère le nom affiché sur le label cliqué
        game_mode = self.__board.charger_partie_sauvegardee(name) # Restaure le plateau et le tour dans Algorithmes

        if game_mode is None:
            messagebox.showerror("Erreur", "Sauvegarde introuvable.")
            return

        self.__game_mode.set(game_mode) # Restaure le mode de jeu de la partie sauvegardée
        self.create_game()

    def revenir_mode_classique(self):
        """Repasse sur le plateau classique 7x7 par défaut."""
        if self.__file_chosen:
            self.__file_chosen = False
            self.__file_chosen_text.set("Aucun fichier texte sélectionné")
            self.__file_chosen_label.configure(border_color="grey", text_color_disabled="grey")
            self.__classic_board_chosen_information.set("Sélectionné")
            self.__classic_board_chosen_information_label.configure(text_color="aqua", border_color="aqua")

    def file_choice_board_disposition(self):
        """Ouvre une boîte de dialogue pour charger une configuration TXT personnalisée."""
        path = askopenfilename(
            title="Sélectionner un fichier de plateau ATAXX",
            filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", "*.*")]
        )
        if path:
            self.__file_chosen = True
            self.__file_chosen_text.set(f"Fichier texte sélectionné : {os.path.basename(path)}")
            self.__classic_board_chosen_information.set("Non Sélectionné")
            self.__classic_board_chosen_information_label.configure(text_color="grey", border_color="grey")
            self.__file_chosen_label.configure(text_color_disabled="aqua", border_color="aqua")
            self.__board = Algorithmes(fichier_config=path) # Charge la grille et le joueur initial depuis le fichier

    def play_sound(self, path, asynch=True):
        if sys.platform == "win32":
            type_son = winsound.SND_FILENAME | (
                winsound.SND_ASYNC if asynch else 0
            )
            winsound.PlaySound(path, type_son)

        else:
            lecteur = shutil.which("paplay") or shutil.which("aplay")

            if lecteur:
                subprocess.Popen(
                    [lecteur, path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )

    def start_game(self):
        """Lance la partie uniquement si un mode de jeu a été sélectionné."""
        if self.__game_mode.get() == "None":
            return
        if not self.__file_chosen:
            self.__board = Algorithmes() # Crée un plateau classique neuf si aucun fichier n'a été importé
        self.create_game()

    def play(self, listes_frames, label, i=0):
        """Anime le GIF de bienvenue image par image puis affiche les éléments du plateau."""
        if not self.__fenetre_active:
            return
        if i < len(listes_frames):
            label.config(image=listes_frames[i]) # Affiche la frame actuelle du GIF
            self.__after_jobs.append(self.__root.after(150, self.play, listes_frames, label, i + 1))
        else:
            # Une fois l'animation terminée, supprime le GIF et affiche l'interface de jeu
            label.destroy()
            self.__score_frame.pack(pady=(20, 20))
            self.__current_blue_score_label.pack(side="left")
            self.__current_orange_score_label.pack(side="right")
            self.__save_button.pack(pady=5)
            self.__canvas.pack(pady=(20, 20))
            self.__turn_label.pack(pady=(10, 20))
            self.verifier_tour_ia() # Déclenche l'IA si la partie chargée commence par son tour

    def play_selection(self, listes_frames, label, i=0):
        """Anime en boucle le GIF autour du pion actuellement sélectionné."""
        if not self.__fenetre_active or self.__pawn_label_gif is not label:
            return
        index = i if i < len(listes_frames) else 0 # Revient à la première frame pour boucler
        label.config(image=listes_frames[index])
        self.__after_jobs.append(self.__root.after(70, self.play_selection, listes_frames, label, index + 1))

    def play_gif(self, path, label):
        """Charge toutes les frames du GIF d'introduction et lance son animation."""
        self.__frames = [ImageTk.PhotoImage(f.copy().resize((600, 300))) for f in ImageSequence.Iterator(Image.open(path))]
        self.play(self.__frames, label, 0)

    def play_gif_selection(self, path, label):
        """Charge toutes les frames du GIF de sélection de pion et lance son animation."""
        dim = max(1, self.__taille_case - 5)
        self.__frames_selection = [ImageTk.PhotoImage(f.copy().resize((dim, dim))) for f in ImageSequence.Iterator(Image.open(path))]
        self.play_selection(self.__frames_selection, label, 0)

    def update_turn(self):
        """Met à jour le texte et la couleur indiquant à quel joueur revient le tour."""
        if self.__board.get_joueur_actuel() == 1:
            self.__turn_label.configure(fg="aqua")
            self.__turn_label_text.set("Tour du joueur 1")
        else:
            self.__turn_label.configure(fg="#FF5100")
            self.__turn_label_text.set("Tour du joueur 2")

    def demander_rejouer(self, match_nul=False):
        """Affiche le vainqueur et propose de relancer une nouvelle partie."""
        if not self.__fenetre_active:
            return
        if not match_nul:
            self.show_winner()

        # Revient au menu principal si l'utilisateur clique sur Oui, sinon quitte le jeu
        if messagebox.askyesno("Fin de partie", "Voulez-vous rejouer ?"):
            self.retour_menu_principal()
        else:
            self.fermer_fenetre()

    def create_game(self):
        """Initialise et affiche l'écran principal de la partie."""
        for label in self.__all_saves_labels:
            label.pack_forget()
        self.__frame1.pack_forget()
        self.__fenetre_active = True # Réactive les animations si on lance une nouvelle partie après un retour menu
        self.__root.title("Ataxx - Partie en cours")
        # Calcule dynamiquement la taille des cases pour que le plateau tienne dans 600x600 pixels
        self.__taille_case = max(1, min(60, 550 // self.__board.get_taille()))
        # longueur de la case = 600 (max longueur) / taille d'une ligne, mais jamais plus de 60px et 
        # jamais moins de 1px (aussi pour éviter zéro le 1er cas est pour éviter une division par zéro si jamais le plateau est vide)

        self.update_turn()
        self.update_score_label()
        self.__canvas.bind("<Button-1>", self.deplacement) # Active la détection des clics sur le plateau

        # Lance le son et le GIF d'introduction avant d'afficher le plateau
        label = Label(self.__root, bg="#080D20")
        label.pack(expand=True) # Prends tout l'espace dispo et donc centre le GIF
        self.play_sound(path="Sounds/clicking_keyboard_[cut_3sec].wav", asynch=True)
        self.play_gif(path="images/gif_welcome_ataxx.gif", label=label)

        self.__root.geometry("1080x720") # Agrandit la fenêtre pour accueillir le plateau de jeu
        self.update_canvas()

    def demander_match_nul(self):
        """Gère la demande de match nul lorsqu'une répétition triple est détectée."""
        if messagebox.askyesno("Match nul", "Voulez-vous faire match nul ?"):
            messagebox.showinfo("Match nul", "La partie se termine par un match nul !")
            self.demander_rejouer(match_nul=True)

    def show_winner(self):
        """Affiche une fenêtre pop-up annonçant le vainqueur ou l'égalité."""
        vainqueur = self.__board.get_vainqueur()
        if vainqueur == 0:
            messagebox.showinfo("Fin de partie", "La partie est terminée par égalité !")
        elif vainqueur == -1 and self.__game_mode.get() == "IA":
            messagebox.showinfo("Fin de partie", "L'IA a gagné !")
        else:
            gagnant = "1" if vainqueur == 1 else "2"
            messagebox.showinfo("Fin de partie", f"Le joueur {gagnant} a gagné !")

    def update_canvas(self):
        """Redessine intégralement la grille, les pions et les cases bloquées sur le canvas."""
        self.__canvas.delete("all") # Efface tous les éléments graphiques précédents
        taille = self.__taille_case
        dimension = self.__board.get_taille()
        self.__canvas.config(width=taille * dimension + 1, height=taille * dimension + 1, bg="black")
        # Le + 1 ajoute 1 pixel de marge pour éviter que la bordure grise tout à droite et tout en bas soit coupée.

        # Redimensionne les images des pions à la taille exacte des cases
        self.__blue_pawn_img = ImageTk.PhotoImage(Image.open("images/pion_bleu.png").resize((taille, taille)))
        self.__orange_pawn_img = ImageTk.PhotoImage(Image.open("images/pion_orange.png").resize((taille, taille)))

        plateau = self.__board.get_plateau()
        # Parcourt chaque case pour dessiner son contour et son contenu (pion bleu, orange ou mur gris)
        for ligne in range(dimension):
            for colonne in range(dimension):
                x, y = taille * colonne, taille * ligne
                self.__canvas.create_rectangle(x, y, x + taille, y + taille, outline="grey")

                if plateau[ligne][colonne] == 1:
                    self.__canvas.create_image(x + taille // 2, y + taille // 2, image=self.__blue_pawn_img) # Viser le centre exact de la case
                elif plateau[ligne][colonne] == -1:
                    self.__canvas.create_image(x + taille // 2, y + taille // 2, image=self.__orange_pawn_img)
                elif plateau[ligne][colonne] == 3:
                    self.__canvas.create_rectangle(x, y, x + taille, y + taille, fill="grey")

    def delete_visu_ovals_deplacement(self):
        """Efface les cercles d'aide au déplacement, détruit le GIF de sélection et réinitialise l'état."""
        for oval in self.__ovals_deplacement:
            self.__canvas.delete(oval) # Supprime chaque petit cercle dessiné sur le canvas
        self.__ovals_deplacement.clear()

        if self.__pawn_label_gif is not None:
            self.__pawn_label_gif.destroy() # Supprime le widget GIF du pion sélectionné
            self.__pawn_label_gif = None

        self.__pion_deja_clique = False
        self.__board.set_pion_selectionne(None)

    def verifier_tour_ia(self):
        """Déclenche le tour de l'IA après un court délai si c'est à elle de jouer."""
        if (
            self.__fenetre_active
            and self.__game_mode.get() == "IA"
            and self.__board.get_joueur_actuel() == Algorithmes.JOUEUR_2 # Si c'est au joueur 2 donc l'ia
            and not self.__board.partie_est_finie()
        ):
            self.__ia_en_cours = True # Bloque les clics du joueur pendant le délai de l'IA
            self.__after_jobs.append(self.__root.after(500, self.deplacement_ordi))
        else:
            self.__ia_en_cours = False

    def finaliser_coup(self):
        """Gère le changement de tour, la répétition triple, l'actualisation visuelle et la fin de partie."""
        self.__board.changer_tour() # Passe au joueur suivant (ou conserve le joueur si l'adversaire est bloqué)
        if self.__board.règle_de_la_répétition_triple():
            self.__draw_button.pack(pady=10) # Affiche le bouton de match nul dès la 3ème répétition

        self.update_turn()
        self.update_score_label()
        self.update_canvas()

        # Vérifie si la partie est terminée, sinon passe la main à l'IA si nécessaire
        if self.__board.partie_est_finie():
            self.delete_visu_ovals_deplacement()
            self.__ia_en_cours = False
            self.play_sound(path="Sounds/victory_sound.wav", asynch=True)
            self.__after_jobs.append(self.__root.after(7500, self.demander_rejouer))
        else:
            self.verifier_tour_ia()

    def deplacement_ordi(self):
        """Demande un coup à l'algorithme de l'IA et l'exécute sans erreur même si aucun coup n'existe."""
        if not self.__fenetre_active:
            return
        self.__ia_en_cours = False

        coup = self.__board.ordi(self.__board.get_joueur_actuel())
        if coup is None: # Si l'IA n'a aucun coup valide, on finalise directement le tour
            self.finaliser_coup()
            return

        self.__board.deplacer_pion(coup[0][0], coup[0][1], coup[1][0], coup[1][1])
        self.play_sound(path="Sounds/moving_pawn.wav", asynch=True)
        self.finaliser_coup()

    def deplacement(self, event):
        """Gère les clics du joueur humain sur le plateau (sélection, désélection et déplacement)."""
        # Ignore le clic si l'IA est en train de jouer ou si la partie est terminée
        if self.__ia_en_cours or self.__board.partie_est_finie():
            return

        # Convertit les coordonnées en pixels du clic en indices (colonne, ligne) du tableau bidimensionnel
        x_pawn_click = event.x // self.__taille_case
        y_pawn_click = event.y // self.__taille_case

        # Si le clic est en dehors de la grille, on annule la sélection en cours
        if not self.__board.est_dans_plateau(y_pawn_click, x_pawn_click):
            self.delete_visu_ovals_deplacement()
            return

        case_cliquee = self.__board.get_plateau()[y_pawn_click][x_pawn_click] # retenir la case cliquée

        # Premier cas : le joueur clique sur une case vide pour y déplacer son pion sélectionné
        if case_cliquee == 0:
            if self.__pion_deja_clique:
                coords_pion = self.__board.get_pion_selectionne()
                if coords_pion and self.__board.deplacement_valide(coords_pion[0], coords_pion[1], y_pawn_click, x_pawn_click):
                    self.__board.deplacer_pion(coords_pion[0], coords_pion[1], y_pawn_click, x_pawn_click)
                    self.delete_visu_ovals_deplacement()
                    self.play_sound(path="Sounds/moving_pawn.wav", asynch=True)
                    self.finaliser_coup()
                else:
                    self.delete_visu_ovals_deplacement() # Désélectionne si la case vide cliquée est trop loin
            return

        # Deuxième cas : le joueur clique sur l'un de ses propres pions jouables
        if case_cliquee == self.__board.get_joueur_actuel() and self.__board.peut_selectionner_pion(y_pawn_click, x_pawn_click):
            # Si on reclique sur le même pion déjà sélectionné, on le désélectionne
            if self.__pion_deja_clique and self.__board.get_pion_selectionne() == (y_pawn_click, x_pawn_click):
                self.delete_visu_ovals_deplacement()
                return

            # Nettoie une ancienne sélection si il y en avait unepuis sélectionne le nouveau pion cliqué
            self.delete_visu_ovals_deplacement()
            self.__board.set_pion_selectionne((y_pawn_click, x_pawn_click))
            self.__pion_deja_clique = True

            # Choisit la couleur des indicateurs et le GIF selon le joueur actif
            couleur = "aqua" if self.__board.get_joueur_actuel() == 1 else "orange"
            gif = "images/selected_blue.gif" if self.__board.get_joueur_actuel() == 1 else "images/selected_orange.gif"

            # Place l'animation GIF centrée sur le pion sélectionné
            taille = self.__taille_case
            self.__pawn_label_gif = Label(self.__canvas, bd=0, bg="black")
            self.__pawn_label_gif.place(
                x=x_pawn_click * taille + taille // 2,
                y=y_pawn_click * taille + taille // 2,
                anchor="center" # permet de poser le label exactement au centre de la case du pion sélectionné
            )

            # Dessine un petit cercle coloré au centre de chaque case d'arrivée autorisée
            marge = taille // 3 #pour définir comment le cercle va être petit par rapport à la case, ici 1/3 de la taille de la case
            for voisin_tuple in self.__board.get_coups_valides(y_pawn_click, x_pawn_click):
                self.__ovals_deplacement.append(
                    self.__canvas.create_oval(
                        voisin_tuple[1] * taille + marge,
                        voisin_tuple[0] * taille + marge,
                        voisin_tuple[1] * taille + taille - marge,
                        voisin_tuple[0] * taille + taille - marge,
                        fill=couleur
                    )
                )
            self.play_gif_selection(gif, self.__pawn_label_gif)
            return

        # Troisième et dernier cas : clic sur une case bloquée (grise) ou un pion adverse = on annule la sélection
        self.delete_visu_ovals_deplacement()