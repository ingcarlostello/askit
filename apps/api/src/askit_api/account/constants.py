from datetime import timedelta
from typing import Final

# Where the export's README sends a question about it.
CONTACT_EMAIL: Final = "hola@askit.site"

# The export builds a ZIP with every original (plan, 8.7d): a few an hour are
# plenty for a person, and more would only load the API.
EXPORTS_PER_HOUR: Final = 5
EXPORT_WINDOW: Final = timedelta(hours=1)

# Deleting the account asks for a first factor this recent (plan, 8.7e1), as
# Clerk's own strict reverification does.
REVERIFY_WITHIN_MINUTES: Final = 10
