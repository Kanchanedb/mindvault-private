# MindVault Week 1 submission notes

## Form details

- **Project title:** MindVault — Finding the next useful screenshot
- **Path:** C, Build Your Own Vibe-Coded App
- [Week 1 handout](MindVault-Week-1.pdf) · Use this archived PDF for Week 1.
- [Original Drive reference, currently titled Week 2 Project](https://docs.google.com/document/d/1dakzI5kyjUOe9IbaKtnPFmOyGZ4H78H5tYdhKcaf1Sc/edit)
- **Video:** [58-second narrated walkthrough](https://drive.google.com/file/d/1dsi0vze377S_KRWiFgMRr6d8YsilThtI/view?usp=drivesdk). It uses synthetic narration and six demo screenshots created for this submission.
- **Code:** [Kanchanedb/mindvault](https://github.com/Kanchanedb/mindvault)
- **Submission form:** [The Gen Academy Week 1 form](https://forms.gle/eboNdqzE5MwtVYJW8)

**Short description to paste if requested**

I used Codex to build MindVault, a local web app that turns saved screenshots into a searchable knowledge library. It extracts text, answers questions with links to the originals, and maps related ideas. When two captures of the same slide dominated the rankings, I changed Home to show topics with distinct highlights and grouped versions. In my 67-screenshot library, the app found 13 topics and surfaced five on Home.

## If recording in your own voice

Aim for about four minutes. Use authored examples in a demo library so it is safe to open the originals on camera.

| Time | Show | Suggested narration |
|---|---|---|
| 0:00–0:25 | Home, then My library | “I save screenshots because an idea interests me. When I need that idea again, I rarely remember the filename. I built MindVault to find the source and show what else I saved about it.” |
| 0:25–1:05 | Add a screenshot or ZIP. Open a saved image and its extracted text. | “The original stays on my Mac. Tesseract reads the words. I can fix the OCR and add my own reason for saving it. Search can use both.” |
| 1:05–1:45 | Search for a real phrase from the demo set. Ask a question about it and open one citation. | “This is how I check an answer: I open the image it cited. An early version also displayed unrelated search results. Seeing that happen gave me a specific fix to ask Codex for.” |
| 1:45–2:45 | On Home, expand a topic and its Versions disclosure. | “The first version showed one pair. Two shots of the same slide won because their text was almost identical. I asked Codex to group those captures and surface distinct examples from the topic. Both originals are still here.” |
| 2:45–3:30 | Explore that topic on the map. Select a screenshot, raise the cutoff, and open a neighbor. | “Every dot is a screenshot. These are the text similarity scores for this one. Watch the neighbor list as I raise the minimum. I can open the strongest match and judge it myself.” |
| 3:30–3:55 | Return to Home or show the regression-check figure in the document. | “I learned to describe a failure with an example and check the result against the original data. In the full library, 67 screenshots produced 13 topics. The next question is whether these suggestions help me find something I actually use.” |

Before submitting, give course reviewers access to the document and video, and verify that they can open the repository at the map build, commit `c7c7d35`. At preparation time, local `main` was one commit ahead of `origin/main`. The handout gives **Sunday, December 13, 2026 at 11:59 p.m. Pacific** as the Builder of the Week cutoff (Monday, December 14 at 2:59 a.m. Eastern). Later submissions use the same form.
