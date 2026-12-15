from dataclasses import dataclass
from typing import Union

@dataclass(repr=False)
class Token:
    type: str
    value: Union[float, str]

    def __repr__(self) -> str:
        return f"{{{self.type}: {self.value}}}"

PRECEDENCE = {
    '+': 1,
    '-': 1,
    '*': 2,
    '/': 2,
    '^': 3,
}

def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False

def assign_precedence(token: Token):
    return PRECEDENCE.get(token.value, 0)

def has_greater_precedence(token1: Token, token2: Token):
    return assign_precedence(token1) > assign_precedence(token2)

def has_equal_precedence(token1: Token, token2: Token):
    return assign_precedence(token1) == assign_precedence(token2)

def is_left_associative(token: Token):
    return token.value != '^'
