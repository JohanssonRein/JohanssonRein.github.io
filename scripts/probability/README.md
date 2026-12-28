# Probability Theory I · Chapters 1 and 2

Run these commands from the repository root with Python 3.10+ and the site's locked pnpm dependencies installed.

```powershell
python scripts/probability/convert.py
pnpm run build
python scripts/probability/check.py
pnpm exec astro preview --host 127.0.0.1 --port 4382
```

Edit section1.tex or section2.tex here. Regeneration overwrites all 18 probability posts and the two marked blocks in content/notes/probability2.md. Keep subsection order stable to preserve URLs. The exercises follow 1.10 and 2.8. Check the publication date in convert.py before release.

This parser targets the first two chapters. Update Formula.astro for changes to main.tex macros and Chapter.astro for changes to statement colours. The three figures are dn.jpg, mon.jpg and markov.png in public/probability/. The source repeats fig:placeholder, so figures use distinct sequential HTML IDs. Extend the figure mapping before adding more images. New LaTeX environments, nested commands and changes to chapter structure may require parser changes.

For an additional prose comparison, run python scripts/probability/audit.py with beautifulsoup4 installed. It compares alphabetic word sequences after stripping math, markup, and generated labels and returning footnotes to their source positions. It ignores punctuation and numbers.

The checks compare the KaTeX annotations with generated MDX, resolve references and count proofs, figures, remarks and statement titles. They do not verify mathematical correctness.

