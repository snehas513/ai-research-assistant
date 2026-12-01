evaluation_cases = [
    {
        "query": "What is the difference between arrays and linked lists?",
        "expected_answer": "I couldn't find relevant information in the uploaded documents.",
        "expected_chunks": [],
        "document_id": "b1591e3b-0c6f-4b58-8aff-cb3e01d50b40",
        "answerable": False
    },
    {
        "query": "What graph algorithms should I learn?",
        "expected_answer": "BFS/DFS, Topological Sort, Union-Find and Dijkstra.",
        "expected_chunks": [0],
        "document_id": "b1591e3b-0c6f-4b58-8aff-cb3e01d50b40",
        "answerable": True
    },
    {
        "query": "What DSA topics should I study?",
        "expected_answer": (
            "Big-O, Arrays, Strings, Two Pointers, Sliding Window, "
            "Prefix Sum, Hashing, Linked Lists, Stacks, Queues, "
            "Binary Search, Trees, BST, Heap, Backtracking, "
            "Graphs (BFS/DFS, Topological Sort, Union-Find, Dijkstra), "
            "Dynamic Programming, Greedy and Trie."
        ),
        "expected_chunks": [0],
        "document_id": "b1591e3b-0c6f-4b58-8aff-cb3e01d50b40",
        "answerable": True
    },
    {
        "query": "Who invented Python?",
        "expected_answer": "I couldn't find relevant information in the uploaded documents.",
        "expected_chunks": [],
        "answerable": False
    },
    {
        "query": "What is the difference between offset pagination and cursor pagination?",
        "expected_answer": "Cursor pagination uses a marker that identifies where the next page should continue, often based on a unique ordered field such as an ID or timestamp. It can perform more consistently for large or changing datasets, provided the cursor ordering is stable. Offset pagination is often adequate for small datasets and interfaces that need direct page numbers.",
        "expected_chunks": [6, 7],
        "document_id": "58433947-54de-4fc3-b560-6a248f5f4812",
        "answerable": True
    },
    {
        "query": "What are the differences between fixed-window, sliding-window, and token-bucket rate-limiting algorithms?",
        "expected_answer": "Common algorithms A fixed-window counter counts requests within fixed time intervals. It is simple but can allow bursts around window boundaries. A sliding-window log tracks request timestamps for a rolling interval but can require more memory. A token bucket accumulates tokens up to a capacity and spends one token per request; it allows controlled bursts while enforcing a long-term average rate.",
        "expected_chunks": [9],
        "document_id": "58433947-54de-4fc3-b560-6a248f5f4812",
        "answerable": True
    },
    {
        "query": "According to the document, what makes large OFFSET values expensive in offset-based pagination?",
        "expected_chunks": [6],
        "answerable": True,
        "document_id": "58433947-54de-4fc3-b560-6a248f5f4812",
        "expected_answer": (
            "Large OFFSET values can become expensive."
        )
    },
    {
        "query": "Why can offset pagination become inefficient for large datasets?",
        "expected_chunks": [6],
        "answerable": True,
        "document_id": "58433947-54de-4fc3-b560-6a248f5f4812",
        "expected_answer": "Large offsets can become expensive."
    },
    {
        "query": "What is cursor pagination, and how does it identify where the next page should start?",
        "expected_chunks": [7],
        "answerable": True,
        "document_id": "58433947-54de-4fc3-b560-6a248f5f4812",
        "expected_answer": "Cursor pagination uses a marker to identify where the next page should continue. This marker is often based on a unique ordered field, such as an ID or timestamp."
    },
    {
        "query": "How can an API avoid returning duplicate or skipped records when new data is added between page requests?",
        "expected_chunks": [7],
        "answerable": True,
        "document_id": "58433947-54de-4fc3-b560-6a248f5f4812",
        "expected_answer": "The document explains that concurrent inserts or deletes can cause records to shift between pages. It describes cursor pagination as using a marker based on a unique ordered field and says it performs more consistently for changing datasets when cursor ordering is stable."
    },
    {
        "query": "Why must a cursor use a stable ordering field?",
        "expected_chunks": [7],
        "answerable": True,
        "document_id": "58433947-54de-4fc3-b560-6a248f5f4812",
        "expected_answer": (
            "Cursor pagination performs more consistently for large "
            "or changing datasets when cursor ordering is stable."
        )
    }
]
