evaluation_cases = [
    {
        "query": "What is the difference between arrays and linked lists?",
        "expected_answer": "I couldn't find relevant information in the uploaded documents.",
        "expected_chunks": [0],
        "document_id": "08750849-9164-4654-8af8-2b97873e3cb7",
        "answerable": False
    },
    {
        "query": "What graph algorithms should I learn?",
        "expected_answer": "BFS/DFS, Topological Sort, Union-Find and Dijkstra.",
        "expected_chunks": [0],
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
        "document_id": "bfd749bb-40d8-4ad2-ba61-1d5dab005f27",
        "answerable": True
    },
    {
        "query": "What are the differences between fixed-window, sliding-window, and token-bucket rate-limiting algorithms?",
        "expected_answer": "Common algorithms A fixed-window counter counts requests within fixed time intervals. It is simple but can allow bursts around window boundaries. A sliding-window log tracks request timestamps for a rolling interval but can require more memory. A token bucket accumulates tokens up to a capacity and spends one token per request; it allows controlled bursts while enforcing a long-term average rate.",
        "expected_chunks": [9],
        "document_id": "bfd749bb-40d8-4ad2-ba61-1d5dab005f27",
        "answerable": True
    }

]