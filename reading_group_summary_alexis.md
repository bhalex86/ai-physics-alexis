# Reading Group Summary: Combined Seminar

## Paper 1: Sasaoka et al. (2022), locating gravitational waves with machine learning

**Main claim:** Neural networks can quickly tell which part of the sky a gravitational-wave signal came from, and they work best when two network types are combined and a fourth detector (KAGRA) is added.

**Strongest part of the evaluation:** Results are broken down by grid size, signal strength and sky position, so readers can see exactly where the method works and where it fails (weak signals and sources near the poles).

**Weakest part:** All tests use simulated signals with artificial noise, and the method is never compared with the standard, slower technique, even though the authors suggest it may be more accurate.

**Question:** How does your method compare with the standard technique on the same signals, including real detector data?

## Paper 2: Dai et al. (2025), a chatbot for particle accelerator documents

**Main claim:** A chatbot that first finds relevant passages in old accelerator documents and then has a language model write the answer can effectively answer questions written by domain experts, working best with small 800-character passages.

**Strongest part of the evaluation:** Two experts wrote 100 test questions with correct answers, so finding passages and writing answers could be measured separately across several settings. The authors also traced one failure to text being cut off by a software limit.

**Weakest part:** The same Gemma model that writes the answers also grades them, counting partly correct answers as right, with no check against human grading. With only 100 questions, small differences between settings may be noise.

**Question:** How often do the model's grades agree with the experts' own grading of the answers?
