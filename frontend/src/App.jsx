import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
import { useEffect, useRef, useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [uploadStatus, setUploadStatus] = useState("");
  const [conversations, setConversations] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  useEffect(() => {
    async function loadConversations() {
      try {
        const response = await fetch("http://127.0.0.1:8000/conversations");

        if (!response.ok) {
          throw new Error("Could not load conversations");
        }

        const data = await response.json();
        setConversations(data);
      } catch (error) {
        console.error("History loading error:", error);
      }
    }

    loadConversations();
  }, []);
  const fileInputRef = useRef(null);

  async function askQuestion() {
    const currentQuestion = question.trim();

    if ((!currentQuestion && !selectedFile) || loading) return;

    setLoading(true);

    try {
      // If a PDF is selected, send the PDF first
      if (selectedFile) {
        const file = selectedFile;
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch("http://127.0.0.1:8000/upload", {
          method: "POST",
          body: formData,
        });

        if (!response.ok) {
          throw new Error("PDF upload failed");
        }

        const data = await response.json();

        setMessages((prev) => [
          ...prev,
          { role: "user", text: `📄 ${file.name}` },
          {
            role: "assistant",
            text: `I've successfully processed **${file.name}**. You can now ask me questions about this document.`,
          },
        ]);

        setSelectedFile(null);
        setUploadStatus("");
        setQuestion("");

        return;
      }

      // Otherwise, send a normal text question
      setMessages((prev) => [...prev, { role: "user", text: currentQuestion }]);

      setQuestion("");

      const response = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: currentQuestion,
          conversation_id: conversationId,
        }),
      });

      if (!response.ok) {
        throw new Error("Request failed");
      }

      const data = await response.json();
      setConversationId(data.conversation_id);

      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.answer },
      ]);
    } catch (error) {
      console.error("StudyMate error:", error);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "I couldn't complete that request. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function uploadDocument(event) {
    const file = event.target.files[0];

    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setUploadStatus("Please select a PDF file.");
      event.target.value = "";
      return;
    }

    setSelectedFile(file);
    setUploadStatus("");
    event.target.value = "";
  }
  async function loadConversation(conversationId) {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/conversations/${conversationId}`,
      );

      if (!response.ok) {
        throw new Error("Could not load conversation");
      }

      const data = await response.json();
      setConversationId(data.id);
      if (!conversationId) {
        const historyResponse = await fetch(
          "http://127.0.0.1:8000/conversations",
        );

        const historyData = await historyResponse.json();
        setConversations(historyData);
      }
      setMessages(data.messages);
    } catch (error) {
      console.error("Conversation loading error:", error);
    }
  }
  function newChat() {
    setMessages([]);
    setQuestion("");
    setUploadStatus("");
    setConversationId(null);
  }

  return (
    <div className="app-layout">
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        hidden
        onChange={uploadDocument}
      />
      {sidebarOpen && (
        <aside className="sidebar">
          <div className="sidebar-brand">
            <div className="brand-icon">⚡</div>
            <h1>StudyMate</h1>
          </div>

          <button className="side-button" onClick={newChat}>
            <span>＋</span> New chat
          </button>

          <div className="sidebar-section">
            <p className="sidebar-label">YOUR CHATS</p>
            {!Array.isArray(conversations) || conversations.length === 0 ? (
              <p className="empty-history">No conversations yet.</p>
            ) : (
              conversations.map((conversation) => (
                <button
                  key={conversation.id}
                  className="side-button"
                  onClick={() => loadConversation(conversation.id)}
                >
                  {conversation.title}
                </button>
              ))
            )}
          </div>

          <div className="sidebar-bottom">
            {uploadStatus && <p className="upload-status">{uploadStatus}</p>}
            <p>StudyMate · Your learning companion</p>
          </div>
        </aside>
      )}

      <main className="main-content">
        <header className="topbar">
          <button
            className="menu-button"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            aria-label="Toggle sidebar"
          >
            ☰
          </button>

          {!sidebarOpen && <h2 className="topbar-title">StudyMate</h2>}
          <div className="topbar-right">AI Study Assistant</div>
        </header>

        <section className="chat-area">
          {messages.length === 0 ? (
            <div className="welcome">
              <p className="greeting">YOUR PERSONAL AI STUDY COMPANION ✨</p>
              <h2>Hey, future engineer!</h2>
              <p>What would you like to learn today?</p>
            </div>
          ) : (
            <div className="messages">
              {messages.map((message, index) => (
                <div key={index} className={`message ${message.role}`}>
                  {message.role === "assistant" ? (
                    <ReactMarkdown
                      remarkPlugins={[remarkMath]}
                      rehypePlugins={[rehypeKatex]}
                    >
                      {message.text}
                    </ReactMarkdown>
                  ) : (
                    message.text
                  )}
                </div>
              ))}

              {loading && <div className="message assistant">thinking...</div>}
            </div>
          )}
        </section>

        <div className="input-area">
          <div className="question-box">
            <button
              type="button"
              className="upload-button"
              onClick={() => fileInputRef.current.click()}
              title="Upload PDF"
            >
              +
            </button>
            {selectedFile && (
              <span className="selected-file">📄 {selectedFile.name}</span>
            )}
            <input
              type="text"
              placeholder={selectedFile ? "" : "Ask anything academic..."}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter") askQuestion();
              }}
            />

            <button
              onClick={askQuestion}
              disabled={(!question.trim() && !selectedFile) || loading}
            >
              ↑
            </button>
          </div>
          <p className="input-note">
            StudyMate can make mistakes. Check important information.
          </p>
        </div>
      </main>
    </div>
  );
}

export default App;
