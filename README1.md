# Recherche Opérationnelle — Algorithme de Dijkstra

Projet scolaire implémentant l'algorithme de Dijkstra avec une interface graphique interactive en Python / Tkinter.

## Installation

```bash
# 1. Cloner / télécharger le projet
cd ProjetRO1

# 2. (Optionnel) Créer un environnement virtuel
python -m venv venv
venv\Scripts\activate        # Windows

# 3. Installer les dépendances
pip install -r requirements.txt
```

## Lancement

```bash
python main.py
```

### Principe
1. Initialise toutes les distances à l'infini, sauf la source (0).
2. Extrait le Noeud de distance minimale non visité.
3. Relaxe toutes ses arêtes sortantes.
4. Répète jusqu'à ce que tous les Noeuds soient visités (ou la cible atteinte).
5. Reconstruit le chemin optimal via les prédécesseurs.

---

## Couleurs des Noeuds

| Couleur | Signification |
=========================
|  Vert | Noeud source |
|  Rouge | Noeud cible |
|  Orange | Noeud visité |
|  Bleu-violet | Noeud en cours de traitement |
|  Cyan | Noeud sur le chemin optimal final |
|  Gris | Noeud non encore visité |