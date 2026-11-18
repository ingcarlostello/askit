"""The spam guard (plan, 10.3), in the API's memory: more than 8 messages a
minute, or the same message 3 times in a row, block the visitor and bar new
visitors from that IP on that business. An IP alone is blocked above 30 a
minute."""

from datetime import UTC, datetime, timedelta

from askit_api.limits.spam import SpamBlock, SpamGuard, SpamMessage

BLOCK = timedelta(minutes=60)
START = datetime(2026, 11, 14, 20, 0, tzinfo=UTC)
TERRAZA = "business-terraza"
IP = "203.0.113.7"


def message(
    question: str, *, visitor: str = "user_ana", ip: str | None = IP, scope: str = TERRAZA
) -> SpamMessage:
    return SpamMessage(scope=scope, visitor=visitor, ip=ip, question=question)


def at(seconds: float) -> datetime:
    return START + timedelta(seconds=seconds)


def block_spammer(guard: SpamGuard, *, ip: str | None = IP) -> datetime:
    """Blocks user_spam with the same message three times, in the first two
    seconds; returns when the block ends."""
    for second in range(3):
        decision = guard.check(message("spam", visitor="user_spam", ip=ip), at(second))
    assert decision is not None
    return decision.until


def test_allows_eight_quick_messages_and_blocks_the_ninth() -> None:
    guard = SpamGuard(BLOCK)

    for n in range(8):
        assert guard.check(message(f"Pregunta {n}"), at(n)) is None
    blocked = guard.check(message("Pregunta 8"), at(8))

    assert blocked == SpamBlock(until=at(8) + BLOCK, rule="messages_per_minute")


def test_messages_a_minute_apart_dont_add_up() -> None:
    guard = SpamGuard(BLOCK)
    for n in range(8):
        guard.check(message(f"Pregunta {n}"), at(0))

    assert guard.check(message("Pregunta 8"), at(60)) is None


def test_blocks_the_third_identical_message_in_a_row() -> None:
    guard = SpamGuard(BLOCK)

    assert guard.check(message("¿Me cuentas un chiste?"), at(0)) is None
    assert guard.check(message("¿Me cuentas un chiste?"), at(20)) is None
    blocked = guard.check(message("¿Me cuentas un chiste?"), at(40))

    assert blocked == SpamBlock(until=at(40) + BLOCK, rule="repeats")


def test_case_and_spacing_dont_make_a_message_different() -> None:
    guard = SpamGuard(BLOCK)
    guard.check(message("Me cuentas un chiste"), at(0))
    guard.check(message("  me cuentas  un CHISTE "), at(20))

    assert guard.check(message("ME CUENTAS UN CHISTE"), at(40)) is not None


def test_a_different_message_in_between_starts_the_row_again() -> None:
    guard = SpamGuard(BLOCK)
    questions = ["¿Abren hoy?", "¿Abren hoy?", "¿Y mañana?", "¿Abren hoy?", "¿Abren hoy?"]

    decisions = [guard.check(message(q), at(10 * n)) for n, q in enumerate(questions)]

    assert decisions == [None] * 5


def test_repeats_ten_minutes_apart_dont_add_up() -> None:
    guard = SpamGuard(BLOCK)
    guard.check(message("¿Abren hoy?"), START)
    guard.check(message("¿Abren hoy?"), START + timedelta(minutes=5))

    assert guard.check(message("¿Abren hoy?"), START + timedelta(minutes=15)) is None


def test_a_blocked_visitor_waits_until_the_block_ends_and_then_starts_afresh() -> None:
    guard = SpamGuard(BLOCK)
    until = block_spammer(guard)

    meanwhile = guard.check(message("¿Tienen terraza?", visitor="user_spam"), at(1800))
    after = guard.check(message("spam", visitor="user_spam"), until)

    # Already blocked: no rule of its own, so it isn't logged again.
    assert meanwhile == SpamBlock(until=until, rule=None)
    assert after is None


def test_a_block_bars_new_visitors_from_that_ip_on_that_business() -> None:
    guard = SpamGuard(BLOCK)
    until = block_spammer(guard)

    # The same person with a new account, or with new cookies.
    new_visitor = guard.check(message("Hola", visitor="user_new"), at(60))

    assert new_visitor == SpamBlock(until=until, rule="barred_ip")


