from typing import Final

# Voyage voyage-4's default output size (plan, Phase 4). The `vector` column
# has a fixed size: changing it means a migration and re-embedding every chunk.
EMBEDDING_DIMENSIONS: Final = 1024

FILE_NAME_MAX_LENGTH: Final = 255
ERROR_CODE_MAX_LENGTH: Final = 50
EMBEDDING_MODEL_MAX_LENGTH: Final = 50
