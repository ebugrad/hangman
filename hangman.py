import os
import pickle
import random
import sys
from string import ascii_uppercase
from tkinter import (
    Tk, PhotoImage, StringVar, messagebox, OptionMenu, Button, Label,
    Toplevel, Listbox, END, simpledialog
)
from tkinter.constants import DISABLED, NORMAL


# ==========================================
# 1. STORAGE MANAGER (File and Save Operations)
# ==========================================
class StorageManager:
    def __init__(self, words_file="wordlist.txt", save_dir="Save"):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.words_file_path = os.path.join(self.base_path, words_file)
        self.save_dir = os.path.join(self.base_path, save_dir)
        self.images_dir = os.path.join(self.base_path, "images")

    def load_words(self):
        """Reads the word list from the file."""
        if not os.path.exists(self.words_file_path):
            raise FileNotFoundError(f"Word file not found: {self.words_file_path}")

        with open(self.words_file_path, "r") as file:
            return [line.strip().upper() for line in file if line.strip()]

    def save_game_state(self, state, filename):
        """Saves the game state to a file."""
        os.makedirs(self.save_dir, exist_ok=True)
        file_path = os.path.join(self.save_dir, f"{filename}.pkl")
        with open(file_path, "wb") as f:
            pickle.dump(state, f)
        return file_path

    def load_game_state(self, filename):
        """Loads a saved game from a file."""
        file_path = os.path.join(self.save_dir, filename)
        with open(file_path, "rb") as f:
            return pickle.load(f), file_path

    def delete_save(self, file_path):
        """Deletes the save file (for Permadeath mechanics)."""
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as _:
                print(f"Error deleting save: {_}")

    def get_save_files(self):
        """Lists existing save files in the save directory."""
        if not os.path.exists(self.save_dir):
            return []
        return [f for f in os.listdir(self.save_dir) if f.endswith(".pkl")]

    def get_image_path(self, index):
        """Returns the full path for a hangman image based on index."""
        return os.path.join(self.images_dir, f"hang{index}.png")


# ==========================================
# 2. HANGMAN MODEL (Game Logic)
# ==========================================
class HangmanModel:
    def __init__(self, word):
        self.max_guesses = None
        self.current_save_path = None
        self.hint_given = None
        self.num_guesses = None
        self.guessed_letters = None
        self.display_word = None
        self.target_word = None
        self.difficulty = None
        self.words = word
        self.reset_game()

    def reset_game(self, difficulty="medium"):
        self.difficulty = difficulty
        self.target_word = self._choose_word(difficulty)
        self.display_word = ["_"] * len(self.target_word)
        self.guessed_letters = set()
        self.num_guesses = 0
        self.hint_given = False
        self.current_save_path = None
        self.max_guesses = 11

    def _choose_word(self, difficulty):
        if difficulty == "easy":
            candidates = [w for w in self.words if len(w) <= 4]
        elif difficulty == "medium":
            candidates = [w for w in self.words if 5 <= len(w) <= 7]
        elif difficulty == "hard":
            candidates = [w for w in self.words if len(w) > 7]
        else:
            candidates = self.words

        return random.choice(candidates) if candidates else random.choice(self.words)

    def guess_letter(self, letter):
        """
        Processes a letter guess.
        Returns True if the guess is correct, False otherwise.
        """
        if letter in self.guessed_letters or self.is_game_over():
            return False

        self.guessed_letters.add(letter)

        if letter in self.target_word:
            # Reveal letters
            for i, char in enumerate(self.target_word):
                if char == letter:
                    self.display_word[i] = letter
            return True
        else:
            # Incorrect guess
            self.num_guesses += 1
            return False

    def get_hint(self):
        """Reveals a random letter if available."""
        if self.hint_given:
            return None

        available_indices = [i for i, x in enumerate(self.display_word) if x == "_"]
        if available_indices:
            idx = random.choice(available_indices)
            letter = self.target_word[idx]
            self.guess_letter(letter)
            self.hint_given = True
            return letter
        return None

    def is_won(self):
        return "_" not in self.display_word

    def is_lost(self):
        return self.num_guesses >= self.max_guesses

    def is_game_over(self):
        return self.is_won() or self.is_lost()

    def get_state_dict(self):
        """Returns the game state as a dictionary for saving."""
        return {
            "num_guesses": self.num_guesses,
            "target_word": self.target_word,
            "display_word": self.display_word,
            "guessed_letters": self.guessed_letters,
            "selected_difficulty": self.difficulty,
            "hint_given": self.hint_given
        }

    def load_from_state(self, state, file_path):
        """Restores game state from the loaded dictionary."""
        self.num_guesses = state["num_guesses"]
        self.target_word = state["target_word"]
        self.display_word = state.get("display_word", list("_" * len(self.target_word)))
        self.guessed_letters = state.get("guessed_letters", set())
        self.difficulty = state["selected_difficulty"]
        self.hint_given = state.get("hint_given", False)
        self.current_save_path = file_path


