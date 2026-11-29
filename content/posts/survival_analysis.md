---
title: "Statistical Inference for Survival Data"
description: "An Introduction to Survival Analysis"
publishDate: "2026-11-28"
tags: ["statistics", "survival analysis"]
draft: true
---

Suppose we follow patients from the start of remission until relapse. Some relapse during follow-up. Others are still in remission when the study ends. For the latter group, we know how long remission had lasted by their last observation. We do not know its full duration. How can we use that partial information to estimate the chance of remaining in remission?

*Adapted from my report on statistical inference for survival data.*

## What do we actually observe?

A **time to event** is the elapsed time from a specified origin to a specified event. The origin might be the start of remission, and the event might be relapse or death. The word *survival* refers here to remaining free of whatever event we defined.

| Observation | What we learn about the event time $T$ |
| --- | --- |
| Exact event at time $t$ | $T=t$. |
| Right censoring at time $c$ | The participant was event-free through follow-up, so $T>c$. |
| Left censoring at time $c$ | The event had already occurred by the first assessment, so $T\le c$. |
| Interval censoring between $l$ and $r$ | The event occurred between two assessments, so $l<T\le r$. |

With right censoring, we record $X=\min(T,C)$, where $C$ is the censoring time, and an event indicator $\delta=\mathbf 1\{T\le C\}$. Two patients may both have $X=8$ weeks and contribute different information. If $\delta=1$, we observed the event at week 8. If $\delta=0$, we observed at least eight event-free weeks.

**Left truncation**, also called delayed entry in this setting, changes who enters the dataset. If we start the clock at diagnosis but recruit patients later, only those still event-free at recruitment can join. A participant who enters at week 5 contributes to the risk set from entry onward. Counting them as observed and at risk from diagnosis would add person-time during which they had to remain event-free to be included.

## Survival and hazard

The **survival function** $S(t)=P(T>t)$ is the probability of remaining event-free past time $t$. It answers a question about the whole population at the start of follow-up. The **hazard** answers a different question: among those who have made it to time $t$ event-free, how quickly are events occurring right now?

$$
h(t)=\lim_{\Delta\downarrow0}
\frac{P(t\le T<t+\Delta\mid T\ge t)}{\Delta}.
$$

A hazard is a rate. If time is measured in weeks, its units are per week. For a small $\Delta$, the conditional event probability over that interval is approximately $h(t)\Delta$. For a continuous event time with density $f$, $h(t)=f(t)/S(t)$. Integrating the rate gives the **cumulative hazard**:

$$
H(t)=\int_0^t h(u)\,du,
\qquad S(t)=\exp\{-H(t)\}.
$$

If we specify a parametric model, an exact event at $x$ contributes the density $f(x)$ to the event-time likelihood. A right-censored observation contributes $S(x)$, because its information is that the event time exceeds $x$. Under independent censoring, these contributions combine as $f(x)^\delta S(x)^{1-\delta}$. With delayed entry at $l$, the corresponding contribution is divided by $S(l)$ because the participant was observed only after surviving to entry.

## Building a survival curve from risk sets

A **risk set** is the group under observation and still eligible to experience the event just before a given time. A life table organizes these counts into intervals. When we have individual event times, the Kaplan–Meier estimator updates the survival curve at each distinct event time.

Let $n_j$ be the size of the risk set just before $t_j$, and let $d_j$ be the number of events at $t_j$. The estimated probability of getting past $t_j$, conditional on having reached it, is $1-d_j/n_j$. Multiplying those conditional probabilities gives

$$
\widehat S_{\mathrm{KM}}(t)=
\prod_{t_j\le t}\left(1-\frac{d_j}{n_j}\right).
$$

If six people are at risk and one experiences the event, the curve is multiplied by $5/6$. If one person is then censored, the curve stays at $5/6$. The censored person leaves the risk set, so the next event occurs among four people. That event multiplies the curve by $3/4$, bringing the estimate to $5/8$. When events and censorings share a recorded time, the usual convention counts the events before removing the censorings.

<aside style="border-inline-start:4px solid #0d9488;background:rgba(13,148,136,.14);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.35rem">
<strong>Try this.</strong> Step through the six-person example below. Then treat the week-3 observation as an event and replay. The risk set shrinks in both versions, but only an event changes the curve at week 3.
</aside>

<iframe src="/posts-assets/survival-data/kaplan-meier.html" title="Interactive Kaplan–Meier example" height="610" width="640" loading="lazy" style="display:block;width:100%;border:0;border-radius:.6rem"></iframe>

[Open the Kaplan–Meier demo on its own](/posts-assets/survival-data/kaplan-meier.html)

The usual Kaplan–Meier analysis assumes censoring is independent of the event time within the group being analyzed. If people with worsening symptoms tend to leave follow-up early, the remaining risk set can give an overly optimistic picture. Also pay attention to the far right of a curve. A single event in a small risk set can produce a large step, and a flat tail can reflect limited follow-up. **Greenwood’s formula** estimates the variance of the curve by accumulating the contributions of the event times, with each term depending on both $d_j$ and $n_j$.

