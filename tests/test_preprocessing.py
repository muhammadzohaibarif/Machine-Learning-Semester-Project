from src.preprocessing.skill_extractor import extract_skills
from src.preprocessing.text_cleaner import clean_text, normalize_for_skills, remove_personal_info


def test_personal_info_is_removed():
    text = "Contact: jane.doe@example.com, +92 300 1234567, https://linkedin.com/in/jane and www.jane.dev"
    out = remove_personal_info(text)
    assert "@" not in out and "1234567" not in out and "linkedin" not in out and "jane.dev" not in out


def test_date_ranges_are_not_mistaken_for_phone_numbers():
    assert "2019 - 2023" in remove_personal_info("BSc 2019 - 2023")


def test_clean_text_lowercases_and_removes_noise():
    out = clean_text("Senior <b>Data</b> Analyst!!  (SQL/Excel)")
    assert out == "senior data analyst sql excel"


def test_clean_text_keeps_plus_and_hash_in_names():
    assert "c++" in clean_text("Experience with C++ and C#").split()
    assert "c#" in clean_text("Experience with C++ and C#").split()


def test_normalize_keeps_skill_punctuation():
    assert "node.js" in normalize_for_skills("Built APIs with Node.js")
    assert "ci/cd" in normalize_for_skills("Set up CI/CD")


def test_extract_skills_basic_and_order():
    skills = extract_skills("Worked with Python, then SQL and Microsoft Excel. Python again.")
    assert skills == ["python", "sql", "excel"]


def test_extract_skills_maps_aliases_to_one_name():
    assert extract_skills("Used sklearn and Scikit-Learn, plus natural language processing") == ["scikit-learn", "nlp"]


def test_java_is_not_found_inside_javascript():
    assert extract_skills("Wrote JavaScript for the website") == ["javascript"]


def test_special_character_skills():
    assert extract_skills("C++ and C# services with Node.js and CI/CD") == ["c++", "c#", "node.js", "ci/cd"]


def test_multiword_skill_beats_its_parts():
    assert extract_skills("strong machine learning background") == ["machine learning"]


def test_no_skills_gives_empty_list():
    assert extract_skills("I enjoy hiking and cooking.") == []
    assert extract_skills("") == []


# ---- vocabulary and diagnostics ----

def test_vocabulary_has_no_name_used_twice():
    from collections import Counter
    from src.preprocessing.skills_vocab import SKILLS
    counts = Counter(n.lower() for k, v in SKILLS.items() for n in [k] + v)
    assert [n for n, c in counts.items() if c > 1] == []


def test_computer_science_skills_are_found():
    text = "Built mobile apps with Flutter and Firebase, a Laravel backend, OOP, data structures and algorithms."
    assert extract_skills(text) == ["flutter", "firebase", "laravel", "object-oriented programming",
                                    "data structures", "algorithms"]


def test_dot_net_is_not_found_inside_asp_net():
    assert extract_skills("ASP.NET Core and .NET services") == ["asp.net", ".net"]


def test_describe_text_reports_counts_skills_and_unknown_words():
    from src.preprocessing.diagnostics import describe_text
    d = describe_text("Skills: Python, SQL and Zephyrix. Built Zephyrix tools with Python. " * 3)
    assert d["skills"] == ["python", "sql"]
    assert d["unknown_words"][0] == ("zephyrix", 6)
    assert d["words"] > 20 and d["single_letter_share"] == 0


def test_describe_text_flags_spaced_out_letters():
    from src.preprocessing.diagnostics import describe_text
    assert describe_text("P y t h o n  a n d  S Q L  s k i l l s")["single_letter_share"] > 0.5


def test_non_tech_skills_are_found():
    text = "Conducted household surveys and fieldwork, data collection, community engagement, customer service and bookkeeping."
    assert extract_skills(text) == ["surveys", "fieldwork", "data collection", "community engagement",
                                    "customer service", "accounting"]
