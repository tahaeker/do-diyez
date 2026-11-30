"""VocalScope Aşama 3 için düzenlenebilir UML şekillerini üretir.

Şekil işlevleri ``tools/uml/`` paketindedir. Kullanım::

    python tools/render_uml.py                  # tüm şekiller → docs/tasarim/uml
    python tools/render_uml.py --only 04,E01    # yalnız seçilen kodlar
    python tools/render_uml.py --out /tmp/uml   # başka klasöre yaz
    python tools/render_uml.py --strict         # lint uyarısı varsa çıkış kodu 1
"""

import argparse
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from uml import FAMILY_ORDER, core  # noqa: E402


def collect():
    """Aile sırasıyla ``[(kod, işlev)]`` döndürür; aynı kod iki kez tanımlıysa hata verir."""
    ordered, seen = [], {}
    for family in FAMILY_ORDER:
        figures = importlib.import_module(f"uml.{family}").FIGURES
        for code in sorted(figures):
            if code in seen:
                raise SystemExit(f"hata: {code} kodu hem {seen[code]} hem {family} ailesinde tanımlı")
            seen[code] = family
            ordered.append((code, figures[code]))
    return ordered


def main(argv=None):
    parser = argparse.ArgumentParser(description="VocalScope UML SVG şekillerini üretir.")
    parser.add_argument("--only", help="virgülle ayrılmış şekil kodları, ör. 04,04b,E01")
    parser.add_argument("--out", help="çıktı klasörü (varsayılan docs/tasarim/uml)")
    parser.add_argument("--strict", action="store_true", help="lint uyarısında sıfırdan farklı çıkış")
    args = parser.parse_args(argv)
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    except (AttributeError, ValueError):
        pass

    figures = collect()
    if args.only:
        wanted = [c.strip() for c in args.only.split(",") if c.strip()]
        known = {code for code, _ in figures}
        unknown = [c for c in wanted if c not in known]
        if unknown:
            parser.error(f"bilinmeyen şekil kodu: {', '.join(unknown)} (bilinen: {', '.join(sorted(known))})")
        figures = [(code, fn) for code, fn in figures if code in wanted]
    core.set_target(args.out)
    core.set_strict(args.strict)
    core.reset_lint()
    for _, render in figures:
        render()
    count = core.lint_warning_count()
    if count:
        print(f"{len(figures)} şekil üretildi, {count} lint uyarısı.", file=sys.stderr)
        if args.strict:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
