"""
dijkstra.py
===========
Implémentation de l'algorithme de Dijkstra avec enregistrement
de chaque étape pour la visualisation animée.

Architecture :
  - DijkstraStep   : snapshot d'une étape (état Noeuds + arête explorée + log)
  - DijkstraAlgorithm : calcule tous les steps sur un Graph donné
"""

from __future__ import annotations
import heapq
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from src.models.graph import Graph


# ─────────────────────────────────────────────────────────────────────────────
# Snapshot d'une étape de l'algorithme
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class DijkstraStep:
    """
    Capture l'état complet du graphe à un instant T de l'algorithme.

    Attributes
    ----------
    step_number : int
        Numéro séquentiel de l'étape (commence à 0).
    current_node : str | None
        Noeud en cours de traitement.
    relaxed_edge : tuple[str, str] | None
        Arête (u, v) qui vient d'être relaxée, si applicable.
    distances : dict[str, float]
        Copie des distances minimales connues à cette étape.
    predecessors : dict[str, str | None]
        Copie des prédécesseurs à cette étape.
    visited : set[str]
        Ensemble des Noeuds définitivement visités.
    log_message : str
        Message lisible décrivant l'action effectuée.
    is_final : bool
        True si c'est la dernière étape (algorithme terminé).
    """

    step_number:   int
    current_node:  Optional[str]
    relaxed_edge:  Optional[Tuple[str, str]]
    distances:     Dict[str, float]
    predecessors:  Dict[str, Optional[str]]
    visited:       set
    log_message:   str
    is_final:      bool = False


# Résultat final de l'algorithme

@dataclass
class DijkstraResult:
    source:         str
    target:         Optional[str]
    distances:      Dict[str, float]
    predecessors:   Dict[str, Optional[str]]
    steps:          List[DijkstraStep] = field(default_factory=list)
    path_to_target: List[str]         = field(default_factory=list)


# Algorithme principal

class DijkstraAlgorithm:

    def __init__(self, graph: Graph) -> None:
        self.graph = graph

    # ================ API publique =================================

    def run(self, source: str, target: Optional[str] = None) -> DijkstraResult:
        if not self.graph.has_node(source):
            raise ValueError(f"Noeud source « {source} » introuvable dans le graphe.")
        if target and not self.graph.has_node(target):
            raise ValueError(f"Noeud cible « {target} » introuvable dans le graphe.")

        dist, pred, steps = self._dijkstra_with_steps(source, target)
        path = self._reconstruct_path(pred, source, target) if target else []

        return DijkstraResult(
            source=source,
            target=target,
            distances=dist,
            predecessors=pred,
            steps=steps,
            path_to_target=path,
        )

    # ========== Logique interne ==============================

    def _dijkstra_with_steps(
        self,
        source: str,
        target: Optional[str],
    ) -> Tuple[Dict[str, float], Dict[str, Optional[str]], List[DijkstraStep]]:
        nodes     = list(self.graph.nodes.keys())
        dist      = {n: float("inf") for n in nodes}
        pred: Dict[str, Optional[str]] = {n: None for n in nodes}
        visited: set[str] = set()
        steps:   List[DijkstraStep] = []
        step_n  = 0

        dist[source] = 0

        # File de priorité  (distance, Noeud)
        heap: List[Tuple[float, str]] = [(0, source)]

        # ====== Étape 0 : initialisation =========================
        steps.append(DijkstraStep(
            step_number  = step_n,
            current_node = None,
            relaxed_edge = None,
            distances    = dict(dist),
            predecessors = dict(pred),
            visited      = set(visited),
            log_message  = f"Initialisation. Source = {source}.",
        ))
        step_n += 1

        while heap:
            d_u, u = heapq.heappop(heap)

            if u in visited:
                continue

            visited.add(u)

            # ============ Étape : Noeud courant extrait ===============
            msg = (
                f"{u} visité. Distance {dist[u]}. "
                f"Préc. {pred[u] or '—'}."
            )
            steps.append(DijkstraStep(
                step_number  = step_n,
                current_node = u,
                relaxed_edge = None,
                distances    = dict(dist),
                predecessors = dict(pred),
                visited      = set(visited),
                log_message  = msg,
            ))
            step_n += 1

            # Arrêt anticipé si cible atteinte
            if target and u == target:
                break

            # =========== Relaxation des voisins ==================
            for v, w in self.graph.neighbors(u):
                if v in visited:
                    continue

                new_dist = dist[u] + w

                if new_dist < dist[v]:
                    dist[v] = new_dist
                    pred[v] = u
                    heapq.heappush(heap, (new_dist, v))

                    relaxed_msg = (
                        f"{v} relaxé via {u}. "
                        f"Nouvelle distance : {new_dist}."
                    )
                else:
                    relaxed_msg = (
                        f"{v} exploré via {u}. "
                        f"Distance {new_dist} ≥ {dist[v]} (non améliorée)."
                    )

                steps.append(DijkstraStep(
                    step_number  = step_n,
                    current_node = u,
                    relaxed_edge = (u, v),
                    distances    = dict(dist),
                    predecessors = dict(pred),
                    visited      = set(visited),
                    log_message  = relaxed_msg,
                ))
                step_n += 1

        # ============ Étape finale =======================
        if target:
            path = self._reconstruct_path(pred, source, target)
            path_str = " → ".join(path) if path else "Aucun chemin"
            final_msg = f"Algorithme terminé. Chemin {path_str}."
        else:
            final_msg = "Algorithme terminé. Toutes les distances calculées."

        steps.append(DijkstraStep(
            step_number  = step_n,
            current_node = None,
            relaxed_edge = None,
            distances    = dict(dist),
            predecessors = dict(pred),
            visited      = set(visited),
            log_message  = final_msg,
            is_final     = True,
        ))

        return dist, pred, steps

    # -========== Reconstruction du chemin ==========================

    @staticmethod
    def _reconstruct_path(
        pred: Dict[str, Optional[str]],
        source: str,
        target: str,
    ) -> List[str]:
        path: List[str] = []
        current: Optional[str] = target

        while current is not None:
            path.append(current)
            if current == source:
                break
            current = pred.get(current)
            if current is None and path[-1] != source:
                return []  

        path.reverse()
        if not path or path[0] != source:
            return []
        return path

    # =========== Méthodes utilitaires statiques ===========================

    @staticmethod
    def format_distance_table(result: DijkstraResult) -> List[Tuple[str, str, str]]:
        rows = []
        for name in sorted(result.distances.keys()):
            d = result.distances[name]
            p = result.predecessors.get(name) or "—"
            dist_str = "∞" if d == float("inf") else str(int(d))
            rows.append((name, dist_str, p))
        return rows
