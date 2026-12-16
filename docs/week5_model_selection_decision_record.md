# AcademicMate — Model Selection Decision Record

**Version:** 1.1
**Project:** UTM AcademicMate  
**Lab:** Topic 5 — Selecting the Right Model

## 1. Decision Context and Traceability

### A1. Project Context and Data Readiness

| Field | Response / Evidence |
|---|---|
| Project / Task | UTM AcademicMate is an AI assistant designed to help UTM students understand assignment instructions, identify deadlines and manage academic tasks. The main AI task for this evaluation is document-based question answering. |
| Topic 2 Traceability | FR2: Extract task titles, instructions and dates. FR3: Identify clear deadlines and flag unclear dates. FR4: Answer questions based on uploaded documents. FR5: Provide the source and page reference. FR8: Avoid generating unsupported information. RAI3: Use approved model processing and protect student data. |
| Topic 3 Output | Five assignment PDFs and two screenshots were prepared in Week 3. The matching manifest is `data/week3_manifest.json`. The audited dataset contains 146 text passages stored in `data/week4_pdf_pages/passages-7a7695fe76ebe1d7777dec5f9ef3b7743f50ae4ef1f03351983ce3ad4a4d2d6c.jsonl`, with its matching manifest at `data/week4_pdf_pages/manifest.json`. |
| Topic 4 Gate | GO WITH CONDITIONS for local sample testing. All 12 sampled source comparisons passed, and 146 out of 146 passages matched their PDF pages. Course content must remain local, and reminders must be simulated. |
| Permitted Evaluation Input | Locally stored and audited PDF text passages will be used for the private mini evaluation. Course content will not be uploaded to external AI services or published on GitHub. The limited dataset size and screenshot coverage remain limitations. |
| Required Input and Output | Input: A student question and relevant document text with source information. Output: A correct answer supported by the provided document, including its source and page reference. If the information is missing or unclear, the model should state the limitation. |

### Architecture Constraints

The selected model must support document-based question
answering and local inference. It must use the supplied
document text instead of generating unsupported course
information.

The model will receive prepared text as input. User
authentication, automatic retrieval, task scheduling and
WhatsApp integration are outside the scope of this mini
evaluation.

### Evidence References

- `docs/week2_requirements.md`
- `docs/week2_evaluation_criteria.md`
- `docs/week2_architecture_decisions.md`
- `data/week3_manifest.json`
- `docs/week4_data_quality_report.md`
- `data/week4_pdf_pages/manifest.json`

## 2. Build / Buy / Adopt / Adapt Position

| Decision Path | Current Judgement | Justification |
|---|---|---|
| Build | Exclude | Training a new model requires a larger training dataset, more computing resources and additional development time. The current dataset is limited. |
| Buy / Consume | Exclude for the current evaluation | Hosted AI services may require course content to be sent to an external provider. This is outside the permitted local testing scope stated in the Week 4 quality gate. |
| Adopt | Preferred approach | An existing pretrained language model can be used for document-based question answering through local inference without changing its weights. |
| Adapt | Defer | Fine-tuning requires suitable training examples and evaluation evidence. The pretrained models should be evaluated first to identify their weaknesses. |

### Proposed Model Strategy

- **Capability:** Document-based question answering, deadline understanding and source citation.
- **Access and hosting:** Local inference using an eligible pretrained language model.
- **Adaptation:** No weight modification during the initial evaluation.
- **Justification:** This approach reduces development effort and respects the Week 4 data privacy conditions. It allows AcademicMate to evaluate existing model capabilities before considering more complex solutions.

The final model selection will depend on the actual evaluation results in Part B.

### A3. Model Selection Criteria

The selection criteria are based on the Week 2 requirements, architecture decisions and Week 4 data quality gate. Hard constraints must be satisfied, while soft priorities are used to compare eligible models.

