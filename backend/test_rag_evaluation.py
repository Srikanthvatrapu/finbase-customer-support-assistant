
from app.services.rag_service import (
    generate_rag_answer,
    ABSTAIN_MESSAGE
)


# ============================================================
# EVALUATION QUESTIONS
# ============================================================

TEST_CASES = [
    {
        "category": "Fixed Deposits",
        "question": "What are the minimum and maximum fixed deposit amounts?",
        "expected_source": "sample_1.pdf"
    },
    {
        "category": "UPI and Payments",
        "question": "What are the UPI transaction limits?",
        "expected_source": "sample_2.pdf"
    },
    {
        "category": "Credit Cards",
        "question": "What is the credit card billing cycle and grace period?",
        "expected_source": "sample_3.pdf"
    },
    {
        "category": "Savings Accounts",
        "question": "What are the savings account operational standards?",
        "expected_source": "sample_4.pdf"
    },
    {
        "category": "Personal Loans",
        "question": "What are the eligibility criteria for a personal loan?",
        "expected_source": "sample_5.pdf"
    },
    {
        "category": "KYC and Compliance",
        "question": "What documents are required for KYC verification?",
        "expected_source": "sample_6.pdf"
    },
    {
        "category": "Unsupported Question",
        "question": "What is the weather on Mars?",
        "expected_source": None
    }
]


# ============================================================
# EVALUATION
# ============================================================

def run_evaluation():

    print("\n========== FINBASE RAG EVALUATION ==========")

    results = []

    for index, test in enumerate(TEST_CASES, start=1):

        category = test["category"]
        question = test["question"]
        expected_source = test["expected_source"]

        print("\n" + "=" * 70)
        print(f"TEST {index}: {category}")
        print("=" * 70)

        print("Question:", question)

        try:

            result = generate_rag_answer(question)

            answer = result.get("answer", "").strip()
            sources = result.get("sources", [])

            print("\nAnswer:")
            print(answer)

            print("\nSources:")

            for source in sources:
                print(
                    f"- {source.get('source')} | "
                    f"Page {source.get('page')} | "
                    f"{source.get('section')}"
                )

            # Check answer exists
            answer_valid = bool(answer)

            # Check citations exist
            citations_valid = bool(sources)

            if expected_source is None:

                # Unsupported questions must abstain.
                abstention_valid = (
                    answer == ABSTAIN_MESSAGE
                    and not sources
                )

                passed = (
                    answer_valid
                    and abstention_valid
                )

                print("\nExpected behavior: Abstain")

            else:

                # Supported category should return
                # a citation from the expected PDF.
                correct_source = any(
                    source.get("source") == expected_source
                    for source in sources
                )

                passed = (
                    answer_valid
                    and citations_valid
                    and correct_source
                    and answer != ABSTAIN_MESSAGE
                )

                print(
                    "\nExpected source:",
                    expected_source
                )

            print(
                "Result:",
                "PASS" if passed else "FAIL"
            )

            results.append({
                "category": category,
                "passed": passed
            })

        except Exception as error:

            print("\nEvaluation error:", error)

            results.append({
                "category": category,
                "passed": False
            })

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    passed_count = sum(
        item["passed"] for item in results
    )

    total_count = len(results)

    failed_count = total_count - passed_count

    print("\n")
    print("=" * 70)
    print("FINBASE RAG EVALUATION SUMMARY")
    print("=" * 70)

    for item in results:

        status = "PASS" if item["passed"] else "FAIL"

        print(
            f"{item['category']:<25} : {status}"
        )

    print("-" * 70)

    print(f"Total tests : {total_count}")
    print(f"Passed      : {passed_count}")
    print(f"Failed      : {failed_count}")

    accuracy = (passed_count / total_count) * 100

    print(f"Pass rate   : {accuracy:.2f}%")

    print("=" * 70)


if __name__ == "__main__":
    run_evaluation()
