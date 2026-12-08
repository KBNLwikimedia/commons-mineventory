"""{{Image extracted}} on the original: all cut-outs in one template (functional design 9.3, wish Olaf 8-12-2026)."""

from cutter.wikitekst import extracted_files, with_extracted

BOOK = """=={{int:filedesc}}==
{{Book
 |Author =
 |Homecat = Buiten waar de vogels fluiten
 |Other_versions = {{Image extracted|1=002-KW XKZ 0214-Buiten waar de vogels fluiten-page2.jpg|2=003-KW XKZ 0214-Buiten waar de vogels fluiten-page3.jpg}}
 |ISBN =
}}"""


def test_new_cutouts_get_the_next_numbers_in_the_template_that_is_there():
    text = with_extracted(BOOK, ["File:Man met gekke spencer – extracted from 003.png", "002-KW XKZ 0214-Buiten waar de vogels fluiten-page2.jpg"])
    assert "|2=003-KW XKZ 0214-Buiten waar de vogels fluiten-page3.jpg|3=Man met gekke spencer – extracted from 003.png}}" in text
    assert text.count("{{Image extracted") == 1  # never a second template, nothing named twice
    assert extracted_files(text)[-1] == "File:Man met gekke spencer – extracted from 003.png"
    assert with_extracted(text, ["Man met gekke spencer – extracted from 003.png"]) == text


def test_without_a_template_it_goes_into_other_versions_or_at_the_top():
    empty = "{{Information\n|description=x\n|other versions=\n}}"
    assert "|other versions= {{Image extracted|1=A.jpg|2=B.png}}\n" in with_extracted(empty, ["A.jpg", "File:B.png"])
    filled = "{{Information\n|description=x\n|other versions=[[:File:Old.jpg]]\n}}"
    assert "|other versions= [[:File:Old.jpg]] {{Image extracted|1=A.jpg}}" in with_extracted(filled, ["A.jpg"])
    missing = "{{Information\n|description=x\n}}"
    assert "|other versions={{Image extracted|1=A.jpg}}\n}}" in with_extracted(missing, ["A.jpg"])
    assert with_extracted("Just text", ["A.jpg"]).startswith("{{Image extracted|1=A.jpg}}\n")


def test_the_concept_shows_what_the_original_gets():
    from cutter.concept import image_extracted_call

    call = image_extracted_call({"_wikitekst": BOOK}, "Man – extracted from 003.png")
    assert call == ("{{Image extracted|1=002-KW XKZ 0214-Buiten waar de vogels fluiten-page2.jpg"
                    "|2=003-KW XKZ 0214-Buiten waar de vogels fluiten-page3.jpg|3=Man – extracted from 003.png}}")
    assert image_extracted_call({"_wikitekst": ""}, "A.png") == "{{Image extracted|1=A.png}}"
