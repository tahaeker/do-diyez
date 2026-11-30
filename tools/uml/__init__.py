"""VocalScope UML şekil paketi.

- ``core``: palet, ``Diagram``, ortak çizim yardımcıları, lint.
- ``c4``: C4 modeli yardımcıları.
- ``behavior``, ``structural``, ``interaction``, ``data``: şekil aileleri. Her biri
  ``FIGURES = {"kod": işlev}`` sözlüğü verir; kod SVG dosya adıdır (ör. "04", "04b", "E03").
"""

FAMILY_ORDER = ("behavior", "structural", "interaction", "data")
