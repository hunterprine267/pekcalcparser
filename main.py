from calclib import Token
import calclib

usr_input = input(": ")
usr_input = "".join(usr_input.split())

tokens = []
output_queue = []
operator_stack = []

OPERATORS = "+-*/^"

SINGLE_TOKENS = {
    ',': Token.COM,
    '(': Token.LPAR,
    ')': Token.RPAR,
}

def find_num_fun(text, i, token_type, list):
    j = i + 1
    token_str = text[i]

    while j < len(text) and (
        (token_type == Token.NUM and (text[j].isnumeric()) or text[j] == '.') or
        (token_type == Token.FUN and text[j].isalpha())
    ):
        token_str += text[j]
        j += 1

    if token_type == Token.NUM:
        decimal_count = 0
        for k in range(len(token_str)):
            if token_str[k] == '.' and decimal_count <= 1:
                decimal_count += 1
        if decimal_count > 1:
            raise ValueError(f"Too many decimals at index {k}")
        list.append(Token(token_type, float(token_str)))
    elif token_type == Token.FUN:
        list.append(Token(token_type, token_str))

    return j

i = 0
while i < len(usr_input):
    char = usr_input[i]

    if char in OPERATORS:
        op_token = Token(Token.OP, char)
        while (len(operator_stack) != 0 and operator_stack[-1].type != Token.LPAR) and (
            calclib.has_greater_precedence(operator_stack[-1], op_token) or (
            calclib.has_equal_precedence(operator_stack[-1], op_token) and 
            calclib.is_left_associative(op_token)
        )): 
            output_queue.append(operator_stack.pop())
        operator_stack.append(op_token)
        i += 1

    elif char in SINGLE_TOKENS:
        match SINGLE_TOKENS.get(char):
            case Token.COM:
                while len(operator_stack) != 0 and operator_stack[-1].type != Token.LPAR:
                    output_queue.append(operator_stack.pop())
            case Token.LPAR:
                operator_stack.append(Token(Token.LPAR, char))
        i += 1

    # Find full number
    elif char.isnumeric():
        i = find_num_fun(usr_input, i, Token.NUM, output_queue)

    # Find full function
    elif char.isalpha():
        i = find_num_fun(usr_input, i, Token.FUN, operator_stack)

    else:
        raise ValueError(f"Unexpected character '{char}' at index {i}")

print(f"Tokens  : {tokens}")
print(f"Op Stack: {operator_stack}")
print(f"Ot Queue: {output_queue}")