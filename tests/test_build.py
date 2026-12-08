"""build.py: schema notes, and a full build of the example edition without the network."""

import json
import shutil
import subprocess

import pytest

import build
from conftest import EXAMPLE


def test_check_passes_the_example():
    assert build.check(json.loads(EXAMPLE.read_text())) == []


def test_check_reports_missing_fields_and_duplicates():
    edition = {"edition": "x", "title": "t", "lead": [], "sections": [
        {"id": "a", "stories": [{"id": "s1", "headline": "h", "summary": "s", "sources": [1], "tags": ["t"]},
                                {"id": "s1", "headline": "h"}]}]}
    problems = build.check(edition)
    assert "duplicate story id s1" in problems
    assert "s1: missing summary" in problems


def test_check_wants_both_sides_of_a_split():
    edition = {"edition": "x", "title": "t", "lead": [], "sections": [{"id": "a", "stories": [
        {"id": "s", "headline": "h", "summary": "s", "sources": [1], "tags": ["t"],
         "coverage": {"split": {"a": {"source": "A", "says": "1"}}}}]}]}
    assert "s: a split needs topic, a and b" in build.check(edition)


def _story(**kw):
    s = {"id": "s", "headline": "h", "summary": "The EU faces 15% from 1 March under a deal signed in Brussels on Tuesday.", "sources": [1], "tags": ["t"]}
    s.update(kw)
    return {"edition": "x", "title": "t", "lead": [], "sections": [{"id": "a", "stories": [s]}]}


def test_check_flags_a_detail_that_repeats_the_summary():
    problems = build.check(_story(what_happened="From 1 March the EU faces 15%; China gets 20%."))
    assert any("repeats the summary's numbers 1, 15%" in p for p in problems)
    problems = build.check(_story(why_it_matters="It was a deal signed in Brussels on Tuesday after long talks."))
    assert any("copies the summary's words" in p for p in problems)


def test_check_allows_one_shared_number_and_a_fresh_read():
    assert build.check(_story(what_happened="China gets 20% and the EU's 15% can rise to 20%.",
                              my_read="Exporters should plan on the higher rate.")) == []


def test_check_flags_a_read_that_copies_the_summary():
    problems = build.check(_story(my_read="Under a deal signed in Brussels on Tuesday, nothing changes."))
    assert any("So what (my_read) copies" in p for p in problems)


def test_check_splits_and_framing():
    sp = {"topic": "t", "a": {"source": "A", "says": "1"}, "b": {"source": "B", "says": "2"}}
    assert build.check(_story(coverage={"splits": [sp] * 4})) == ["s: at most three splits"]
    assert build.check(_story(coverage={"framing": [{"source": "A", "leads_with": "x"}]})) == [
        "s: framing needs two or more outlets, each with source and leads_with"]
    assert build.check(_story(coverage={"splits": [sp], "framing": [{"source": "A", "leads_with": "x"}, {"source": "B", "leads_with": "y"}]})) == []



def test_check_perspectives():
    a = {"who": "A", "says": "wants x", "source": "S1"}
    b = {"who": "B", "says": "wants y", "source": "S2"}
    gone = {"who": "C", "says": "has not spoken", "absent": True}
    assert build.check(_story(perspectives=[a, b, gone])) == []
    assert "s: perspectives needs 2 to 4 actors, or none" in build.check(_story(perspectives=[a]))
    assert "s: perspectives needs 2 to 4 actors, or none" in build.check(_story(perspectives=[a, b, a, b, a]))
    assert "s: each perspective needs who and says" in build.check(_story(perspectives=[a, {"who": "B", "source": "S"}]))
    assert "s: at most one perspective marked absent" in build.check(_story(perspectives=[a, gone, gone]))
    assert "s: a perspective that is in the coverage names its source" in build.check(_story(perspectives=[a, {"who": "B", "says": "y"}]))
    framing = [{"source": "A", "leads_with": "x"}, {"source": "B", "leads_with": "y"}]
    assert build.check(_story(perspectives=[a, b], coverage={"framing": framing})) == ["s: perspectives replaces framing; keep one"]


def test_check_second_slant_needs_note_and_answer():
    assert build.check(_story(second_slant={"note": "leans", "answer": "kept"})) == []
    assert build.check(_story(second_slant={"note": "leans"})) == ["s: second_slant needs note and answer"]

def test_check_voices_quotes_word_for_word(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "LV_TEXTS", tmp_path)
    monkeypatch.setattr(build, "DATA", tmp_path)
    (tmp_path / "v1.txt").write_text("Seats aren\u2019t going away; they\u2019re getting a meter.")
    (tmp_path / "v2.txt").write_text("Something else entirely.")
    voice = lambda vid, q: {"id": vid, "who": "W", "outlet": "O", "url": "u", "quote": q, "stake": "sells x"}
    edition = _story()
    edition["long_view"] = {"voices": [voice("v1", "Seats aren't going away; they're getting a meter."), voice("v2", "not in the text")]}
    assert build.check(edition) == ["voice v2: quote not found word for word in v2.txt"]
    edition["long_view"] = {"voices": [voice("v1", "x")]}
    assert "long view: 1 voices, 2 to 4 or none" in build.check(edition)


@pytest.fixture
def offline_build(tmp_path, monkeypatch):
    """Point build.py at a temp folder and serve one stand-in image for every photo, so nothing is fetched."""
    monkeypatch.setattr(build, "SITE", tmp_path / "site")
    monkeypatch.setattr(build, "OUT", tmp_path / "site" / "briefing.html")
    monkeypatch.setattr(build, "CACHE", tmp_path / "cache")
    stand_in = tmp_path / "stand-in.jpg"
    stand_in.write_bytes(b"\xff\xd8\xff\xd9")
    monkeypatch.setattr(build, "thumb_file", lambda page: stand_in)
    edition = json.loads(EXAMPLE.read_text())
    path = tmp_path / "edition.json"
    path.write_text(json.dumps(edition))
    return path, tmp_path / "site" / "briefing.html"


