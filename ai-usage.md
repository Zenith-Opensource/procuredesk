# AI Tool Use

I used Claude (Anthropic) during this evaluation. Disclosure below.

## What I asked for

- An explanation of the student guide and the assessment criteria before I
  started, so that I could plan the day against the marks.
- Help reading the failing test output: how to group 238 failures by the
  function under test rather than working through them one at a time.
- Discussion of each issue's contract, the evidence in the test data, and the
  alternatives for each fix.
- Drafts of the regression tests, the feature module and the documentation,
  which I then reviewed, ran and edited.

## What I accepted and what I changed

I accepted the structure of the three fixes after checking each against
ISSUES.md and the failing assertions myself. For Issue 1 I confirmed the
once-per-order reading from the arithmetic in quote(21, 1540, 269) rather than
taking the wording on trust.

I rejected a suggestion to add a .gitignore entry for my baseline output as
unnecessary scope, and an initial plan to commit Issues 2 and 3 together,
because separate commits show the failure count falling at each step.

## How I verified the result

- Ran python3 -m unittest discover after every change and recorded the actual
  counts: 238 failures at the start, then 156, 83 and 0.
- Predicted the drop before each fix and compared it with the measured result.
- Checked each fix in the running browser against the walkthrough in the
  student guide, not only in the test suite. This caught a case where the
  suite was green while the page was still wrong, because the tests bypass
  product.py.
- Exercised the feature in the browser with a normal case and a boundary case.

I did not paste any private data or credentials into the tool. I can explain
and defend every line of the code I have submitted, and I can make a small
change to it on request.
