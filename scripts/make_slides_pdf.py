#!/usr/bin/env python3
"""Render a Aquinas slide deck (templates/slides-deck.html) to a PDF, one slide per Letter landscape page.

Usage: python3 scripts/make_slides_pdf.py deck.html deck.pdf [--format Letter|A4] [--png-preview DIR]

A thin wrapper over make_pdf.py. The deck's print stylesheet sets the landscape page size, hides every
answer and shows the answer-key slides after a page break, so the wrapper only passes the arguments through.
"""
import subprocess
import sys
from pathlib import Path

if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
    print(__doc__)
    sys.exit(0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2)
sys.exit(subprocess.call([sys.executable, str(Path(__file__).with_name("make_pdf.py")), *sys.argv[1:]]))
