# Three-Minute Demo Script

## 0:00-0:30 Setup

Show `make seed`, then open the dashboard at `http://localhost:3000`. Point to live API status, examples, labels, outputs, latency, cost, agreement, and failure categories.

## 0:30-1:05 Dataset Versioning

Open Datasets. Upload the sample JSONL from the text area or show the seeded dataset version. Call out that the raw artifact path is preserved and each experiment references a version ID.

## 1:05-1:40 Evaluation Run

Open Experiments. Create a Claude-vs-open-source run against the latest dataset version. Run the evaluation and refresh the dashboard. Show exact-match accuracy, win-rate placeholders, latency, cost, and failure taxonomy.

## 1:40-2:20 Human Feedback

Open Labeling. Load a blind pairwise comparison. Pick Output A or Output B, set confidence, submit the label, and show the label count update. Mention randomized ordering, confidence, comments, QC examples, and role-based headers.

## 2:20-2:45 Reward Model and Failures

Click Train. Explain that labels are converted into winner/loser samples for TF-IDF logistic regression. Open Failures and show prompt, output, expected answer, category, and latency for individual review.

## 2:45-3:00 CI/CD

Open CI Gates and run the regression check. Show pass/fail status and connect it to `make regression` in pull-request workflows.

