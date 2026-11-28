---
title: "The Circular Restricted Three-Body Problem"
description: "A visual introduction to Lagrange points, orbital stability, and how a relay satellite can reach the Moon’s far side."
publishDate: "2025-04-11"
tags: ["dynamical systems", "celestial mechanics"]
draft: false
---

How can a satellite relay messages from the far side of the Moon, where the Moon itself blocks a direct signal to Earth? One answer is to fly a loop near a place called **L₂**, beyond the Moon. To understand why that works, it helps to look at the Earth and Moon from a frame that turns with them.

*Adapted from my final report on dynamical systems (MATH 574) course I took at McGill University. If you want to learn more and are not afarid of math, check out my report [here](/posts/MATH_574_Project.pdf)*

## Ride along with the Moon

Start with two massive bodies, such as Earth and the Moon. In the **circular** model, they travel in circles around their shared center of mass. Earth is heavier, so it moves in the smaller circle. Now add a spacecraft whose mass is small enough that we can ignore its pull on Earth and the Moon. That assumption is what **restricted** means.

Imagine watching from a camera that turns once each time the Moon completes an orbit. Earth and the Moon now look fixed. We still account for their gravity, but changing viewpoint also introduces centrifugal and Coriolis terms. The centrifugal term depends on position. The Coriolis term depends on how the spacecraft moves in the rotating frame. This gives a system of differential equations with a fixed Earth–Moon geometry.

<aside style="border-inline-start:4px solid #0d9488;background:rgba(13,148,136,.14);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.35rem">
<strong>Try this.</strong> Play the animation in the inertial view, then switch to the rotating view without pausing. The motion appears to stop because the camera is now turning with the Earth and Moon.
</aside>

<iframe src="/posts-assets/cr3bp/rotating-frame.html" title="Interactive Earth–Moon rotating frame" width="640" height="450" loading="lazy" style="display:block;width:100%;border:0;border-radius:.6rem"></iframe>

[Open the interactive illustration on its own](/posts-assets/cr3bp/rotating-frame.html)

## Five places to stay in step

A **Lagrange point** is a place where a spacecraft can remain at rest in that rotating frame. Its velocity there is zero, so the Coriolis term vanishes. Gravity and the centrifugal term balance. An observer watching from outside the rotating frame would still see the spacecraft going around the system.

| Point | Where to find it |
| --- | --- |
| L₁ | Between Earth and the Moon |
| L₂ | Beyond the Moon |
| L₃ | Beyond Earth, opposite the Moon |
| L₄ | Ahead of the Moon, forming an equilateral triangle with Earth and the Moon |
| L₅ | Behind the Moon, forming the other equilateral triangle |

The triangular points follow from geometry. The three points on the Earth–Moon line are usually located numerically. In my original report, I used **Newton’s method**, which takes a guess for each position and repeatedly improves it until the balance equation is nearly zero.

## What happens after a nudge?

Finding a balance point is one question. Finding out what happens when you drift slightly away is another. In the report, I used **linearization**: keep the terms that matter most for a tiny displacement and ask whether the resulting motion oscillates or grows.

<aside style="border-inline-start:4px solid #d97706;background:rgba(217,119,6,.14);padding:.75rem 1rem;border-radius:.45rem;margin-block:1.35rem">
<strong>Equilibrium and stability.</strong> An object placed exactly at L₁, L₂, or L₃ can stay there in the ideal model. A small error in certain directions grows, however. Near L₄ and L₅, small disturbances can instead remain bounded when the two primary masses differ enough, as in the Earth–Moon and Sun–Jupiter systems.
</aside>

Jupiter’s Trojan asteroids offer a real-world example. Many gather around the regions ahead of and behind Jupiter in its orbit, near the Sun–Jupiter L₄ and L₅ points. They move around those regions over time.

## From balance points to useful orbits

Even near an unstable point, the equations allow paths that stay nearby. **Lyapunov orbits** are repeating loops in the orbital plane. **Halo orbits** are repeating loops that extend above and below it. **Lissajous trajectories** also combine motions in and out of the plane. Their oscillations generally have different periods, so the path usually does not close.

![Example halo orbits near Earth–Moon L₂](/images/cr3bp/halo-orbits.png)

*Illustration from “Leveraging Intermediate Dynamical Models for Transitioning from the Circular Restricted Three-Body Problem to an Ephemeris Model.”*

That brings us back to **Queqiao**, the relay satellite for China’s **Chang’e 4** mission. Its halo orbit around Earth–Moon L₂ lets it see Earth and the lunar far side, so it can pass messages between them. Small thruster corrections keep it on course.

## Further reading

- Ari Rubinsztejn, [Circular Restricted Three-Body Problem series](https://gereshes.com/category/math/astrodynamics/cr3bp/).
- John V. Breakwell and John V. Brown, *The “Halo” Family of 3-Dimensional Periodic Orbits in the Earth-Moon Restricted 3-Body Problem*.
- Richard Frnka, *The Circular Restricted Three-Body Problem*.
- J. Peraire and S. Widnall, *Central Force Motion: Kepler’s Laws*, MIT lecture notes.
- *Astronomy*, [How and why do satellites orbit Lagrange points?](https://www.astronomy.com/science/ask-astro-how-and-why-do-satellites-orbit-lagrange-points/).
