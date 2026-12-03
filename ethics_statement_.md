# AI Tools and Ethics Statement

**Bianca Alexis, PHYS 7440 project**

## (a) AI tools used

- **Claude Opus 5.5** (`claude-opus-5-5`, Anthropic), in Weeks 7, 9 and 10 (in Week 10 through a claude.ai agent session, 26 Nov 2026).
- **Claude Sonnet 5.5** (`claude-sonnet-5-5`, Anthropic), through Claude Desktop with my `cats-tilt` MCP server.

## (b) What each tool was used for

**Claude Opus 5.5:**
- **Code generation:** most of the Week 7 and 9 code (the MCP server and data pipeline) and, in Week 10, the logging, rebuild and review-check scripts, new tests and Makefile.
- **Data analysis:** in Week 10 it ran the analysis behind the committed result tables and figure (from my Week 9 results for all five runs) and the physics review's measurements.
- **Code and physics review:** in Week 10 it found seven of the eight logged bugs.
- **Prose drafting:** the reproducibility notes, bug log, physics review, parts of the README and this statement.

**Claude Sonnet 5.5** is the subject of the study: it must faithfully report my server's numbers.

I chose the research question and success criteria (in my proposal), ran the Athena++ simulation, and decided which AI changes to keep.

## (c) How I verified the AI's outputs

- **Week 8 cross-check:** my Week 9 lab notebook shows the AI-built pipeline reproduces all twelve Week 8 results for the four CATS simulations exactly, and compares every run with my Week 8 baseline (a constant 30° guess).
- **Human review:** I reviewed parts of Claude's work myself, and a peer review in Week 10 found the eighth bug.
- **Tests:** 115 automated tests, including checks of the Chen et al. equations and regression tests for six of the eight bugs; every equation was also compared with the paper. Rerun by Claude on a fresh copy (1 Dec 2026), no test failed and the results reproduced exactly.
- **Claude Sonnet's answers:** every number from the server carries a signed verification ID that Claude cannot forge, and the answer key comes from code, not AI.

## (d) Limitations a reader should know

- **Two physics errors in the mostly AI-generated Week 7 code went unnoticed until Week 10:** the server labelled every run with δB/B₀ < 1 reliable, although very ordered fields bias the estimate low (my Athena++ run by a median 19°), and the Alfvén Mach number used a non-standard formula.
- **Much of the checking was Claude's own** (the Week 10 review, newer tests and the fresh-copy rerun), so it may share the AI's blind spots.
- **The CATS rebuild is not yet committed.** I reran Claude's Week 10 method on the raw CATS files on my computer, but the committed CATS numbers are still from Week 9. On my Athena++ data the method shifts estimates by at most 0.2°.
- **Claude Sonnet's evaluation is not yet committed;** the API harness has only run with a simulated client.

No API or signing keys were shared with any AI tool.
