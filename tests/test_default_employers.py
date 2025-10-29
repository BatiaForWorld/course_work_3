import src.default_employers as de


def test_default_employers_list():
    assert isinstance(de.DEFAULT_EMPLOYER_IDS, list)
    if de.DEFAULT_EMPLOYER_IDS:
        assert all(isinstance(x, int) for x in de.DEFAULT_EMPLOYER_IDS)
