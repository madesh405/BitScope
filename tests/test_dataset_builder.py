from src.dataset_builder import build_dataset


def test_dataset_builder_creates_all_classes():
    data = build_dataset(samples_per_class=2, bits=64)
    assert len(data) == 12
    assert data["label"].nunique() == 6
    assert set(data["sequence_length"]) == {64}
    assert data["bit_sequence"].map(lambda value: set(value) <= {"0", "1"}).all()