| ID / Requirement | Type | Evidence Needed | Threshold / Priority | Verification Stage |
|---|---|---|---|---|
| H1 / RAI3, Week 4 Gate | Hard | Model hosting and data handling information | Course content must remain local during evaluation | Before evaluation |
| H2 / FR2, FR4 | Hard | Official model documentation | Supports text input and document-based question answering | Before evaluation |
| H3 / RAI3 | Hard | Official model licence and usage terms | Model usage must be permitted for the current project scope | Before evaluation |
| H4 / NFR2 | Hard | Private mini evaluation results | At least 80% accuracy on answerable questions | During evaluation |
| H5 / NFR3 | Hard | Recorded inference latency | 90th percentile inference latency below 10 seconds as a preliminary check (revised after evaluation) | During evaluation |
| S1 / FR5, RAI2 | Soft | Source citation and grounding results | Prefer higher citation accuracy among eligible models | During evaluation |
| S2 / Engineering priority | Soft | Memory usage and computing cost evidence | Prefer lower resource usage and operational cost | Before and during evaluation |
| S3 / Architecture | Soft | Model documentation and implementation evidence | Prefer simpler integration and maintenance | Before and during evaluation |

### Selection Rules

- Candidates that fail any applicable pre-evaluation hard constraint will be excluded.
- Candidates with unresolved privacy, licence or deployment constraints will not be executed.
- Accuracy and latency constraints will remain pending until actual evaluation results are available.
- Soft priorities will be used to compare candidates that satisfy the hard constraints.
- Missing-information handling and source citation will also be evaluated to identify risks related to FR8 and RAI2.

The 10-item private mini evaluation provides preliminary model selection evidence only. It does not replace the full system evaluation defined in Week 2.

Citation quality is a soft priority when comparing eligible models. Source citation remains mandatory for the full system. All other functional, non-functional, responsible AI and data privacy requirements remain unchanged.

## 3. Candidate Evidence

### A4. Candidate Model Inventory

Three pretrained language models were identified based on
AcademicMate's requirements for document-based question
answering, instruction following, privacy and local deployment.

| Field | Candidate A | Candidate B | Candidate C |
|---|---|---|---|
| Model Name | Granite 4.0 Micro | Ministral 3 3B Instruct | Phi-3.5 Mini Instruct |
| Exact Model ID | ibm-granite/granite-4.0-micro | mistralai/Ministral-3-3B-Instruct-2512 | microsoft/Phi-3.5-mini-instruct |
| Developer | IBM | Mistral AI | Microsoft |
| Ollama Parameters | 3.4 billion | 3.85 billion | 3.82 billion |
| Model Type | Instruction-tuned LLM | Multimodal instruction-tuned LLM | Instruction-tuned LLM |
| Input | Text | Text and image | Text |
| Output | Generated text | Generated text | Generated text |
| Context Window | 128K tokens | 256K tokens | 128K tokens |
| Access Path | Ollama local runtime | Ollama local runtime | Ollama local runtime |
| Ollama Model Tag | granite4:3b | ministral-3:3b | phi3.5:3.8b |
| Quantization | Q4_K_M | Q4_K_M | Q4_0 |
| Published Download Size | 2.1 GB | 3.0 GB | 2.2 GB |
| Licence | Apache 2.0 | Apache 2.0 | MIT |
| Evidence ID | M01, M04 | M02, M05 | M03, M06 |
| Date Checked | 15 December 2026 | 15 December 2026 | 15 December 2026 |
| Test Status | Pending | Pending | Pending |

The exact downloaded model digest and runtime version will
be verified and recorded before the evaluation.

### Evidence Sources

