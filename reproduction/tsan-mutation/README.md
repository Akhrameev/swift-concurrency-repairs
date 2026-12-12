# Thread Sanitizer and lifecycle mutation evidence

Status: **PENDING_TSAN_ARTIFACTS**. Experiment design and execution credited to Akhrameev, subject to **PENDING_AKHRAMEEV_CONFIRMATION**.

Akhrameev reports that sequential replays produced zero TSan reports. Sequential actions make this uninformative about real concurrent schedules. On a copy of the Kingfisher #2526 cancellation component under concurrent actions, removing the lock reportedly produced a TSan data-race report; removing the cancellation latch while retaining the lock reportedly left TSan silent while most cancellations were lost. These are attributed reports, not artifact-verified results in this repository. No exact counts are available here.

Before release, supply:

- Upstream base SHA, copied source and its license, copy hash, and minimal mutation diffs (baseline, lock removed, latch removed).
- Fixture and valid concurrent schedule, controls, iteration counts, cancellation-loss counts and TSan report counts for each condition.
- Exact commands and environment: OS, architecture, Xcode/Swift/runtime, language mode, optimization, sanitizer instrumentation and options.
- Raw and sanitized logs, exit statuses, timestamps, hashes and redaction policy; evidence that TSan instrumentation was active.
- Separate replay logs for Nuke #916, Kingfisher #2526 and NIO #3453, identifying whether faulty and repaired revisions were both instrumented.

Do not infer sanitizer blindness from sequential replay silence. Do not add mutation variants to the 29-family denominator. Keep build output and package caches in a unique external scratch folder with explicit SwiftPM scratch/cache paths.
