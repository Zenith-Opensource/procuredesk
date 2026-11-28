# Approach

## Problem understood
ProcureDesk helps a buyer compare supplier prices, check overdue orders, and understand supplier reliability.
I had to fix three bugs in the existing code and add one new feature to make supplier performance easier to understand.
## Codebase map
I checked these files:
workflows.py – Contains the main functions for quote calculation, overdue orders, reliability, and supplier rating.
product.py – Takes the input data, calls the functions, and prepares the results.
app.py – Runs the local web server.
index.html – Displays the inputs and results on the website.
The user enters data on the website. app.py sends it to product.py, which uses functions from workflows.py to calculate the results and display them.
## Plan
First, I worked on the three existing bugs:
Fixed the quote calculation by adding delivery charges.
Fixed the overdue condition by checking the due date, remaining quantity, and active status.
Fixed supplier reliability by excluding pending orders from the calculation.
After that, I decided to add a Supplier Performance Rating feature.
I chose this feature because it makes supplier reliability easier to understand using stars and simple labels.
## Implementation summary
I made the following changes:
Updated the quote() function to include freight.
Updated the late() function to check all required conditions.
Updated the reliability() function to consider only completed orders.
Added a new supplier_rating() function that gives suppliers stars and performance labels.

Connected the new function to product.py.
Added Stars and Performance columns to the supplier reliability table.
## Verification
I ran the tests using:
python3 -m unittest discover -v
And the result was:
Ran 306 tests

OK
I also tested the supplier rating function separately and ran the website using:
python3 app.py
I checked the website with sample data.
Supplier A showed 75.0% reliability, 3 stars, and Good.
Supplier B showed No completed orders and Not Rated.
Both suppliers appeared correctly in the final table.
