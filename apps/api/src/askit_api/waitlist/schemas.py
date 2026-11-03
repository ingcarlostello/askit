from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints

from askit_api.core.i18n import Locale
from askit_api.waitlist.constants import NAME_MAX_LENGTH

type BusinessType = Literal["restaurant", "store", "services", "other"]

# No control characters: the name may end up in an email header.
type PersonName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=NAME_MAX_LENGTH,
        pattern=r"^[^\x00-\x1f\x7f]+$",
    ),
]


class JoinWaitlistRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: PersonName
    # email-validator also caps the address at 254 characters.
    email: EmailStr
    business_type: BusinessType | None = None
    # The launch email goes out in this language.
    locale: Locale
    # Ley 1581: no sign-up without explicit consent to the data policy.
    consent: Literal[True]
