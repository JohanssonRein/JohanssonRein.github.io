---
academicTypography: true
title: "Spatial Statistics and Modelling"
description: ""
publishDate: "20 April 2026"
tags: ["bayesian statistics","spatial statistics"]
updatedDate: 30 November 2026
pinned: false
---


## Introduction

We are interested in the rental market in the province of Alberta. We would like to build up a model that predicts the rental price at a certain location.
We will be working with spatial data, which means the observations are not necessarily independent. Think about the rainfall data: The rainfall collected at UBC and downtown Vancouver may not be independent because they are 
geographically close to each other. However, we may assume the rainfall collected at UBC and at UofT have very small correlations. 

Our final result is listed below. Scroll down if you are interested in the theory behind it.

You can find the written report [here](/notes/STAT_535_Project.pdf)

<iframe
  src="/posts-assets/spatialGP/calgary_spatial.html"
  title="Interactive Calgary spatial-effect map"
  width="100%"
  height="560"
  loading="lazy"
  style="border: 0;"
></iframe>

*In the plot above, yellow represents positive spatial effect: Meaning the actual price is higher than a linear model can predict; while blue represents
negative spatial effect, meaning the actual price is lower than a linear model can predict. Red dots represent testing data, blue dots represent training data*

To view the plot in full screen, use [this link](https://johanssonrein.github.io/posts-assets/spatialGP/calgary_spatial.html)


## Spatial Hierarchal Model

To investigate the rental price $y_i$, it is usually common to model the log-observed-price $\log(y_i)$. Suppose we have observations $(\vec x_1(s_1),y_1),\cdots,(\vec x_n(s_n),y_n)^\top$, 
where $\vec x_i(s_i)$ is the $i$ th observation with its spatial location vector $\vec s_i$. The model we use is given by

$$
\log(y_i) = \vec x_i(\vec s_i)^\top\vec\beta + \vec\omega(\vec s_i) + \epsilon(\vec s_i),
$$

or

$$
\log(\vec Y)=\vec X(\vec s)\vec\beta + \vec\omega(\vec s)+\vec \epsilon(\vec s)
$$

where the above three terms are defined as follow:

### Fixed Effect

The first term $\vec x_i(\vec s_i)^\top\vec\beta$ is the **fixed effect** in our model, which is a *linear regression term* with covariates independent from its spatial location. 
For example, those covariates may include the number of bedrooms, the number of bathrooms, the apartment type, etc. 

### Spatial Gaussian Processes (SGP)

The second term $\omega(\vec s_i)$ is a **Gaussian process** with mean zero, i.e $\omega(\vec s_i) \sim N(\vec 0, \vec\Sigma)$. Its goal is to capture the spatial dependency which cannot be explained by the linear predictor term. 
The matrix $\vec\Sigma$ is an $n\times n$ variance-covariance matrix, with its entries defined as the spatial dependency between any two observations. The covariance function of $\omega(\vec s)$ is monotonically decreasing, 
modelling the idea that the further the distance, the less the spatial location. We will assume the Gaussian process is *isotropic*, i.e, the spatial correlation between two points $\vec s, \vec s'$ depends only on their 
euclidean distance $d = \Vert \vec s - \vec s' \Vert$, also $E[\vec\omega(\vec s)]=E[\vec\omega(\vec s+\vec h)]$ where $\vec h = \vec s - \vec s'$. 

With covariance function defined, the **variogram** (denote as $\gamma(\vec h)$ as a function of spatial distance) is defined as

$$
\gamma(d) = \frac{1}{2}Var(\vec\omega(\vec s+\vec h) - \vec w(\vec s)).
$$

Theoretically, the variogram increases within a certain range; Behaviorally, we would expect similar values of $E[\vec\omega(\vec s)]$ and $E[\vec\omega(\vec s+\vec h)]$ at short distance. 
When $\Vert \vec h \Vert$ gets large the similarity decreases resulting in a larger variogram. When $\Vert \vec h \Vert$ is large enough so that the spatial dependency is allmost negligible, the variogram will stay stable at a certain 
threshold. A variogram is modeled by $3$ parameters: Range $\phi$, sill $\sigma^2$ and nugget $\tau^2$. A common choice of the variogram is the Matérn variogram:

$$
\gamma(d) = \begin{cases}  \sigma^2 \left[ 1- \frac{(2\sqrt{\nu} d \phi)^{\nu}}{2^{\nu-1} \Gamma(\nu)} K_{\nu}(2\sqrt{\nu} d \phi) \right] +\tau^2& \text{if $d>0$} \\ 0 & \text{if $d=0$}\end{cases},
$$

where $d=\Vert h \Vert$, and $K_\nu$ is the modified Bessel function of order $\nu$, and $\nu$ is the smoothing parameter of our choice. 

Apart from variogram, we also define the **covariogram** (denote as $C(\vec h)$ ) as the covariance between two spatial sites. In fact

$$
C(\vec h) = \lim_{\Vert \vec u \Vert \to \infty} \gamma(\vec u)-\gamma(\vec h),
$$

and using Matérn model, the covariogram becomes

$$
C(d) = \begin{cases} 
	\frac{\sigma^2}{2^{\nu-1}\Gamma(\nu)}(\phi d)^\nu K_\nu(\phi d) & \text{if $d>0$} \\
 \sigma^2+\tau^2 & \text{if $d=0$} \quad 
\end{cases}.
$$

### Nugget

We have already introduced nugget before, but in general nugget can be viewed as the pure error independent from linear effect and spatial Gaussian process. We have $\vec\epsilon(\vec s) \sim N(0,\tau^2)$.


## Methods

Under our model assumption, we have

$$
\vec Y = \vec X\vec\beta + N\Big(\vec 0 , \vec\Sigma(\sigma^2,\tau^2,\phi)\Big),
$$

as our working model. The linear predictor term is modelled by Ordinary Least Squares (OLS) estimator with proper variable selection. For the residual effect (the spatial Gaussian process with nugget), we may write down its likelihood as

$$
\ell(\vec\theta;\vec r) = \frac{1}{(2\pi)^{N/2} \cdot (\det \vec\Sigma)^{1/2}} \cdot \exp\left\{ -\frac{1}{2} \vec r^\top \vec\Sigma^{-1} \vec r\right\}.
$$

where $N$ is the number of observations, $\vec\Sigma = \vec\Sigma(\sigma^2,\tau^2,\phi)$ is the covariance matrix. 

The evaluation of the likelihood requires the knowledge of $\vec\Sigma^{-1}$, which can be computational heavy when the amount of data is large. To reduce computational cost, 
we introduce the *Nearest Neighbor Gaussian Process* (NNGP). The idea is to first order the observed locations into, say $s_1,\cdots,s_N$. Then at each $s_i$, we can write the conditional distribution of $w(s_i)$ given the previous
observed $s_1,\cdots,s_{i-1}$. Within those previous observations, we only consider its nearest few neighbors (common choice include 25,50). The resulting covariance matrix will hence be *sparse* and easier to compute compared to the whole
matrix.

Fortunately, the spNNGP package in R will implement this algorithm for us. It also has a built-in Metropolis-within-Gibbs MCMC sampler. Below is a NNGP template

```r
result <- spNNGP::spNNGP(
      formula = formula_nngp,
      data = Calgary_rental_price,
      coords = coords_train,
      method = "response",
      family = "gaussian",
      n.neighbors = n_neighbors,
      starting = starting_i,
      tuning = tuning_response,
      priors = priors,
      cov.model = "matern",
      n.samples = n_iter,
      n.omp.threads = 12,
      fit.rep = FALSE,
      verbose = TRUE,
      n.report = 500
    )
```

*More to come...*







