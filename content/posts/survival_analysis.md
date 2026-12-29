---
academicTypography: true
title: "An Introduction to Survival Analysis"
description: "An Introduction to Survival Analysis"
publishDate: "2026-01-10"
tags: ["statistics", "survival analysis"]
draft: false
updatedDate: 28 November 2026
---

Suppose we follow patients from the start of remission until relapse. Some relapse during follow-up. Others are still in remission when the study ends. For the latter group, we only know how long remission had lasted by their last observation, and we do not know its full duration. How can we use that partial information to estimate the chance of remaining in remission?

*Adapted from my report on statistical inference for survival data. I also gave a talk on survival analysis at the 2026 SUMM conference in Montreal. The slides of my talk is available [here](/files/survival_analysis_talk.pdf). I also recorded my talk, which is available [on YouTube](https://youtu.be/VrINiS_dOF4?si=B7EmRSw-lZfpy2Ks). To see my original report, go [here](/files/MATH_470_Report/pdf), to see a shorter report, go [here](files/Intro_to_Survival_Analysis.pdf)*.

## Censoring and Truncation

Survival analysis studies **time to event**, which is the elapsed time from a specified origin to a specified event. The origin might be the start of remission, and the event might be relapse or death. The word *survival* refers here to remaining free of whatever event we defined.

Time-to-event data often presents characteristic features known as *censoring* and *truncation*. In short, censoring occurs when the observation is incompletely determined for some subjects, and truncation occurs when only a group of chosen individuals are observed and the rest are systematically excluded from the study.

| Observation | What we learn about the event time $T$ |
| --- | --- |
| Exact event at time $t$ | $T=t$. |
| Right censoring at time $c$ | The participant was event-free through follow-up, so $T>c$. |
| Left censoring at time $c$ | The event had already occurred by the first assessment, so $T\le c$. |
| Interval censoring between $l$ and $r$ | The event occurred between two assessments, so $l<T\le r$. |

Let us take a look at 3 examples:

<aside style="border-inline-start:4px solid #0891b2;background:rgba(6,182,212,.13);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.1rem">
  <strong>Right censoring · Survival after kidney transplantation</strong><br>
  From 1982 to 1992, researchers followed 863 kidney transplant recipients at the Ohio State University transplant center. The longest follow-up was 9.47 years. For a patient who was alive at their last follow-up, we know their survival time exceeded that patient's follow-up time.
</aside>

<aside style="border-inline-start:4px solid #0891b2;background:rgba(6,182,212,.13);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.1rem">
  <strong>Left censoring · Age at first marijuana use</strong><br>
  In 1978, Turnbull and Weiss studied first marijuana use among California high school boys. Some reported having used it before the interview but could not recall when. Their age at the interview gives an upper bound on their age at first use.
</aside>

<aside style="border-inline-start:4px solid #0891b2;background:rgba(6,182,212,.13);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.1rem">
  <strong>Interval censoring · Pregnancy between interviews</strong><br>
  From 1979 to 1988, the National Longitudinal Survey of Youth interviewed a random sample of young women annually. Participants were asked about pregnancies since their previous interview. When the exact date is unavailable, a report places the pregnancy’s onset between two interviews.
</aside>

For the simplicity of this post, let us only consider right censoring.

With right censoring, we record $X=\min(T,C)$, where $C$ is the censoring time, and an event indicator $\delta=\mathbf 1\{T\le C\}$. Two patients may both have $X=8$ weeks but they contribute different information, depending on what $\delta$ is: If $\delta=1$, we observe the event (death, for example) at week 8. If $\delta=0$, then the individual is cencored, and we only know it survives beyond week $8$. *We don't know how far they survive beyond week 8, maybe another 20 years, or another 2 days*.


## Parametric Inference for Survival Data

The **survival function** of a non-negative random variable is defined as follow:

$$
S(t)=P(T>t) = 1-F(t) = \int_t^{\infty} f(x) dx.
$$

It is the *probability of survival* at time $t$.  Another definition is the The **hazard function**, which answers a different question: among those who have made it to time $t$, how quickly are events occurring right now?
*i.e, given I am still alive now, what is the probability I die instantly after I said this?*

The hazard function $h(x)$ is defined by

$$
h(t)=\lim_{\Delta\downarrow0}
\frac{P(t\le T<t+\Delta\mid T\ge t)}{\Delta}.
$$

A hazard is a rate (with units). If time is measured in weeks, its units are per week. For a small $\Delta$, the conditional event probability over that interval is approximately $h(t)\Delta$. For a continuous event time with density $f$, we infact have $h(t)=f(t)/S(t)$. Integrating the rate gives the **cumulative hazard**:

$$
H(t)=\int_0^t h(u)\,du,
\qquad S(t)=\exp\{-H(t)\}.
$$

If we specify a parametric model, an exact event at $x$ contributes the density $f(x)$ to the event-time likelihood. A right-censored observation contributes $S(x)$, because its information is that the event time exceeds $x$. Under independent censoring, these contributions combine as $f(x)^\delta S(x)^{1-\delta}$, and the likelihood of the data $X_1,\cdots,X_n$ with $X_i = \min\{ T_i, C_i\}$ is therefore

$$
L(\theta) = \prod_{i=1}^n f(x_i)^{\delta_i} \cdot S(C_i)^{1-\delta_i}.
$$



## Survival Analysis in Non-parametric Setting

### Kaplan-Meier Estimator

More often, we do not assume the observation $X_i$ follows a parametric family. In non-parameteric inference, we do not make any assumption on the type of distribution $X_i$ can have (well maybe some constriant like bounded second moment).
Suppose at time $t=0$, we have $N$ total number of observations that entered our study. A **risk set** is the group of people under observation and are still alive (or still has not experienced the event) at a certain time $t$.

Let $n_j$ be the size of the risk set (the number of people still alive) just before $t_j$, and let $d_j$ be the number of events (the number of deaths) at $t_j$. 
We split the time into sub-intervals: $[0,t_1),[t_1,t_2),\cdots,[t_m,+\infty)$. 

* If $t \in [0,t_1)$, it means that no deaths had been observed in that interval, and in this case the survival probability is simply $1$.

* Next if $t \in [t_1,t_2)$, by definition, we have

$$
\begin{aligned}
S(t) &= P(X\geq t_1)\\ &= P(\text{Survived after $t_1$ })\\
&=\frac{\text{Number of Individuals survived after $t_1$}}{\text{Number of individuals at risk at $t_1^-$}}\\
&= \frac{n_1-d_1}{n_1}.
\end{aligned}
$$

* Now we consider $t \in [t_2,t_3)$, then we have the conditional probability given by

$$
\begin{aligned}
S(t) &= P(X\geq t_2)\\ &= P(\text{Survived after $t_2$})\\
&= P(\text{Survived after $t_2$ | Survived after $t_1$}) \cdot P(\text{Survived after $t_1$})\\
&=\frac{\text{Number of Individuals survived after $t_2$}}{\text{Number of individuals at risk at $t=t_2^-$}} \times \frac{n_1-d_1}{n_1}\\
&= \frac{n_2-d_2}{n_2} \times \frac{n_1-d_1}{n_1}.
\end{aligned}
$$

Thus, we may use this plug in approach recursively, and we will get the **Kaplan-Meier Estimator** for the survival function $S(x)$:

$$
\widehat S_{\mathrm{KM}}(t)=
\prod_{t_j\le t}\left(1-\frac{d_j}{n_j}\right).
$$

If six people are at risk and one experiences the event, the curve is multiplied by $5/6$. If one person is then censored, the curve stays at $5/6$. The censored person leaves the risk set, so the next event occurs among four people. That event multiplies the curve by $3/4$, bringing the estimate to $5/8$. When events and censorings share a recorded time, the usual convention counts the events before removing the censorings. 

By doing so, we can obtain better estimate than the empirical cumulative distribution function (ECDF), which is defined as

$$
\hat{F}(x) = \frac{1}{n}\sum_{i=1}^n 1(X_i \leq x).
$$

The simulation below illustrates this difference. If we use the empirical survival function $1-\hat{F}(x)$ as our estimate, we are in fact *underestimating* the survival probability, since we assume the censored observation is actually a death. 

![A simulation. We have $X \sim Exp(0.08)$, the black curve is the true survival function, blue one is the KM, red one is the empirical survival function](/images/different_level_censoring.png)


### Nelson–Aalen and Aalen–Johansen Estimators

The **Nelson–Aalen estimator** estimates cumulative hazard by adding risk-set increments:

$$
\widehat H_{\mathrm{NA}}(t)=\sum_{t_j\le t}\frac{d_j}{n_j}.
$$

The same risk-set idea extends to **multi-state models**. In a healthy–diseased–dead model, a person can leave the healthy state by developing disease or by dying first. The **Aalen–Johansen estimator** replaces each scalar step with a transition matrix. Its off-diagonal entry for a move from state $g$ to state $h$ is the number of those transitions divided by the number at risk in state $g$. Multiplying the matrices in time order gives estimated transition probabilities. 

## The Log-rank Test

In clinical trails, we often want to see if a medicine is effective. To do so we recruit two groups of patients, and we give group 1 the medcine and group 2 the placebo. 
We then monitor their lifetime, and we can use Kaplan-Meier (or Nelson-Aalen) estimator to obtain the suvival curve for the two groups. How can we tell if the medcine is indeed effective?

The log-rank test is a non-parametric hypothesis testing methods commonly used. It can be used to compare the survival data from $2$ or more groups (most commonly, treatment group \& placebo group), and conclude their statistical similarity. This usually involves a null hypothesis $\mathcal{H}_0$: *They are statistically equivalent at a certain significance level*, and an alternative hypothesis $\mathcal{H}_1$: *They are not statistically equivalent at a certain significance level*.

We first define the expected number of failures $e_{if}$ for group $i=1,2$ at each observed failure time $f$ by 

$$
e_{1f} = \left( \frac{n_{1f}}{n_{1f}+n_{2f}} \right) \times \Big(d_{1f} + d_{2f} \Big),
$$

$$
e_{2f} = \left( \frac{n_{2f}}{n_{1f}+n_{2f}} \right) \times \Big(d_{1f} + d_{2f} \Big).
$$

That is, $e_{if}$ is the proportion of individuals at risk in group $i$ multiplied by the total number of failures over both groups. Let $n_f = n_{1f} + n_{2f}$ and $d_{f} = d_{1f}+d_{2f}$, at time $t_{(f)}$, we obtain the following table:

| Outcome at week $t_{(f)}$ | Group 1 | Group 2 | Total |
| --- | ---: | ---: | ---: |
| Event | $d_{1f}$ | $d_{2f}$ | $d_f$ |
| No event at this time | $n_{1f}-d_{1f}$ | $n_{2f}-d_{2f}$ | $n_f-d_f$ |
| Total at risk | $n_{1f}$ | $n_{2f}$ | $n_f$ |

Under the null hypothesis, where the survival curve of group 1,2 are statistically equivalent, the random variable $d_{if}$ forms a hyper-geometric distribution, with expected value and variance given by

$$
\mathbb{E}[d_{if}] = e_{if} = \frac{n_{if}}{n_f}\cdot d_f \quad \mathbf{Var}[d_{if}] = v_{if} = n_{if} \cdot \frac{d_{f}}{n_f}\cdot \frac{n_f - d_f}{n_f}\cdot \frac{n_f - n_{if}}{n_f-1}.
$$

We further define the total difference between observed fails and the expected fails in each group by

$$
D_i - E_i = \sum_{f=1}^n \Big( d_{if} - e_{if} \Big), i=1,2,
$$

then the \textbf{log-rank statistic} is defined by

$$
Z^2 = \frac{(D_i - E_i)^2}{\mathbf{Var}(D_i)},
$$
for any group $i=1,2$.  *Under $\mathcal{H}_0$, the log-rank statistic $Z^2$ forms a $\chi$-squared distribution with one degree of freedom*.


### Case study: Leukemia and 6-MP

We will consider a study done by Freireich et al., where they studied the effectiveness of 6-mercaptopurine (6-MP) among children with leukemia. In their experiment, $21$ children were given 6-MP treatment (group $1$), and $21$ children were given a placebo (group $2$). The data collected is shown in Table below.

| Week $t_{(f)}$ | Events $d_{1f}$ | Events $d_{2f}$ | At risk $n_{1f}$ | At risk $n_{2f}$ |
| ---: | ---: | ---: | ---: | ---: |
| 1  | 0 | 2 | 21 | 21 |
| 2  | 0 | 2 | 21 | 19 |
| 3  | 0 | 1 | 21 | 17 |
| 3  | 0 | 2 | 21 | 16 |
| 5  | 0 | 2 | 21 | 14 |
| 6  | 3 | 0 | 21 | 12 |
| 7  | 1 | 0 | 17 | 12 |
| 8  | 0 | 4 | 16 | 12 |
| 10 | 1 | 0 | 15 | 8  |
| 11 | 0 | 2 | 13 | 8  |
| 12 | 0 | 2 | 12 | 6  |
| 13 | 1 | 0 | 12 | 4  |
| 15 | 0 | 1 | 11 | 4  |
| 16 | 1 | 0 | 11 | 3  |
| 17 | 0 | 1 | 10 | 3  |
| 22 | 1 | 1 | 7  | 2  |
| 23 | 1 | 1 | 6  | 1  |


We use KM and NA estimators to estimate the survivor and hazard function for these data and generate the following plots:

![Kaplan–Meier remission curves for 6-MP and placebo with confidence intervals](/posts-assets/survival-data/remission-km.png)

![Nelson–Aalen cumulative hazard curves for 6-MP and placebo](/posts-assets/survival-data/remission-na.png)

From the plots we can see that group 1 (6-MP) has a lower hazard rate and higher survival probability compared to group 2 (placebo), and hence we may conclude that 6-MP is important in leukemia remission. In order to conclude our hypothesis, a rigorous testing is required.  From the table above we are able to compute the log-rank statistic directly: $Z^2 = 10.37$. The $p$-value is given by $0.0013$, which provides strong evidence against the null hypothesis. Hence there is a significant difference in leukemia remission between 6-MP group and placebo group.

## Further reading

- Kaplan, E. L., and Meier, P. (1958). *Nonparametric Estimation from Incomplete Observations*.
- Cox, D. R. (1972). *Regression Models and Life-Tables*.
- Klein, J. P., and Moeschberger, M. L. *Survival Analysis: Techniques for Censored and Truncated Data*.
- Fleming, T. R., and Harrington, D. P. *Counting Processes and Survival Analysis*.
