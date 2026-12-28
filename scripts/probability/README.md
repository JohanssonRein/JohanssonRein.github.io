# Basics of Measure Theory

Run these commands from the repository root with Python 3.10+ and the site's locked pnpm dependencies installed.

```powershell
python scripts/probability/convert.py
pnpm run build
python scripts/probability/check.py
pnpm exec astro preview --host 127.0.0.1 --port 4382
```

Edit section1.tex here. Regeneration overwrites the ten content/posts/probability-1-*.mdx files and the marked block in content/notes/probability2.md. Keep subsection order stable to preserve URLs. The exercises follow 1.10. Check the publication date in convert.py before release.

This parser targets the Chapter 1 conventions. Update Formula.astro for changes to main.tex macros and Chapter.astro for changes to statement colours. The two figure files are public/probability/dn.jpg and mon.jpg. The source repeats fig:placeholder, so figures use distinct sequential HTML IDs. Extend the figure mapping before adding more images. New LaTeX environments, nested commands and changes to chapter structure may require parser changes.

The checks compare the KaTeX annotations with generated MDX, resolve references and count proofs, figures, remarks and statement titles. They do not verify mathematical correctness.
