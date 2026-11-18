from datetime import timedelta
from typing import Final

# The spam guard's scope for questions to an address no business has (plan,
# 8.2): they all count together.
UNKNOWN_LINK_SCOPE: Final = "link:unknown"
# The backup per IP on each business (plan, 8.2c): many visitors can share an
# IP (a restaurant's wifi, a mobile network), so it's well above one visitor's.
LINK_QUESTIONS_PER_IP: Final = 60
LINK_IP_WINDOW: Final = timedelta(hours=1)
# A visitor token is about 80 characters (visitor.tokens); anything much longer
# isn't one.
VISITOR_TOKEN_MAX_LENGTH: Final = 200
