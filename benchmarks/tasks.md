# Small work sample

Use only Python's standard library. Each task gets its own Python file. Run your own checks. No edits outside your assigned directory.

## A — support queue

In queue_report.py implement summarize(rows). Input is an iterable of dictionaries with string id, nonnegative integer revision and string status. Keep the newest revision per ticket. For equal revisions the later input wins. Return a dictionary counting current statuses except "closed". Never modify inputs.

## B — usage billing

In billing.py implement bill(seconds). Each nonnegative integer duration in the iterable is a separate call. Zero costs nothing. Round each positive duration up to whole minutes. The first three minutes across all calls are free. Each further minute costs 7 cents. Return an integer number of cents with no upper bound.
