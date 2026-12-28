# Probability Theory I · Chapters 1–3

The website build regenerates the probability pages before Astro runs. Saving a solution to master on GitHub triggers deployment. For a local preview, run these commands from the repository root with Python 3.10+ and the site's locked pnpm dependencies installed.

```powershell
pnpm run build
python scripts/probability/check.py
pnpm exec astro preview --host 127.0.0.1 --port 4383
```

Edit section1.tex, section2.tex or section3.tex here. Regeneration overwrites all 21 probability sections and two exercise pages and the three marked blocks in content/notes/probability2.md. Keep subsection order stable to preserve URLs. The exercises follow 1.10 and 2.8. Check the publication date in convert.py before release.

The lectureNote flag keeps sections out of blog listings while preserving direct URLs. Chapter 3 opens with the introductory definition in 3.1. Its stale prop:4.6 reference points to prop:2.21. The proof ending in a dangling inequality is marked incomplete until the source is finished.

This parser targets the first three chapters. Update Formula.astro for changes to main.tex macros and Chapter.astro for changes to statement colours. The three figures are dn.jpg, mon.jpg and markov.png in public/probability/. The source repeats fig:placeholder, so figures use distinct sequential HTML IDs. Extend the figure mapping before adding more images. New LaTeX environments, nested commands and changes to chapter structure may require parser changes.

For an additional prose comparison, run python scripts/probability/audit.py with beautifulsoup4 installed. It compares alphabetic word sequences after stripping math, markup, and generated labels and returning footnotes to their source positions. It ignores punctuation and numbers.

The checks compare the KaTeX annotations with generated MDX, resolve references and count proofs, figures, remarks and statement titles. They do not verify mathematical correctness.


## Adding a solution

Open solutions1.tex or solutions2.tex. The number in brackets matches the top-level exercise number. Remove the three leading percent signs from that block and replace the placeholder with your LaTeX. Keep the opening and closing lines. Then rerun the commands above.

Each active solution appears below its exercise in a collapsed “See the solution” panel. Commented blocks produce no HTML. The converter never overwrites the solutions files. If you reorder exercises, update the bracketed numbers to match. Keep private drafts outside the public repository because comments in tracked files are visible on GitHub.
