import sys
import tkinter as tk
from tkinter import messagebox


def main() -> None:
    """Lance l'application."""
    # ── Vérification de la version Python
    if sys.version_info < (3, 10):
        print(
            "Python 3.10+ requis. "
            f"Version détectée : {sys.version_info.major}.{sys.version_info.minor}"
        )
        sys.exit(1)

    try:
        from src.gui.main_window import MainWindow

        app = MainWindow()
        try:
            app.iconbitmap("assets/icon.ico")
        except Exception:
            pass

        app.mainloop()

    except ImportError as e:
        tk.Tk().withdraw()
        messagebox.showerror(
            "Erreur d'importation",
            f"Un module est manquant :\n{e}\n\n"
            "Installez les dépendances avec :\n"
            "  pip install -r requirements.txt",
        )
        sys.exit(1)

    except Exception as e:
        tk.Tk().withdraw()
        messagebox.showerror("Erreur inattendue", str(e))
        raise


if __name__ == "__main__":
    main()
