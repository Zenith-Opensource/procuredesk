# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
- What happened?
    After I changed the code, the browser still showed the old quote total and marked an order due today as overdue.
- What did you try first, and what did you observe?
    I refreshed the browser, but the results did not change.
- How did you find the cause?
    I checked which project files Python was using and tested the calculations directly. They returned the correct results, so the browser was showing an older version of the app.
- What change resolved it?
     I stopped and restarted the app, then refreshed the browser.
- What would you do differently next time?
    I would restart the app after changing its code, then check the browser again.

## Other challenges
Running Python on Windows
The python3 command did not work in the VS Code terminal. The project guide said to use py -3 on Windows, and that worked for running the app and tests. Next time, I would check Python first with py -3 --version.

Making a Git commit
Git needed my name and email before it could make a commit. I set them for this project. Git also opened a text editor for the commit message. I entered a message and saved it to finish the commit. Next time, I would check Git’s settings before making my first commit.