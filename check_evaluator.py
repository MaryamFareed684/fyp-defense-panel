from agents.evaluator import evaluate

proposal = (
    "Title: Smart Crop Disease Detector\n"
    "Abstract: A mobile app that detects crop diseases from leaf photos "
    "using a CNN and suggests treatments to farmers.\n"
    "Tech stack: Python, TensorFlow, Flutter, Firebase"
)

question = "Why did you choose a CNN instead of a Vision Transformer?"

answers = {
    "strong": (
        "We chose a CNN because our dataset has only about 20,000 images and "
        "CNNs generalise better on small data. We tested MobileNetV2 and a "
        "ViT-small; MobileNetV2 reached 94 percent accuracy and runs on a "
        "phone, while the ViT was slower and needed more data."
    ),
    "vague": "CNN is good for images and it is popular so we used it.",
    "idk": "I do not know.",
}

for name, text in answers.items():
    print(name, evaluate(proposal, question, text))