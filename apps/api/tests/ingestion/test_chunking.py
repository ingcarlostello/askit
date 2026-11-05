from askit_api.ingestion.chunking import chunk_blocks, split_text
from askit_api.ingestion.extractors.base import ExtractedBlock, PageLocation, RowLocation


def paragraphs(count: int, size: int) -> str:
    return "\n\n".join(f"P{index} " + "x" * (size - 4) for index in range(count))


def test_a_short_text_is_one_chunk() -> None:
    assert split_text("Paella: 18 USD", max_chars=100, overlap_chars=20) == ["Paella: 18 USD"]


def test_a_long_text_is_split_by_paragraphs_within_the_limit() -> None:
    chunks = split_text(paragraphs(6, 50), max_chars=120, overlap_chars=20)

    assert len(chunks) > 1
    assert all(len(chunk) <= 120 for chunk in chunks)
    assert chunks[0].startswith("P0 ")
    assert "P5 " in chunks[-1]


def test_each_chunk_repeats_the_end_of_the_previous_one() -> None:
    text = " ".join(f"word{index}" for index in range(60))

    first, second, *_ = split_text(text, max_chars=100, overlap_chars=30)

    overlap = second.split("\n\n")[0]
    assert overlap and first.endswith(overlap)


def test_a_paragraph_longer_than_the_limit_is_cut_at_spaces() -> None:
    chunks = split_text("palabra " * 50, max_chars=80, overlap_chars=0)

    assert all(len(chunk) <= 80 for chunk in chunks)
    assert all(not chunk.startswith("alabra") for chunk in chunks)


def test_chunks_keep_their_block_location_and_are_numbered_in_order() -> None:
    blocks = [
        ExtractedBlock(text=paragraphs(4, 50), location=PageLocation(page=1)),
        ExtractedBlock(text="Postres", location=PageLocation(page=2)),
        ExtractedBlock(text="Plato: Paella · Precio: 18 USD", location=RowLocation(row=2)),
    ]

    chunks = chunk_blocks(blocks, max_chars=120, overlap_chars=20)

    assert [chunk.position for chunk in chunks] == list(range(len(chunks)))
    assert len(chunks) > 3
    assert all(chunk.location == PageLocation(page=1) for chunk in chunks[:-2])
    assert (chunks[-2].content, chunks[-2].location) == ("Postres", PageLocation(page=2))
    assert chunks[-1].location == RowLocation(row=2)
