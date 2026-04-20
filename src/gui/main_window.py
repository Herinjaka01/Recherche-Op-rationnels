"""
Fenêtre principale de l'application.
ireo ilaina :
  - ControlPanel (gauche)
  - GraphCanvas  (centre)
  - ResultsPanel (droite)
  - Barre de statut (bas)
Et gère la logique de l'animation step by step
"""

from __future__ import annotations
import tkinter as tk
from tkinter import messagebox
from typing import Optional

from src.models.graph import Graph
from src.algorithm.dijkstra import DijkstraAlgorithm, DijkstraResult, DijkstraStep
from src.gui.control_panel import ControlPanel
from src.gui.graph_canvas import GraphCanvas
from src.gui.results_panel import ResultsPanel
from src.utils.constants import (
    Colors, Fonts, Sizes, AppMessages, NodeState
)


class MainWindow(tk.Tk):
    """
    Fenêtre principale (Tink root).

    Architecture MVC légère :
    - Model  : self.graph (Graph)
    - View   : ControlPanel, GraphCanvas, ResultsPanel
    - Controller : méthodes _on_* + boucle d'animation
    """

    APP_TITLE = "Recherche Opérationnelle — Algorithme de Dijkstra"

    def __init__(self) -> None:
        super().__init__()

        self.title(self.APP_TITLE)
        self.configure(bg=Colors.BG_APP)
        self.minsize(Sizes.MIN_WINDOW_WIDTH, Sizes.MIN_WINDOW_HEIGHT)
        self.resizable(True, True)

        # ============ Modèle============
        self.graph = Graph.default_example()

        # ===== État d' animation ================
        self._result: Optional[DijkstraResult] = None
        self._step_index: int = 0
        self._playing: bool = False
        self._speed_ms: int = Sizes.SPEED_DEFAULT
        self._after_id: Optional[str] = None

        # ============ Construction UI ==================
        self._build_header()
        self._build_body()
        self._build_status_bar()

        # ============== Initialisation de la vue ========================
        self._refresh_node_lists()
        self.canvas.set_graph(self.graph)
        self._set_status(AppMessages.READY, Colors.TEXT_SECONDARY)

        # Centrage ny fenêtre
        self.after(0, self._center_window)

    # ===================== Header ================

    def _build_header(self) -> None:
        header = tk.Frame(self, bg=Colors.BG_PANEL, height=50)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)

        # Titre
        tk.Label(
            header,
            text="RECHERCHE OPÉRATIONNELLE : ",
            bg=Colors.BG_PANEL, fg=Colors.TEXT_PRIMARY,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
        ).pack(side=tk.LEFT, padx=(16, 0), pady=12)

        tk.Label(
            header,
            text="ALGORITHME DE DIJKSTRA  —  PROJET SCOLAIRE",
            bg=Colors.BG_PANEL, fg=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_HEADER),
        ).pack(side=tk.LEFT, pady=12)

        # Indicateur d'état ( a droite)
        self._status_indicator = tk.Label(
            header, text="● Prêt",
            bg=Colors.BG_PANEL, fg=Colors.TEXT_MUTED,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_SMALL),
        )
        self._status_indicator.pack(side=tk.RIGHT, padx=16)

        # Séparateur
        tk.Frame(self, height=1, bg=Colors.BORDER).pack(fill=tk.X)

    # ====================== Corps principal ===================

    def _build_body(self) -> None:
        body = tk.Frame(self, bg=Colors.BG_APP)
        body.pack(fill=tk.BOTH, expand=True)

        # ============= Panneau gauche =======================
        self.ctrl_panel = ControlPanel(
            body,
            on_add_node    = self._on_add_node,
            on_add_edge    = self._on_add_edge,
            on_clear       = self._on_clear_graph,
            on_run         = self._on_run,
            on_pause       = self._on_pause,
            on_step_fwd    = self._on_step_forward,
            on_step_bwd    = self._on_step_backward,
            on_reset       = self._on_reset,
            on_speed_change= self._on_speed_change,
        )
        self.ctrl_panel.pack(side=tk.LEFT, fill=tk.Y)

        # Séparateur vertical
        tk.Frame(body, width=1, bg=Colors.BORDER).pack(side=tk.LEFT, fill=tk.Y)

        # ========== smpovosny ==================
        center = tk.Frame(body, bg=Colors.BG_APP)
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        canvas_header = tk.Frame(center, bg=Colors.BG_APP)
        canvas_header.pack(fill=tk.X, padx=16, pady=(10, 4))

        tk.Label(
            canvas_header,
            text="Visualisation du Graphe",
            bg=Colors.BG_APP, fg=Colors.TEXT_PRIMARY,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_HEADER, Fonts.WEIGHT_BOLD),
        ).pack(side=tk.LEFT)

        self._algo_status_lbl = tk.Label(
            canvas_header,
            text="",
            bg=Colors.BG_APP, fg=Colors.TEXT_MUTED,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_SMALL),
        )
        self._algo_status_lbl.pack(side=tk.RIGHT)

        self.canvas = GraphCanvas(
            center, self.graph,
            bg=Colors.BG_CANVAS,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Indicateur bas du canvas
        self._canvas_status = tk.Label(
            center, text="",
            bg=Colors.BG_APP, fg=Colors.TEXT_MUTED,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_SMALL),
        )
        self._canvas_status.pack(pady=(0, 6))

        # Séparateur vertical
        tk.Frame(body, width=1, bg=Colors.BORDER).pack(side=tk.LEFT, fill=tk.Y)

        # ============== Panneau a droit ============================
        self.results = ResultsPanel(body)
        self.results.pack(side=tk.LEFT, fill=tk.Y)

    # =============== Barre de statut ============================

    def _build_status_bar(self) -> None:
        bar = tk.Frame(self, bg=Colors.BG_PANEL, height=26)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)

        tk.Frame(self, height=1, bg=Colors.BORDER).pack(fill=tk.X, side=tk.BOTTOM)

        self._status_bar_lbl = tk.Label(
            bar, text=AppMessages.READY,
            bg=Colors.BG_PANEL, fg=Colors.TEXT_MUTED,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_TINY),
            anchor="w",
        )
        self._status_bar_lbl.pack(side=tk.LEFT, padx=10)

        # Infos graphe
        self._graph_info_lbl = tk.Label(
            bar, text="",
            bg=Colors.BG_PANEL, fg=Colors.TEXT_MUTED,
            font=(Fonts.FAMILY_MAIN, Fonts.SIZE_TINY),
            anchor="e",
        )
        self._graph_info_lbl.pack(side=tk.RIGHT, padx=10)
        self._update_graph_info()

    # =============== Callbacks des boutons =========================

    def _on_add_node(self, name: str) -> None:
        if self.graph.has_node(name):
            messagebox.showwarning(
                "Doublon",
                AppMessages.DUPLICATE_NODE.format(name=name),
            )
            return
        # Position au centre
        w = self.canvas.winfo_width()  or 500
        h = self.canvas.winfo_height() or 400
        import random
        x = random.randint(80, max(90, w - 80))
        y = random.randint(80, max(90, h - 80))
        self.graph.add_node(name, x, y)
        self._refresh_node_lists()
        self.canvas.redraw()
        self._set_status(AppMessages.NODE_ADDED.format(name=name))
        self._update_graph_info()

    def _on_add_edge(self, src: str, dst: str, weight: int) -> None:
        if not self.graph.has_node(src):
            messagebox.showwarning("Erreur", AppMessages.NODE_NOT_FOUND.format(name=src))
            return
        if not self.graph.has_node(dst):
            messagebox.showwarning("Erreur", AppMessages.NODE_NOT_FOUND.format(name=dst))
            return
        self.graph.add_edge(src, dst, weight)
        self.canvas.redraw()
        self._set_status(AppMessages.EDGE_ADDED.format(u=src, v=dst, w=weight))
        self._update_graph_info()

    def _on_clear_graph(self) -> None:
        self._stop_animation()
        self.graph.clear()
        self._result = None
        self._step_index = 0
        self._refresh_node_lists()
        self.canvas.set_graph(self.graph)
        self.results.clear_table()
        self.results.clear_log()
        self._set_status(AppMessages.GRAPH_CLEARED)
        self._update_graph_info()
        self._update_algo_status("")

    def _on_run(self) -> None:
        """Lance (/ relance) l'animation depuis le début."""
        source = self.ctrl_panel.get_source()
        target = self.ctrl_panel.get_target() or None

        if not source:
            messagebox.showwarning("Source manquante", AppMessages.NO_SOURCE)
            return
        if not self.graph.has_node(source):
            messagebox.showwarning("Erreur", AppMessages.NODE_NOT_FOUND.format(name=source))
            return

        # Préparer le graphe
        self._stop_animation()
        self.graph.reset_algorithm_state()
        self.graph.nodes[source].set_source()
        if target:
            self.graph.set_target_state(target)

        # Exécuter l'algorithme
        algo = DijkstraAlgorithm(self.graph)
        try:
            self._result = algo.run(source, target)
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))
            return

        self._step_index = 0
        self.results.clear_log()
        self.results.clear_table()
        self._playing = True
        self._set_status(AppMessages.ALGO_RUNNING, Colors.ACCENT_BLUE)
        self._update_algo_status("Algorithme en cours…")
        self._animate()

    def _on_pause(self) -> None:
        if self._playing:
            self._stop_animation()
            self._set_status(AppMessages.ALGO_PAUSED, Colors.WARNING)
            self._update_algo_status("En pause")
        else:
            if self._result and self._step_index < len(self._result.steps):
                self._playing = True
                self._set_status(AppMessages.ALGO_RUNNING, Colors.ACCENT_BLUE)
                self._update_algo_status("Algorithme en cours…")
                self._animate()

    def _on_step_forward(self) -> None:
        if not self._result:
            return
        self._stop_animation()
        if self._step_index < len(self._result.steps):
            self._apply_step(self._result.steps[self._step_index])
            self._step_index += 1

    def _on_step_backward(self) -> None:
        if not self._result:
            return
        self._stop_animation()
        if self._step_index > 1:
            self._step_index -= 2
            self._apply_step(self._result.steps[self._step_index])
            self._step_index += 1

    def _on_reset(self) -> None:
        self._stop_animation()
        if self._result:
            self._step_index = 0
            self.graph.reset_algorithm_state()
            self.canvas.reset_view()
            self.results.clear_table()
            self.results.clear_log()
            self._update_algo_status("")
            self._set_status(AppMessages.READY)

    def _on_speed_change(self, value: int) -> None:
        self._speed_ms = value

    # ================ Animation ========================

    def _animate(self) -> None:
        if not self._playing or not self._result:
            return

        if self._step_index >= len(self._result.steps):
            self._finish_animation()
            return

        step = self._result.steps[self._step_index]
        self._apply_step(step)
        self._step_index += 1

        if step.is_final:
            self._finish_animation()
        else:
            self._after_id = self.after(self._speed_ms, self._animate)

    def _apply_step(self, step: DijkstraStep) -> None:
        self.canvas.apply_step(step)

        # Log
        tag = "info"
        if step.is_final:
            tag = "final"
        elif step.current_node and not step.relaxed_edge:
            tag = "current"
        elif step.relaxed_edge:
            tag = "relaxed"
        self.results.add_log(step.log_message, tag)

        # Tableau
        rows = DijkstraAlgorithm.format_distance_table(
            self._result  # type: ignore[arg-type]
        )
        # Surcharge avec les distances courantes du step
        rows_step = []
        for name, _, _ in rows:
            d = step.distances.get(name, float("inf"))
            p = step.predecessors.get(name) or "—"
            dist_str = "∞" if d == float("inf") else str(int(d))
            rows_step.append((name, dist_str, p))

        self.results.update_table(rows_step)

    def _finish_animation(self) -> None:
        self._playing = False
        if self._result:
            # Afficher le chemin final
            path = self._result.path_to_target
            self.canvas.highlight_path(path)

            # Tableau final
            from src.algorithm.dijkstra import DijkstraAlgorithm
            rows = DijkstraAlgorithm.format_distance_table(self._result)
            self.results.update_table(rows, path_nodes=path)

            if path:
                path_str = " → ".join(path)
                self.results.add_log(
                    f"Chemin optimal : {path_str}  "
                    f"(coût = {int(self._result.distances[self._result.target])})",
                    "path",
                )

        self._set_status(AppMessages.ALGO_DONE, Colors.SUCCESS)
        self._update_algo_status("Algorithme Terminé")
        self._status_indicator.config(text="Algorithme Terminé", fg=Colors.SUCCESS)

    def _stop_animation(self) -> None:
        self._playing = False
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None

    # ======================= Utilitaires UI ===========================

    def _refresh_node_lists(self) -> None:
        names = self.graph.sorted_node_names()
        self.ctrl_panel.update_node_list(names)

    def _set_status(self, msg: str, color: str = Colors.TEXT_MUTED) -> None:
        self._status_bar_lbl.config(text=msg, fg=color)

    def _update_algo_status(self, text: str) -> None:
        self._algo_status_lbl.config(text=text)

    def _update_graph_info(self) -> None:
        info = (
            f"Noeuds : {self.graph.node_count}   "
            f"Arêtes : {self.graph.edge_count}"
        )
        self._graph_info_lbl.config(text=info)

    def _center_window(self) -> None:
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
