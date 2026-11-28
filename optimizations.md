# Optimizations

## Implemented

- Fixed the quote calculation so that delivery charges are included in the total cost.
- Improved overdue order checking by adding all the required conditions.
- Changed supplier reliability calculation to exclude pending orders.
- Added a Supplier Performance Rating feature that displays stars and labels based on reliability.
- Updated the website table to show supplier ratings, making it easier to compare suppliers.
These changes improved the correctness and usability of the project. I did not measure any speed or memory improvements.

## Considered but not implemented

I considered adding a feature to let users change the rating limits themselves. I did not implement it because the fixed rating system was enough for this project.
I also considered adding more detailed supplier reports, but kept the project simple and focused on the required workflows and my new feature.

## Future improvements

- Allow users to set their own rating limits.
- Add a supplier performance report.
- Improve the website design to make results easier to read.
- Add more test cases for different supplier ratings and order conditions.
- Store supplier history so that performance can be checked over time.