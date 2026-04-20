from dataclasses import dataclass, field
from src.utils.constants import NodeState


@dataclass
class Node:
    """
    Représente un Noeud ny graphe.

    ny attribut reetra
    ----------
    name : str
        Identifiant unique du Noeud (ex : "S", "A", "B"…).
    x : float
        Position horizontale sur le canvas (pixels).
    y : float
        Position verticale sur le canvas (pixels).
    state : str
        État courant pour la colorisation (voir NodeState).
    distance : float
        Distance minimale calculée pqr Dijkstra (inf par défaut).
    predecessor : str | None
        Nom du Noeud prédécesseur @ chemin optimal.
    """

    name: str
    x: float = 0.0
    y: float = 0.0
    state: str = field(default=NodeState.DEFAULT)
    distance: float = field(default=float("inf"))
    predecessor: str | None = field(default=None)

    def reset(self) -> None:
        """Remet le Noeud à son état initial (avant algorithmie)."""
        self.state       = NodeState.DEFAULT
        self.distance    = float("inf")
        self.predecessor = None

    def set_source(self) -> None:
        self.state    = NodeState.SOURCE
        self.distance = 0

    def mark_visited(self) -> None:
        self.state = NodeState.VISITED

    def mark_current(self) -> None:
        self.state = NodeState.CURRENT

    def mark_path(self) -> None:
        self.state = NodeState.PATH

    def mark_target(self) -> None:
        self.state = NodeState.TARGET

    @property
    def dist_label(self) -> str:
        """Retourne la distance sous forme lisible (rah infinie)."""
        return "∞" if self.distance == float("inf") else str(self.distance)

    def __repr__(self) -> str:
        return f"Node(name={self.name!r}, dist={self.dist_label}, pred={self.predecessor!r})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Node):
            return self.name == other.name
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self.name)
