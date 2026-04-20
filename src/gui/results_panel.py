"""
Panneau droite :
  - Tableau des distances minimales (Noud / Distance / Prédécesseur)
  - Journal d'exécution (Logs) scrollable
  - Indicateur d'état de l'algorithme
"""

from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import List, Tuple

from src.utils.constants import Colors, Fonts, Sizes


class ResultsPanel(tk.Frame):
    """
    Panneau droit manoro :
    - ny tableau des distances calculées.
    - nu journal des étapes de l'algorithme.
    """

    def __init__(self, parent: tk.Widget, **kwargs) -> None:
        super().__init__(
            parent,
            bg=Colors.BG_PANEL,
            width=Sizes.RESULTS_PANEL_WIDTH,
            **kwargs,
        )
        self.pack_propagate(False)
        self._build_ui()

    # ==================== Construction -=======================

    def _build_ui(self) -> None:
        self._section_title("Résultats et Étapes")
        self._separator()
        self._build_distance_table()
        self._separator()
        self._build_log_panel()

    def _section_title(self, text: str) -> None:
        tk.Label(
            self, text=text,
            bg=Colors.BG_PANEL, fg=Colors.TEXT_PRIMARY,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_HEADER, Fonts.WEIGHT_BOLD),
            pady=10,
        ).pack(fill=tk.X, padx=10)

    def _sub_title(self, text: str) -> None:
        tk.Label(
            self, text=text,
            bg=Colors.BG_PANEL, fg=Colors.ACCENT_BLUE,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_BODY, Fonts.WEIGHT_BOLD),
            anchor="w",
        ).pack(fill=tk.X, padx=12, pady=(8, 2))

    def _separator(self) -> None:
        tk.Frame(self, height=1, bg=Colors.BORDER).pack(fill=tk.X, padx=8, pady=4)

    # ========================== Tableau des distances ===============================

    def _build_distance_table(self) -> None:
        self._sub_title("Tableau des Distances")

        # Style Treeview sombre
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Dark.Treeview",
            background=Colors.BG_CARD,
            foreground=Colors.TEXT_PRIMARY,
            fieldbackground=Colors.BG_CARD,
            rowheight=28,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_SMALL),
        )
        style.configure(
            "Dark.Treeview.Heading",
            background=Colors.BG_INPUT,
            foreground=Colors.ACCENT_BLUE,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_SMALL, Fonts.WEIGHT_BOLD),
            relief="flat",
        )
        style.map(
            "Dark.Treeview",
            background=[("selected", Colors.ACCENT_BLUE)],
            foreground=[("selected", Colors.TEXT_PRIMARY)],
        )

        columns = ("node", "dist", "pred")
        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            style="Dark.Treeview",
            height=7,
            selectmode="browse",
        )
        self.tree.heading("node", text="Noeud")
        self.tree.heading("dist", text="Dist. Minimale")
        self.tree.heading("pred", text="Noeud Précédent")

        self.tree.column("node", width=55,  anchor=tk.CENTER)
        self.tree.column("dist", width=100, anchor=tk.CENTER)
        self.tree.column("pred", width=105, anchor=tk.CENTER)

        # Scrollbar
        sb = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(fill=tk.X, padx=10, pady=2)
        sb.pack(side=tk.RIGHT, padx=(0, 10))

        # Alternance des lignes
        self.tree.tag_configure("odd",  background=Colors.BG_CARD)
        self.tree.tag_configure("even", background=Colors.BG_PANEL)
        self.tree.tag_configure("path", background="#1A3A2A", foreground=Colors.NODE_PATH)

    # =================== Journal d'exécution =================================

    def _build_log_panel(self) -> None:
        self._sub_title("Journal d'Exécution (Logs)")

        log_frame = tk.Frame(self, bg=Colors.BG_CARD, bd=0)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(2, 10))

        self.log_text = tk.Text(
            log_frame,
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY_MONO, Fonts.SIZE_SMALL),
            relief=tk.FLAT,
            state=tk.DISABLED,
            wrap=tk.WORD,
            cursor="arrow",
        )
        log_sb = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_sb.set)

        log_sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # Tags de couleur dans le log
        self.log_text.tag_configure("info",    foreground=Colors.TEXT_SECONDARY)
        self.log_text.tag_configure("current", foreground=Colors.NODE_CURRENT)
        self.log_text.tag_configure("relaxed", foreground=Colors.WARNING)
        self.log_text.tag_configure("final",   foreground=Colors.SUCCESS)
        self.log_text.tag_configure("path",    foreground=Colors.NODE_PATH)

    # ========== API publique ================================

    def update_table(
        self,
        rows: List[Tuple[str, str, str]],
        path_nodes: List[str] | None = None,
    ) -> None:
        """
        Parametere
        ----------
        rows : list of (node_name, distance_str, predecessor_str)
        path_nodes : Noeuds sur le chemin optimal (colorisation)
        """
        for item in self.tree.get_children():
            self.tree.delete(item)

        path_set = set(path_nodes) if path_nodes else set()

        for i, (name, dist, pred) in enumerate(rows):
            tag = "path" if name in path_set else ("even" if i % 2 == 0 else "odd")
            self.tree.insert("", tk.END, values=(name, dist, pred), tags=(tag,))

    def add_log(self, message: str, tag: str = "info") -> None:
        """Ajoute une ligne dans le journal."""
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n", tag)
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def clear_log(self) -> None:
        """Efface le journal."""
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def clear_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
