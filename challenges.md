# Challenges

## Main challenge
Three failures had similar symptoms but different rules. I ran named contract tests, traced them through `workflows.py`, and fixed one guarded condition at a time.

## Edge cases
- `late()` could not treat the due day or zero/negative remaining as overdue.
- `reliability()` could not divide by completed plus pending or use pending as a denominator.
- Quote arithmetic could not apply freight per unit.

## Result
The fixes are isolated in `workflows.py`, with 13 focused regression tests covering normal and boundary cases. Named tests and full discovery confirmed the behavior.
