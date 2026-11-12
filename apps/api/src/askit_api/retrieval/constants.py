from typing import Final

# Passages retrieved for each question. Measured in Phase 7 (eval/results): 8
# answers questions that need several rows of a menu, with the same time and
# about 13 % more input tokens than 5.
DEFAULT_TOP_K: Final = 8