def test_visitors_already_chatting_from_that_ip_go_on() -> None:
    guard = SpamGuard(BLOCK)
    guard.check(message("¿Tienen terraza?", visitor="user_ana"), at(-300))
    block_spammer(guard)

    assert guard.check(message("¿Y parqueadero?", visitor="user_ana"), at(60)) is None


def test_the_bar_stays_on_its_ip_and_its_business() -> None:
    guard = SpamGuard(BLOCK)
    block_spammer(guard)

    other_ip = guard.check(message("Hola", visitor="user_new", ip="198.51.100.4"), at(60))
    other_business = guard.check(
        message("Hola", visitor="user_new", scope="business-fogon"), at(60)
    )

    assert (other_ip, other_business) == (None, None)


def test_an_ip_alone_is_blocked_above_thirty_messages_a_minute() -> None:
    guard = SpamGuard(BLOCK)
    for n in range(30):
        assert guard.check(message("¿Abren hoy?", visitor=f"user_{n}"), at(n)) is None

    blocked = guard.check(message("¿Abren hoy?", visitor="user_30"), at(30))
    # Even someone who was already chatting from that IP waits.
    known = guard.check(message("¿Y mañana?", visitor="user_0"), at(31))

    assert blocked == SpamBlock(until=at(30) + BLOCK, rule="ip_messages_per_minute")
    assert known == SpamBlock(until=at(30) + BLOCK, rule=None)


def test_a_blocked_visitor_who_keeps_writing_doesnt_block_their_ip() -> None:
    guard = SpamGuard(BLOCK)
    guard.check(message("¿Tienen terraza?", visitor="user_ana"), at(-300))
    block_spammer(guard)
    for n in range(40):
        guard.check(message(f"spam {n}", visitor="user_spam"), at(3 + n / 10))

    assert guard.check(message("¿Y parqueadero?", visitor="user_ana"), at(10)) is None


def test_a_question_given_back_isnt_a_repeat() -> None:
    # A failure on Askit's side gives the question back (plan, 10.3): asking it
    # again after an error isn't the same message in a row.
    guard = SpamGuard(BLOCK)
    for n in range(2):
        guard.check(message("¿Abren hoy?"), at(10 * n))
        guard.give_back(message("¿Abren hoy?"), at(10 * n))

    assert guard.check(message("¿Abren hoy?"), at(20)) is None


def test_a_question_given_back_leaves_the_visitors_minute() -> None:
    guard = SpamGuard(BLOCK)
    for n in range(8):
        guard.check(message(f"Pregunta {n}"), at(n))
    guard.give_back(message("Pregunta 7"), at(7))

    assert guard.check(message("Pregunta 8"), at(8)) is None


def test_a_question_given_back_leaves_the_ips_minute() -> None:
    guard = SpamGuard(BLOCK)
    for n in range(30):
        guard.check(message("¿Abren hoy?", visitor=f"user_{n}"), at(n))
    guard.give_back(message("¿Abren hoy?", visitor="user_29"), at(29))

    assert guard.check(message("¿Abren hoy?", visitor="user_30"), at(30)) is None


def test_without_the_ip_only_each_visitor_counts() -> None:
    guard = SpamGuard(BLOCK)
    block_spammer(guard, ip=None)

    decisions = [
        guard.check(message("Hola", visitor=f"user_{n}", ip=None), at(3 + n)) for n in range(31)
    ]

    assert decisions == [None] * 31


def test_keeps_no_question_text() -> None:
    guard = SpamGuard(BLOCK)
    guard.check(message("Mi correo es ana@example.com"), START)

    assert "ana@example.com" not in repr(vars(guard))


def test_forgets_an_ip_after_a_minute_and_a_visitor_after_a_blocks_length() -> None:
    guard = SpamGuard(BLOCK)
    guard.check(message("¿Abren hoy?"), START)

    guard.forget_idle_keys(START + timedelta(minutes=1))
    # The visitor stays known that long, so a bar on their IP doesn't catch them.
    assert len(guard) == 1
    guard.forget_idle_keys(START + BLOCK)
    assert len(guard) == 0


def test_keeps_a_block_and_its_ip_until_the_block_ends() -> None:
    guard = SpamGuard(BLOCK)
    until = block_spammer(guard)

    guard.forget_idle_keys(until - timedelta(seconds=1))
    assert len(guard) == 2
    guard.forget_idle_keys(until)
    assert len(guard) == 0
