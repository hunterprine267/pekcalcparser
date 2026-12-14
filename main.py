from calclib import Token
import calclib
import math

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

FUNCTIONS = {
    "sin": 1,
    "cos": 1,
    "tan": 1,
    "asin": 1,
    "acos": 1,
    "atan": 1,
    "sqrt": 1,
    "cbrt": 1,
    "root": 2,
    "ln": 1,
    "logten": 1,
    "log": 2,
    "abs": 1,
    "max": 2,
    "min": 2
}

CONSTANTS = {"pi": math.pi, "e": math.e}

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
            if token in CONSTANTS:
                stack.append(CONSTANTS[token])

        elif token in OPERATORS:
            if len(stack) < 2:
                raise ValueError(f"Not enough operands for '{token}'")
            op1 = stack.pop()
            op2 = stack.pop()

            match token:
                case "+":
                    result = op2 + op1
                case "-":
                    result = op2 - op1
                case "*":
                    result = op2 * op1
                case "/":
                    result = op2 / op1
                case "^":
                    result = math.pow(op2, op1)

            stack.append(result)
            
        elif token in FUNCTIONS:
            arg_count = FUNCTIONS[token]

            if len(stack) < arg_count:
                raise ValueError(f"Not enough operands for '{token}'")

            args = []
            for i in range(arg_count):
                args.append(stack.pop())
            
            match token:
                case "sin":
                    result = math.sin(args[0])
                case "cos":
                    result = math.cos(args[0])
                case "tan":
                    result = math.tan(args[0])
                case "asin":
                    result = math.asin(args[0])
                case "acos":
                    result = math.acos(args[0])
                case "atan":
                    result = math.atan(args[0])
                case "sqrt":
                    result = math.sqrt(args[0])
                case "cbrt":
                    result = math.cbrt(args[0])
                case "root":
                    result = math.cbrt(args[0], args[1])
                case "ln":
                    result = math.log(args[0])
                case "logten":
                    result = math.log10(args[0])
                case "log":
                    result = math.log(args[0], args[1])
                case "abs":
                    result = abs(args[0])
                case "max":
                    result = max(args[0], args[1])
                case "min":
                    result = min(args[0], args[1])

            stack.append(result)

        else:
            try:
                stack.append(float(token))
            except ValueError:
                raise ValueError(f"Unknown token: '{token}'")

    if len(stack) != 1:
        raise ValueError("Invalid expression")

    return stack[0]
    
while True:
    usr_input = input(": ")
    usr_input = "".join(usr_input.split())

    tokens = shunting_yard(usr_input)
    result = evaluate_RPN(tokens)

    print(f"> {result}")