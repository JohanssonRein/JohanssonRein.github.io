---
title: "Introduction to LEAN Programming"
description: "I found this programming language very interesting and I think it is benefical to learn"
publishDate: "4 December 2026"
tags: ["LEAN Programming","proofs"]
updatedDate: 4 December 2026
pinned: true
---

I recently came across the LEAN programming language, which I found very interesting and useful. In this post I would like to share some of my thoughts and understanding of this programming language.

In short, LEAN is a **functional programming language** (OCaml is one example of functional programming language).


To set up lean, you can either go to the [web editor](https://live.lean-lang.org/?from=lean), or download lean extension from VS code ([link here](https://lean-lang.org/install/)). I won't spend too much paragraph on how to set up
`lean`. Instead I want to use a few examples to demonstrate how we can use this programming language.

You may have heard about the proof on Generalised Riemann Hypothesis (GRH), where the author used lean to check the proofs. How does that work though?

Think about the easiest example, if $a,b$ are real numbers, and $a+1<b$, how can we prove $a<b$? In `lean`, this can be done by the following:

```lean
example (a b : \R) (h : a+1<b) : a<b := by
  linarith
```
Let me decode the above expression carefully:

* `(a b: \R)` is our assumption, where we assume $a,b$ are real numbers;
* ` (h : a+1<b)` is our hypothesis, where `h` stands for the hypothesis, and the content is `a+1<b`;
* `... : a<b` means we want to prove $a<b$, i.e our desired result.
* ` := by ` is the way we will construct our proof. In this example the proof can be done by `linarith`, which attempts to find a contradiction between hypotheses that are *linear (in)equalitiesis*.
 It is a built-in feature called *tactics*, where you read more about it [here](https://leanprover-community.github.io/mathlib4_docs/tactics.html#Mathlib.Tactic.linarith) (this page also has documentations for other tactics)