# ==========================================
# 3. HANGMAN UI (User Interface)
# ==========================================
class HangmanUI:
    def __init__(self, model, storge):
        self.model = model
        self.storage = storge
        self.window = Tk()
        self.window.title("Hangman")
        self.window.resizable(False, False)

        self.photos = self._load_images()
        self._setup_gui()
        self.update_ui()

    def _load_images(self):
        photos = []
        for i in range(12):
            path = self.storage.get_image_path(i)
            if os.path.exists(path):
                photos.append(PhotoImage(file=path))
            else:
                # Fallback if the image is missing
                photos.append(PhotoImage(width=1, height=1))
        return photos

    def _setup_gui(self):
        # Image Label
        self.img_label = Label(self.window)
        self.img_label.grid(row=0, column=0, columnspan=4, padx=10, pady=40)

        # Word Label
        self.lbl_word_var = StringVar()
        Label(self.window, textvariable=self.lbl_word_var, font="Consolas 24 bold").grid(
            row=0, column=3, columnspan=6, padx=10
        )

        # Difficulty Menu
        self.selected_difficulty = StringVar(value="medium")
        OptionMenu(
            self.window, self.selected_difficulty, "easy", "medium", "hard",
            command=self.on_difficulty_change
        ).grid(row=3, column=8, sticky="NSWE")

        # Keyboard Buttons
        self.letter_buttons = {}
        n = 0
        for c in ascii_uppercase:
            btn = Button(
                self.window, text=c, font="Helvetica 24", width=5,
                command=lambda letter=c: self.on_guess(letter)
            )
            btn.grid(row=1 + n // 9, column=n % 9)
            self.letter_buttons[c] = btn
            n += 1

        # Control Buttons
        self._create_control_btn("New\nGame", lambda: self.start_new_game(self.selected_difficulty.get()), 4, 1)
        self.btn_save = self._create_control_btn("Save", self.on_save, 4, 3)
        self._create_control_btn("Load", self.on_load_dialog, 4, 5)
        self.btn_hint = self._create_control_btn("Hint", self.on_hint, 4, 7)

    def _create_control_btn(self, text, command, row, col):
        btn = Button(self.window, text=text, command=command, font="Helvetica 10 bold", width=5)
        btn.grid(row=row, column=col, sticky="NSWE")
        return btn

    def start_new_game(self, difficulty):
        self.model.reset_game(difficulty)
        self.selected_difficulty.set(difficulty)
        self.unlock_ui()
        self.update_ui()

    def on_difficulty_change(self, value):
        self.start_new_game(value)

    def on_guess(self, letter):
        self.model.guess_letter(letter)
        self.letter_buttons[letter].config(state=DISABLED)
        self.update_ui()
        self.check_game_over()

    def on_hint(self):
        hint = self.model.get_hint()
        if hint:
            messagebox.showinfo("Hint", f"Revealed: '{hint}'")
            self.letter_buttons[hint].config(state=DISABLED)
            self.update_ui()
            self.check_game_over()
        else:
            messagebox.showinfo("Hint", "Cannot give hint (already given or no slots).")

    def update_ui(self):
        # Update Word Display
        self.lbl_word_var.set(" ".join(self.model.display_word))

        # Update Image Display
        idx = min(self.model.num_guesses, len(self.photos) - 1)
        if self.photos:
            self.img_label.config(image=self.photos[idx])

    def check_game_over(self):
        if self.model.is_won():
            messagebox.showinfo("Hangman", "You won! 🎉")
            self.storage.delete_save(self.model.current_save_path)
            self.start_new_game(self.model.difficulty)

        elif self.model.is_lost():
            messagebox.showwarning("Hangman", f"Game Over! Word was: {self.model.target_word}")
            self.storage.delete_save(self.model.current_save_path)
            self.lock_ui()

    def lock_ui(self):
        for btn in self.letter_buttons.values():
            btn.config(state=DISABLED)
        self.btn_save.config(state=DISABLED)

    def unlock_ui(self):
        for btn in self.letter_buttons.values():
            btn.config(state=NORMAL)
        self.btn_save.config(state=NORMAL)

    # === SAVE / LOAD HANDLERS ===

    def on_save(self):
        name = simpledialog.askstring("Save", "Enter save name:")
        if not name: return

        try:
            path = self.storage.save_game_state(self.model.get_state_dict(), name)
            self.model.current_save_path = path
            messagebox.showinfo("Success", "Game saved.")
        except Exception as _:
            messagebox.showerror("Error", str(_))

    def on_load_dialog(self):
        saves = self.storage.get_save_files()
        if not saves:
            messagebox.showinfo("Info", "No saves found.")
            return

        top = Toplevel(self.window)
        top.title("Load Game")

        lb = Listbox(top)
        lb.pack(side="left", fill="both", expand=True)
        for s in saves: lb.insert(END, s)

        def do_load():
            sel = lb.curselection()
            if sel:
                fname = lb.get(sel[0])
                try:
                    state, path = self.storage.load_game_state(fname)
                    self.model.load_from_state(state, path)

                    # UI Restore Logic
                    self.unlock_ui()
                    self.selected_difficulty.set(self.model.difficulty)
                    # Disable buttons for already guessed letters
                    for l in self.model.guessed_letters:
                        if l in self.letter_buttons:
                            self.letter_buttons[l].config(state=DISABLED)

                    self.update_ui()
                    top.destroy()
                    messagebox.showinfo("Loaded", "Game loaded!")
                except Exception as _:
                    messagebox.showerror("Error", f"Corrupt save: {_}")

        Button(top, text="Load", command=do_load).pack(fill="x")

    def run(self):
        self.window.mainloop()


# ==========================================
# MAIN ENTRY POINT
# ==========================================
if __name__ == "__main__":
    # 1. Initialize Storage
    storage = StorageManager("wordlist.txt")

    try:
        # 2. Load Data
        words = storage.load_words()
    except Exception as e:
        # Since Tkinter hasn't started yet, use standard sys.exit.
        # However, creating a hidden root to show a message box is cleaner:
        root = Tk()
        root.withdraw()
        messagebox.showerror("Critical Error", str(e))
        sys.exit(1)

    # 3. Initialize Model with Data
    game_model = HangmanModel(words)

    # 4. Initialize UI with Model and Storage
    app = HangmanUI(game_model, storage)

    # 5. Run Application
    app.run()