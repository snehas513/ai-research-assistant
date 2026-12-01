
evaluator_validation_cases = [

    {
        "name": "correct_answer",
        "query": "How does cursor pagination work?",
        "context": (
            "Cursor pagination uses a marker that identifies "
            "where the next page should continue, often based "
            "on a unique ordered field such as an ID or timestamp. "
            "It performs more consistently for large or changing "
            "datasets when cursor ordering is stable."
        ),
        "answer": (
            "Cursor pagination uses a marker, such as an ID "
            "or timestamp, to identify where the next page "
            "should begin. Stable ordering is important."
        ),
        "expected_answer": (
                    "Cursor pagination uses a marker, such as an ID "
                    "or timestamp, to identify where the next page "
                    "should begin. Stable ordering is important."
                ),
        "expected_faithful": True,
        "expected_relevant": True,
        "expected_complete": True
    },

    {
        "name": "unsupported_claim",
        "query": "How does cursor pagination work?",
        "context": (
            "Cursor pagination uses a marker to identify "
            "where the next page should continue. "
            "Stable cursor ordering is important."
        ),
        "answer": (
            "Cursor pagination uses a marker to identify "
            "where the next page should continue. "
            "Stable cursor ordering is important."
        ),
        "expected_answer": (
            "Cursor pagination uses a marker to identify "
            "where the next page should continue. "
            "Stable cursor ordering is important."
        ),
        "expected_faithful": False,
        "expected_relevant": True,
        "expected_complete": True
    },

    {
        "name": "irrelevant_answer",
        "query": "How does cursor pagination work?",
        "context": (
            "Cursor pagination uses a marker to identify "
            "where the next page should continue. "
            "Cache-Control tells clients and intermediaries "
            "how a response may be cached."
        ),
        "answer": (
            "Cache-Control tells clients and intermediaries "
            "how a response may be cached."
        ),
        "expected_answer": (
                    "Cache-Control tells clients and intermediaries "
                    "how a response may be cached."
                ),
        "expected_faithful": True,
        "expected_relevant": False,
        "expected_complete": False
    },

    {
        "name": "incomplete_answer",
        "query": "How does cursor pagination work?",
        "context": (
            "Cursor pagination uses a marker based on a unique "
            "ordered field such as an ID or timestamp. "
            "It performs more consistently for large or changing "
            "datasets when cursor ordering is stable."
        ),
       "answer": (
            "Cursor pagination uses a marker based on a unique "
            "ordered field such as an ID or timestamp. "
            "It performs more consistently for large or changing "
            "datasets when cursor ordering is stable."
        ),
        "expected_answer": (
            "Cursor pagination uses a marker based on a unique "
            "ordered field such as an ID or timestamp. "
            "It performs more consistently for large or changing "
            "datasets when cursor ordering is stable."
        ),
        "expected_faithful": True,
        "expected_relevant": True,
        "expected_complete": False
    },

    {
        "name": "appropriate_abstention",
        "query": "Who invented Python?",
        "context": (
            "The document discusses HTTP pagination, "
            "caching, and authentication. It contains "
            "no information about Python's inventor."
        ),
        "answer": (
            "I couldn't find relevant information "
            "in the uploaded documents."
        ),
        "expected_answer": (
                    "I couldn't find relevant information "
                    "in the uploaded documents."
                ),
        "expected_faithful": True,
        "expected_relevant": True,
        "expected_complete": True
    }

]
