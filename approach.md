# Approach

## Problem understood
In your own words, describe the user problem and the behavior that needs to change.

==> The user needs to compare delivered costs of quotations, identify overdue orders, and assess supplier reliability. The expected behavior includes calculating delivered costs accurately, determining overdue orders based on due dates and remaining units, and calculating the percentage of completed orders delivered on time.

## Codebase map
List the files or modules you inspected and explain how data moves through the application.

==> The main files inspected are (workflows.py), which contains the logic and the functions for calculating delivered costs, identifying overdue orders, and assessing supplier reliability. Data moves through the application by taking input from quotations and orders, processing them through the functions in (workflows.py), and returning the results to the user, and another file is (demo.py) which is used to trace inputs and outputs for testing and debugging purposes, and (issues.md) which contains the user stories and expected outputs behavious.

## Plan
Describe the implementation steps and why you chose them. Include important alternatives you considered.

==> The implementation steps include:
1. Reviewing the existing code in (workflows.py) to understand the current logic and identify any issues or areas for improvement.
2. Writing unit tests to cover the expected behavior for delivered costs, overdue orders, and supplier reliability.
3. Implementing the necessary changes in (workflows.py) to ensure that the functions return the correct results based on the user stories in (issues.md).   
## Implementation summary
Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together.
==> The changes made in (workflows.py) are linked to the user stories in (issues.md). The functions for calculating delivered costs, identifying overdue orders, and assessing supplier reliability were updated to ensure they return the correct results. The unit tests were added or modified to cover the expected behavior, and the changes were committed to the repository with appropriate commit messages.
## Verification
List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful.
==>> The following commands were run to verify the changes:
- `python3 -m unittest -v` from the track directory to run the unit tests.
