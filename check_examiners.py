from agents.examiners import EXAMINERS, ask_question

proposal = (
    "Title: Smart Crop Disease Detector\n"
    "Abstract: A mobile app that detects crop diseases from leaf photos "
    "using a CNN and suggests treatments to farmers.\n"
    "Tech stack: Python, TensorFlow, Flutter, Firebase"
)

for kind, info in EXAMINERS.items():
    print(f'--- {info["name"]} ---')
    for _ in range(2):
        print(ask_question(kind, proposal, []))
    print()