import re


def parse_log(log: str) -> dict[str, str]:
    """Parse UTscapy test runner output into per-test results.

    Args:
        log: Full stdout+stderr output of `bash run_test.sh 2>&1`.

    Returns:
        Dict mapping test_id to status.
        - test_id format: "test/file.uts::Test name" (with [N] suffix for duplicates)
        - status: one of "PASSED", "FAILED"
    """
    # Strip ANSI escape codes
    ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
    log = ansi_escape.sub('', log)

    results = {}
    # Track (file, name) -> occurrence count for deduplication
    seen: dict[tuple[str, str], int] = {}
    current_file = None

    # Match loading lines: "━ Loading: test/foo.uts" or "-- Loading: test/foo.uts"
    loading_re = re.compile(r'^[━\-]+\s+Loading:\s+(\S+\.uts)', re.MULTILINE)
    # Match test result lines: "passed DEADBEEF 000.01s Test name here"
    result_re = re.compile(r'^(passed|failed)\s+[0-9A-F]{8}\s+\d+\.\d+s\s+(.+)$', re.MULTILINE)

    # Build a list of (position, event_type, data) sorted by position
    events = []
    for m in loading_re.finditer(log):
        events.append((m.start(), 'load', m.group(1)))
    for m in result_re.finditer(log):
        events.append((m.start(), 'result', (m.group(1), m.group(2).strip())))

    events.sort(key=lambda x: x[0])

    for pos, etype, data in events:
        if etype == 'load':
            current_file = data
        elif etype == 'result' and current_file is not None:
            raw_status, name = data
            status = 'PASSED' if raw_status == 'passed' else 'FAILED'
            key = (current_file, name)
            count = seen.get(key, 0) + 1
            seen[key] = count
            if count == 1:
                test_id = '%s::%s' % (current_file, name)
            else:
                test_id = '%s::%s[%d]' % (current_file, name, count)
            results[test_id] = status

    return results

