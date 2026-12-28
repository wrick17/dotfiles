# Test tabs

Each agent tests in its own background Ardia tabs. Follow [Drive Ardia](../SKILL.md#drive-ardia) for opening and closing them. Open the tab when the check starts.

## During each check

- Work only in tabs you opened, including popups they open.
- Restore any persona or experience you switched.
- Stay signed in: logging out and typing credentials belong to the user.
- For responsive and theme checks, use `browser_act` `set viewport <w> <h>` and `set media dark|light`. `set viewport` takes the tab off-screen and out of the Agents group. When done, close it instead of running `set viewport reset`, which reloads the page in a new tab outside the group.

## Proof screenshots

- Every proof screenshot shows the page URL. The capture has no address bar, so overlay `location.href` on the page with `page.evaluate` before capturing, then remove it.
- Save with `page.screenshot({path})` to a private subfolder of the session temp folder.
