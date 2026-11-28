def parse(rows, converters, label):
    result=[]
    for i,row in enumerate(rows,1):
        try:
            if len(row)!=len(converters):
                raise ValueError('wrong number of columns')
            result.append(tuple(fn(value.strip()) for fn,value in zip(converters,row)))
        except ValueError as exc:
            raise ValueError(f'{label}, row {i}: {exc}. Check the column guide above.') from exc
    return result

def whole(value):
    n=int(value)
    if n<0:
        raise ValueError('expected a non-negative whole number')
    return n

def yesno(value):
    if value.lower() not in ('yes','no'):
        raise ValueError('enter yes or no')
    return value.lower()=='yes'

# addition from our side -------------------------------------------------

def unique_names(records, label):
    seen = []
    for record in records:
        name = record[0]
        if name.lower() in seen:
            raise ValueError(f'{label}: "{name}" appears more than once.')
        seen.append(name.lower())
