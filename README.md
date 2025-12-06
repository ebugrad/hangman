# 🐍 Hangman Game

A modern, object-oriented Hangman game built with Python and Tkinter. This project demonstrates a clean separation of concerns using a modular architecture (Model-View-Controller inspired).

## 🌟 Features

* **Modular Design:** Logic, Storage, and UI are separated for better maintainability.
* **GUI:** Built with `tkinter`, featuring a clean interface and visual progression.
* **Save/Load System:** Uses `pickle` to save game states locally.
* **Difficulty Levels:** Easy (≤4 chars), Medium (5-7 chars), Hard (>7 chars).
* **Permadeath Mechanic:** Save files are deleted upon winning or losing to prevent reloading for a better score.
* **Hint System:** Reveals a random letter if you get stuck.

## 📂 Project Structure

```text
hangman/
├── images/          # Assets for the hangman drawings (hang0.png - hang11.png)
├── hangman.py          # Main entry point and class definitions
├── wordlist.txt     # Database of words (one per line)
└── Save/            # Directory for local save files (auto-generated)
```

## 🚀 How to Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ebugrad/hangman.git
   cd hangman
   ```

2. **Ensure you have the assets:**
   * Make sure `wordlist.txt` is in the root directory.
   * Ensure the `images/` folder contains `hang0.png` through `hang11.png`.

3. **Run the game:**
   ```bash
   python hangman.py
   ```

## 🛠 Requirements

* Python 3.x
* `tkinter` (Standard Python library, usually pre-installed)

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## 📜 License

This project is open source and available under the [MIT License](LICENSE).