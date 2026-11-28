# Challenges

## Challenge 1: Only the Last Supplier Was Showing
- What happened? After adding the supplier rating feature, only the last supplier was appearing in the reliability table.
- What did I try first? I checked the website output and noticed that Supplier A was missing while Supplier B was showing.
- How did I find the cause? I checked the loop in product.py and found an issue with where the results list was initialized.
- What change resolved it? I moved rates = [] outside the loop so that the results of all suppliers could be stored.
- What would I do differently next time? I would check indentation and list placement more carefully.
## Other challenges

### Understanding the Existing Code
At first, I found it difficult to understand how app.py, product.py, and workflows.py work together. I went through the files and understood how data moves from the website to the Python functions and then back to the results table.
### Connecting the New Feature
Initially, my supplier_rating() function was working, but its result was not appearing on the website. I understood that I also needed to import and call the function in product.py. After connecting it and updating the table, the ratings started appearing correctly.
### Testing the Changes
I ran the test cases after making the changes and checked the website using sample data. All 306 tests passed, and both suppliers appeared with the expected ratings.