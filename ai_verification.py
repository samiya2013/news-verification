import torch
from transformers import pipeline

print("Loading AI model...")

classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli"
)

print("AI model loaded successfully!")


def analyze_evidence(news_claim, article_text):

    labels = [
        "supports the claim",
        "contradicts the claim",
        "is unrelated to the claim"
    ]

    result = classifier(
        article_text,
        candidate_labels=labels,
        hypothesis_template="This article {}."
    )

    scores = dict(zip(result["labels"], result["scores"]))

    return {
        "labels": result["labels"],
        "scores": result["scores"],
        "verdict": (
            "SUPPORTED"
            if scores["supports the claim"] >= 0.80
            else "CONTRADICTED"
            if scores["contradicts the claim"] >= 0.80
            else "UNVERIFIED"
        ),
        "support_score": scores["supports the claim"],
        "contradict_score": scores["contradicts the claim"]
    }


def get_overall_verdict(evidence_results):

    if len(evidence_results) < 2:
        return "UNVERIFIED"

    support_count = 0
    contradict_count = 0

    for item in evidence_results:

        analysis = item["analysis"]

        if analysis["support_score"] >= 0.80:
            support_count += 1

        elif analysis["contradict_score"] >= 0.80:
            contradict_count += 1

    if support_count >= 2 and contradict_count == 0:
        return "SUPPORTED"

    elif contradict_count >= 2 and support_count == 0:
        return "CONTRADICTED"

    return "UNVERIFIED"
