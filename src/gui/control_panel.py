"""
Panneau ho an contrôle gauche :
  - Gestion du graphe (ajout noud / arête / effacement)
  - Configuration source & cible
  - Contrôles d'exécution (lancer, pause, step, reset, vitess)
"""

from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional

from src.utils.constants import Colors, Fonts, Sizes, AppMessages


class ControlPanel(tk.Frame):
    """
    Panneau gauche de l'interface:
    - La gestion du graphe (nud / arête)
    - Les paramètres source / cible
    - Les boutons de contrôle de l'algorithme
    """

    def __init__(
        self,
        parent: tk.Widget,
        on_add_node: Callable[[str], None],
        on_add_edge: Callable[[str, str, int], None],
        on_clear: Callable[[], None],
        on_run: Callable[[], None],
        on_pause: Callable[[], None],
        on_step_fwd: Callable[[], None],
        on_step_bwd: Callable[[], None],
        on_reset: Callable[[], None],
        on_speed_change: Callable[[int], None],
        **kwargs,
    ) -> None:
        super().__init__(
            parent,
            bg=Colors.BG_PANEL,
            width=Sizes.CONTROL_PANEL_WIDTH,
            **kwargs,
        )
        self.pack_propagate(False)

        # Callbacks
        self._on_add_node     = on_add_node
        self._on_add_edge     = on_add_edge
        self._on_clear        = on_clear
        self._on_run          = on_run
        self._on_pause        = on_pause
        self._on_step_fwd     = on_step_fwd
        self._on_step_bwd     = on_step_bwd
        self._on_reset        = on_reset
        self._on_speed_change = on_speed_change

        # Variables tkinter
        self._node_name_var  = tk.StringVar()
        self._edge_src_var   = tk.StringVar()
        self._edge_dst_var   = tk.StringVar()
        self._edge_weight_var = tk.StringVar(value="1")
        self._source_var     = tk.StringVar()
        self._target_var     = tk.StringVar()
        self._speed_var      = tk.IntVar(value=Sizes.SPEED_DEFAULT)
        self._mode_var       = tk.StringVar(value="node")  # "node" | "edge"

        # Références amin ilay exemple
        self.source_combo: Optional[ttk.Combobox] = None
        self.target_combo: Optional[ttk.Combobox] = None
        self.src_combo: Optional[ttk.Combobox] = None
        self.dst_combo: Optional[ttk.Combobox] = None

        self._build_ui()

    #================  UI  ============================================================

    def _build_ui(self) -> None:
        self._section_title("Panneau de Contrôle")
        self._separator()
        self._build_graph_management()
        self._separator()
        self._build_configuration()
        self._separator()
        self._build_execution()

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
        ).pack(fill=tk.X, padx=14, pady=(8, 2))

    def _separator(self) -> None:
        tk.Frame(self, height=1, bg=Colors.BORDER).pack(fill=tk.X, padx=8, pady=4)

    def _label(self, text: str) -> None:
        tk.Label(
            self, text=text,
            bg=Colors.BG_PANEL, fg=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_SMALL),
            anchor="w",
        ).pack(fill=tk.X, padx=14, pady=(4, 0))

    def _entry(self, textvariable: tk.StringVar, placeholder: str = "") -> tk.Entry:
        e = tk.Entry(
            self, textvariable=textvariable,
            bg=Colors.BG_INPUT, fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_BODY),
        )
        e.pack(fill=tk.X, padx=14, pady=2, ipady=5)
        return e

    def _button(
        self, text: str, command: Callable,
        bg: str = Colors.BTN_SECONDARY,
        fg: str = Colors.TEXT_PRIMARY,
        full_width: bool = True,
    ) -> tk.Button:
        btn = tk.Button(
            self, text=text, command=command,
            bg=bg, fg=fg,
            activebackground=Colors.BTN_SECONDARY_HOVER,
            activeforeground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT, cursor="hand2",
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_BODY),
            pady=6,
        )
        if full_width:
            btn.pack(fill=tk.X, padx=14, pady=3)
        else:
            btn.pack(padx=6, pady=3)

        # Hover effect
        btn.bind("<Enter>", lambda e: btn.config(bg=Colors.BTN_SECONDARY_HOVER))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    def _combobox(self, textvariable: tk.StringVar) -> ttk.Combobox:
        style = ttk.Style()
        style.configure(
            "Dark.TCombobox",
            fieldbackground=Colors.BG_INPUT,
            background=Colors.BG_INPUT,
            foreground=Colors.TEXT_PRIMARY,
            selectbackground=Colors.ACCENT_BLUE,
        )
        cb = ttk.Combobox(
            self, textvariable=textvariable,
            style="Dark.TCombobox",
            state="readonly",
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_SMALL),
        )
        cb.pack(fill=tk.X, padx=14, pady=3, ipady=3)
        return cb

    # ── Section gestion ny graph

    def _build_graph_management(self) -> None:
        self._sub_title("Gestion du Graphe")

        # Mode : Ajouter Noeud
        self._label("Nom du Noeud")
        self._entry(self._node_name_var, "Ex : A")
        self._button("Ajouter Noeud", self._add_node_clicked,
            bg=Colors.SUCCESS,
            )

        # Mode : Ajouter Arête
        self._label("Source de l'Arête")
        self.src_combo = self._combobox(self._edge_src_var)
        self._label("Destination de l'Arête")
        self.dst_combo = self._combobox(self._edge_dst_var)
        self._label("Poids de l'Arête")
        self._entry(self._edge_weight_var)
        self._button(
            "Ajouter Arête", self._add_edge_clicked,
            bg=Colors.WARNING,
        )

        # Effacer
        self._button(
            "Effacer le Graphe", self._clear_clicked,
            bg=Colors.DANGER,
        )

    # ==========Section du configuration====================

    def _build_configuration(self) -> None:
        self._sub_title("Configuration")
        self._label("Noeud Source")
        self.source_combo = self._combobox(self._source_var)
        self._label("Noeud Cible (Optionnel)")
        self.target_combo = self._combobox(self._target_var)

    # ======= Section refa exécution =========================
    def _build_execution(self) -> None:
        self._sub_title("Exécution")

        # Bouton principal
        self._button(
            "▶  Lancer Dijkstra", self._on_run,
            bg=Colors.BTN_PRIMARY,
        )

        # replay
        ctrl_frame = tk.Frame(self, bg=Colors.BG_PANEL)
        ctrl_frame.pack(fill=tk.X, padx=14, pady=4)

        controls = [
            ("⏮", self._on_reset),
            ("⏪", self._on_step_bwd),
            ("⏸", self._on_pause),
            ("⏩", self._on_step_fwd),
            ("⏭", self._on_run),
        ]
        for icon, cmd in controls:
            btn = tk.Button(
                ctrl_frame, text=icon, command=cmd,
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY,
                activebackground=Colors.BTN_SECONDARY_HOVER,
                activeforeground=Colors.TEXT_PRIMARY,
                relief=tk.FLAT, cursor="hand2",
                font=(Fonts.FAMILY_MAIN, 11),
                width=3, padx=2,
            )
            btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=Colors.BTN_SECONDARY_HOVER))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=Colors.BG_CARD))

        # vitesse
        self._label("Vitesse d'animation")
        speed_frame = tk.Frame(self, bg=Colors.BG_PANEL)
        speed_frame.pack(fill=tk.X, padx=14, pady=(2, 8))

        tk.Label(
            speed_frame, text="Lent",
            bg=Colors.BG_PANEL, fg=Colors.TEXT_MUTED,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_TINY),
        ).pack(side=tk.LEFT)

        speed_slider = tk.Scale(
            speed_frame,
            from_=Sizes.SPEED_MAX, to=Sizes.SPEED_MIN,
            orient=tk.HORIZONTAL,
            variable=self._speed_var,
            command=lambda v: self._on_speed_change(int(v)),
            bg=Colors.BG_PANEL, fg=Colors.TEXT_SECONDARY,
            activebackground=Colors.ACCENT_BLUE,
            highlightthickness=0, troughcolor=Colors.BG_INPUT,
            sliderrelief=tk.FLAT, showvalue=False,
        )
        speed_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        tk.Label(
            speed_frame, text="Rapide",
            bg=Colors.BG_PANEL, fg=Colors.TEXT_MUTED,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_TINY),
        ).pack(side=tk.LEFT)

    # ================ Callbacks internes ===============

    def _add_node_clicked(self) -> None:
        name = self._node_name_var.get().strip().upper()
        if not name:
            messagebox.showwarning("Attention", "Entrez un nom de Noeud valide.")
            return
        self._on_add_node(name)
        self._node_name_var.set("")

    def _add_edge_clicked(self) -> None:
        src = self._edge_src_var.get().strip()
        dst = self._edge_dst_var.get().strip()
        try:
            w = int(self._edge_weight_var.get().strip())
            if w <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Poids invalide", AppMessages.INVALID_WEIGHT)
            return
        if not src or not dst:
            messagebox.showwarning("Attention", "Sélectionnez source et destination.")
            return
        self._on_add_edge(src, dst, w)

    def _clear_clicked(self) -> None:
        if messagebox.askyesno("Confirmation", "Effacer tout le graphe ?"):
            self._on_clear()

    # ====== Mise à jour comme liste des noeud ====================

    def update_node_list(self, node_names: list[str]) -> None:
        """Met à jour toutes les combobox avec la liste de Noeuds."""
        options = node_names
        for cb in (self.src_combo, self.dst_combo, self.source_combo, self.target_combo):
            if cb:
                cb["values"] = options

    def get_source(self) -> str:
        return self._source_var.get().strip()

    def get_target(self) -> str:
        return self._target_var.get().strip()

    def get_speed(self) -> int:
        return self._speed_var.get()
