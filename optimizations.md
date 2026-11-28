# Optimizations

## Implemented
Describe any improvement to speed, memory use, reliability, clarity, or usability. Include a before-and-after measurement if you have one; do not invent measurements.
-- Used simple functions to keep the code easy to read, understand, and maintain.
-- Calculated supplier totals by including both unit cost and delivery charges, so suppliers can be compared fairly.
-- Used conditions to identify overdue orders accurately.
-- Handled the case where a supplier has no completed deliveries by returning None, avoiding division by zero.
-- No performance measurements were taken because the example uses a small amount of data.

## Considered but not implemented
Describe other options and why you did not implement them within the evaluation scope.
-- I considered adding more detailed error handling for invalid inputs, but it was not necessary for the given example.
-- I considered adding more complex sorting and filtering options, but the existing calculations were sufficient for the task.
-- I did not add a database because the example uses manually entered data.

## Future improvements
List the next improvements you would make with more time, data, or production infrastructure.
-- Add input validation to prevent incorrect or missing data.
-- Allow users to add more suppliers and purchase orders dynamically.
-- Store supplier and order information in a database.
-- Add a dashboard with charts to visualize supplier costs and reliability.
-- Automate overdue order notifications and follow-up reminders.
-- Add more test cases to check edge cases and improve reliability.