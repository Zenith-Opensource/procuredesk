# AI Tool Use

I used GitHub Copilot through Copilot SDK in VS Code as an implementation and verification assistant.

I asked it to trace the supplied files and establish the 300-test baseline before edits. I accepted the baseline, workflow diagnosis, and focused test-first edits after reviewing the named failures and supplied test argument order myself.

I asked it to implement the web ranking and `Record decision reason` feature using the existing standard-library starter. I accepted the changes, but I reviewed the resulting HTML, POST handling, validation, and test file. I verified behavior with `python3 demo.py`, named unittest commands, full discovery, HTTP POST requests, and `python3 -m py_compile`.

I asked it to draft these documents from the actual changes and test evidence. I reviewed and accepted the specific descriptions after checking the files and final 316-test result. I did not send private credentials or repository secrets to the AI.