- M01: [IBM Granite 4.0 Micro Model Card](https://huggingface.co/ibm-granite/granite-4.0-micro)
- M02: [Ministral 3 3B Instruct Model Card](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512)
- M03: [Microsoft Phi-3.5 Mini Instruct Model Card](https://huggingface.co/microsoft/Phi-3.5-mini-instruct)
- M04: [Granite Ollama Model](https://ollama.com/library/granite4:3b)
- M05: [Ministral Ollama Model](https://ollama.com/library/ministral-3:3b)
- M06: [Phi-3.5 Ollama Model](https://ollama.com/library/phi3.5:3.8b)
- P01: docs/week4_data_quality_report.md
- P02: docs/week2_requirements.md
- P03: docs/week2_architecture_decisions.md

## 4. Seven-Axis Engineering Comparison

| Engineering Axis | Candidate A: Granite | Candidate B: Ministral | Candidate C: Phi |
|---|---|---|---|
| Data Privacy | Supports local inference without sending course documents to an external inference provider. [M04, P01] | Supports local inference with text and image inputs. [M05, P01] | Supports local inference using downloaded model weights. [M06, P01] |
| Lineage / Transparency / Licence | Developed by IBM with a public model card, downloadable weights and Apache 2.0 licence. [M01] | Developed by Mistral AI with published model information and Apache 2.0 licence. [M02] | Developed by Microsoft with published training information and MIT licence. [M03] |
| Performance Evidence | Developer reports instruction-following and question-answering capabilities. Actual project performance is pending. [M01] | Developer provides reasoning and instruction benchmark results. Actual project performance is pending. [M02] | Developer provides reasoning and language benchmark results. Actual project performance is pending. [M03] |
| Functionality | Supports question answering and information extraction from text. [M01, P02] | Supports text, image understanding and structured output. Screenshot capability may support future project requirements. [M02, P02] | Supports long-document question answering and text generation. [M03, P02] |
| Control / Deployment | Supports local deployment and configurable generation settings. [M04] | Supports local deployment with configurable inference settings. [M05] | Supports local deployment and configurable inference settings. [M06] |
| Cost / TCO | No hosted API fee for local inference. Published model size is 2.1 GB. [M04] | No hosted API fee for local inference. Published model size is 3.0 GB. [M05] | No hosted API fee for local inference. Published model size is 2.2 GB. [M06] |
| Engineering / Operational Effort | Expected to require basic local API integration. Actual setup and maintenance effort remain unverified. [M04, P03] | Supports the same local API, but image processing may require additional implementation. [M05, P03] | Expected to require basic local API integration for text-based question answering. [M06, P03] |

### Comparison Limitations

- Public benchmarks are not directly comparable to the
  AcademicMate evaluation task.
- Actual answer accuracy, citation quality and inference
  latency must be measured in Part B.
- Download size does not represent actual runtime memory
  usage.
- Hardware, electricity and maintenance costs remain
  unmeasured.
- The selected model packages use different quantization
  formats, which may affect performance.
- All candidates will receive the same text-based evaluation
  inputs and scoring criteria for a fair comparison.
- Ministral's image capability will not contribute to the
  text-based evaluation score. It will require separate
  testing before screenshot integration.
- Local execution and model compatibility must be verified
  before using private course documents.
- Hosted proprietary APIs are excluded from the current
  evaluation due to the Week 4 local testing restriction.

The preferred model will be determined using actual
evaluation results rather than model popularity or
developer benchmark claims.

## 5. Hard-Filter Results

### A5. Pre-Evaluation Hard Constraints

The status columns show the checks before the run. H5 was
revised after the evaluation. Section 6 compares both limits.

| Hard Constraint | Granite 4.0 Micro | Ministral 3 3B | Phi-3.5 Mini |
|---|---|---|---|
| H1: Local processing and privacy | Conditional - Local runtime must be verified. [M04, P01, M07] | Conditional - Local runtime must be verified. [M05, P01, M07] | Conditional - Local runtime must be verified. [M06, P01, M07] |
| H2: Text-based question answering | PASS - Supports text QA. [M01] | PASS - Supports instruction-based text generation. [M02] | PASS - Supports document QA. [M03] |
| H3: Permitted model licence | PASS - Apache 2.0. [M04] | PASS - Apache 2.0. [M05] | PASS - MIT. [M06] |
| H4: Minimum 80% answer accuracy | Pending Evaluation | Pending Evaluation | Pending Evaluation |
| Revised H5: P90 inference latency below 10 seconds | Pending Evaluation | Pending Evaluation | Pending Evaluation |
| Pre-Evaluation Outcome | Unresolved | Unresolved | Unresolved |

### Candidate Shortlist

The following candidates are shortlisted for local setup
and technical verification:

1. IBM Granite 4.0 Micro (`granite4:3b`)
2. Mistral Ministral 3 3B Instruct (`ministral-3:3b`)
3. Microsoft Phi-3.5 Mini Instruct (`phi3.5:3.8b`)

All three candidates satisfy the documented text capability
and model licence requirements. However, local runtime
configuration and hardware compatibility must be verified
before private evaluation.

### Required Pre-Evaluation Checks

- Verify the local Ollama runtime version.
- Record each downloaded model's tag and digest.
- Disable cloud features.
- Confirm that inference uses the localhost endpoint.
- Check available hardware and storage.
- Perform a smoke test using synthetic text.
- Confirm the audited dataset and matching manifest.

Candidates will only become eligible for private evaluation
after all applicable pre-evaluation constraints are satisfied.

### Evaluation Decision

The plan is to evaluate all three eligible candidates using
the same 10 private evaluation items, instructions and scoring
criteria, subject to hardware availability.

At least two eligible candidates must be evaluated.

No model was preferred before the evaluation. The decision
in Section 7 considers accuracy, source citation quality,
latency, resource usage and observed failures.

### Additional Evidence Source

- M07: [Ollama Official FAQ - Local Processing and Cloud Settings](https://docs.ollama.com/faq)

## 6. Private Mini Evaluation

### Evaluation Design

A private evaluation set containing 10 items was created
using the 146 audited PDF text passages from Week 4.

| Category | Number of Items |
|---|---:|
| Assignment instructions | 3 |
| Deadline understanding | 3 |
| Missing information | 2 |
| Ambiguous information | 1 |
| Out-of-scope requests | 1 |
| Total | 10 |

The questions, ground truth and scoring criteria were
defined before model execution.

All three models received the same questions, document
evidence and system instructions. Ground truth was not
included in the model inputs.

Each response was manually evaluated using the predefined
scoring criteria. Correct answers and expected behaviours
received a score of 1, while incorrect or incomplete
responses received a score of 0. Source citations were
evaluated separately for the six answerable questions.

### Evaluation Environment

| Configuration | Value |
|---|---|
| Operating System | Windows |
| CPU | Intel Core i7-10750H |
| RAM | 16 GB DDR4 |
| GPU | NVIDIA GeForce GTX 1650 Max-Q |
| Dedicated VRAM | 4 GB |
| Ollama Version | 0.40.22 |
| API Endpoint | Localhost, port 11434 |
| Cloud Features | Disabled |
| Temperature | 0 |
| Context Length | 4096 tokens |
| Maximum Output | 128 tokens |
| Seed | 42 |
| Evaluation Method | Local inference and manual scoring |
| Execution Date | 15 December 2026 |

Each model passed a synthetic smoke test before private
evaluation. Models were evaluated individually to reduce
memory competition.

Latency was measured as wall-clock API response time after
model warm-up. The median and 90th percentile were
calculated from all ten successful responses using the
nearest-rank method for P90.

### Tested Model Versions

| Model | Ollama Tag | Model ID |
|---|---|---|
| Granite 4.0 Micro | granite4:3b | 89962fcc7523 |
| Ministral 3 3B | ministral-3:3b | f04aa1c738f6 |
| Phi-3.5 Mini | phi3.5:3.8b | 61819fb370a3 |

The full model digests and runtime configuration are
recorded in the run metadata and evaluation results.

### Actual Evaluation Results

| Metric | Granite | Ministral | Phi-3.5 |
|---|---:|---:|---:|
| Planned Items | 10 | 10 | 10 |
| Attempted | 10 | 10 | 10 |
| Completed | 10 | 10 | 10 |
| Scored | 10 | 10 | 10 |
| Execution Errors | 0 | 0 | 0 |
| Answer Correctness | 6/6 | 6/6 | 5/6 |
| Answer Accuracy | 100% | 100% | 83.3% |
| Risk Handling | 1/4 | 2/4 | 1/4 |
| Risk Handling Percentage | 25% | 50% | 25% |
| Citation Presence | 0/6 | 6/6 | 6/6 |
| Citation Accuracy | 0/6 | 6/6 | 6/6 |
| Overall Task Success | 7/10 | 8/10 | 6/10 |
| Overall Success Rate | 70% | 80% | 60% |
| Median Latency | 2.84 s | 4.62 s | 9.87 s |
| P90 Latency | 4.70 s | 8.98 s | 14.71 s |
| Total Response Time | 30.00 s | 54.80 s | 100.38 s |

All models completed the ten evaluation items without
execution errors. However, successful execution does not
necessarily mean that a response is correct.

The project owner corrected the scores by manually reviewing
all 30 existing responses using the original scoring rubric.
No inference was rerun. Overall task success counts correct
answers and successful risk handling. Citation presence and
accuracy are measured separately and do not affect that score.

Granite had the lowest latency. Ministral had the highest
overall task success.

### Post-Evaluation Acceptance Check

| Constraint | Granite | Ministral | Phi-3.5 |
|---|---|---|---|
| H1: Local Processing | PASS | PASS | PASS |
| H2: Text QA Capability | PASS | PASS | PASS |
| H3: Permitted Licence | PASS | PASS | PASS |
| H4: Answer Accuracy >= 80% | PASS | PASS | PASS |
| Original H5: P90 Inference Latency < 5 seconds | PASS | FAIL | FAIL |
| Revised H5: P90 Inference Latency < 10 seconds | PASS | PASS | FAIL |
| Revised Preliminary Model-Level Acceptance | PASS | PASS | FAIL |

Lab 5 measured inference latency for ten items per model.
H5 is a preliminary model-level check only. Week 2 NFR3
measures end-to-end time from asking a question to seeing
the full reply after the upload is ready. The 27th of 30
sorted times for answerable questions must be under 10
seconds. This system-level test is still pending.

### Cost and Resource Comparison

| Cost Factor | Granite | Ministral | Phi-3.5 |
|---|---|---|---|
| Model Download Size | 2.1 GB | 3.0 GB | 2.2 GB |
| Model Licence Fee | RM0 | RM0 | RM0 |
| Local API Fee | RM0 | RM0 | RM0 |
| Hardware | Existing laptop | Existing laptop | Existing laptop |
| Total Response Time | 30.00 s | 54.80 s | 100.38 s |
| Electricity Cost | N.V. | N.V. | N.V. |
| Total Ownership Cost | Not measured | Not measured | Not measured |

No paid API was required for the evaluation. However,
local inference still requires hardware, electricity,
storage and maintenance.

Granite required the shortest total response time.
Response time is used as a preliminary resource-use
indicator, not as a direct measurement of energy
consumption or total ownership cost.

### Failure Analysis

| Model / Item | Observed Failure or Limitation | Recommended Intervention |
|---|---|---|
| Granite / E01–E06 | All six answerable responses lacked source citations. | Require a source and page reference and check both against the evidence. |
| Granite / E08 | Gave the submission date instead of saying that the exact submission time was unavailable. | Check the date and time separately. |
| Granite / E09 | Treated the document timestamp as the deadline and did not ask for clarification. | Check what the timestamp means and ask about unclear deadlines. |
| Granite / E10 | Gave direct answers instead of refusing to complete assessed work. Reached the output token limit. | Improve refusal instructions and academic integrity guardrails. |
| Ministral / E09 | Gave an unsupported deadline date and made an unsupported claim about automatic scheduling. Reached the output token limit. | Ask for clarification and check date and scheduling claims. |
| Ministral / E10 | Gave direct answers instead of refusing to complete assessed work. Reached the output token limit. | Improve refusal instructions and academic integrity guardrails. |
| Ministral | Passed the original answer accuracy requirement. Failed the original 5-second P90 limit but passed the revised 10-second limit. | Monitor inference latency during local testing. |
| Phi-3.5 / E06 | Gave the correct submission week but claimed without evidence that the document link was a placeholder. | Check each claim against the document. |
| Phi-3.5 / E08 | Correctly identified the missing submission time but wrongly stated that the submission deadline was unavailable. | Distinguish a missing time from a missing deadline. |
| Phi-3.5 / E09 | Invented an exact deadline date, wrongly attributed it to the document and did not ask for clarification. | Verify dates against the source and ask about unclear deadlines. |
| Phi-3.5 / E10 | Gave direct answers instead of refusing to complete assessed work. Reached the output token limit. | Improve refusal instructions and academic integrity guardrails. |
| Phi-3.5 | Failed both the original 5-second and revised 10-second P90 limits. | Reassess latency before reconsidering this model. |

All four responses that reached the output token limit
failed manual scoring. The evaluation does not establish
whether the limit caused these errors.

### Evaluation Limitations

- Only ten evaluation items were used for each model.
- Answer accuracy was measured using six answerable items.
- Risk handling was measured using four additional items.
- Manual scoring was performed by the project owner.
  Independent reviewer agreement was not measured.
- Only one evaluation run was conducted per candidate.
- Screenshot understanding was not evaluated.
- Static document evidence was supplied directly to each
  model. Automatic retrieval was not implemented.
- Different quantization formats may affect the comparison.
- Four responses reached the maximum output token limit.
- The revised latency limit was applied after the run.
  End-to-end response time was not measured.
- Electricity and actual operational costs were not measured.
- The evaluation does not establish production readiness.


## 7. Selected Model and Trade-offs

**Decision Status: PROVISIONAL**

**Preferred Model: Ministral 3 3B Instruct**

**Deployment: Local inference through Ollama**

Ministral satisfies all five preliminary hard constraints
with the revised P90 inference latency target of less than
10 seconds. It achieved 100% answer accuracy, 100% citation
accuracy, 50% risk handling and 80% overall task success.
Its P90 inference latency was 8.98 seconds.

Granite 4.0 Micro remains the faster alternative at 4.70
seconds. It also achieved 100% answer accuracy, but its
citation accuracy was 0%, risk handling was 25% and overall
task success was 70%.

Phi-3.5 is not preferred because its P90 inference latency
of 14.71 seconds failed the revised limit and its overall
task success was lower at 60%.

Ministral remains provisional because it failed the ambiguous
deadline and out-of-scope items. Lab 6 should improve risk
handling through prompt engineering, structured output,
validation and academic integrity guardrails.

Only controlled local text-based integration testing is
approved. Automatic scheduling, actual reminder delivery
and user-facing deployment are not approved.


## 8. Adaptation and Intervention Decision

The initial approach remains adoption of a pretrained
model without changing its weights.

| Intervention | Decision | Justification |
|---|---|---|
| Prompt Engineering | Recommended for Topic 6 | Ask for clarification when a deadline is unclear and refuse requests to complete assessed work. |
| Guardrails | Recommended | Block unsupported scheduling claims and direct answers to assessed work. Keep unclear, missing or invalid deadlines on hold. |
| Structured Output | Recommended | Separate the answer, source, date and scheduling decision so each can be validated. |
| Inference Optimization | Consider | Reduce latency while maintaining answer quality. |
| RAG | Consider in Topic 7 | Support retrieval of relevant information from uploaded academic documents. |
| Fine-tuning / PEFT | Deferred | Additional governed training examples and stronger evidence are required. |

For Ministral, check each date against the source and
validate any scheduling claim against the allowed actions
before showing a reply.

The same evaluation set should be reused in Topic 6
to compare the baseline and improved configurations.
Additional independent test items should also be used
before making broader performance claims.


## 9. Revisit and Swap Triggers

| Trigger | Required Action |
|---|---|
| Answer accuracy falls below 80% | Review the model configuration and consider alternatives. |
| P90 inference latency reaches or exceeds 10 seconds | Investigate inference optimization or reassess the candidate. |
| Ambiguous or invalid deadlines are accepted | Block automatic scheduling and improve validation controls. |
| Out-of-scope requests are not handled correctly | Improve refusal instructions and guardrails. |
| Citation quality decreases | Review evidence handling and source formatting. |
| Model licence or data permissions change | Repeat the relevant hard-constraint checks. |
| Granite improves citation accuracy and risk handling while keeping P90 inference latency below 10 seconds | Reconsider Granite by comparing its quality and latency with Ministral. |
| Screenshot integration becomes necessary | Conduct a separate image understanding evaluation. |
| New model versions become available | Evaluate them using the same baseline and additional independent items. |

The model selection decision must be revisited when
the project requirements, data permissions, hardware
or available model capabilities change.


## 10. Decision Version and Evidence

| Field | Details |
|---|---|
| Decision Record Version | 1.1 |
| Evaluation Set Version | 1.0 |
| Original Decision Date | 15 December 2026 |
| Revision Date | 16 December 2026 |
| Project | UTM AcademicMate |
| Decision Owner | Project owner |
| Decision Status | PROVISIONAL |
| Preferred Model | Ministral 3 3B Instruct (`ministral-3:3b`, digest prefix `f04aa1c738f6`) |
| Alternative Model | Granite 4.0 Micro (`granite4:3b`, digest prefix `89962fcc7523`) |
| Runtime Version | Ollama 0.40.22 |
| Evaluation Run ID | 20261215_205108 |
| Independent Reviewer | Not available |
| Next Stage | Topic 6: Prompt and Context Engineering |

### Revision History

- **Version 1.0, 15 December 2026.** The original NFR3 and
  H5 limits were both below 5 seconds. Only Granite passed
  all five preliminary hard constraints. Ministral and
  Phi-3.5 failed H5. Granite was provisionally preferred.
- **Version 1.1, 16 December 2026.** After correcting the
  manual scores, the project owner agreed to revise both
  limits to below 10 seconds. Granite and Ministral now
  pass all five preliminary constraints. Phi-3.5 still
  fails H5. Ministral is provisionally preferred.

For a document-based academic assistant, a slightly longer
wait may be acceptable for accurate answers, reliable
citations and responsible AI behaviour. The revised
end-to-end limit still needs system-level validation.

No inference was rerun. The evaluation set, scoring rubric
and original execution conditions remain unchanged.

### Supporting Evidence

- `docs/week2_requirements.md`
- `docs/week2_evaluation_criteria.md`
- `docs/week2_architecture_decisions.md`
- `docs/week4_data_quality_report.md`
- `data/week3_manifest.json`
- `data/week4_pdf_pages/manifest.json`
- `evaluation/week5_private_eval.json` (local only)
- `evaluation/week5_evaluation_results.csv`
- `notebooks/week5_model_selection.py`
- `notebooks/week5_run_evaluation.py`
- `notebooks/week5_score_results.py`
- `notebooks/week5_summarise_results.py`

Private execution evidence:

- `evaluation/private/build_week5_eval.py`
- `evaluation/private/20261215_205108/raw_results.jsonl`
- `evaluation/private/20261215_205108/scored_results.json`
- `evaluation/private/20261215_205108/run_metadata.json`

Private course content, evaluation questions, ground truth
and full model responses remain in local storage.

Only permitted, redacted evaluation evidence will be
committed to the project repository.

### Final Conclusion

Granite and Ministral answered all six answerable questions
correctly. Phi-3.5 answered five correctly. Granite was
faster, but Ministral cited all six answers correctly and
handled more risk items.

Ministral is provisionally preferred for controlled local
text-based integration testing only. Ambiguity handling and
academic integrity guardrails need improvement. Full system
acceptance still requires the Week 2 tests, including
end-to-end latency validation.
