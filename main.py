from calclib import Token
import calclib as cl
import math
import operator

NUM = "NUMBER"
OP = "OPERATOR"
FUN = "FUNCTION"
COM = "COMMA"
LPAR = "LPAREN"
RPAR = "RPAREN"

results = [0]

OPERATORS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "^": operator.pow
}

SINGLE_TOKENS = {
    ',': COM,
    '(': LPAR,
    ')': RPAR,
}

# -1 = Unlimited Inputs
FUNCTIONS = {
    "sin": (math.sin, 1),
    "cos": (math.cos, 1),
    "tan": (math.tan, 1),
    "asin": (math.asin, 1),
    "acos": (math.acos, 1),
    "atan": (math.atan, 1),
    "sqrt": (math.sqrt, 1),
    "cbrt": (math.cbrt, 1),
    "root": (math.sqrt, 2),
    "ln": (math.log, 1),
    "log": (math.log10, 1),
    "logb": (math.log, 2),
    "abs": (abs, 1),
    "max": (max, -1),
    "min": (min, -1)
}

CONSTANTS = {"pi": math.pi, "e": math.e, "phi": 1.618033988749894, "ans": 0}
                                                            #ans handled in evaluate_RPN

def find_num_fun(text, i, output_queue, operator_stack):
    j = i + 1
    token_str = text[i]

    if text[i].isnumeric():
        while j < len(text) and (text[j].isnumeric() or text[j] == '.'):
            token_str += text[j]
            j += 1

        decimal_count = 0
        for k in range(len(token_str)):
            if token_str[k] == '.' and decimal_count <= 1:
                decimal_count += 1
        if decimal_count > 1:
            raise ValueError(f"Too many decimals")
        output_queue.append(Token(NUM, float(token_str)))

    elif text[i].isalpha():
        while j < len(text) and text[j].isalpha():
            token_str += text[j]
            j += 1

        if token_str in CONSTANTS:
            output_queue.append(Token(NUM, token_str))
        else:
            operator_stack.append(Token(FUN, token_str))

    return j

def shunting_yard(text):
    output_queue = []
    operator_stack = []
    output_str = ""

    i = 0
    while i < len(text):
        char = text[i]

        # Find full number, constant, or function
        if char.isnumeric() or char.isalpha():
            i = find_num_fun(text, i, output_queue, operator_stack)

        # Operators
        elif char in OPERATORS:
            op_token = Token(OP, char)
            while (len(operator_stack) != 0 and operator_stack[-1].type != LPAR) and (
                cl.has_greater_precedence(operator_stack[-1], op_token) or (
                cl.has_equal_precedence(operator_stack[-1], op_token) and 
                cl.is_left_associative(op_token)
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
            raise ValueError(f"Unexpected character '{char}'")

    while len(operator_stack) != 0:
        if operator_stack[-1].type == LPAR:
            raise ValueError(f"Mismatched parentheses")
        output_queue.append(operator_stack.pop())

    while len(output_queue) != 0:
        output_str += str(output_queue.pop(0).value)
        output_str += " "

    return output_str

def evaluate_RPN(str):
    tokens = str.split()

    stack = []
    result = 0

    for token in tokens:
        if token in CONSTANTS:
            if token == "ans":
                stack.append(results[-1])
            else:
                stack.append(CONSTANTS[token])

        elif token in OPERATORS:
            if len(stack) < 2:
                raise ValueError(f"Not enough operands for '{token}'")
            
            op1 = stack.pop()
            op2 = stack.pop()

            stack.append(OPERATORS[token](op2, op1))
            
        elif token in FUNCTIONS:
            function = FUNCTIONS[token][0]
            arg_count = FUNCTIONS[token][1]

            if len(stack) < arg_count:
                raise ValueError(f"Not enough operands for '{token}'")

            args = []

            if arg_count == -1:
                while len(stack) != 0 and cl.is_number(stack[-1]):
                    args.append(stack.pop())
            else:
                for i in range(arg_count):
                    args.append(stack.pop())

            stack.append(function(*args))
        else:
            try:
                stack.append(float(token))
            except ValueError:
                raise ValueError(f"Unknown token: '{token}'")

    if len(stack) != 1:
        raise ValueError("Invalid expression")

    return stack[0]
    
while True:
    try:
        usr_input = input(": ")
        usr_input = "".join(usr_input.split())

        tokens = shunting_yard(usr_input)
        result = evaluate_RPN(tokens)

        print(f"> {result}")

        if results[-1] != result:
            results.append(result)

    except (ValueError, ZeroDivisionError, OverflowError) as error:
        print(f"> Error: {error}")