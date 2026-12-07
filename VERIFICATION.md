# Final verification

A fresh local Git clone of the implemented experiment was tested using a newly
created Python 3.12.16 virtual environment and a fresh requirements installation.
Saved result files were removed in that clone before running the pipeline.

- Default command: `python main.py` (real loading, fitting and evaluation).
- Wall time including interpreter startup: **38.242 seconds**.
- Peak child-process RSS: **226.82 MiB** on Linux (232260 KiB).
- 14 automated tests passed.
- Seven numeric/selection output files reproduced **byte-for-byte**, including
  every per-round prediction, session metric, condition/game aggregate, adaptation
  metric, selected configuration and human confusion matrix.
- All 700 live predictions were independently reconstructed from logged seeds and
  earlier moves during every final run.
- Full dataset equals runnable sample. No GPU, credentials or services are used.
- Main report: **3,308 whitespace-counted words** excluding references/disclosure.
  Abstract: **202 words**. Local report/README links and figure paths checked.
- Figures were generated from actual outputs and visually inspected for readability.

Machine-specific runtime/platform fields are expected to vary. The clean run used
the pinned scientific packages; installed dependencies are recorded in
results/sample/environment.txt. The raw personal upload and temporary synthetic
test logs are not in the package.

## Boundaries

This is a fresh **local** clone verification, not a verification of a newly pushed
GitHub commit. The student still needs to upload/push the final files, inspect
report rendering/access on GitHub, and copy that remote commit's full SHA.
The Windows game launcher was not run on the student's machine by the assistant.
The final numerical pipeline and tests were checked on Linux.

No additional experiment is necessary merely to reproduce these results. The
student should review the code, report, data-sharing choice and AI disclosure
before submission. No claim is made that this review has already happened.

After the clean run, confusion-matrix colors were normalized from zero to improve
text contrast. This presentation-only change was regenerated from the same saved
counts; numerical results and evaluation logic were unchanged.
