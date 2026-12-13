from dataclasses import dataclass
from typing import Union

usr_input = input(": ")
usr_input = "".join(usr_input.split())

tokens = []

OPERATORS = "+-*/^"

NUM = "NUM"
OP = "OP"
FUN = "FUN"
COM = "COM"
LPAR = "LPAR"
RPAR = "RPAR"

SINGLE_TOKENS = {
    ',': COM,
    '(': LPAR,
    ')': RPAR,
}

@dataclass(repr=False)
class Token:
    type: str
    value: Union[float, str]

    def __repr__(self) -> str:
        return f"({self.type}: {self.value})"

def find_num_fun(text, i, token_type):
    j = i + 1
    token_str = text[i]

    while j < len(text) and (
        (token_type == NUM and (text[j].isnumeric()) or text[j] == '.') or
        (token_type == FUN and text[j].isalpha())
    ):
        token_str += text[j]
        j += 1

    if token_type == NUM:
        decimal_count = 0
        for k in range(len(token_str)):
            if token_str[k] == '.' and decimal_count <= 1:
                decimal_count += 1
        if decimal_count >= 1:
            raise ValueError(f"Too many decimals at index {k}")
        tokens.append(Token(token_type, float(token_str)))
    elif token_type == FUN:
        tokens.append(Token(token_type, token_str))

    return j

i = 0
while i < len(usr_input):
    char = usr_input[i]

    if char in OPERATORS:
        tokens.append(Token(OP, char))
        i += 1

    elif char in SINGLE_TOKENS:
        tokens.append(Token(SINGLE_TOKENS[char], char))
        i += 1

    # Find full number
    elif char.isnumeric():
        i = find_num_fun(usr_input, i, NUM)

    # Find full function
    elif char.isalpha():
        i = find_num_fun(usr_input, i, FUN)

    else:
        raise ValueError(f"Unexpected character '{char}' at index {i}")

print(tokens)