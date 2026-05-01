from __future__ import annotations

from datetime import date, timedelta

from sorry._scanner import scan_source


def _only(obs):
    assert len(obs) == 1, obs
    return obs[0]


def test_detects_direct_import_runtime_call():
    src = """
from sorry import sorry

def f():
    return sorry("nope", issue="AG-1")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.marker_kind == "runtime"
    assert o.target == "sorry"
    assert o.reason == "nope"
    assert o.issue == "AG-1"
    assert o.status == "open"


def test_detects_aliased_callable_import():
    src = """
from sorry import sorry as s

def f():
    s("nope")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.target == "sorry"
    assert o.reason == "nope"


def test_detects_aliased_decorator_import():
    src = """
from sorry import unfinished as pending

@pending("later", issue="AG-2")
def f():
    ...
"""
    o = _only(scan_source(src, "x.py"))
    assert o.marker_kind == "decorator"
    assert o.target == "unfinished"
    assert o.issue == "AG-2"


def test_detects_module_import_attribute_call():
    src = """
import sorry as py_sorry

def f():
    py_sorry.sorry("nope")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.target == "sorry"
    assert o.marker_kind == "runtime"


def test_detects_module_import_decorator():
    src = """
import sorry

@sorry.unfinished("later")
def f():
    ...
"""
    o = _only(scan_source(src, "x.py"))
    assert o.target == "unfinished"
    assert o.marker_kind == "decorator"


def test_ignores_unrelated_function_named_sorry():
    src = """
def sorry_about_that():
    return 1

def caller():
    return sorry_about_that()
"""
    assert scan_source(src, "x.py") == []


def test_ignores_local_function_named_sorry_when_not_imported():
    src = """
def sorry(reason):
    return reason

def caller():
    return sorry("hi")
"""
    assert scan_source(src, "x.py") == []


def test_flags_nonliteral_reason_invalid():
    src = """
from sorry import sorry

REASON = "nope"

def f():
    sorry(REASON)
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "invalid"
    assert "non-literal reason" in (o.invalid_reason or "")


def test_flags_nonliteral_metadata_invalid():
    src = """
from sorry import sorry

issue_var = "X"

def f():
    sorry("nope", issue=issue_var)
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "invalid"
    assert "non-literal issue" in (o.invalid_reason or "")


def test_flags_malformed_expires_invalid():
    src = """
from sorry import sorry

def f():
    sorry("nope", expires="not-a-date")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "invalid"
    assert "malformed expires" in (o.invalid_reason or "")


def test_marks_expired_when_today_past_expires():
    src = """
from sorry import sorry

def f():
    sorry("stale", expires="1999-01-01")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "expired"
    assert o.expires == "1999-01-01"


def test_open_when_expires_in_future():
    future = (date.today() + timedelta(days=30)).isoformat()
    src = f"""
from sorry import sorry

def f():
    sorry("fresh", expires="{future}")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "open"


def test_open_today_is_still_valid():
    today = date.today().isoformat()
    src = f"""
from sorry import sorry

def f():
    sorry("today", expires="{today}")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "open"


def test_decorator_call_not_double_recorded_as_runtime():
    src = """
from sorry import unfinished

@unfinished("later")
def f():
    ...
"""
    obs = scan_source(src, "x.py")
    assert len(obs) == 1
    assert obs[0].marker_kind == "decorator"


def test_runtime_and_decorator_in_same_file():
    src = """
from sorry import sorry, unfinished

@unfinished("a")
def g():
    ...

def f():
    return sorry("b")
"""
    obs = scan_source(src, "x.py")
    kinds = sorted((o.marker_kind, o.reason) for o in obs)
    assert kinds == [("decorator", "a"), ("runtime", "b")]


def test_bare_decorator_without_call_is_invalid():
    src = """
from sorry import unfinished

@unfinished
def f():
    ...
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "invalid"
    assert o.marker_kind == "decorator"


def test_unknown_keyword_is_invalid():
    src = """
from sorry import sorry

def f():
    sorry("nope", priority="high")
"""
    o = _only(scan_source(src, "x.py"))
    assert o.status == "invalid"
    assert "unknown keyword" in (o.invalid_reason or "")
