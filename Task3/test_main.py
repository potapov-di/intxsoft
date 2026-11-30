import string

import pytest

from main import (
    _shift_char,
    decrypt,
    encrypt,
    is_reversible,
    only_letters_shifted,
)

@pytest.mark.parametrize(
    "ch, k, expected",
    [
        ("a", 3, "d"),       
        ("A", 3, "D"),      
        ("x", 3, "a"),   
        ("Z", 1, "A"),  
        ("a", -1, "z"),  
        ("A", -1, "Z"),
        ("m", 0, "m"),    
        ("q", 26, "q"),   
        ("q", 52, "q"),     
        ("a", 29, "d"),       
        ("a", -27, "z"), 
    ],
)
def test_shift_char_letters(ch, k, expected):
    assert _shift_char(ch, k) == expected


@pytest.mark.parametrize(
    "ch", ["1", " ", "!", "-", "\n", "я", "Я", "é", "[", "`", "@", "{"]
)
def test_shift_char_non_latin_unchanged(ch):
    assert _shift_char(ch, 5) == ch



def test_encrypt_basic_lowercase():
    assert encrypt("abc", 1) == "bcd"


def test_encrypt_basic_uppercase():
    assert encrypt("ABC", 1) == "BCD"


def test_encrypt_mixed_case_preserved():
    assert encrypt("Hello", 3) == "Khoor"


def test_encrypt_wraps_around_alphabet():
    assert encrypt("xyz XYZ", 3) == "abc ABC"


def test_encrypt_keeps_non_letters():
    assert encrypt("Hello, World! 123", 3) == "Khoor, Zruog! 123"


def test_encrypt_empty_string():
    assert encrypt("", 5) == ""


def test_encrypt_zero_shift_is_identity():
    assert encrypt("Any text, 42!", 0) == "Any text, 42!"


def test_encrypt_shift_26_is_identity():
    assert encrypt("Any text", 26) == "Any text"


def test_encrypt_large_shift_equals_modulo():
    assert encrypt("abc", 27) == encrypt("abc", 1)


def test_encrypt_negative_shift():
    assert encrypt("def", -3) == "abc"


def test_encrypt_full_alphabet():
    lower = string.ascii_lowercase
    assert encrypt(lower, 13) == "nopqrstuvwxyzabcdefghijklm"


def test_encrypt_non_latin_letters_unchanged():
    assert encrypt("Привет, abc", 1) == "Привет, bcd"



def test_decrypt_basic():
    assert decrypt("Khoor, Zruog!", 3) == "Hello, World!"


def test_decrypt_wraps_around():
    assert decrypt("abc", 3) == "xyz"


def test_decrypt_empty_string():
    assert decrypt("", 7) == ""


def test_decrypt_zero_shift():
    assert decrypt("Text", 0) == "Text"


def test_decrypt_negative_shift_is_encrypt():
    assert decrypt("abc", -2) == encrypt("abc", 2)



@pytest.mark.parametrize("k", [-30, -1, 0, 1, 3, 13, 26, 100])
def test_is_reversible_true_for_various_shifts(k):
    assert is_reversible("The Quick Brown Fox, 123!", k) is True


def test_is_reversible_empty_string():
    assert is_reversible("", 4) is True


def test_is_reversible_non_latin_text():
    assert is_reversible("Привет, мир!", 5) is True



def test_only_letters_shifted_shifts_letters_only():
    assert only_letters_shifted("a1 B2!", 2) == "c1 D2!"


def test_only_letters_shifted_equals_encrypt():
    text = "Mixed Case, punctuation... and 42"
    assert only_letters_shifted(text, 7) == encrypt(text, 7)


def test_only_letters_shifted_empty_string():
    assert only_letters_shifted("", 3) == ""


def test_round_trip_all_shifts():
    text = "Round Trip Test, 2024!"
    for k in range(-52, 53):
        assert decrypt(encrypt(text, k), k) == text
