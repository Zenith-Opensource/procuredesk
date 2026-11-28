# Challenges

This project was initially overwhelming because of the amount of information and the number of files provided. There were multiple files whose purpose and connections I was not familiar with. A major part of the challenge was understanding how the different parts of the project worked together before I could confidently start making changes.

## Challenge 1: Understanding the codebase and how the files connect

- **What happened?**

  At the beginning, I found it difficult to understand the project because there were multiple files, each serving a different purpose. I was unfamiliar with some of the functions and the overall structure of the application. Understanding the codebase took approximately 80–90% of my initial project time.

- **What did you try first, and what did you observe?**

  After cloning my repository, the first thing I did was look for the `README.md` file. Similar to most open-source projects, it provided an overview of the project and instructions on where to start.

  I then referred to the provided Student Guide PDF, which explained the assigned issues and helped me navigate the different files. I read the issue descriptions one by one and started connecting them to the corresponding functions in `workflows.py`.

  I gradually realised that the files were interconnected rather than independent. The README explained the project, the issue descriptions explained what needed to be fixed, and the workflow functions handled the actual calculations and conditions.

- **How did you find the cause?**

  The main difficulty was understanding how data moved through the application. I initially found `demo.py` particularly confusing because it used some functions and methods I had not encountered before.

  However, I realised that I did not necessarily need to understand every individual function immediately. By following the overall workflow, I could understand how the input data was being processed, how functions from `workflows.py` were being called, and how the final outputs were produced.

- **What change resolved it?**

  Instead of trying to understand the entire codebase at once, I used the README, Student Guide and issue descriptions as a roadmap. I then followed the data flow from `data.jsonl` through `demo.py` to `workflows.py` and its returned results.

  Running `demo.py` also helped me connect the code to actual outputs, making the purpose of each workflow easier to understand.

- **What would you do differently next time?**

  In future projects, I would begin by creating a small map of the codebase, identifying the important files, their responsibilities and how they communicate with each other. This would help me avoid spending so much time navigating the project before beginning implementation.

## Challenge 2: Identifying an overlooked edge case in reliability

- **What happened?**

  While fixing the third function, `reliability()`, I initially corrected the denominator to consider only completed orders instead of completed and pending orders. However, I overlooked the situation where a supplier had zero completed orders.

  In this situation, calculating a reliability percentage would not make sense because there was no completed delivery history to evaluate.

- **What did you try first, and what did you observe?**

  I initially tested the function using the sample outputs from `demo.py` and then ran the complete test suite using:

  `python3 -m unittest -v`

  The test results showed that most cases were passing, but there was still a failing case related to the reliability function.

- **How did you find the cause?**

  I reviewed the failing test cases and noticed a similarity between them. They involved situations where there were no completed orders.

  I went back to the issue descriptions and realised that I had missed an important edge case: when the number of completed orders is zero, the function should return `None` instead of attempting to calculate a percentage.

- **What change resolved it?**

  I added a condition to check whether `completed` was zero.

  If completed orders were zero, the function returned `None`. Otherwise, it calculated the reliability percentage using only completed orders.

  After making this change, I ran the complete test suite again and all 300 tests passed.

- **What would you do differently next time?**

  I would pay more attention to edge cases while reading the issue descriptions, especially conditions involving zero values, empty records and incomplete data. I would also identify these cases before implementing the main logic rather than relying entirely on the test results to discover them.

## Other challenges

Apart from these two major challenges, another learning experience was understanding the existing testing structure. Initially, I was more focused on the sample outputs from `demo.py`, but running the complete test suite helped me understand how important it is to verify a solution against multiple scenarios rather than relying on just a few examples.

The overall implementation became much more straightforward once I understood the relationships between the files and the purpose of each workflow.

This project taught me that understanding an existing codebase is an important part of development. Writing the actual correction may take less time than understanding where the problem originates and how a change might affect the rest of the application.
