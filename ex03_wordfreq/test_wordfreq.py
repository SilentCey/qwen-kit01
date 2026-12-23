from wordfreq import top_words

TEXT = """Aujourd'hui, le chat dort. Le chien ne dort pas : il garde la maison.
L'oiseau chante ; le chat l'écoute. Peut-être que le chien rêve ?
« C'est l'heure », dit l’oiseau. Don't panic — 42 chats_noirs, rock''n'roll, 'quoted'.
"""


def test_basic():
    assert top_words("b a b c a b", 2) == [("b", 3), ("a", 2)]


def test_tie_break_alphabetical():
    assert top_words("z y x z y x w", 10) == [("x", 2), ("y", 2), ("z", 2), ("w", 1)]


def test_k_edge_cases():
    assert top_words("a a b", 0) == []
    assert top_words("a a b", -3) == []
    assert top_words("", 5) == []
    assert top_words("   ...  ", 5) == []
    assert top_words("a a b", 99) == [("a", 2), ("b", 1)]


def test_apostrophes():
    assert top_words("aujourd'hui l' 'hello' rock''n don’t", 10) == [
        ("aujourd'hui", 1), ("don't", 1), ("hello", 1), ("l", 1), ("n", 1), ("rock", 1),
    ]


def test_separators():
    assert top_words("peut-être abc123def snake_case", 10) == [
        ("abc", 1), ("case", 1), ("def", 1), ("peut", 1), ("snake", 1), ("être", 1),
    ]


def test_case_and_unicode():
    assert top_words("Été ÉTÉ été Straße", 5) == [("été", 3), ("straße", 1)]


def test_longer_text():
    assert top_words(TEXT, 8) == [
        ("le", 4), ("chat", 2), ("chien", 2), ("dort", 2), ("l'oiseau", 2),
        ("aujourd'hui", 1), ("c'est", 1), ("chante", 1),
    ]
    assert len(top_words(TEXT, 1000)) == 28
