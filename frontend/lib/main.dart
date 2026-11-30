
import 'dart:convert';

import 'package:flutter/rendering.dart';
import 'package:material_ui/material_ui.dart';
import 'package:file_picker/file_picker.dart';
import 'package:http/http.dart' as http;

const String baseUrl = 'http://10.0.2.2:8000';
// const String baseUrl = 'http://192.168.1.5:8000';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'AI Research Assistant',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF3563E9)),
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  PlatformFile? selectedFile;

  List<Map<String, dynamic>> documents = [];
  List<Map<String, dynamic>> conversations = [];
  List<Map<String, dynamic>> messages = [];

  String? conversationId;
  String? documentId;
  bool isReadOnlyConversation = false;

  bool isLoadingConversations = false;
  bool isLoadingDocuments = false;
  bool isUploading = false;
  bool isSearching = false;

  String? conversationsError;
  String? documentsError;
  String? uploadError;
  String? searchError;

  String? answer;
  List<dynamic> citations = [];

  final questionController = TextEditingController();

  // Scroll targets and controller.
  final GlobalKey _conversationKey = GlobalKey();
  final GlobalKey _questionKey = GlobalKey();
  final ScrollController _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();
    loadDocuments();
    loadConversations();
  }

  // Scroll to a section in the main scrollable content.
  void scrollToSection(GlobalKey key) {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted || !_scrollController.hasClients) return;

      final targetContext = key.currentContext;

      if (targetContext == null) {
        debugPrint('Target section not found');
        return;
      }

      final renderObject = targetContext.findRenderObject();
      if (renderObject == null) return;

      final viewport = RenderAbstractViewport.maybeOf(renderObject);
      if (viewport == null) return;

      final targetOffset =
          viewport.getOffsetToReveal(renderObject, 0.05).offset;

      final position = _scrollController.position;

      final clampedOffset = targetOffset
          .clamp(position.minScrollExtent, position.maxScrollExtent)
          .toDouble();

      _scrollController.animateTo(
        clampedOffset,
        duration: const Duration(milliseconds: 500),
        curve: Curves.easeInOut,
      );
    });
  }

  // Start a new draft without creating a database record.
  void startNewChat() {
    setState(() {
      conversationId = null;
      isReadOnlyConversation = false;
      messages = [];
      answer = null;
      citations = [];
      searchError = null;
      questionController.clear();
    });

    scrollToSection(_questionKey);
  }

  Future<void> loadConversations() async {
    setState(() {
      isLoadingConversations = true;
      conversationsError = null;
    });

    try {
      final response = await http.get(Uri.parse('$baseUrl/conversations/'));
      final data = jsonDecode(response.body);

      if (response.statusCode != 200) {
        throw Exception(data['detail'] ?? 'Failed to load conversations');
      }

      if (!mounted) return;

      setState(() {
        conversations = (data as List)
            .map((item) => Map<String, dynamic>.from(item))
            .toList();
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        conversationsError = e.toString();
      });
    } finally {
      if (mounted) {
        setState(() {
          isLoadingConversations = false;
        });
      }
    }
  }

  Future<void> loadConversation(String id) async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/conversations/$id'));
      final data = jsonDecode(response.body);

      if (response.statusCode != 200) {
        throw Exception(data['detail'] ?? 'Failed to load conversation');
      }

      if (!mounted) return;

      setState(() {
        conversationId = data['id'];
        messages = (data['messages'] as List)
            .map((item) => Map<String, dynamic>.from(item))
            .toList();

        documentId = data['document_id'];
        isReadOnlyConversation = data['document_id'] == null;
        answer = null;
        citations = [];
        searchError = null;
        questionController.clear();
      });

      scrollToSection(_conversationKey);
    } catch (e) {
      if (!mounted) return;

      setState(() {
        searchError = e.toString();
      });
    }
  }

  Future<void> loadDocuments({String? selectDocumentId}) async {
    setState(() {
      isLoadingDocuments = true;
      documentsError = null;
    });

    try {
      final response = await http.get(Uri.parse('$baseUrl/documents/'));

      if (response.statusCode != 200) {
        final data = jsonDecode(response.body);
        throw Exception(data['detail'] ?? 'Failed to load documents');
      }

      final data = jsonDecode(response.body) as List;

      if (!mounted) return;

      setState(() {
        documents = data
            .map((item) => Map<String, dynamic>.from(item))
            .toList();

        if (selectDocumentId != null) {
          documentId = selectDocumentId;
        } else if (documentId != null &&
            !documents.any((doc) => doc['document_id'] == documentId)) {
          documentId = null;
        }
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        documentsError = e.toString();
      });
    } finally {
      if (mounted) {
        setState(() {
          isLoadingDocuments = false;
        });
      }
    }
  }

  Future<void> selectPdf() async {
    final file = await FilePicker.pickFile(
      type: FileType.custom,
      allowedExtensions: ['pdf'],
    );

    if (file != null && mounted) {
      setState(() {
        selectedFile = file;
        uploadError = null;
      });
    }
  }

  Future<void> uploadPdf() async {
    if (selectedFile == null) {
      setState(() {
        uploadError = 'Please select a PDF first.';
      });
      return;
    }

    setState(() {
      isUploading = true;
      uploadError = null;
    });

    try {
      final fileBytes = await selectedFile!.readAsBytes();

      if (fileBytes.length > 10 * 1024 * 1024) {
        throw Exception('PDF cannot exceed 10 MB.');
      }

      final request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/documents/upload'),
      );

      request.files.add(
        http.MultipartFile.fromBytes(
          'file',
          fileBytes,
          filename: selectedFile!.name,
        ),
      );

      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);
      final data = jsonDecode(response.body);

      if (response.statusCode == 200) {
        final uploadedId = data['document_id'];

        if (!mounted) return;

        setState(() {
          documentId = uploadedId;
          selectedFile = null;
          conversationId = null;
          isReadOnlyConversation = false;
          messages = [];
          answer = null;
          citations = [];
        });

        await loadDocuments(selectDocumentId: uploadedId);
      } else {
        throw Exception(data['detail'] ?? 'Upload failed');
      }
    } catch (e) {
      if (!mounted) return;

      setState(() {
        uploadError = e.toString();
      });
    } finally {
      if (mounted) {
        setState(() {
          isUploading = false;
        });
      }
    }
  }

  Future<String> createConversation() async {
    final response = await http.post(
      Uri.parse('$baseUrl/conversations/'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'document_id': documentId}),
    );

    final data = jsonDecode(response.body);

    if (response.statusCode != 200 && response.statusCode != 201) {
      throw Exception(data['detail'] ?? 'Failed to create conversation');
    }

    return data['id'];
  }

  Future<void> askQuestion() async {
    final question = questionController.text.trim();

    if (question.isEmpty || isSearching || isReadOnlyConversation) return;

    if (conversationId == null && documentId == null) {
      setState(() {
        searchError = 'Please select a PDF before asking a question.';
      });
      return;
    }

    setState(() {
      isSearching = true;
      searchError = null;
      answer = null;
      citations = [];
    });

    try {
      String activeConversationId = conversationId ?? '';

      if (activeConversationId.isEmpty) {
        activeConversationId = await createConversation();

        if (!mounted) return;

        setState(() {
          conversationId = activeConversationId;
        });
      }

      final response = await http.post(
        Uri.parse('$baseUrl/conversations/$activeConversationId/messages'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'query': question}),
      );

      final data = jsonDecode(response.body);

      if (response.statusCode != 200) {
        throw Exception(data['detail'] ?? 'Failed to send message');
      }

      if (!mounted) return;

      setState(() {
        messages.add(Map<String, dynamic>.from(data['user_message']));
        messages.add(Map<String, dynamic>.from(data['assistant_message']));

        answer = data['assistant_message']['content'];
        citations = data['citations'] ?? [];

        questionController.clear();
      });

      await loadConversations();
    } catch (e) {
      if (!mounted) return;

      setState(() {
        searchError = e.toString();
      });
    } finally {
      if (mounted) {
        setState(() {
          isSearching = false;
        });
      }
    }
  }

  Widget buildChatMessage(Map<String, dynamic> message) {
    final isUser = message['role'] == 'user';

    return Align(
      alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: BoxConstraints(
          maxWidth: MediaQuery.of(context).size.width * 0.82,
        ),
        margin: const EdgeInsets.only(bottom: 12),
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: isUser ? const Color(0xFF3563E9) : Colors.white,
          borderRadius: BorderRadius.circular(16),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              isUser ? 'You' : 'AI Assistant',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 12,
                color: isUser ? Colors.white70 : Colors.grey,
              ),
            ),
            const SizedBox(height: 6),
            Text(
              message['content'] ?? '',
              style: TextStyle(
                fontSize: 14,
                height: 1.5,
                color: isUser ? Colors.white : Colors.black87,
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    questionController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final canAsk =
        questionController.text.trim().isNotEmpty &&
        (conversationId != null || documentId != null) &&
        !isReadOnlyConversation &&
        !isSearching;

    return Scaffold(
      backgroundColor: const Color(0xFFF7F8FC),
      appBar: AppBar(
        backgroundColor: Colors.white,
        title: const Text(
          'AI Research Assistant',
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        actions: [
          IconButton(
            tooltip: 'Refresh documents',
            onPressed: isLoadingDocuments ? null : () => loadDocuments(),
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          controller: _scrollController,
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text('Your knowledge,', style: TextStyle(fontSize: 27)),
              const Text(
                'one question away.',
                style: TextStyle(fontSize: 27, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 8),
              const Text(
                'Upload a PDF and ask questions about its contents.',
                style: TextStyle(color: Colors.grey),
              ),
              const SizedBox(height: 20),

              // New Chat
              SizedBox(
                width: double.infinity,
                child: FilledButton.icon(
                  onPressed: isSearching ? null : startNewChat,
                  icon: const Icon(Icons.add),
                  label: const Text('New Chat'),
                ),
              ),

              const SizedBox(height: 20),

              // Chat history
              Card(
                color: Colors.white,
                child: Padding(
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Row(
                        children: [
                          Icon(
                            Icons.chat_bubble_outline,
                            color: Color(0xFF3563E9),
                          ),
                          SizedBox(width: 10),
                          Text(
                            'Chat history',
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 16),
                      if (isLoadingConversations)
                        const Center(child: CircularProgressIndicator())
                      else if (conversationsError != null)
                        Text(
                          conversationsError!,
                          style: const TextStyle(color: Colors.red),
                        )
                      else if (conversations.isEmpty)
                        const Text(
                          'No previous conversations yet.',
                          style: TextStyle(color: Colors.grey),
                        )
                      else
                        ...conversations.map((conversation) {
                          return ListTile(
                            contentPadding: EdgeInsets.zero,
                            leading: const Icon(Icons.chat_outlined),
                            title: Text(
                              conversation['title'] ?? 'New conversation',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                            ),
                            subtitle: const Text('Saved conversation'),
                            onTap: () => loadConversation(conversation['id']),
                          );
                        }),
                    ],
                  ),
                ),
              ),

              // Conversation messages
              if (conversationId != null) ...[
                const SizedBox(height: 20),
                Card(
                  key: _conversationKey,
                  color: const Color(0xFFF0F2F8),
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Conversation',
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 16),
                        if (messages.isEmpty)
                          const Text(
                            'No messages in this conversation yet.',
                            style: TextStyle(color: Colors.grey),
                          )
                        else
                          ...messages.map(buildChatMessage),
                      ],
                    ),
                  ),
                ),
              ],

              const SizedBox(height: 24),

              // Document library
              Card(
                color: Colors.white,
                child: Padding(
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Row(
                        children: [
                          Icon(Icons.library_books, color: Color(0xFF3563E9)),
                          SizedBox(width: 10),
                          Text(
                            'Document library',
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 16),
                      if (isLoadingDocuments)
                        const Center(child: CircularProgressIndicator())
                      else
                        DropdownButtonFormField<String?>(
                          initialValue: documentId,
                          isExpanded: true,
                          decoration: InputDecoration(
                            labelText: 'Select a document',
                            border: OutlineInputBorder(
                              borderRadius: BorderRadius.circular(12),
                            ),
                          ),
                          items: [
                            DropdownMenuItem<String?>(
                              value: null,
                              child: Text(
                                isReadOnlyConversation
                                    ? 'Source PDF deleted (read-only)'
                                    : 'All documents',
                              ),
                            ),
                            ...documents.map((doc) {
                              final id = doc['document_id'] as String;
                              final filename = doc['filename'] as String;

                              return DropdownMenuItem<String?>(
                                value: id,
                                child: Text(
                                  '$filename (${id.substring(0, 8)})',
                                  overflow: TextOverflow.ellipsis,
                                ),
                              );
                            }),
                          ],
                          onChanged: isReadOnlyConversation
                              ? null
                              : (value) {
                                  setState(() {
                                    documentId = value;
                                    conversationId = null;
                                    isReadOnlyConversation = false;
                                    messages = [];
                                    answer = null;
                                    citations = [];
                                    searchError = null;
                                  });
                                },
                        ),
                      if (documentsError != null) ...[
                        const SizedBox(height: 10),
                        Text(
                          documentsError!,
                          style: const TextStyle(color: Colors.red),
                        ),
                      ],
                      const SizedBox(height: 10),
                      Text(
                        '${documents.length} uploaded document(s)',
                        style: const TextStyle(color: Colors.grey, fontSize: 12),
                      ),
                      const Divider(height: 28),
                      const Text(
                        'Upload a new PDF',
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                      const SizedBox(height: 12),
                      if (selectedFile == null)
                        const Text(
                          'No new PDF selected.',
                          style: TextStyle(color: Colors.grey),
                        )
                      else
                        Text(
                          selectedFile!.name,
                          overflow: TextOverflow.ellipsis,
                        ),
                      const SizedBox(height: 12),
                      SizedBox(
                        width: double.infinity,
                        child: OutlinedButton.icon(
                          onPressed: isUploading ? null : selectPdf,
                          icon: const Icon(Icons.upload_file),
                          label: const Text('Choose PDF'),
                        ),
                      ),
                      const SizedBox(height: 8),
                      SizedBox(
                        width: double.infinity,
                        child: FilledButton.icon(
                          onPressed: isUploading ? null : uploadPdf,
                          icon: isUploading
                              ? const SizedBox(
                                  width: 18,
                                  height: 18,
                                  child: CircularProgressIndicator(
                                    strokeWidth: 2,
                                  ),
                                )
                              : const Icon(Icons.cloud_upload),
                          label: Text(
                            isUploading ? 'Uploading...' : 'Upload PDF',
                          ),
                        ),
                      ),
                      if (uploadError != null) ...[
                        const SizedBox(height: 12),
                        Text(
                          uploadError!,
                          style: const TextStyle(color: Colors.red),
                        ),
                      ],
                    ],
                  ),
                ),
              ),

              const SizedBox(height: 24),

              // Deleted-source notice
              if (isReadOnlyConversation) ...[
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: const Color(0xFFFFF3E0),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: const Color(0xFFFFCC80)),
                  ),
                  child: const Text(
                    'The source PDF has been deleted. This conversation is read-only.',
                    style: TextStyle(color: Color(0xFF8A4B08)),
                  ),
                ),
                const SizedBox(height: 16),
              ],

              // Ask a question
              Container(
                key: _questionKey,
                child: const Text(
                  'Ask a question',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: questionController,
                enabled: !isReadOnlyConversation,
                maxLines: 3,
                onChanged: (_) => setState(() {}),
                decoration: InputDecoration(
                  hintText: isReadOnlyConversation
                      ? 'This conversation is read-only'
                      : 'What would you like to know?',
                  filled: true,
                  fillColor: Colors.white,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
              const SizedBox(height: 14),
              SizedBox(
                width: double.infinity,
                child: FilledButton.icon(
                  onPressed: canAsk ? askQuestion : null,
                  icon: isSearching
                      ? const SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Icon(Icons.auto_awesome),
                  label: Text(isSearching ? 'Thinking...' : 'Ask AI'),
                ),
              ),
              if (searchError != null) ...[
                const SizedBox(height: 12),
                Text(searchError!, style: const TextStyle(color: Colors.red)),
              ],

              const SizedBox(height: 28),

              // Latest answer
              const Text(
                'Answer',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 12),
              Card(
                color: Colors.white,
                child: Padding(
                  padding: const EdgeInsets.all(18),
                  child: Text(
                    answer ??
                        'Your answer will appear here after you ask a question.',
                    style: const TextStyle(fontSize: 15),
                  ),
                ),
              ),

              const SizedBox(height: 20),

              // Citations
              const Text(
                'Sources & citations',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 12),
              if (citations.isEmpty)
                const Card(
                  color: Colors.white,
                  child: Padding(
                    padding: EdgeInsets.all(18),
                    child: Text(
                      'Document references will appear here.',
                      style: TextStyle(color: Colors.grey),
                    ),
                  ),
                )
              else
                ...citations.map((citation) {
                  final isSummary = citation['chunk_type'] == 'summary';

                  final sourceLabel = isSummary
                      ? 'Document summary · AI-generated'
                      : 'Page ${citation['page_number'] ?? 'N/A'}';

                  return Card(
                    color: Colors.white,
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            citation['filename'] ?? 'Unknown document',
                            style: const TextStyle(fontWeight: FontWeight.bold),
                          ),
                          const SizedBox(height: 6),
                          Text(
                            sourceLabel,
                            style: const TextStyle(
                              color: Colors.grey,
                              fontSize: 12,
                            ),
                          ),
                          const SizedBox(height: 10),
                          Text(
                            citation['content'] ?? '',
                            style: const TextStyle(fontSize: 14),
                          ),
                        ],
                      ),
                    ),
                  );
                }),
            ],
          ),
        ),
      ),
    );
  }
}
