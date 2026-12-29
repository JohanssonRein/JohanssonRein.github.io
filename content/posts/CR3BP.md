---
academicTypography: true
title: "The Circular Restricted Three-Body Problem"
description: "A visual introduction to Lagrange points, orbital stability, and how a relay satellite can reach the Moon’s far side."
publishDate: "2025-04-11"
tags: ["dynamical systems"]
draft: false
---

How can a satellite relay messages from the far side of the Moon, where the Moon itself blocks a direct signal to Earth? One answer is to fly a loop near a place called **L₂**, beyond the Moon. To understand why that works, it helps to look at the Earth and Moon from a frame that turns with them.

*Adapted from my final report on dynamical systems (MATH 574) course I took at McGill University. If you want to learn more and are not afraid of math, check out my report [here](/notes/MATH_574_Project.pdf)*

## Ride along with the Moon

Start with two massive bodies, such as Earth and the Moon. In the **circular** model, they travel in circles around their shared center of mass. Earth is heavier, so it moves in the smaller circle. Now add a spacecraft whose mass is small enough that we can ignore its pull on Earth and the Moon. That assumption is what **restricted** means.

Imagine watching from a camera that turns once each time the Moon completes an orbit. Earth and the Moon now look fixed. We still account for their gravity, but changing viewpoint also introduces centrifugal and Coriolis terms. The centrifugal term depends on position. The Coriolis term depends on how the spacecraft moves in the rotating frame. This gives a system of differential equations with a fixed Earth–Moon geometry.

To see what that means mathematically, let the Earth–Moon distance be one unit, put the origin at the center of mass, and choose time units so the frame rotates at unit angular speed. Write $\mu=m_{\mathrm{Moon}}/(m_{\mathrm{Earth}}+m_{\mathrm{Moon}})$. Earth and the Moon then sit at $x=-\mu$ and $x=1-\mu$. For motion in their orbital plane, let $r_E$ and $r_M$ be the spacecraft's distances to Earth and the Moon. The equations are

$$
\begin{aligned}
\ddot{x}-2\dot{y} &= \frac{\partial\Omega}{\partial x},\\
\ddot{y}+2\dot{x} &= \frac{\partial\Omega}{\partial y},\\[4pt]
\Omega(x,y) &= \frac{x^2+y^2}{2}+\frac{1-\mu}{r_E}+\frac{\mu}{r_M}.
\end{aligned}
$$

Here $\Omega$ combines the centrifugal contribution and the two gravitational contributions. The velocity terms on the left are the Coriolis terms. Finding where a spacecraft can stay fixed is now a question about the stationary points of $\Omega$.

One way to read the first equation is to imagine the spacecraft moving purely in the $y$ direction at a given instant. Its $x$ acceleration still includes $2\dot y$. Changing the initial velocity can therefore change the direction in which the spacecraft starts to curve, even at the same position. Once the spacecraft is at rest in the rotating frame, those velocity terms disappear. That is what lets us find the five balance points using position alone.



<aside style="border-inline-start:4px solid #0d9488;background:rgba(13,148,136,.14);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.35rem">
<strong>Try this.</strong> Play the animation in the inertial view, then switch to the rotating view without pausing. The motion appears to stop because the camera is now turning with the Earth and Moon.
</aside>

<iframe src="/posts-assets/cr3bp/rotating-frame.html" title="Interactive Earth–Moon rotating frame" width="640" height="500" loading="lazy" style="display:block;width:100%;border:0;border-radius:.6rem"></iframe>

[Open the interactive illustration on its own](/posts-assets/cr3bp/rotating-frame.html)

## Five places to stay in step

A **Lagrange point** is a place where a spacecraft can remain at rest in that rotating frame. Its velocity there is zero, so the Coriolis term vanishes. Gravity and the centrifugal term balance. An observer watching from outside the rotating frame would still see the spacecraft going around the system.

In the equations above, setting velocity and acceleration to zero gives $\nabla\Omega=0$. This is a condition on the **rotating-frame** forces, which explains why a point can be an equilibrium even though it travels around the center of mass in the inertial view.

| Point | Where to find it |
| --- | --- |
| L₁ | Between Earth and the Moon |
| L₂ | Beyond the Moon |
| L₃ | Beyond Earth, opposite the Moon |
| L₄ | Ahead of the Moon, forming an equilateral triangle with Earth and the Moon |
| L₅ | Behind the Moon, forming the other equilateral triangle |

The triangular points lie one unit from each primary. Their coordinates are $(\tfrac12-\mu,\ \pm\tfrac{\sqrt3}{2})$. At those points, both distances in $\Omega$ are equal to one, and substituting shows that the two derivatives vanish. For the three collinear points, set $y=0$ and solve $f(x)=\Omega_x(x,0)=0$ separately in the three intervals split by Earth and the Moon. In my original report, I used **Newton’s method**, which improves a starting guess by repeating $x_{k+1}=x_k-f(x_k)/f'(x_k)$.

## What happens after a nudge?

At a Lagrange point, the ideal spacecraft can stay fixed indefinitely. Stability asks what happens if it starts a little off target or with a slight velocity error. In the plane, those errors have four components: two in position and two in velocity. Collect them in a vector $u$. Keeping the first-order terms near equilibrium gives $\dot u=A u$, where $A$ is the Jacobian of the rotating-frame dynamics at that point.