def test_build_writes_the_page(offline_build, monkeypatch):
    path, out = offline_build
    monkeypatch.setattr("sys.argv", ["build.py", str(path)])
    assert build.main() == 0
    html = out.read_text()
    assert "__EDITION_JSON__" not in html
    assert "Lego picks Estarreja" in html


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_render_check_opens_every_story(offline_build, monkeypatch):
    path, out = offline_build
    monkeypatch.setattr("sys.argv", ["build.py", str(path)])
    build.main()
    result = subprocess.run(["node", str(build.SKILL / "scripts" / "check_render.js"), str(out)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
    assert "RESULT: ok" in result.stdout
    assert "sheets opened: 11 of 11" in result.stdout
    assert "worth reading: 1 pieces" in result.stdout


def test_pieces_need_their_fields_and_a_real_quote(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "DATA", tmp_path)
    monkeypatch.setattr(build, "READS", tmp_path)
    (tmp_path / "read-x.txt").write_text("The author wrote this sentence, word for word.")
    good = {"id": "read-x", "voice": "x", "title": "t", "author": "a", "url": "u", "summary": "s", "why_read": "w",
            "key_takeaway": "k", "takeaways": ["one", "two"], "quote": "this sentence, word for word", "open_if": "o", "tags": ["reads-x"]}
    assert build.check_pieces({"reads": [good]}, set()) == []
    bad = {**good, "quote": "a sentence nobody wrote", "takeaways": ["only one"], "why_read": ""}
    problems = build.check_pieces({"reads": [bad]}, set())
    assert "read-x: missing why_read" in problems
    assert "read-x: needs 2 to 5 takeaways" in problems
    assert any("quote not found" in x for x in problems)


def test_career_reading_needs_for_you(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "DATA", tmp_path)
    monkeypatch.setattr(build, "READS", tmp_path)
    piece = {"id": "read-c", "voice": "x", "title": "t", "author": "a", "url": "u", "summary": "s", "why_read": "w",
             "key_takeaway": "k", "takeaways": ["one", "two"], "quote": "q", "open_if": "o", "tags": ["reads-x"]}
    assert "read-c: a career piece needs for_you" in build.check_pieces({"career_reading": [piece]}, set())
    assert "read-c: for_you belongs to career_reading only" in build.check_pieces({"reads": [{**piece, "for_you": "f"}]}, set())


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_render_check_fails_a_story_without_an_image(offline_build, monkeypatch):
    path, out = offline_build
    edition = json.loads(path.read_text())
    edition["sections"][0]["stories"][0]["photo"] = None
    path.write_text(json.dumps(edition))
    monkeypatch.setattr("sys.argv", ["build.py", str(path)])
    build.main()
    result = subprocess.run(["node", str(build.SKILL / "scripts" / "check_render.js"), str(out)], capture_output=True, text=True)
    assert result.returncode == 1
    assert "NO IMAGE on: eu-22nd-sanctions" in result.stdout


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_local_section_carries_career_reading_after_worth_reading(offline_build, monkeypatch):
    path, out = offline_build
    edition = json.loads(path.read_text())
    local = {"id": "scene", "name": "Local tech", "stories": [], "briefs": [],
             "events": [{"date": "3 Dec", "name": "Meetup", "url": "https://example.org", "venue": "Hall"}]}
    edition["sections"].append(local)
    edition["local"] = "scene"
    career = {**edition["reads"][0], "id": "read-career", "for_you": "What it means for the search.", "tags": ["reads-latent-space"]}
    edition["career_reading"] = [career]
    path.write_text(json.dumps(edition))
    monkeypatch.setattr("sys.argv", ["build.py", str(path)])
    build.main()
    result = subprocess.run(["node", str(build.SKILL / "scripts" / "check_render.js"), str(out)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
    assert "career reading: 1 pieces" in result.stdout


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_render_check_shows_perspectives_objection_and_slant(offline_build, monkeypatch):
    path, out = offline_build
    edition = json.loads(path.read_text())
    story = edition["sections"][0]["stories"][0]
    story["perspectives"] = [{"who": "The council", "what": "the EU governments", "says": "It wants the package adopted this week.", "source": "Eunews"},
                             {"who": "The holdout", "says": "It has not said what it would accept.", "absent": True}]
    story["second_agrees"] = True
    story["second_objection"] = "The read ignores that the holdout can still veto the package."
    story["second_slant"] = {"note": "Only the council's side is quoted.", "answer": "fixed: the holdout now has a card."}
    path.write_text(json.dumps(edition))
    monkeypatch.setattr("sys.argv", ["build.py", str(path)])
    build.main()
    check = build.SKILL / "scripts" / "check_render.js"
    result = subprocess.run(["node", str(check), str(out)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
    assert "perspectives: 2 stories | second editor objections: 1 | slant notes: 1" in result.stdout
    html = out.read_text()  # a page that forgets to draw what each actor says must fail the check
    assert html.count("pv.says))) : null") == 1
    out.write_text(html.replace("pv.says))) : null", "null))) : null"))
    result = subprocess.run(["node", str(check), str(out)], capture_output=True, text=True)
    assert result.returncode == 1
    assert "STORY PROBLEM eu-22nd-sanctions not on its sheet" in result.stdout
