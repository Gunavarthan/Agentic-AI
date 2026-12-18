import re

from llm.OllamaClient import OllamaClient


ORCHESTRATOR_PROMPT = """
You are a math orchestrator. Decompose the user's equation or derivation into
an ordered sequence of small, meaningful steps. Each step will be solved by a
separate worker. Steps may depend on earlier steps, so keep them in the order
needed for a valid derivation. Use 1 to 6 steps, as appropriate; do not invent
extra steps for a simple equation.

Return only one step per line, using this exact format:
1. EQUATION: <the equation or sub-equation for this step> | GOAL: <what this worker must derive or calculate>
2. EQUATION: <the next equation or sub-equation> | GOAL: <what this worker must derive or calculate>

Do not use markdown fences or add an introduction.

Equation or derivation from the user:
{equation}
"""

WORKER_PROMPT = """
You are a careful math worker. Solve only the assigned step and show the
algebra or calculations needed. Respect the earlier results and do not assume
that a result is valid unless it follows from the equations provided. If the
step is ambiguous or cannot be derived, explain why instead of guessing.

Original equation or derivation:
{equation}

Your assigned sub-equation:
{sub_equation}

Your goal for this step:
{goal}

Results from earlier workers:
{previous_results}

Return the reasoning and result for this step only.
"""

SYNTHESIZER_PROMPT = """
You are a math synthesizer. Combine the ordered worker results into one
complete, readable derivation for the original equation. Preserve the
important algebraic steps, verify that each step follows from the previous
one, and state the final solution clearly. If worker results conflict or a
step is missing, point that out rather than hiding it.

Original equation or derivation:
{equation}

Ordered worker results:
{worker_results}

Return the complete derivation and final answer.
"""


class OrchestratorWorker:
    def __init__(self, llm=None):
        self.llm = llm if llm is not None else OllamaClient()

    @staticmethod
    def _parse_steps(response, original_equation):
        steps = []
        structured_pattern = re.compile(
            r"^\s*(\d+)\.\s*EQUATION:\s*(.*?)\s*\|\s*GOAL:\s*(.+?)\s*$",
            re.IGNORECASE,
        )
        numbered_pattern = re.compile(
            r"^\s*(?:[-*]\s*)?(?:step\s*)?(\d+)[.):]\s*(.+?)\s*$",
            re.IGNORECASE,
        )
        bullet_pattern = re.compile(r"^\s*[-*]\s+(.+?)\s*$")

        for line in response.splitlines():
            line = re.sub(r"\*\*", "", line).strip()
            match = structured_pattern.match(line)
            if match:
                steps.append(
                    {
                        "number": int(match.group(1)),
                        "equation": match.group(2),
                        "goal": match.group(3),
                    }
                )
                continue

            match = numbered_pattern.match(line)
            bullet_match = bullet_pattern.match(line)
            if match or bullet_match:
                description = match.group(2) if match else bullet_match.group(1)
                equation_match = re.search(
                    r"(?:sub[\s-]*)?equation\s*:\s*(.+?)(?=\s*\|\s*goal\s*:|$)",
                    description,
                    re.IGNORECASE,
                )
                goal_match = re.search(
                    r"\bgoal\s*:\s*(.+)$", description, re.IGNORECASE
                )
                steps.append(
                    {
                        "number": int(match.group(1)) if match else len(steps) + 1,
                        "equation": (
                            equation_match.group(1).strip()
                            if equation_match
                            else original_equation
                        ),
                        "goal": (
                            goal_match.group(1).strip()
                            if goal_match
                            else description
                        ),
                    }
                )

        expected_numbers = list(range(1, len(steps) + 1))
        actual_numbers = [step["number"] for step in steps]
        if len(steps) > 6 or actual_numbers != expected_numbers:
            raise ValueError(
                "The orchestrator must return at most 6 sequentially numbered "
                "steps."
            )

        if not steps:
            print(
                "[Orchestrator] No numbered steps were returned; "
                "assigning the full equation to one worker."
            )
            steps.append(
                {
                    "number": 1,
                    "equation": original_equation,
                    "goal": "Solve the equation step by step and find all valid solutions.",
                }
            )

        return steps

    def run(self, equation):
        if not equation or not equation.strip():
            raise ValueError("Equation or derivation must not be empty.")

        print("\n[Orchestrator] Received equation or derivation:")
        print(equation)

        print("\n[Orchestrator] Loading decomposition from the model...")
        plan = self.llm.generate(ORCHESTRATOR_PROMPT.format(equation=equation))
        print("[Orchestrator] Decomposition response:")
        print(plan)
        steps = self._parse_steps(plan, equation)

        print(f"\n[Orchestrator] Decomposed the problem into {len(steps)} steps:")
        for step in steps:
            print(
                f"  Step {step['number']} equation: {step['equation']}\n"
                f"  Step {step['number']} goal: {step['goal']}"
            )

        worker_results = []
        for step in steps:
            previous_results = "\n\n".join(worker_results) or "None; this is the first step."
            print(
                f"\n[Orchestrator -> Worker {step['number']}] "
                f"Equation handed off: {step['equation']}"
            )
            print(f"[Orchestrator -> Worker {step['number']}] Goal: {step['goal']}")
            print(f"[Worker {step['number']}] Loading solution from the model...")

            result = self.llm.generate(
                WORKER_PROMPT.format(
                    equation=equation,
                    sub_equation=step["equation"],
                    goal=step["goal"],
                    previous_results=previous_results,
                )
            )
            worker_result = f"Step {step['number']} ({step['equation']}):\n{result}"
            worker_results.append(worker_result)

            print(f"[Worker {step['number']} result]:")
            print(result)

        print("\n[Synthesizer] Loading the combined solution from the model...")
        final_solution = self.llm.generate(
            SYNTHESIZER_PROMPT.format(
                equation=equation,
                worker_results="\n\n".join(worker_results),
            )
        )
        print("\n[Synthesizer output]:")
        print(final_solution)
        return final_solution


def main():
    print("=" * 60)
    print("       COMPLEX EQUATION ORCHESTRATOR / WORKERS")
    print("=" * 60)
    print("Enter an equation or derivation to solve.")

    equation = input("> ")
    if not equation.strip():
        print("Please enter an equation or derivation.")
        return

    OrchestratorWorker().run(equation)

# 3(2x + 4) - 2(x - 5) + 4x = 38
# x = 2

if __name__ == "__main__":
    main()
