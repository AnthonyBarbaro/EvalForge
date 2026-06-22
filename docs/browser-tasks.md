# Optional Playwright Computer-Use Tasks

These tasks are designed for isolated browser containers. Each task should record task success, action count, runtime, tool errors, and recovery attempts.

1. Find the current API status indicator on the dashboard.
2. Upload a three-line JSONL dataset through the Datasets tab.
3. Create an experiment from the newest dataset version.
4. Run the experiment and wait for status `completed`.
5. Load a blind A/B comparison and submit a preference.
6. Navigate to Failures and extract a table of failure categories.
7. Run the CI gate and record pass/fail status.
8. Recover from a renamed tab by using visible navigation labels.

Recommended success criteria:

- Success rate: completed task divided by attempted tasks.
- Runtime: wall-clock seconds from first browser action to final assertion.
- Tool errors: Playwright exceptions or selector failures.
- Recovery attempts: alternate selectors or navigation paths used after the first plan failed.

