from __future__ import annotations

import pytest

from sorry import UnprovenObligation, sorry, unfinished


def test_sorry_raises_with_reason():
    with pytest.raises(UnprovenObligation) as ei:
        sorry("not done")
    assert "not done" in str(ei.value)


def test_sorry_renders_metadata():
    with pytest.raises(UnprovenObligation) as ei:
        sorry("nope", issue="AG-27", owner="me", expires="2099-01-01", basis="theorem")
    msg = str(ei.value)
    assert "AG-27" in msg
    assert "owner=me" in msg
    assert "expires=2099-01-01" in msg
    assert "basis=theorem" in msg


def test_sorry_marks_expired_when_past():
    with pytest.raises(UnprovenObligation) as ei:
        sorry("stale", expires="1999-01-01")
    assert "EXPIRED on 1999-01-01" in str(ei.value)


def test_sorry_rejects_malformed_expires():
    with pytest.raises(UnprovenObligation) as ei:
        sorry("bad date", expires="not-a-date")
    assert "invalid expires" in str(ei.value)


def test_sorry_rejects_non_string_expires():
    with pytest.raises(UnprovenObligation) as ei:
        sorry("bad type", expires=20260601)  # type: ignore[arg-type]
    assert "invalid expires" in str(ei.value)


def test_unfinished_does_not_raise_at_decoration():
    @unfinished("later", expires="2099-01-01")
    def f(x):
        return x

    # Decoration succeeded; metadata attached.
    assert f.__sorry_metadata__.reason == "later"
    assert f.__sorry_metadata__.expires == "2099-01-01"


def test_unfinished_raises_when_called():
    @unfinished("later", issue="X-1")
    def f():
        return 42

    with pytest.raises(UnprovenObligation) as ei:
        f()
    assert "later" in str(ei.value)
    assert "X-1" in str(ei.value)


def test_unfinished_rejects_malformed_expires_at_decoration_time():
    with pytest.raises(UnprovenObligation):
        @unfinished("oops", expires="garbage")
        def f():
            return 1


def test_unfinished_preserves_name():
    @unfinished("later")
    def really_specific_name():
        return 1

    assert really_specific_name.__name__ == "really_specific_name"
