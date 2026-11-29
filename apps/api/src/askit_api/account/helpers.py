from askit_api.account.constants import REVERIFY_WITHIN_MINUTES


def is_recently_verified(first_factor_age_minutes: int | None) -> bool:
    """Whether the person proved who they are recently enough to delete the
    account (plan, 8.7e1). A session that doesn't say never is."""
    return first_factor_age_minutes is not None and first_factor_age_minutes <= (
        REVERIFY_WITHIN_MINUTES
    )
