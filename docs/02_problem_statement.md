# problem statement

Separate exports have incompatible clocks and keys. Counting every incoming row inflates ICU activity when a producer retries. Joining billing before reducing the many ICU rows per encounter also inflates revenue. Preserve original records and aggregate each fact at its own grain before comparing totals.
