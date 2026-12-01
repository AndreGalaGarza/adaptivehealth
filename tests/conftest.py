"""Print recorded scientific-screen values so that passing runs still report them."""


def pytest_terminal_summary(terminalreporter):
    lines = [
        value
        for outcome in ("passed", "failed")
        for report in terminalreporter.stats.get(outcome, [])
        if report.when == "call"
        for name, value in report.user_properties
        if name == "screen"
    ]
    if lines:
        terminalreporter.section("recorded scientific screens")
        for line in lines:
            terminalreporter.write_line(line)
