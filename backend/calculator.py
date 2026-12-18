import ast
import operator


# Allowed mathematical operations
operations = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def calculate(expression):

    try:
        tree = ast.parse(expression, mode="eval")

        def evaluate(node):

            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value

            elif isinstance(node, ast.BinOp) and type(node.op) in operations:
                return operations[type(node.op)](
                    evaluate(node.left),
                    evaluate(node.right)
                )

            elif isinstance(node, ast.UnaryOp) and type(node.op) in operations:
                return operations[type(node.op)](evaluate(node.operand))

            else:
                raise ValueError("Unsupported mathematical expression")

        return evaluate(tree.body)

    except Exception as error:
        return f"Calculation error: {error}"