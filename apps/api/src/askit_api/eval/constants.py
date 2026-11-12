from typing import Final

# The most passages a configuration can send the model: well beyond the 5 the
# chat uses, and still a prompt of reasonable size.
MAX_TOP_K: Final = 20
