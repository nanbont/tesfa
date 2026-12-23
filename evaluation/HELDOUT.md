# Held-out test of the coach

The 80 questions in `coach_questions.json` were written by the author of Tesfa, together with the passages. To check
that the coach also works on questions it was not built around, people who did not see the app or the knowledge base
write questions they would really ask.

1. Each person writes 5 to 8 questions about interviews, CVs, letters, emails, networking, negotiation, teamwork or
   presentations, in English, Croatian or Italian, and a few questions about anything else.
2. Before any test is run, the expected passages are written next to each question in
   `coach_questions_heldout.json`, and the file is committed.
3. The test is run once: `python evaluation/coach_test.py evaluation/coach_questions_heldout.json`.
   The result is saved in `evaluation/results/coach_questions_heldout.md` and reported as it is.
