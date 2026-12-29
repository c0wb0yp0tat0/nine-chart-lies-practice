"""
FA_audit_noplot.py — FORK-APPLICATION leg additive extension (2026-12-29).

ADDED BY FORK-APPLICATION on OUR fork c0wb0yp0tat0/nine-chart-lies-practice.
NOT part of Kamrun Nahar's original article code. MIT licence: see LICENSE
(Copyright (c) 2026 Kamrun Nahar); the original MIT notice is kept verbatim
and applies to this addition too. No original file was modified.

WHY THIS FILE EXISTS (the disclosed audit.py PIL quirk + a three-flag gap):
On this seat the inherited PYTHONPATH points at a Python 3.14 venv whose PIL
has no _imaging extension, so `from matplotlib.container import ...` at the top
of the repo's own audit.py fails with
  ImportError: cannot import name '_imaging' from 'PIL'
and `python3 audit.py` exits 1. With a clean PYTHONPATH the original audit.py
runs fine (rc 0) and prints two of the three flags, but its demo never
exercises the "y axis runs upside down" flag that README.md:43 advertises.

This additive script imports the repo's OWN audit_axes() and QUESTIONS (no
arithmetic reimplemented), installs a harmless matplotlib.container stub only
when the real import is broken, and runs all three auditor arms on duck-typed
axes with no chart rendering. It therefore runs in BOTH environments and makes
the README's "flags truncated bars, flipped axes, missing error bars" claim
runnable. Stdlib only.

Run: python FA_audit_noplot.py   (or: python3 FA_audit_noplot.py)
"""
import sys
import types

try:
    from matplotlib.container import BarContainer, ErrorbarContainer
    STUB = False
except ImportError:
    # Harmless, explicitly disclosed substitute: audit.py only needs the two
    # container classes for isinstance() checks against ax.containers.
    STUB = True
    mpl = types.ModuleType("matplotlib")
    cont = types.ModuleType("matplotlib.container")
    class BarContainer: pass
    class ErrorbarContainer: pass
    cont.BarContainer = BarContainer
    cont.ErrorbarContainer = ErrorbarContainer
    mpl.container = cont
    sys.modules.setdefault("matplotlib", mpl)
    sys.modules["matplotlib.container"] = cont

from audit import audit_axes, QUESTIONS   # the repo's own, unmodified code


class Axis:
    """Duck-typed stand-in for the two methods audit_axes actually uses."""
    def __init__(self, containers, ylim):
        self.containers = containers
        self._ylim = ylim
    def get_ylim(self):
        return self._ylim


def marker(cls):
    """A bare instance of the SAME class audit.py checks with isinstance().

    Real matplotlib container classes subclass tuple and need arguments; we
    only need class identity (no chart is rendered), so fall back to
    object.__new__ when the normal constructor asks for drawing arguments.
    """
    try:
        return cls([])          # real matplotlib containers subclass tuple
    except TypeError:
        return cls()            # the harmless stub class takes no arguments


def main():
    print("matplotlib.container stub used:", STUB)
    print("=== 1  the deck's slide one (truncated bars, no error bars) ===")
    slide_one = Axis([marker(BarContainer)], (75, 81))
    for flag in audit_axes(slide_one):
        print("FLAG:", flag)
    print("=== 2  flipped y axis, error bars present ===")
    flipped = Axis([marker(ErrorbarContainer)], (81, 75))
    for flag in audit_axes(flipped):
        print("FLAG:", flag)
    print("=== 3  honest chart (bars, error bars, zero baseline) ===")
    honest = Axis([marker(BarContainer), marker(ErrorbarContainer)], (0, 100))
    flags = audit_axes(honest)
    print("flags:", flags if flags else "none (clean)")
    all_flags = [f for ax in (slide_one, flipped) for f in audit_axes(ax)]
    print("=== the three machine-spottable lies, all exercised ===")
    for i, flag in enumerate(sorted(set(all_flags)), 1):
        print("lie %d: %s" % (i, flag))
    print("=== the nine questions a machine cannot ask ===")
    for i, q in enumerate(QUESTIONS, 1):
        print("%d. %s" % (i, q))


if __name__ == "__main__":
    main()
