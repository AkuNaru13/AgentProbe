"""Choose Playwright's open-source Chromium shell or a local browser channel."""

import os


def launch_browser(pw):
    executable = os.getenv("TRACEVOUCH_CHROMIUM")
    if executable:
        return pw.chromium.launch(executable_path=executable)
    return pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "chrome"))
