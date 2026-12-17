# Self-assessment: Bianca Alexis

PHYS 7440, AI in Physics Research, Final Project

## Strongest result

The Chen et al. (2019) method follows the true magnetic-field tilt for moderately ordered fields but tells us nothing about it for turbulent ones. My two moderate Cho-ENO runs (δB/B₀ = 0.51 and 0.58) have median errors of −2.0° and −1.6° over 30–60°, and their estimates rise with the true tilt. All four turbulent archive runs (δB/B₀ = 2.3–7.9) also pass my proposal's test, with median errors of +5.8° to +10.5° (limit 15°), yet their estimates barely change when the true tilt does. The estimate is just as flat in my Athena++ S4 run, so all three codes show this. A small error alone does not show that an estimator works.

## Biggest methodological limitation

My synthetic maps have no noise, no telescope beam and uniform grain alignment. All three favour the method, so my results are a best case. I planned a test with density-dependent alignment and did not do it. Sampling is also thin: each archive-run grade rests on three maps from one snapshot, so the edges of the working range are approximate.

## What I would do differently

I would test my success criterion against a trivial estimator before running any simulation. My proposal required only a median error below 15°. I later noticed that always answering about 45° would also pass, so I added a second condition: the estimate has to follow the true tilt. That changed the outcome for every turbulent archive run, but because I added it late, it is not a pre-registered test.

## Course reflection

Researching topics independently and then teaching them in class gave me a much better understanding of the material. The debates were an excellent part of the course, and I would welcome more of them, because they challenged different ways of bringing AI into research. Since I will be using AI in my own research, I value leaving with a good toolkit for using it and verifying its output, so that it is less of a black box.

My main suggestion is a bit more guidance on project expectations, so that we can catch and fix errors before the final deadline. It took me some time to adjust to the seminar format, but once I did, the structure made a lot of sense. I think it is the best way to teach a subject that changes so quickly. I would also have been curious to learn about other AI systems, though LLMs are a great starting point for independent research.

---

*AI use: this self-assessment was drafted with Claude's help.*
