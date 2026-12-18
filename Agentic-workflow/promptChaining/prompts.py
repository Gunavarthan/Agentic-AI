
# Stage 1: Understand the educational concept

CONCEPT_PROMPT = """
You are an educational assistant for children.

A child has asked the following question:

{question}

Explain the scientific or educational concept behind this question
in simple, accurate language suitable for a young child.

Keep the explanation short and clear.
Do not write a story yet.

Return only the explanation.
"""


# Stage 2: Generate the story

STORY_PROMPT = """
You are a creative children's story writer.

A child asked this question:

{question}

Here is the educational explanation that must be taught:

{concept}

Create an engaging children's story based on this question.

Requirements:
- Use simple language suitable for young children.
- Introduce 2 or 3 fictional characters.
- Use an imaginative setting.
- Integrate the educational explanation naturally into the story.
- Make the story engaging and easy to understand.
- Do not distort the educational facts.

Write the opening and main events of the story.
Do not conclude the story yet.

Return only the story.
"""


# Stage 3: Conclude the story

CONCLUSION_PROMPT = """
You are completing a children's educational story.

Original question:
{question}

Educational concept:
{concept}

Story so far:
{story}

Continue the existing story and provide a satisfying conclusion.

Requirements:
- Maintain the existing characters and setting.
- Do not contradict earlier events.
- Naturally answer the child's original question.
- Reinforce the educational concept through the story.
- End with a simple learning takeaway.

Return the complete final story, including the previous story.
"""
