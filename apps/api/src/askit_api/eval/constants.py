from typing import Final

# The most passages a configuration can send the model: well beyond the 5 the
# chat uses, and still a prompt of reasonable size.
MAX_TOP_K: Final = 20
# The most questions one comparison takes (plan, 8.5a1): the grouping set has
# a few dozen; Voyage embeds them in batches of 128.
MAX_SIMILARITY_QUESTIONS: Final = 200
