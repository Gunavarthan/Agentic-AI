
from llm.OllamaClient import OllamaClient
from .prompts import (
    CONCEPT_PROMPT,
    STORY_PROMPT,
    CONCLUSION_PROMPT
)


class StoryGenerator:

    def __init__(self):
        self.llm = OllamaClient()

    def understand_question(self, question):
        prompt = CONCEPT_PROMPT.format(
            question=question
        )

        print("\n[Stage 1] Understanding the question...")

        return self.llm.generate(prompt)

    def generate_story(self, question, concept):
        prompt = STORY_PROMPT.format(
            question=question,
            concept=concept
        )

        print("\n[Stage 2] Creating the story...")

        return self.llm.generate(prompt)

    def conclude_story(self, question, concept, story):
        prompt = CONCLUSION_PROMPT.format(
            question=question,
            concept=concept,
            story=story
        )

        print("\n[Stage 3] Completing the story...")

        return self.llm.generate(prompt)

    def create_story(self, question):

        # Stage 1: Extract the educational concept
        concept = self.understand_question(question)

        print("\nEducational Concept:")
        print(concept)

        # Stage 2: Generate the story using the concept
        story = self.generate_story(question, concept)

        print("\nStory in Progress:")
        print(story)

        # Stage 3: Continue and conclude the story
        final_story = self.conclude_story(
            question,
            concept,
            story
        )

        return final_story
