# MATH 325

Edit main.tex here. The site build calls python scripts/pde/convert.py --math325, which regenerates chapters.json and the math325 posts. Preserve section and subsection order for stable URLs. Add a subsection and its text to a pending chapter to give it a page.

Images live under public/math325. The capacitor diagram uses circuit.svg in place of the circuitikz environment. Update the SVG when changing the circuit. The converter recognizes bold Solution headings and closes them at the next example, theorem, vertical spacer or subsection boundary.

After building, run python scripts/math325/check.py with Beautiful Soup installed. Update expected totals when adding material.
