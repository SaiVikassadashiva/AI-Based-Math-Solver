from flask import Flask, render_template, request, jsonify
import sympy as sp
import re
from sympy import symbols, solve, diff, integrate, limit, expand, factor, simplify
from sympy.parsing.sympy_parser import parse_expr

app = Flask(__name__)

# ----------------- Utility Function -----------------

def sanitize_expression(expr_str):
    """
    Converts user-friendly math input into SymPy-friendly format
    """
    expr_str = expr_str.replace("^", "**")  # power
    expr_str = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', expr_str)  # 3x -> 3*x
    expr_str = re.sub(r'([a-zA-Z])(\d)', r'\1*\2', expr_str)  # x2 -> x*2
    return expr_str


# ----------------- Math Solver Class -----------------

class MathSolver:
    def __init__(self):
        self.x, self.y, self.z = symbols('x y z')

    def solve_equation(self, equation_str):
        try:
            equation_str = sanitize_expression(equation_str)

            if '=' in equation_str:
                left, right = equation_str.split('=')
                equation = parse_expr(left) - parse_expr(right)
            else:
                equation = parse_expr(equation_str)

            solutions = solve(equation, self.x)

            return {
                'type': 'equation',
                'solutions': [str(sol) for sol in solutions],
                'step_by_step': f"Solving equation: {equation_str}\nSolutions: {solutions}"
            }
        except Exception as e:
            return {'error': f"Error solving equation: {str(e)}"}

    def solve_derivative(self, expression_str):
        try:
            expression_str = sanitize_expression(expression_str)
            expr = parse_expr(expression_str, local_dict={'x': self.x})
            derivative = diff(expr, self.x)

            return {
                'type': 'derivative',
                'result': str(derivative),
                'step_by_step': f"d/dx ({expression_str}) = {derivative}"
            }
        except Exception as e:
            return {'error': f"Error calculating derivative: {str(e)}"}

    def solve_integral(self, expression_str):
        try:
            expression_str = sanitize_expression(expression_str)
            expr = parse_expr(expression_str, local_dict={'x': self.x})
            integral = integrate(expr, self.x)

            return {
                'type': 'integral',
                'result': str(integral),
                'step_by_step': f"∫({expression_str}) dx = {integral} + C"
            }
        except Exception as e:
            return {'error': f"Error calculating integral: {str(e)}"}

    def solve_limit(self, expression_str, point='0'):
        try:
            expression_str = sanitize_expression(expression_str)
            expr = parse_expr(expression_str, local_dict={'x': self.x})
            point = parse_expr(point)

            lim = limit(expr, self.x, point)

            return {
                'type': 'limit',
                'result': str(lim),
                'step_by_step': f"lim (x → {point}) {expression_str} = {lim}"
            }
        except Exception as e:
            return {'error': f"Error calculating limit: {str(e)}"}

    def simplify_expression(self, expression_str):
        try:
            expression_str = sanitize_expression(expression_str)
            expr = parse_expr(expression_str)

            return {
                'type': 'simplification',
                'simplified': str(simplify(expr)),
                'expanded': str(expand(expr)),
                'factored': str(factor(expr))
            }
        except Exception as e:
            return {'error': f"Error simplifying expression: {str(e)}"}

    def solve_arithmetic(self, expression_str):
        try:
            expression_str = expression_str.replace("^", "**")
            result = eval(expression_str, {"__builtins__": {}})
            return {
                'type': 'arithmetic',
                'result': str(result),
                'step_by_step': f"{expression_str} = {result}"
            }
        except Exception as e:
            return {'error': f"Error in arithmetic calculation: {str(e)}"}


math_solver = MathSolver()

# ----------------- Flask Routes -----------------

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/solve', methods=['POST'])
def solve_math():
    try:
        data = request.get_json()
        problem = data.get('problem', '').strip()
        problem_type = data.get('type', 'auto')

        if not problem:
            return jsonify({'error': 'No problem provided'})

        # Auto-detect type
        if problem_type == 'auto':
            if '=' in problem:
                problem_type = 'equation'
            elif 'd/dx' in problem.lower():
                problem_type = 'derivative'
                problem = problem.replace('d/dx', '').strip()
            elif 'integral' in problem.lower() or '∫' in problem:
                problem_type = 'integral'
                problem = problem.replace('integral of', '').replace('∫', '').replace('dx', '').strip()
            elif 'limit' in problem.lower() or 'lim' in problem.lower():
                problem_type = 'limit'
            elif any(c.isalpha() for c in problem):
                problem_type = 'simplify'
            else:
                problem_type = 'arithmetic'

        # Solve
        if problem_type == 'equation':
            result = math_solver.solve_equation(problem)
        elif problem_type == 'derivative':
            result = math_solver.solve_derivative(problem)
        elif problem_type == 'integral':
            result = math_solver.solve_integral(problem)
        elif problem_type == 'limit':
            result = math_solver.solve_limit(problem)
        elif problem_type == 'simplify':
            result = math_solver.simplify_expression(problem)
        else:
            result = math_solver.solve_arithmetic(problem)

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'})


if __name__ == '__main__':
    app.run(debug=True)
