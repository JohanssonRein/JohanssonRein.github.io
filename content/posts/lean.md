---
academicTypography: true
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
import Mathlib

example (a b : ℝ) (h : a+1<b) : a<b := by
  linarith
```
Let me decode the above expression carefully:

* `(a b: ℝ)` is our assumption, where we assume $a,b$ are real numbers;
* ` (h : a+1<b)` is our hypothesis, where `h` stands for the hypothesis, and the content is `a+1<b`;
* `... : a<b` means we want to prove $a<b$, i.e our desired result.
* ` := by ` is the way we will construct our proof. In this example the proof can be done by `linarith`, which attempts to find a contradiction between hypotheses that are *linear (in)equalitiesis*.
 It is a built-in feature called *tactics*, where you read more about it [here](https://leanprover-community.github.io/mathlib4_docs/tactics.html#Mathlib.Tactic.linarith) (this page also has documentations for other tactics)


Okay, once we have the code, how does the computer know if the proof is correct or not? After writing down the code above, go to `Lean Infoview` (in VS code) or on the side menu (the web editor),
and click on the last line of the code, where we should see the following:

![The output of lean](/images/lean/lean_ex1.png)


The `Goals accomplished` means that `lean` has successfully checked the proof. Of course, if our proof is wrong then it will display something else. For example, if we write the following code

```lean
example (a b c : ℝ) (h : a + c > b + c) : a < b := by
  exact (add_lt_add_iff_right c).mp h
```

where we are trying to prove that for real numbers $a,b,c$, if $a+c>b+c$ then $a<b$, which is clearly false. In this case, we should see the following:

![The output of lean](/images/lean/lean_ex2.png)


The last line of code

```lean
exact (add_lt_add_iff_right c).mp h
```
can be interpreted as follow:

* `exact e` is another built-in tactics (see [here](https://leanprover-community.github.io/mathlib4_docs/tactics.html#Lean.Parser.Tactic.exact) for more detailed explaination) that closes the main goal if its target type matches that of `e`, i.e, it finishes the current goal (proof) if `e` is already a proof of what we are trying to prove. The easiest example I can think of is

```lean
example (a b : ℝ) (h : a > b) : a > b := by
  exact h
```
where "`e`" is exactly our hypothesis `h`, so the above argument is true.

* `add_lt_add_iff_right c` is a built-in function (theorem) that says $x+c<y+c$ if and only if $x<y$.
* `.mp` takes the forward direction of that equivalence. It turns a proof of $x+c<y+c$ into a proof of $x<y$.