Suppose $Av=\lambda v$ and the initial error is $u(0)=\varepsilon v$. Then

$$
u(t)=\varepsilon e^{\lambda t}v.
$$

Differentiating gives $\dot u=\lambda u$, exactly what $Au$ gives along $v$. If $\lambda>0$, the error grows by a factor of $e$ every $1/\lambda$ time units while the linear approximation applies. You can start arbitrarily close and still leave a small neighborhood of the equilibrium. That is what **unstable** means here. At $L_1$, $L_2$, and $L_3$, the planar linearization has a positive real eigenvalue, a negative real eigenvalue, and an imaginary pair. Some perturbations contract or oscillate, but the existence of a growing direction is enough for instability. A generic positioning or velocity error has a component in that direction.

For a complex pair $\alpha\pm i\omega$, the factor $e^{\alpha t}$ controls whether the oscillation grows or decays, and $\omega$ controls how fast it turns. For the triangular points, the planar linearization gives the characteristic equation

$$
\lambda^4+\lambda^2+\frac{27}{4}\mu(1-\mu)=0.
$$

Treating this as a quadratic in $\lambda^2$ shows where the mass ratio matters. When $27\mu(1-\mu)<1$, both roots for $\lambda^2$ are negative, yielding two oscillatory pairs. The Earth–Moon value $\mu\approx0.01215$ satisfies this condition. Here, stability refers to bounded motion in the linearized model. The oscillations have no damping, so the spacecraft does not spiral back to the point.

<aside style="border-inline-start:4px solid #d97706;background:rgba(217,119,6,.14);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.35rem">
<strong>Equilibrium and stability.</strong> An object placed exactly at L₁, L₂, or L₃ can stay there in the ideal model. A small error in certain directions grows, however. Near L₄ and L₅, small disturbances can instead remain bounded when the two primary masses differ enough, as in the Earth–Moon and Sun–Jupiter systems.
</aside>

A $2\times2$ matrix is small enough to see the effect of each eigenvalue. For $\dot u=Bu$, the eigenvalues solve $\lambda^2-\operatorname{tr}(B)\lambda+\det(B)=0$. The phase portrait plots the two components of $u$ against each other as time advances. Each curve starts at a different initial error.

Start with **Saddle**. One eigenvalue is positive and one is negative. Click near the origin, then click directly on the vertical axis. For this diagonal matrix, the vertical axis is the contracting direction. A horizontal component, however small, eventually dominates. Next choose **Center**, then change both diagonal entries from $0$ to $-0.4$. The closed curves become inward spirals as the eigenvalues acquire a negative real part.

The demo illustrates individual growth and oscillation modes. The actual planar CR3BP needs four state variables and can have an oscillatory pair and a growing direction at the same equilibrium.

<iframe src="/posts-assets/cr3bp/phase-portrait.html" title="Interactive phase portrait for a two-by-two matrix" width="640" height="660" loading="lazy" style="display:block;width:100%;border:0;border-radius:.6rem"></iframe>

[Open the phase portrait on its own](/posts-assets/cr3bp/phase-portrait.html)

Jupiter’s Trojan asteroids offer a real-world example. Many gather around the regions ahead of and behind Jupiter in its orbit, near the Sun–Jupiter L₄ and L₅ points. They move around those regions over time.

![Example halo orbits near Earth–Moon L₂](/photos/juptier.png)


## From balance points to useful orbits

Even near an unstable point, the equations allow paths that stay nearby. **Lyapunov orbits** are repeating loops in the orbital plane. **Halo orbits** are repeating loops that extend above and below it. **Lissajous trajectories** also combine motions in and out of the plane. Their oscillations generally have different periods, so the path usually does not close.

The oscillatory modes suggest how these paths arise. In the linear approximation near a collinear point, there is an in-plane oscillation and a separate vertical oscillation. A single mode repeats after one period. A combination with frequencies $\omega_{xy}$ and $\omega_z$ repeats only if their ratio is rational in that approximation. A halo orbit is a periodic solution of the full nonlinear equations. Nonlinear coupling allows the in-plane and vertical motions to share a period along that orbit.

![Example halo orbits near Earth–Moon L₂](/images/cr3bp/halo-orbits.png)

*Illustration from “Leveraging Intermediate Dynamical Models for Transitioning from the Circular Restricted Three-Body Problem to an Ephemeris Model.”*

That brings us back to **Queqiao**, the relay satellite for China’s **Chang’e 4** mission. Its halo orbit around Earth–Moon L₂ lets it see Earth and the lunar far side, so it can pass messages between them. Small thruster corrections keep it on course.


## Further reading

- Ari Rubinsztejn, [Circular Restricted Three-Body Problem series](https://gereshes.com/category/math/astrodynamics/cr3bp/).
- John V. Breakwell and John V. Brown, *The “Halo” Family of 3-Dimensional Periodic Orbits in the Earth-Moon Restricted 3-Body Problem*.
- Richard Frnka, *The Circular Restricted Three-Body Problem*.
- J. Peraire and S. Widnall, *Central Force Motion: Kepler’s Laws*, MIT lecture notes.
- *Astronomy*, [How and why do satellites orbit Lagrange points?](https://www.astronomy.com/science/ask-astro-how-and-why-do-satellites-orbit-lagrange-points/).
