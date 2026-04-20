class Colors:
    # ── Fond & surfaces 
    BG_APP        = "#1E1E2E"   # fond global (dark)
    BG_PANEL      = "#2A2A3E"   # panneaux latéraux
    BG_CANVAS     = "#252538"   # zone de visualisation
    BG_CARD       = "#32324A"   # cartes / zones internes
    BG_INPUT      = "#3A3A52"   # champs de saisie
    BORDER        = "#4A4A6A"   # bordures subtiles

    # ── Textes 
    TEXT_PRIMARY   = "#FFFFFF"
    TEXT_SECONDARY = "#A0A0C0"
    TEXT_MUTED     = "#6A6A8A"
    TEXT_ACCENT    = "#7C83FD"

    # ── Accents 
    ACCENT_BLUE    = "#7C83FD"
    ACCENT_PURPLE  = "#9B59B6"
    ACCENT_CYAN    = "#00D4FF"
    SUCCESS        = "#2ECC71"
    WARNING        = "#F39C12"
    DANGER         = "#E74C3C"

    # ── États des Noeuds (graphe) 
    NODE_DEFAULT   = "#555577"   # Noeud non visité
    NODE_SOURCE    = "#2ECC71"   # source (vert)
    NODE_TARGET    = "#E74C3C"   # cible (rouge)
    NODE_VISITED   = "#F39C12"   # Noeud visité (orange/jaune)
    NODE_CURRENT   = "#7C83FD"   # Noeud courant (bleu violet)
    NODE_PATH      = "#00D4FF"   # chemin final (cyan)
    NODE_BORDER    = "#FFFFFF"   # contour

    # ── Arêtes 
    EDGE_DEFAULT   = "#4A4A6A"
    EDGE_RELAXED   = "#F39C12"
    EDGE_PATH      = "#00D4FF"

    # ── Boutons 
    BTN_PRIMARY    = "#7C83FD"
    BTN_PRIMARY_HOVER = "#5A61E0"
    BTN_SECONDARY  = "#3A3A52"
    BTN_SECONDARY_HOVER = "#4A4A6A"
    BTN_DANGER     = "#E74C3C"


class Fonts:
    FAMILY_MAIN  = "Segoe UI"
    FAMILY_MONO  = "Consolas"

    SIZE_TITLE   = 13
    SIZE_HEADER  = 11
    SIZE_BODY    = 10
    SIZE_SMALL   = 9
    SIZE_TINY    = 8

    WEIGHT_BOLD   = "bold"
    WEIGHT_NORMAL = "normal"


class Sizes:
    # ── Panneaux 
    CONTROL_PANEL_WIDTH  = 220
    RESULTS_PANEL_WIDTH  = 280
    MIN_WINDOW_WIDTH     = 1100
    MIN_WINDOW_HEIGHT    = 680

    # ── Noeuds 
    NODE_RADIUS   = 28
    NODE_BORDER   = 2

    # ── Arêtes 
    EDGE_WIDTH         = 2
    EDGE_WIDTH_PATH    = 3
    ARROW_SIZE         = 12

    # ── Animation 
    SPEED_MIN    = 100    # ms
    SPEED_MAX    = 2000   # ms
    SPEED_DEFAULT = 800   # ms


class NodeState:
    """États possibles d'un Noeud pendant l'algorithme."""
    DEFAULT  = "default"
    SOURCE   = "source"
    TARGET   = "target"
    VISITED  = "visited"
    CURRENT  = "current"
    PATH     = "path"


class AppMessages:
    """Messages affichés dans l'interface."""
    READY           = "Prêt. Configurez votre graphe et lancez Dijkstra."
    ALGO_RUNNING    = "Algorithme en cours d'exécution..."
    ALGO_DONE       = "✔  Algorithme terminé."
    ALGO_PAUSED     = "⏸  En pause."
    NO_SOURCE       = "⚠  Veuillez sélectionner un Noeud source."
    NO_PATH         = "Aucun chemin trouvé vers la cible."
    GRAPH_CLEARED   = "Graphe effacé."
    NODE_ADDED      = "Noeud « {name} » ajouté."
    EDGE_ADDED      = "Arête {u} → {v} (poids {w}) ajoutée."
    INVALID_WEIGHT  = "Le poids doit être un entier positif."
    DUPLICATE_NODE  = "Un Noeud « {name} » existe déjà."
    NODE_NOT_FOUND  = "Noeud « {name} » introuvable."
