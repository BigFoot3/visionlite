"""Seuils de tuilage par modèle vision."""

MODEL_TILE_LIMITS = {
    "claude": {"max_size": 1568, "tile_size": 512, "optimal_long_edge": 1092},
    "gpt-4o": {"max_size": 2048, "tile_size": 512, "optimal_long_edge": 1024},
    "gemini": {"max_size": 3072, "tile_size": 512, "optimal_long_edge": 1536},
}
