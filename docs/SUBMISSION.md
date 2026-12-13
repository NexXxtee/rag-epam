# Course submissions

## Module 4 | Advanced RAG

The [experiment report](../ADVANCED_RAG.md) and implementation are on the
[advanced-rag branch](https://github.com/NexXxtee/rag-epam/tree/advanced-rag).
Use this branch URL on the second line of the submission file. The repository
root opens Module 3. Run the command below from the `advanced-rag` branch.

Use a new 2–3 minute
demonstration of the improved system and report with spoken comments. Give the
mentor access to the recording before creating the final file.

```powershell
uv run python scripts/make_submission.py --module 4 --name YOUR_NAME --last-name YOUR_LAST_NAME --email YOUR_EMAIL@epam.com --repo https://github.com/NexXxtee/rag-epam/tree/advanced-rag --video https://YOUR_MODULE_4_VIDEO_LINK
```

Replace all placeholders. Verify the three lines in
`submission/Module_4_Advanced_RAG_NAME_LASTNAME.txt` and open both links with
the same access as the mentor. The video in PROJECT.md belongs to Module 3.
On the university platform use **Upload Your Assignment** and then **Submit**.
There is one upload attempt. The course allows a ZIP or PDF if the platform
rejects the text file. The template is for reference only.

## Module 3 | Original RAG

The implementation and local demonstration do not replace the owner's final
submission steps.

1. Prepare a video link accessible to the mentor, with your own spoken comments.
   The submission instructions request 2–3 minutes; task step 9 allows 1–3 minutes.
   A 2–3 minute recording satisfies both ranges.
2. Add the working link to the "Demonstration video" section of `PROJECT.md`.
3. The project is in the [public repository](https://github.com/NexXxtee/rag-epam).
   Commit and push `PROJECT.md` after adding the link. Code, source data, docs,
   `uv.lock`, tests, and reports belong in Git. Environments, databases, weights,
   video scripts, recording guides, and video files remain local.
4. Create your personal submission file with the command below. Use Latin letters
   for your first and last names. The script writes exactly three lines: email,
   repository URL, and video URL.
5. Check both links and the file contents. On the university platform, first use
   **Upload Your Assignment**, then click **Submit**. The task allows one upload
   attempt. If the platform rejects the file, the assignment permits ZIP or PDF.

```powershell
uv run python scripts/make_submission.py --name YOUR_NAME --last-name YOUR_LAST_NAME --email YOUR_EMAIL@epam.com --repo https://github.com/NexXxtee/rag-epam --video https://YOUR_VIDEO_URL
```

The file appears as `submission/Module_3_RAG_NAME_LASTNAME.txt` and is ignored by
Git to prevent accidental publication of personal details. The tracked template
is only an example and must not be submitted with placeholders. The script does
not verify remote permissions or upload anything to the university platform.
