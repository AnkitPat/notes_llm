from utils.backblaze_b2 import b2_file_name_from_stored_content


def test_extracts_key_from_friendly_download_url():
    url = "https://f003.backblazeb2.com/file/notes-llm/ms.aaabb@gmail.com/Devkibai.pdf"
    assert b2_file_name_from_stored_content(url) == "ms.aaabb@gmail.com/Devkibai.pdf"


def test_strips_query_string():
    url = "https://f003.backblazeb2.com/file/notes-llm/user@x.com/a.pdf?Authorization=abc"
    assert b2_file_name_from_stored_content(url) == "user@x.com/a.pdf"


def test_leaves_object_key_unchanged():
    assert b2_file_name_from_stored_content("ms.aaabb@gmail.com/Devkibai.pdf") == "ms.aaabb@gmail.com/Devkibai.pdf"