### Nelson–Aalen and Aalen–Johansen

The **Nelson–Aalen estimator** estimates cumulative hazard by adding risk-set increments:

$$
\widehat H_{\mathrm{NA}}(t)=\sum_{t_j\le t}\frac{d_j}{n_j}.
$$

Kaplan–Meier multiplies conditional survival probabilities, whereas Nelson–Aalen adds increments of cumulative hazard. The estimate $\exp(-\widehat H_{\mathrm{NA}})$ is often close to Kaplan–Meier when $d_j/n_j$ is small, because $\log(1-x)\approx-x$ for small $x$. The Nelson–Aalen curve accumulates hazard over time. Its height does not give the instantaneous event rate.

The same risk-set idea extends to **multi-state models**. In a healthy–diseased–dead model, a person can leave the healthy state by developing disease or by dying first. The **Aalen–Johansen estimator** replaces each scalar step with a transition matrix. Its off-diagonal entry for a move from state $g$ to state $h$ is the number of those transitions divided by the number at risk in state $g$. Multiplying the matrices in time order gives estimated transition probabilities. In counting-process notation, the Nelson–Aalen increments are written $dN(t)/Y(t)$, where $N(t)$ counts observed events and $Y(t)$ is the current number at risk. The notation makes explicit why every increment needs a denominator.

## Comparing groups with the log-rank test

The **log-rank test** compares observed events with the numbers expected if both groups had the same survival experience. At an event time $t_j$, suppose there are $n_{1j}$ people at risk in group 1 and $n_j$ overall, with $d_j$ total events. Under the null, group 1’s expected number of events is

$$
e_{1j}=d_j\frac{n_{1j}}{n_j}.
$$

If a group accounts for half the risk set, it is expected to account for half the events at that time. With $d_{1j}$ observed events in that group, the test adds up $d_{1j}-e_{1j}$ across event times. Conditional on the risk-set sizes and total events at a given time, the null event allocation is hypergeometric. Dividing the squared sum of observed-minus-expected counts by its estimated variance gives a statistic compared with a chi-square distribution with one degree of freedom for two groups. A small $p$-value supports a difference in survival experience. An ordinary log-rank test can have low power when the curves cross and differences at early and late times cancel.

### Example: leukemia remission

My report used remission data from 42 children with leukemia, 21 assigned to 6-mercaptopurine (6-MP) and 21 to placebo. The Kaplan–Meier figure shows the estimated probability of remaining in remission. The Nelson–Aalen figure shows cumulative hazard for the study event. The estimated remission curve is higher for 6-MP, and the cumulative hazard is lower.

![Kaplan–Meier remission curves for 6-MP and placebo with confidence intervals](/posts-assets/survival-data/remission-km.png)

![Nelson–Aalen cumulative hazard curves for 6-MP and placebo](/posts-assets/survival-data/remission-na.png)

At week 1, each group had 21 children at risk and two events occurred, both in the placebo group. Under the null, the expected count for 6-MP was $2(21/42)=1$. Its contribution to observed minus expected is therefore $0-1=-1$. The full test repeats this comparison using the changing risk set at each distinct event time.

## Cox regression and hazard ratios

Kaplan–Meier curves describe groups. A **Cox proportional hazards model** lets us compare participants while accounting for measured covariates:

$$
h(t\mid z)=h_0(t)\exp(z^\top\beta).
$$

Here $h_0(t)$ is an unspecified baseline hazard, and $z$ can contain treatment and other variables. For two participants with covariates $z_a$ and $z_b$, the hazard ratio is $\exp\{(z_a-z_b)^\top\beta\}$. The baseline cancels, so the model assumes the ratio is constant over time for fixed covariates. A hazard ratio of $0.7$ means a 30% lower instantaneous event rate among participants who are still at risk at that time. A probability of experiencing the event over a specified period requires more information.

At an event time with one event, the model assigns each person in the risk set a relative weight $\exp(z_i^\top\beta)$. The partial likelihood compares the weight of the person who experienced the event with the sum of those weights over the risk set. This is how Cox regression learns about $\beta$ without specifying the shape of $h_0(t)$. The risk set ties the methods together: Kaplan–Meier uses it to estimate survival, the log-rank test uses it to allocate expected events, and Cox regression uses it to compare covariate profiles.

## Further reading

- Kaplan, E. L., and Meier, P. (1958). *Nonparametric Estimation from Incomplete Observations*.
- Cox, D. R. (1972). *Regression Models and Life-Tables*.
- Klein, J. P., and Moeschberger, M. L. *Survival Analysis: Techniques for Censored and Truncated Data*.
- Fleming, T. R., and Harrington, D. P. *Counting Processes and Survival Analysis*.
