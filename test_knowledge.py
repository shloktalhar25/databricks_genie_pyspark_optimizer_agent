
from backend.knowledge.retrieval import search_knowledge


questions = [
    "Why does Spark generate excessive shuffle during joins?",

    "When should I use broadcast join?",

    "How can I identify data skew?",

    "When should I cache a DataFrame?"
]


for question in questions:

    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    results = search_knowledge(
        query=question,
        n_results=3
    )

    for result in results:

        print("\nSource:", result["source"])
        print("Category:", result["category"])
        print("Distance:", round(result["distance"], 4))
        print("Content:")
        print(result["content"])
