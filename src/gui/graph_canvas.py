"""
Widget de visualisation du graphe orienté pondéré.
Dessine les Noeuds, les arêtes fléchées et les poids
"""

from __future__ import annotations
import math
import tkinter as tk
from typing import Optional, Tuple

from src.models.graph import Graph
from src.algorithm.dijkstra import DijkstraStep
from src.utils.constants import Colors, Sizes, NodeState


class GraphCanvas(tk.Canvas):
    """
  pour la visualisation du graphe.

    Responsabilités

    - Dessiner les arêtes fléchées avec leur poids.
    - Dessiner les Noeuds avec couleur selon leur état.
    - Mettre en surbrillance le chemin final.
    - Supporter le drag & drop des Noeuds.
    """

    def __init__(self, parent: tk.Widget, graph: Graph, **kwargs) -> None:
        kwargs.setdefault("bg", Colors.BG_CANVAS)
        super().__init__(
            parent,
            highlightthickness=0,
            **kwargs,
        )
        self.graph = graph
        self._drag_node: Optional[str] = None
        self._drag_offset: Tuple[float, float] = (0.0, 0.0)
        self._current_step: Optional[DijkstraStep] = None
        self._path_nodes: list[str] = []

        self.bind("<ButtonPress-1>",   self._on_press)
        self.bind("<B1-Motion>",       self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    # =============== API publique =================

    def set_graph(self, graph: Graph) -> None:
        self.graph = graph
        self._current_step = None
        self._path_nodes = []
        self.redraw()

    def apply_step(self, step: DijkstraStep) -> None:
        """Applique un step Dijkstra et redessine."""
        self._current_step = step
        self.redraw()

    def highlight_path(self, path: list[str]) -> None:
        self._path_nodes = path
        self.redraw()

    def reset_view(self) -> None:
        self._current_step = None
        self._path_nodes = []
        self.redraw()

    def redraw(self) -> None:
        """Efface et redessine l'intégralité du graphe."""
        self.delete("all")
        self._draw_edges()
        self._draw_nodes()

    # ================ Dessin ny arêtes ===========================

    def _draw_edges(self) -> None:
        step = self._current_step

        for src_name, dst_name, weight in self.graph.edges:
            src = self.graph.nodes.get(src_name)
            dst = self.graph.nodes.get(dst_name)
            if not src or not dst:
                continue

            # Couleur ny arrete
            color = Colors.EDGE_DEFAULT
            width = Sizes.EDGE_WIDTH

            if self._path_nodes:
                # Arête sur le chemin final ?
                for i in range(len(self._path_nodes) - 1):
                    if (self._path_nodes[i] == src_name
                            and self._path_nodes[i + 1] == dst_name):
                        color = Colors.EDGE_PATH
                        width = Sizes.EDGE_WIDTH_PATH
                        break
            elif step and step.relaxed_edge == (src_name, dst_name):
                color = Colors.EDGE_RELAXED
                width = Sizes.EDGE_WIDTH_PATH

            self._draw_arrow(src.x, src.y, dst.x, dst.y, color, width, str(weight))

    def _draw_arrow(
        self,
        x1: float, y1: float,
        x2: float, y2: float,
        color: str, width: int,
        label: str,
    ) -> None:
        """Dessine une flèche de (xin,yin) vers (xfi,yfi) avec un label de poids."""
        r = Sizes.NODE_RADIUS
        angle = math.atan2(y2 - y1, x2 - x1)

        # Points de départ/arrivée sur le bord des cercles
        sx = x1 + r * math.cos(angle)
        sy = y1 + r * math.sin(angle)
        ex = x2 - r * math.cos(angle)
        ey = y2 - r * math.sin(angle)

        # Gestion des boucles (self-arête)
        if x1 == x2 and y1 == y2:
            return

        self.create_line(
            sx, sy, ex, ey,
            fill=color, width=width,
            arrow=tk.LAST,
            arrowshape=(Sizes.ARROW_SIZE, Sizes.ARROW_SIZE, 5),
            smooth=True,
        )

        # Label du poids (au milieu de l'arête)
        mx = (sx + ex) / 2
        my = (sy + ey) / 2
        # Décalage perpendiculaire
        perp_x = -math.sin(angle) * 12
        perp_y =  math.cos(angle) * 12
        self.create_text(
            mx + perp_x, my + perp_y,
            text=label,
            fill=Colors.TEXT_PRIMARY,
            font=(Colors.BG_APP, 9, "bold"),
        )

    # ================= Dessin des noeud ================

    def _draw_nodes(self) -> None:
        step = self._current_step

        for name, node in self.graph.nodes.items():
            # Déterminer la couleur selon priorité des états
            if self._path_nodes and name in self._path_nodes:
                fill = Colors.NODE_PATH
            elif step and step.current_node == name:
                fill = Colors.NODE_CURRENT
            elif step and name in step.visited:
                fill = Colors.NODE_VISITED
            elif node.state == NodeState.SOURCE:
                fill = Colors.NODE_SOURCE
            elif node.state == NodeState.TARGET:
                fill = Colors.NODE_TARGET
            else:
                fill = Colors.NODE_DEFAULT

            # Distance à afficher sous le noeud
            if step:
                d = step.distances.get(name, float("inf"))
                dist_str = "∞" if d == float("inf") else str(int(d))
            else:
                dist_str = node.dist_label

            self._draw_node_circle(
                node.x, node.y, name, dist_str, fill
            )

    def _draw_node_circle(
        self,
        x: float, y: float,
        name: str, dist_label: str,
        fill: str,
    ) -> None:
        r = Sizes.NODE_RADIUS

        # Ombre
        self.create_oval(
            x - r + 3, y - r + 3,
            x + r + 3, y + r + 3,
            fill="#111122", outline="", tags=("shadow",)
        )

        # Cercle principal
        self.create_oval(
            x - r, y - r, x + r, y + r,
            fill=fill,
            outline=Colors.NODE_BORDER,
            width=2,
        )

        # Nom du noeud (centre)
        self.create_text(
            x, y,
            text=name,
            fill=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 13, "bold"),
        )

        # Distance (sous le noud)
        self.create_text(
            x, y + r + 14,
            text=f"{name}: {dist_label}",
            fill=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 8),
        )

    # ============ Drag & Drop ============================

    def _find_node_at(self, x: float, y: float) -> Optional[str]:
        """Retourne le nom du Noeud cliqué ou None."""
        r = Sizes.NODE_RADIUS
        for name, node in self.graph.nodes.items():
            if math.hypot(x - node.x, y - node.y) <= r:
                return name
        return None

    def _on_press(self, event: tk.Event) -> None:
        name = self._find_node_at(event.x, event.y)
        if name:
            self._drag_node = name
            node = self.graph.nodes[name]
            self._drag_offset = (event.x - node.x, event.y - node.y)

    def _on_drag(self, event: tk.Event) -> None:
        if self._drag_node:
            node = self.graph.nodes[self._drag_node]
            node.x = event.x - self._drag_offset[0]
            node.y = event.y - self._drag_offset[1]
            self.redraw()

    def _on_release(self, _event: tk.Event) -> None:
        self._drag_node = None
