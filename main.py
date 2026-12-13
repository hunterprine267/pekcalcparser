from calclib import Token
import calclib

usr_input = input(": ")
usr_input = "".join(usr_input.split())

tokens = []
output_queue = []
operator_stack = []

NUM = "NUMBER"
OP = "OPERATOR"
FUN = "FUNCTION"
COM = "COMMA"
LPAR = "LPAREN"
RPAR = "RPAREN"

OPERATORS = "+-*/^"

SINGLE_TOKENS = {
    ',': COM,
    '(': LPAR,
    ')': RPAR,
}

def find_num_fun(text, i, token_type, list):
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
        if decimal_count > 1:
            raise ValueError(f"Too many decimals at index {k}")
        list.append(Token(token_type, float(token_str)))
    elif token_type == FUN:
        list.append(Token(token_type, token_str))

    return j

while True:

    i = 0
    while i < len(usr_input):
        char = usr_input[i]

        # Find full number
        if char.isnumeric():
            i = find_num_fun(usr_input, i, NUM, output_queue)

        # Find full function
        elif char.isalpha():
            i = find_num_fun(usr_input, i, FUN, operator_stack)

        # Operators
        elif char in OPERATORS:
            op_token = Token(OP, char)
            while (len(operator_stack) != 0 and operator_stack[-1].type != LPAR) and (
                calclib.has_greater_precedence(operator_stack[-1], op_token) or (
                calclib.has_equal_precedence(operator_stack[-1], op_token) and 
                calclib.is_left_associative(op_token)
            )): 
                output_queue.append(operator_stack.pop())
            operator_stack.append(op_token)
            i += 1

        # Comma or parenthises
        elif char in SINGLE_TOKENS:
            match SINGLE_TOKENS.get(char):
                case x if x == COM:
                    while len(operator_stack) != 0 and operator_stack[-1].type != LPAR:
                        output_queue.append(operator_stack.pop())
                    if len(operator_stack) == 0:
                        raise ValueError(f"Mismatched comma or parenthesis")
                
                case x if x == LPAR:
                    operator_stack.append(Token(LPAR, char))
                
                case x if x == RPAR:
                    while len(operator_stack) != 0 and operator_stack[-1].type != LPAR:
                        if len(operator_stack) == 0:
                            raise ValueError(f"Mismatched parentheses")
                        output_queue.append(operator_stack.pop())
                    if len(operator_stack) == 0:
                        raise ValueError(f"Mismatched parentheses")
                    operator_stack.pop()
                    if len(operator_stack) != 0 and operator_stack[-1].type == FUN:
                        output_queue.append(operator_stack.pop())
            i += 1

        else:
            raise ValueError(f"Unexpected character '{char}' at index {i}")

    while len(operator_stack) != 0:
        if operator_stack[-1].type == LPAR:
            raise ValueError(f"Mismatched parentheses at")
        output_queue.append(operator_stack.pop())

    print(f"Tokens  : {tokens}")
    print(f"Op Stack: {operator_stack}")
    print(f"Ot Queue: {output_queue}")

    operator_stack.clear()
    output_queue.clear()

    usr_input = input(": ")
    usr_input = "".join(usr_input.split())