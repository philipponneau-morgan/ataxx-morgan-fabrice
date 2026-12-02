from tkinter import *
from tkinter import messagebox
from tkinter.filedialog import askopenfile, askopenfilename
from PIL import Image, ImageTk, ImageOps, ImageSequence
from customtkinter import *
from algorithmes import Algorithmes
import os
import winsound

class Jeu:
    def __init__(self):
        self.__root = Tk()
        self.__score_frame = Frame(self.__root)
        self.__board = []
        self.__taille_case = 60
        self.__frames = []
        self.__frames_selection = []
        self.__pawn_label_gif = None
        self.__current_blue_score = StringVar()
        self.__current_orange_score = StringVar()

        # fenêtre principale :
        self.__start_disposition_path = str()

        
        self.__root.configure(bg="#080D20")
        self.__root.title("Menu de Configuration")
        self.__root.resizable(False, False)
        self.__root.geometry("560x900") #560x640

        self.__game_mode = StringVar(value="None")

        # FRAME DU MENU PRINCIPAL :
        self.__logo_attax = PhotoImage(file="images/logo_ataxx.png")
        self.__file_chosen = False

        self.__frame1 = Frame(self.__root) # cette frame contiendra tout le menu
        self.__frame1.configure(bg="#080D20")
        self.__frame1.pack()

        # Labels de texte du haut :
        self.__menu_label_1 = StringVar()
        self.__menu_label_2 = StringVar()
        self.__title_label = Label(self.__frame1, textvariable=self.__menu_label_1, width=50, bg="#080D20", fg="#FFFFFF", font=("Arial", 28, "bold"))
        self.__under_title = Label(self.__frame1, textvariable=self.__menu_label_2, width=30, bg="#080D20", fg="#FFFFFF", font=("Arial", 14, "bold"))
        self.__title_label.pack(pady=(15, 10))
        self.__under_title.pack(pady=(0, 10))
        self.__menu_label_1.set("Menu Principal")
        self.__menu_label_2.set("Ecran de configuration")

        # Image / logo du jeu dans un label :
        self.__logo_label = Label(self.__frame1, image=self.__logo_attax, bg="#080D20")
        self.__logo_label.pack(pady=(0, 30))

        # Section mode de jeu pour choisir le mode de jeu (on utilise des radiobuttons pour choisir :
        self.__text_game_mode = StringVar()
        self.__game_mode_label = Label(self.__frame1, textvariable=self.__text_game_mode, bg="#080D20", fg="#FFFFFF", font=("Times New Roman", 18, "bold"))
        self.__game_mode_label.pack(padx=(15, 0), pady=(0, 18))
        self.__text_game_mode.set("Mode de Jeu :")

        # définir l'intérieur des boutons radios qui eu seront dans une frame spéciale :
        # Frame spéciale pour les boutons radios pour qu'ils soient sur la même ligne :
        self.__radio_frame = Frame(self.__frame1)
        self.__radio_frame.configure(bg="#080D20")
        self.__radio_frame.pack()

        self.__layout_grid_circles_image = ImageTk.PhotoImage(
            ImageOps.expand(
                Image.open("images/layout_grid_circles.png").resize((32, 38)).convert("RGBA"),
                border=10,
                fill=(0, 0, 0, 0)
            )
        )

        self.__image_joueurs = ImageTk.PhotoImage( # icone esthétique des deux joueurs pour le choix 1
            Image.open("images/users.png").resize((32, 32))
        )

        self.__image_ia = ImageTk.PhotoImage( # icone esthétique du robot pour le joueur vs ia
            Image.open("images/ia.png").resize((32, 32))
        )

        self.__blue_pawn_img = ImageTk.PhotoImage( # icone esthétique du robot pour le joueur vs ia
            Image.open("images/pion_bleu.png").resize((60, 60))
        )

        self.__orange_pawn_img = ImageTk.PhotoImage(
            Image.open("images/pion_orange.png").resize((60, 60))
        )

        # Premier radiobutton :
        self.__game_mode_two_players_choice = Radiobutton(self.__radio_frame, image=self.__image_joueurs, variable=self.__game_mode, text="2 JOUEURS", value="two players", compound="top", command=self.game_mode_update, padx=20, pady=15, indicatoron=False, fg="#FFA028", font=("Times New Roman", 13, "bold"), selectcolor="#374047")

        self.__game_mode_two_players_choice.pack(pady=(0, 10), side="left")

        # Deuxième radiobutton :
        self.__game_mode_ia_choice = Radiobutton(self.__radio_frame, image=self.__image_ia, variable=self.__game_mode, text="JOUEUR VS IA", value="IA", compound="top", command=self.game_mode_update, padx=20, pady=15, indicatoron=False, fg="blue", font=("Times New Roman", 12, "bold"), selectcolor="#374047")

        self.__game_mode_ia_choice.pack(padx=(10, 0), pady=(0, 10), side="left")

        # Menu pour choisir le fichier.txt de départ du plateau :
        self.__board_start_file = StringVar()
        self.__board_start_file.set("Choisissez la disposition de départ du plateau :")
        self.__board_start_file_label = Label(self.__frame1, textvariable=self.__board_start_file, bg="#080D20", fg="#FFFFFF", font=("Times New Roman", 18, "bold"))
        self.__board_start_file_label.pack(pady=(20, 30))

        # styliser le choix de plateau :
        self.__classic_board_chosen_frame = Frame(self.__frame1, bg="#080D20")
        self.__classic_board_chosen_frame.pack(pady=(0, 10))
        self.__text_classic_board = StringVar(value="Plateau Classique")
        self.__classic_board_chosen_label = Label(self.__classic_board_chosen_frame, textvariable=self.__text_classic_board, image=self.__layout_grid_circles_image, compound="left", bg="#080D20", fg="#FFFFFF", font=("Times New Roman", 15, "bold"))
        self.__classic_board_chosen_label.pack(padx=20, pady=(20, 5), side="left")

        self.__classic_board_chosen_information = StringVar(value="Sélectionné")
        self.__classic_board_chosen_information_label = CTkButton(self.__classic_board_chosen_frame, textvariable=self.__classic_board_chosen_information, fg_color="#080D20",  hover=False, border_color="aqua", border_width=2,  corner_radius=12, text_color="aqua", font=("Times New Roman", 13, "bold"),  state="normal", command=self.revenir_mode_classique, width=10)
        self.__classic_board_chosen_information_label.pack(padx=20, pady=(20, 5), side="right")

        # label pour dire si on a choisi un fichier texte de départ intégré dans une autre frame
        # avec en dessous bouton pour choisir le fichier texte qui appelle la fonction pour choisir le chemin d'accès :
        self.__file_choice_frame = Frame(self.__frame1, bg="#080D20")
        self.__file_choice_frame.pack(pady=(0, 10))

        self.__file_chosen_text = StringVar(value="Aucun fichier texte sélectionné")

        self.__file_chosen_label = CTkButton(
            self.__file_choice_frame,
            textvariable=self.__file_chosen_text,
            fg_color="#080D20",
            border_width=2,
            corner_radius=5,
            text_color_disabled="grey",
            font=("Times New Roman", 14, "bold"),
            state="disabled",
            width=190,
            height=35
        )

        self.__file_chosen_label.pack(pady=10)

        self.__choose_disposition_button = Button(self.__file_choice_frame, text="Choisir une configuration", command=self.file_choice_board_disposition, font=("Times New Roman", 15, "bold"), width=20, fg="aqua", bg="#080D20")
        self.__choose_disposition_button.pack(pady=10)

        # bouton pour jouer qui va appeler la fonction start_game() qui doit vérifier si on a un mode sélectionné et une disposition
        self.__play_button = Button(self.__frame1, text="Jouer", command=self.start_game, font=("Times New Roman", 15, "bold"), width=10, fg="white", bg="#080D20")
        self.__play_button.pack(pady=10)
        self.__canvas = Canvas(self.__root, bg="#080D20")
        self.__pion_deja_clique = False
        self.__coords_pion_clique = ()
        self.__ovals_deplacement = []

        # label pour dire à qui c'est le tour
        self.__turn_label_text = StringVar(value="Tour du joueur 1")
        self.__turn_label = Label(self.__root, textvariable=self.__turn_label_text, bg="#080D20", fg="aqua", font=("Times New Roman", 18, "bold"))
        self.__root.mainloop()

    def update_score_label(self):
        self.__current_blue_score.set(f"Score j1 : {self.__board.compter_pions()[0]}") #j1
        self.__current_orange_score.set(f"Score j2 : {self.__board.compter_pions()[1]}") #j2


    def game_mode_update(self):
        print(self.__game_mode.get())
        if self.__game_mode.get() == "two players":
            self.__game_mode_two_players_choice.config(highlightbackground="#3B82F6", highlightthickness=3)  # Contour bleu
            self.__game_mode_ia_choice.config(highlightbackground="#080D20")  # Contour effacé

        elif self.__game_mode.get() == "IA":
            self.__game_mode_ia_choice.config(highlightbackground="#3B82F6", highlightthickness=3)  # Contour bleu
            self.__game_mode_two_players_choice.config(highlightbackground="#080D20")  # Contour effacé

    def update_labels(self):
        pass

    def update_file_chosen_text(self, chemin): # si on a choisi un fichier texte
        # Récupérer le nom avec l'extension
        nom_fichier = os.path.basename(chemin)
        self.__file_chosen_text.set(f"Fichier texte sélectionné : {nom_fichier}") if self.__file_chosen == True else self.__file_chosen_text.set("Aucun fichier texte sélectionné")

    def revenir_mode_classique(self):
        if self.__file_chosen:
            self.__file_chosen = False
            self.__file_chosen_text.set("Aucun fichier texte sélectionné")
            self.__file_chosen_label.configure(border_color="grey", text_color_disabled="grey")
            self.__classic_board_chosen_information.set("Sélectionné")
            self.__classic_board_chosen_information_label.configure(text_color="aqua", border_color="aqua")
        return

    def file_choice_board_disposition(self):
        path = askopenfilename(
            title="Sélectionner un fichier de plateau ATAXX",
            filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", "*.*")]
        )

        if path:
            self.__file_chosen = True # définit si partie personnalisée ou pas
            self.update_file_chosen_text(chemin=path) # dire qu on a sélectionné un fichier texte
            self.__classic_board_chosen_information.set("Non Sélectionné")
            self.__classic_board_chosen_information_label.configure(text_color="grey", border_color="grey")
            self.__file_chosen_label.configure(text_color_disabled="aqua", border_color="aqua")
            self.__start_disposition_path = path # attribuer le chemin d'accès du fichier du tableau de début
            self.__board = Algorithmes(fichier_config=path) # instancier algorithmes
            print(self.__board.get_plateau())

    def play_sound(self, path, asynch=True):
        if asynch:
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            winsound.PlaySound(path, winsound.SND_FILENAME)


    def start_game(self):
        # Vérifier qu'un mode de jeu a été sélectionné
        if self.__game_mode.get() == "None":
            return

        # Initialiser le plateau selon le choix effectué
        if not self.__file_chosen:
            self.__board = Algorithmes()

        # Créer la partie
        self.create_game()

    def play(self, listes_frames, label, i=0):
        if i < len(listes_frames):
            label.config(image=listes_frames[i])
            self.__root.after(150, self.play, listes_frames, label, i + 1)
        else:
            label.destroy()  # Supprime le GIF une fois que c'est fini
            self.__score_frame.pack(pady=(20, 20))
            self.__current_blue_score_label.pack(side="left")
            self.__current_orange_score_label.pack(side="right")
            self.__canvas.pack(pady=(20, 20))  # Affiche le canvas UNIQUEMENT maintenant
            self.__turn_label.pack(pady=(10, 20))  # Affiche le label du tour UNIQUEMENT maintenant

    def play_selection(self, listes_frames, label, i=0): # fonction différentes pour les gifs de sélection
        if self.__pawn_label_gif is not label:
            return

        if i < len(listes_frames):
            label.config(image=listes_frames[i])
            self.__root.after(70, self.play_selection, listes_frames, label, i + 1)
        else:
            self.__root.after(70, self.play_selection, listes_frames, label, 0)

    def play_gif(self, path, label, i=0):
        self.__frames = [
            ImageTk.PhotoImage(f.copy().resize((600, 300)))
            for f in ImageSequence.Iterator(Image.open(path))
        ]
        self.play(self.__frames, label, i)

    def play_gif_selection(self, path, label, i=0):
        self.__frames_selection = [
            ImageTk.PhotoImage(f.copy().resize((max(1, self.__taille_case - 5), max(1, self.__taille_case - 5))))
            for f in ImageSequence.Iterator(Image.open(path))
        ]
        self.play_selection(self.__frames_selection, label, i)

    def update_turn(self):
        if self.__board.get_joueur_actuel() == 1:
            self.__turn_label.configure(fg="aqua")
            self.__turn_label_text.set("Tour du joueur 1")
        else:
            self.__turn_label.configure(fg="#FF5100")
            self.__turn_label_text.set("Tour du joueur 2")

    def demander_rejouer(self):
        self.show_winner()
        # Affiche la popup et attend la réponse de l'utilisateur
        reponse = messagebox.askyesno("Fin de partie", "Voulez-vous rejouer ?")
        
        if reponse:  # Le joueur a cliqué sur "Oui"
            self.__root.destroy()
            print("Relancement de la partie...")
            self.__init__()
            # Mettez ici la fonction qui réinitialise votre jeu (ex: lancer_jeu())
        else: # Le joueur a cliqué sur "Non"
            self.__root.destroy()

    def create_game(self):
        self.__frame1.pack_forget()
        self.__root.title("Ataxx - Partie en cours")
        # Adapter la taille des cases à la dimension du plateau.
        self.__taille_case = max(1, min(60, 600 // self.__board.get_taille()))
        # créer les labels de score :
        self.__current_blue_score_label = Label(self.__score_frame, textvariable=self.__current_blue_score, width=30, bg="#080D20", fg="aqua", font=("Arial", 16, "bold"))
        self.__current_orange_score_label = Label(self.__score_frame, textvariable=self.__current_orange_score, width=30, bg="#080D20", fg="#FF5100", font=("Arial", 16, "bold"))

        self.update_score_label()
        self.__canvas.bind("<Button-1>", self.deplacement)
        label = Label(self.__root, bg="#080D20") # label pour le gif
        label.pack(expand=True)
        self.play_sound(path="Sounds/clicking_keyboard_[cut_3sec].wav", asynch=True)
        self.play_gif(path="images/gif_welcome_ataxx.gif", label=label, i=0)

        self.__root.geometry('1080x720')

        self.update_canvas()

    def show_winner(self):
        gagnant = "1" if self.__board.get_vainqueur() == 1 else "2"
        gagnant = "ia" if self.__board.get_vainqueur() == -1 and self.__game_mode.get() == "IA" else gagnant
        gagnant = "égalité" if self.__board.get_vainqueur() == 0 else gagnant

        if gagnant == "égalité":
            messagebox.showinfo("Fin de partie", "La partie est terminée par égalité !")
            return
        
        if gagnant is not "ia":
            messagebox.showinfo("Fin de partie", f"Le joueur {gagnant} a gagné !")
        else:
            messagebox.showinfo("Fin de partie", f"L'IA a gagné !")

    def update_canvas(self):
        self.__canvas.delete("all")
        taille = self.__taille_case
        dimension = self.__board.get_taille()
        self.__canvas.config(width=taille * dimension + 1, height=taille * dimension + 1, bg="black")

        self.__blue_pawn_img = ImageTk.PhotoImage(
            Image.open("images/pion_bleu.png").resize((taille, taille))
        )
        self.__orange_pawn_img = ImageTk.PhotoImage(
            Image.open("images/pion_orange.png").resize((taille, taille))
        )

        for ligne in range(dimension):
            for colonne in range(dimension):
                x = taille * colonne
                y = taille * ligne
                self.__canvas.create_rectangle(x, y, x + taille, y + taille, outline="grey")

                if self.__board.get_plateau()[ligne][colonne] == 1:
                    self.__canvas.create_image(x + taille // 2, y + taille // 2, image=self.__blue_pawn_img)
                elif self.__board.get_plateau()[ligne][colonne] == -1:
                    self.__canvas.create_image(x + taille // 2, y + taille // 2, image=self.__orange_pawn_img)
                elif self.__board.get_plateau()[ligne][colonne] == 3:
                    self.__canvas.create_rectangle(x, y, x + taille, y + taille, fill="grey")

    def delete_visu_ovals_deplacement(self): # enlever les ovales pour les visus d'ou on peut aller
        for oval in self.__ovals_deplacement:
            self.__canvas.delete(oval)

        self.__ovals_deplacement.clear()
        return

    def deplacement_ordi(self):
        coup = self.__board.ordi(self.__board.get_joueur_actuel())

        self.__board.deplacer_pion(
            coup[0][0], coup[0][1],
            coup[1][0], coup[1][1]
        )

        self.play_sound(path="Sounds/moving_pawn.wav", asynch=True)

        self.__board.changer_tour()
        self.update_turn()
        self.update_score_label()
        if self.__board.partie_est_finie():
            print(self.__board.get_vainqueur())
            if self.__pawn_label_gif:
                self.__pawn_label_gif.destroy()
                self.__pawn_label_gif = None

            self.update_canvas()
            self.play_sound(path="Sounds/victory_sound.wav", asynch=True)
            self.__root.after(7500, self.demander_rejouer)
        
        self.update_canvas()

    def deplacement(self, event):
        x_pawn_click = event.x // self.__taille_case # On récupère l'indice colonne
        y_pawn_click = event.y // self.__taille_case # On récupère l'indice ligne

        if not self.__board.est_dans_plateau(x_pawn_click, y_pawn_click):
            if self.__pion_deja_clique:
                self.delete_visu_ovals_deplacement()
                self.__board.set_pion_selectionne(None)
                self.__pawn_label_gif = None if self.__pawn_label_gif else 0
                self.__pion_deja_clique = False
                self.update_canvas()
            return
        
        if self.__board.get_plateau()[y_pawn_click][x_pawn_click] == 0: # si on a cliqué sur une case vide
            if self.__pion_deja_clique:
                # traiter d'abord le cas où on souhaite se déplacer sur une case où on peut :
                coords_pion_a_deplacer = self.__board.get_pion_selectionne()
                if self.__board.deplacement_valide(coords_pion_a_deplacer[0], coords_pion_a_deplacer[1], y_pawn_click, x_pawn_click):
                    # alors le déplacement est autorisé :
                    self.__board.deplacer_pion(coords_pion_a_deplacer[0], coords_pion_a_deplacer[1], y_pawn_click, x_pawn_click)
                    self.play_sound(path="Sounds/moving_pawn.wav", asynch=True)
                    self.__board.changer_tour()
                    self.update_turn()
                    self.update_score_label()
                    if self.__board.partie_est_finie():
                        print(self.__board.get_vainqueur())
                        if self.__pawn_label_gif:
                            self.__pawn_label_gif.destroy()
                            self.__pawn_label_gif = None
                                        
                        self.update_canvas()
                        self.play_sound(path="Sounds/victory_sound.wav", asynch=True)
                        self.__root.after(7500, self.demander_rejouer)

                    if self.__game_mode.get() == 'IA':
                        self.__root.after(500, self.deplacement_ordi)

                    self.delete_visu_ovals_deplacement()
                    self.__pawn_label_gif.destroy()
                    self.__pawn_label_gif = None
                    self.__pion_deja_clique = False
                    self.update_canvas()
                else:
                    self.delete_visu_ovals_deplacement()
                    self.__pawn_label_gif.destroy()
                    self.__pawn_label_gif = None
                    self.__pion_deja_clique = False
                    self.update_canvas()

                return
            else: # on fait rien si aucun pion n'était sélectionné auparavant, tout simplement
                return

        elif self.__board.get_plateau()[y_pawn_click][x_pawn_click] == 3: # si on a cliqué sur une case grise
            self.delete_visu_ovals_deplacement()
            self.__pawn_label_gif.destroy() if self.__pawn_label_gif else 0
            self.__pawn_label_gif = None
            self.__pion_deja_clique = False
            self.update_canvas()
            self.__board.set_pion_selectionne(None)

        elif self.__board.get_plateau()[y_pawn_click][x_pawn_click] == self.__board.get_joueur_actuel(): # si on a cliqué sur un pion du joueur dont c'est actuellement le tour
            if self.__board.peut_selectionner_pion(y_pawn_click, x_pawn_click): # si on est bien le joueur a qui c'est le tour
                if self.__board.get_joueur_actuel() == 1:
                    couleur = "aqua"
                    gif = "images/selected_blue.gif"
                else:
                    couleur = "orange"
                    gif = "images/selected_orange.gif"

                if self.__pion_deja_clique:
                    self.delete_visu_ovals_deplacement()
                    self.__pion_deja_clique = False
                    self.__board.set_pion_selectionne(None)
                    if self.__pawn_label_gif:
                        self.__pawn_label_gif.destroy()
                        self.__pawn_label_gif = None
                    return
                else:
                    self.__board.set_pion_selectionne((y_pawn_click, x_pawn_click))
                    self.__pion_deja_clique = True

                # créer un label pour animer le GIF du pion sélectionné :
                self.__pawn_label_gif = Label(self.__canvas, bd=0, bg="black")
                self.__pawn_label_gif.place(
                    x=x_pawn_click * self.__taille_case + self.__taille_case // 2,
                    y=y_pawn_click * self.__taille_case + self.__taille_case // 2,
                    anchor="center"
                )
                # voir les voisins et pour chaque dessiner à leurs coordonnées les mini-cercles de la bonne couleur
                for voisin_tuple in self.__board.get_coups_valides(y_pawn_click, x_pawn_click):
                    taille = self.__taille_case
                    marge = taille // 3
                    self.__ovals_deplacement.append(self.__canvas.create_oval(
                        voisin_tuple[1] * taille + marge,
                        voisin_tuple[0] * taille + marge,
                        voisin_tuple[1] * taille + taille - marge,
                        voisin_tuple[0] * taille + taille - marge,
                        fill=couleur
                    ))
                # animer le gif:
                self.play_gif_selection(gif, self.__pawn_label_gif)