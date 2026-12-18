
from .story_generator import StoryGenerator

def main():

    print("=" * 50)
    print("       KIDS EDUCATIONAL STORY GENERATOR")
    print("=" * 50)

    question = input("\nWhat would you like to know?\n> ")

    if not question.strip():
        print("Please enter a question.")
        return

    generator = StoryGenerator()

    final_story = generator.create_story(question)

    print("\n" + "=" * 50)
    print("             YOUR STORY")
    print("=" * 50)

    print(final_story)

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()
