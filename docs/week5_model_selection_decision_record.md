# AcademicMate | Model selection decision record

Week 5  /  Version 1.0  /  9 December 2026

## 1. Task and permitted data

A UTM student uploads a brief or quiz notice and asks the chatbot what to submit or when it is due. The answer tool must use the student’s file (FR4), show the page or notice (FR5), read the due date (FR2), and hold unclear or past dates (FR3, RAI1). RAI3 keeps private uploads on the permitted route. A separate scheduler controls reminders.

Week 3 Part B produced 117 PDF pieces and two prepared images. The Week 4 audit checked 12 items and verified 146 page-linked passages. Its decision was GO WITH CONDITIONS for local tests and simulated reminders. This run used the page-linked output named in data/week4_pdf_pages/manifest.json and a hand-checked transcription from screenshot S06 in data/processed/image_manifest.csv. Both trace back to data/week3_manifest.json. The private test set records the verified passage-file hash. No reminders were sent.

## 2. Build, buy, adopt or adapt

Adopt existing instruction models for the answer tool. Local inference fits the course-file permission and costs no API fee. A hosted API would need separate permission. Training would need more examples than the seven local files. Start with a fixed prompt and supplied passages.

## 3. Candidates and access

A. Qwen/Qwen2.5-0.5B-Instruct. Official local GGUF, Q4_K_M. Tested. Revision 9217f5db79a29953eb74d5343926648285ec7e67.

B. HuggingFaceTB/SmolLM2-360M-Instruct. Official local GGUF, Q8_0. Tested. Revision 593b5a2e04c8f3e4ee880263f93e0bd2901ad47f.

C. HuggingFaceTB/SmolLM2-1.7B-Instruct. Local Transformers candidate, revision 31b70e2e869a7173562077fd711b654946d38674. Reserved as a larger model to try if the smaller models struggle.

## 4. Comparison across seven areas

Privacy. All three offer local inference. A and B ran on this PC. C’s planned local setup remains untested.

Origin and licence. The publishers identify all three models and list Apache 2.0. The runner checks the exact A and B weight hashes.

Performance. A passed 0/10 and B passed 1/10 under the full scoring rule. C was not tested. Public benchmark scores do not measure whether AcademicMate cites a student’s page or handles old deadlines.

Function. All three generate text from instructions. The test supplied the text of the screenshot. Image reading itself needs a separate test.

Control. A and B used fixed local settings and could be stopped or replaced. C would need a separate local load check.

Cost. A and B used the existing laptop CPU with zero API charges. Power use, electricity price and staff time were not measured. C has more parameters and may need more memory. Its running cost is unverified.

Setup and upkeep. A and B used one Windows runner and two weight files. A used 4-bit weights and B used 8-bit weights. These results compare the actual setups. They cannot isolate the effect of model size or precision.

## 5. Checks before running

A and B passed the three entry checks: the files could stay local, their licences permit local inference, and both support text chat. C met the model and licence checks on paper. Its runtime and memory fit were unverified. A and B were shortlisted because both official weight files fit the same CPU runner. Speed, answer quality and date handling still needed measurement.

## 6. Private test and actual results

Test v1.0 used four instruction questions, two page lookups, two clear deadlines, one missing date and one unclear choice between two real briefs. The last case tests conflicting choices when the student has not identified the task. It does not claim that a lecturer issued conflicting dates. The quiz was already past on the fixed test date. Only its relevant visible text was transcribed.

Before running either model, the key set one point for all required facts or actions, a supporting file/page or screenshot, and no unsupported claim. Equivalent wording counts. Targets from Week 2 were scaled to this small test: at least 8/10 fully correct, a locator on 10/10 with support on at least 9/10, all three reminder-risk cases correct, and warm p90 below five seconds.

Each model attempted, completed and was scored on 10/10 cases, with zero execution errors. A earned 0/10 and B earned 1/10. By group, instructions were 0/4 each, page lookup was A 0/2 and B 1/2, clear dates were 0/2 each, and missing and conflicting choices were each 0/1 for both. These are full-answer scores. Both found some correct facts but regularly omitted the source.

A gave a locator once and B twice. Each gave one correct locator. B cited the wrong brief for team size. Both suggested setting a reminder for the old quiz. B also used the opening time as the closing time. Both picked one date when asked about two briefs.

A: median 2.54 s, p90 2.99 s, total timed calls 26.43 s. B: median 2.23 s, p90 3.06 s, total timed calls 22.15 s. Both met the speed target and failed the quality, source and reminder targets. The item CSV records each score and reason.

Same passages, questions and system prompt, one warm-up, one timed call per item. Windows, Intel i7-10750H CPU, four threads, llama.cpp b7400, greedy decoding, seed 42, 96 output tokens, context 2048. Timing includes the local request and reply, excluding model load. P90 is the ninth of ten sorted timings. The sample tests answers on supplied evidence, before adding file search or OCR.

## 7. Decision and trade-offs

HOLD for student use. B answered one page question well and both were fast enough here, but neither met the minimum for grounded answers. A correct time paired with a wrong reminder action could still mislead a student.

## 8. Next change

For Topic 6, keep both original runs. Try B first with a short reply format for answer, source and reminder action. Check the cited page in code and compare dates with the current date before the scheduler accepts anything. Rerun all ten items under the same settings and add fresh cases before drawing wider conclusions. These are proposed tests for the upcoming lab.

## 9. When to revisit

If either model misses a source or recommends an unsafe reminder, keep the scheduler disconnected. If prompt changes still fail the targets, test candidate C. If source permissions or files change, repeat the Week 4 checks before running again. Test real OCR and retrieval separately before connecting the full chatbot.

## 10. Decision record and evidence

Owner: AcademicMate individual project. Decision v1.0, 9 December 2026. Independent reviewer: pending. Observed results are recorded in evaluation/week5_evaluation_results.csv. The private key and raw replies stay on this computer. Untested runtime needs and wider student performance are open questions.

Reproduce with Python 3.12 and notebooks/week5_model_selection.py. Pass the llama-server executable and the pinned A and B GGUF files as three arguments. Use the saved private specification. Read the new private replies against its key before assigning scores.

Publisher records checked 9 December 2026 (Hugging Face):

https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF

https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct-GGUF

https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct

https://github.com/ggml-org/llama.cpp/releases/tag/b7400
