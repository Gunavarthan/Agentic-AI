import re

from llm.OllamaClient import OllamaClient


BUILDER_PROMPT = """
You are a dramatic improv script writer.

Write a short script using this setting:
- Location: {location}
- Time: {time}
- Context: {context}

Script requirements:
- Use exactly 2 named characters, and keep their names consistent.
- Write exactly 10 numbered dialogue exchanges.
- Each exchange must contain exactly 2 spoken lines, one from each character.
- Format each exchange as:
  1. CHARACTER ONE: dialogue
     CHARACTER TWO: dialogue
- Include expressive stage directions inline in dialogue parentheses, not on
  separate lines.
- Make the scene feel like dramatic improv: give the characters distinct
  voices, emotional reactions, tension, surprises, and a satisfying ending.
- Use the supplied location, time, and context throughout the scene.

Return only the script.
"""

EVALUATOR_PROMPT = """
You are a strict but constructive script evaluator.

Evaluate the script against these criteria:
1. It follows the supplied location, time, and context.
2. It contains exactly 10 numbered dialogue exchanges and exactly 2 characters.
3. The characters have distinct voices and react naturally to one another.
4. The scene feels expressive, dramatic, and spontaneous, with a coherent arc.
5. The ending feels satisfying and consistent with the scene.

Give an overall integer score from 1 to 10. Be honest: a script that misses
the required structure must not receive a high score.
Return your review in this format:
SCORE: <integer>/10
FEEDBACK: <specific strengths and changes needed>

Setting:
Location: {location}
Time: {time}
Context: {context}

Script to evaluate:
{script}
"""

OPTIMIZER_PROMPT = """
You are revising a dramatic improv script using an evaluator's feedback.
Preserve the supplied setting and the script's strongest moments, while
making the specific improvements requested.

The revised script must still have exactly 2 named characters and exactly 10
numbered dialogue exchanges. Each exchange must contain exactly 2 spoken
lines, one from each character, in this format:
1. CHARACTER ONE: dialogue
   CHARACTER TWO: dialogue

Keep stage directions inline in parentheses. Return only the complete revised
script.

Setting:
Location: {location}
Time: {time}
Context: {context}

Current script:
{script}

Evaluator feedback:
{feedback}

Structural issues detected:
{structure_issues}
"""


class EvaluatorOptimizer:
    PASSING_SCORE = 8
    MAX_REVISIONS = 2

    def __init__(self, llm=None):
        self.llm = llm if llm is not None else OllamaClient()

    @staticmethod
    def _parse_score(evaluation):
        patterns = (
            r"\b(?:overall\s+)?score\s*[:=]\s*(10|[1-9])(?:\s*/\s*10)?\b",
            r"\b(10|[1-9])\s*/\s*10\b",
        )
        for pattern in patterns:
            match = re.search(pattern, evaluation, re.IGNORECASE)
            if match:
                return int(match.group(1))

        raise ValueError(
            "The evaluator response did not contain a score from 1 to 10."
        )

    @staticmethod
    def _check_script_structure(script):
        lines = [line.strip().replace("**", "") for line in script.splitlines()]
        exchange_pattern = re.compile(r"^(\d+)\.\s*([^:]{1,40}):\s*(.+)$")
        speaker_pattern = re.compile(r"^([^:]{1,40}):\s*(.+)$")

        exchanges = []
        for index, line in enumerate(lines):
            match = exchange_pattern.match(line)
            if match:
                exchanges.append((index, int(match.group(1)), match.group(2).strip()))

        issues = []
        if len(exchanges) != 10:
            issues.append(f"Expected 10 numbered exchanges; found {len(exchanges)}.")
        if [exchange[1] for exchange in exchanges] != list(range(1, 11)):
            issues.append("Exchange numbers must run from 1 through 10 in order.")

        character_names = set()
        for exchange_index, (line_index, _, first_character) in enumerate(exchanges):
            character_names.add(first_character)
            if line_index + 1 >= len(lines):
                issues.append(f"Exchange {exchange_index + 1} is missing its second line.")
                continue

            second_match = speaker_pattern.match(lines[line_index + 1])
            if not second_match:
                issues.append(f"Exchange {exchange_index + 1} is missing its second speaker line.")
                continue

            second_character = second_match.group(1).strip()
            character_names.add(second_character)
            if first_character == second_character:
                issues.append(f"Exchange {exchange_index + 1} needs two different speakers.")

        if len(character_names) != 2:
            issues.append(
                f"Expected exactly 2 consistent character names; found {len(character_names)}."
            )

        return issues

    def create_script(self, location, time, context):
        if not location.strip() or not time.strip() or not context.strip():
            raise ValueError("Location, time, and context must all be provided.")

        setting = {
            "location": location,
            "time": time,
            "context": context,
        }

        print("\n[Builder] Loading the first script draft from the model...")
        script = self.llm.generate(BUILDER_PROMPT.format(**setting))
        print("\n[Builder output]:")
        print(script)

        final_score = 0
        for evaluation_round in range(self.MAX_REVISIONS + 1):
            print(
                f"\n[Evaluator] Loading review "
                f"({evaluation_round + 1}/{self.MAX_REVISIONS + 1})..."
            )
            evaluation = self.llm.generate(
                EVALUATOR_PROMPT.format(script=script, **setting)
            )
            print("[Evaluator feedback]:")
            print(evaluation)
            final_score = self._parse_score(evaluation)

            structure_issues = self._check_script_structure(script)
            print(f"[Evaluator] Score: {final_score}/10")
            if structure_issues:
                print("[Evaluator] Structure needs improvement:")
                for issue in structure_issues:
                    print(f"- {issue}")

            if final_score >= self.PASSING_SCORE and not structure_issues:
                print("[Evaluator] Script meets the quality threshold.")
                break

            if evaluation_round == self.MAX_REVISIONS:
                print("[Optimizer] Revision limit reached.")
                break

            print(
                f"\n[Optimizer] Loading revision "
                f"({evaluation_round + 1}/{self.MAX_REVISIONS})..."
            )
            script = self.llm.generate(
                OPTIMIZER_PROMPT.format(
                    script=script,
                    feedback=evaluation,
                    structure_issues=(
                        "\n".join(structure_issues) or "None detected."
                    ),
                    **setting,
                )
            )
            print("[Optimizer revised script]:")
            print(script)

        print(f"\n[Final script] Evaluator score: {final_score}/10")
        print(script)
        return script


def main():
    print("=" * 60)
    print("       DRAMATIC IMPROV SCRIPT BUILDER")
    print("=" * 60)
    location = input("Location: ")
    time = input("Time: ")
    context = input("Context for the scene: ")

    if not location.strip() or not time.strip() or not context.strip():
        print("Please provide a location, time, and context.")
        return

    EvaluatorOptimizer().create_script(location, time, context)


if __name__ == "__main__":
    main()