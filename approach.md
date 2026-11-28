# Approach

## Problem understood
First, I opened the ProcureDesk project and tried to understand how it works. While checking the project, I found three problems. The quotation calculation was not including delivery charges, some orders were showing the wrong overdue status, and supplier reliability was including pending orders.

I also added a new feature called Supplier Selection Reason. With this feature, a buyer can select a supplier and write why they selected that supplier.

## Codebase map
I checked these files to understand the project:
app.py - Runs the website.
index.html - Contains the webpage.
style.css - Used for website design.
inputs.py - Reads and checks user input.
product.py - Processes the input and prepares the results.
workflows.py - Contains the main calculations.
test_contract.py - Contains tests for checking the code.

The user enters data on the website. The application processes that data using Python and shows the results in the browser.

## Plan
I followed these steps while working on the project:
1. First, I explored the project files.
2. I ran the existing tests to understand the problems.
3. I fixed the three bugs one by one.
4. I added new tests for checking my changes.
5. I added the Supplier Selection Reason feature.
6. I tested the feature with valid and invalid inputs.
7. Finally, I ran all the tests again.

I used the existing project structure and did not add any new libraries.

## Implementation summary

### 1. Quote calculation
I fixed the quotation calculation by adding the delivery charge to the total price. Now the delivery charge is added only once per order.

### 2. Overdue orders
I corrected the overdue order condition. Now an order is marked overdue only when its due day has passed, some units are still remaining and the order is active.

### 3. Supplier reliability
I corrected the supplier reliability calculation. Now pending orders are not included. If there are no completed orders, the result is None.

### 4. New feature
I added the Supplier Selection Reason feature.
Users can enter a supplier name and a reason for selecting that supplier. The program checks whether the supplier exists and whether a reason has been entered.
The selected supplier and reason are displayed in a separate section on the website.

## Verification
I tested the changes using different inputs and Python unit tests.
I added tests for:
- Zero delivery charges.
- Negative remaining units in an order.
- Excluding pending orders from supplier reliability.
- Valid supplier selection.
- Invalid supplier selection.
- Empty selection reason.

I also opened the website in my browser and checked whether the new feature was working.

I used these commands:
py -3 -m unittest -v test_contract
py -3 -m unittest discover -v


The final result was 306 tests passed with 0 failures.