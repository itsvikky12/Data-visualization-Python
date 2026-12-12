numbers = range(1, 6)

# A generator expression produces values only as the loop asks for them.
squares = (number**2 for number in numbers)

print(type(squares))
print(next(squares))
print(list(squares))  # The first value was already consumed by next().

# A generator can also include a filter.
even_squares = (number**2 for number in range(1, 11) if number % 2 == 0)
for square in even_squares:
    print(square)
