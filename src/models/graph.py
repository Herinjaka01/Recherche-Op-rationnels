"""
Gère Noeuds, arêtes sy fournit les opérations
nécessaires à l'algorithme de Dijkstra.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Tuple
from src.models.node import Node
from src.utils.constants import NodeState


# Type alias : liste d'adjacence  {nom_Noeud: [(voisin, poids), ...]}
AdjList = Dict[str, List[Tuple[str, int]]]


class Graph:
    """
    Attributes
    ----------
    nodes : dict[str, Node]
        Dictionnaire nom → Node.
    edges : list[tuple[str, str, int]]
        Liste de (source, destination, poids).
    """

    def __init__(self) -> None:
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Tuple[str, str, int]] = []

    # Noeud

    def add_node(self, name: str, x: float = 0.0, y: float = 0.0) -> Node:
        """Ajoute un Noeud si inexistant. Retourne le Noeud créé."""
        if name not in self.nodes:
            self.nodes[name] = Node(name=name, x=x, y=y)
        return self.nodes[name]

    def remove_node(self, name: str) -> None:
        """Supprime un Noeud et toutes ses arêtes associées."""
        if name in self.nodes:
            del self.nodes[name]
            self.edges = [
                e for e in self.edges if e[0] != name and e[1] != name
            ]

    def has_node(self, name: str) -> bool:
        return name in self.nodes

    def get_node(self, name: str) -> Optional[Node]:
        return self.nodes.get(name)

    # arêtes 

    def add_edge(self, src: str, dst: str, weight: int) -> bool:
        """
        Ajoute une arête orientée src → dst avec le poids donné.
        Retourne False si l'arête existe déjà ou si les Noeuds sont absents.
        """
        if src not in self.nodes or dst not in self.nodes:
            return False
        # Empêche les doublons exacts
        if any(e[0] == src and e[1] == dst for e in self.edges):
            # Met à jour le poids existant
            self.edges = [
                (u, v, weight) if (u == src and v == dst) else (u, v, w)
                for u, v, w in self.edges
            ]
            return True
        self.edges.append((src, dst, weight))
        return True

    def remove_edge(self, src: str, dst: str) -> None:
        self.edges = [e for e in self.edges if not (e[0] == src and e[1] == dst)]

    def has_edge(self, src: str, dst: str) -> bool:
        return any(e[0] == src and e[1] == dst for e in self.edges)

    # miAccès voisins

    def neighbors(self, src: str) -> List[Tuple[str, int]]:
        """Retourne la liste (voisin, poids) pour le Noeud src."""
        return [(dst, w) for (u, dst, w) in self.edges if u == src]

    def adjacency_list(self) -> AdjList:
        result: AdjList = {name: [] for name in self.nodes}
        for src, dst, w in self.edges:
            result[src].append((dst, w))
        return result

    #Réinitialisation algorithmiqu

    def reset_algorithm_state(self) -> None:
        """Remet tous les noud à leur état initial (avant Dijkstra)."""
        for node in self.nodes.values():
            node.reset()

    def set_source(self, name: str) -> None:
        self.reset_algorithm_state()
        if name in self.nodes:
            self.nodes[name].set_source()

    def set_target_state(self, name: str) -> None:
        if name in self.nodes:
            self.nodes[name].mark_target()

    #Graphe par défaut

    @classmethod
    def default_example(cls) -> "Graph":
        """
        mi-Crée graphe (exemple):
        noeud : S, A, B, C, E, T
        Arêtes orientées avec leurs poids.
        """
        g = cls()

        # Positions relatives sur un canvas 700×450
        positions = {
            "S": (100, 230),
            "A": (300, 120),
            "B": (300, 340),
            "C": (500, 120),
            "E": (500, 340),
            "T": (650, 230),
        }
        for name, (x, y) in positions.items():
            g.add_node(name, x, y)

        # Arêtes (src, dist, poids)
        edges = [
            ("S", "A", 4),
            ("S", "B", 2),
            ("A", "C", 8),
            ("A", "T", 10),
            ("B", "A", 10),
            ("B", "E", 3),
            ("C", "T", 9),
            ("E", "T", 6),
            ("E", "C", 7),
        ]
        for src, dst, w in edges:
            g.add_edge(src, dst, w)

        return g

    # Statistique

    @property
    def node_count(self) -> int:
        return len(self.nodes)

    @property
    def edge_count(self) -> int:
        return len(self.edges)

    def sorted_node_names(self) -> List[str]:
        return sorted(self.nodes.keys())

    def clear(self) -> None:
        self.nodes.clear()
        self.edges.clear()

    def __repr__(self) -> str:
        return (
            f"Graph({self.node_count} Noeuds, "
            f"{self.edge_count} arêtes)"
        )
