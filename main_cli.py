from agents.examiners import ask_question

print("=== FYP Defense Panel (Day 1 - terminal version) ===")

title = input("Project title: ")
abstract = input("Short abstract (2-3 lines): ")
stack = input("Tech stack: ")

proposal = f"Title: {title}\nAbstract: {abstract}\nTech stack: {stack}"
history = []

for i in range(3):
    question = ask_question("strict", proposal, history)
    print(f"\nExaminer: {question}")
    answer = input("\nYour answer: ")
    history.append(question)

print("\nDay 1 complete!")