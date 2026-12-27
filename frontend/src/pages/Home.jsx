
import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  MessageCircle,
  CreditCard,
  Wallet,
  Landmark,
  ShieldCheck,
  ArrowUpRight,
  Sparkles,
  Send,
  Bot,
  User,
  FileText,
  Plus,
  ChevronRight,
  Menu,
  X
} from "lucide-react";

import {
  sendMessage,
  checkBackendHealth
} from "../services/api";

const suggestions = [
  {
    icon: Landmark,
    title: "Fixed Deposits",
    description: "Interest rates and maturity",
    question: "What are the fixed deposit options?"
  },
  {
    icon: CreditCard,
    title: "Credit Cards",
    description: "Fees, rewards and cashback",
    question: "What are the credit card benefits?"
  },
  {
    icon: Wallet,
    title: "Personal Loans",
    description: "EMI and loan policies",
    question: "What are the personal loan policies?"
  },
  {
    icon: ShieldCheck,
    title: "KYC & Security",
    description: "Verification and safety",
    question: "Which documents are accepted for KYC?"
  }
];

function Home() {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [backendOnline, setBackendOnline] = useState(false);

  useEffect(() => {
    let active = true;

    const checkConnection = async () => {
      try {
        await checkBackendHealth();

        if (active) {
          setBackendOnline(true);
        }
      } catch {
        if (active) {
          setBackendOnline(false);
        }
      }
    };

    checkConnection();

    return () => {
      active = false;
    };
  }, []);

  const handleSend = async (customQuestion) => {
    const userQuestion = (customQuestion ?? question).trim();

    if (!userQuestion || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userQuestion }
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await sendMessage(userQuestion);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: response.answer || "No answer was returned.",
          sources: response.sources || []
        }
      ]);

      setBackendOnline(true);
    } catch (error) {
      console.error("Chat API error:", error);

      setBackendOnline(false);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            "I couldn't connect to the FinBase support service. Please check that the backend server is running and try again.",
          sources: []
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="finbase-layout">

      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="sidebar-brand">
          <div className="brand-logo">
            <ShieldCheck size={25} />
          </div>

          <div>
            <h2>FinBase</h2>
            <span>INTELLIGENCE</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <button className="nav-item active">
          <LayoutDashboard size={19} />
          Dashboard
        </button>

        <button
          className="nav-item"
          onClick={() =>
            document.querySelector(".assistant-section")?.scrollIntoView({
              behavior: "smooth"
            })
          }
        >
          <MessageCircle size={19} />
          AI Assistant
        </button>

        <div className="sidebar-label product-label">
          FINANCIAL SERVICES
        </div>

        {suggestions.map((item) => {
          const Icon = item.icon;

          return (
            <button
              className="nav-item"
              key={item.title}
              onClick={() => {
                setQuestion(item.question);
                setSidebarOpen(false);
              }}
            >
              <Icon size={18} />
              {item.title}
            </button>
          );
        })}

        <div className="sidebar-bottom">
          <div className="sidebar-help">
            <Sparkles size={20} />
            <strong>Need assistance?</strong>
            <p>Ask FinBase AI anything about our services.</p>
          </div>

          <div className="profile">
            <div className="profile-avatar">FB</div>
            <div>
              <strong>FinBase Customer</strong>
              <span>Support workspace</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="dashboard">

        <header className="topbar">
          <button
            className="mobile-menu"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu size={22} />
          </button>

          <div className="breadcrumb">
            Workspace <ChevronRight size={15} />
            <strong>Dashboard</strong>
          </div>

          <div className="topbar-right">
            <span className="system-status">
              <span
                className="online-dot"
                style={{
                  background: backendOnline ? "#22c55e" : "#ef4444"
                }}
              />
              {backendOnline
                ? "Backend connected"
                : "Backend disconnected"}
            </span>

            <div className="top-avatar">FB</div>
          </div>
        </header>

        <div className="dashboard-content">

          <section className="hero">
            <div className="hero-content">
              <div className="eyebrow">
                <Sparkles size={15} />
                YOUR INTELLIGENT FINANCIAL ASSISTANT
              </div>

              <h1>
                Banking answers,<br />
                <span>made intelligent.</span>
              </h1>

              <p>
                Get clear answers about FinBase products and services,
                backed by our financial knowledge base.
              </p>

              <div className="hero-badges">
                <span>
                  <ShieldCheck size={15} />
                  Knowledge-grounded answers
                </span>
                <span>
                  <FileText size={15} />
                  Source references
                </span>
              </div>
            </div>

            <div className="hero-art">
              <div className="hero-glow"></div>

              <div className="hero-orb">
                <Bot size={65} strokeWidth={1.3} />
              </div>

              <div className="floating-card card-one">
                <Sparkles size={17} /> AI Powered
              </div>

              <div className="floating-card card-two">
                <ShieldCheck size={17} /> Verified Sources
              </div>
            </div>
          </section>

          <section className="section-heading">
            <div>
              <span className="section-overline">EXPLORE FINBASE</span>
              <h2>How can we help you?</h2>
              <p>Select a category or ask your own question.</p>
            </div>
          </section>

          <section className="product-grid">
            {suggestions.map((item, index) => {
              const Icon = item.icon;

              return (
                <button
                  className="product-card"
                  key={item.title}
                  onClick={() => handleSend(item.question)}
                  disabled={loading}
                >
                  <div className={`product-icon product-icon-${index}`}>
                    <Icon size={23} />
                  </div>

                  <h3>{item.title}</h3>
                  <p>{item.description}</p>

                  <div className="product-arrow">
                    Explore <ArrowUpRight size={16} />
                  </div>
                </button>
              );
            })}
          </section>

          <section className="assistant-section">
            <div className="chat-heading">
              <div className="chat-heading-icon">
                <Bot size={23} />
              </div>

              <div>
                <h2>FinBase AI Assistant</h2>
                <p>
                  <span className="online-dot"></span>
                  {backendOnline ? "Ready to assist you" : "Checking connection"}
                </p>
              </div>

              <button
                className="new-chat"
                onClick={() => {
                  if (!loading) {
                    setMessages([]);
                    setQuestion("");
                  }
                }}
                disabled={loading}
              >
                <Plus size={16} /> New chat
              </button>
            </div>

            <div className="conversation">
              {messages.length === 0 ? (
                <div className="empty-chat">
                  <div className="assistant-avatar">
                    <Bot size={29} />
                  </div>

                  <h3>Hello! How can I help you today?</h3>

                  <p>
                    Ask me about financial policies, banking services,
                    payments or loans.
                  </p>

                  <div className="quick-questions">
                    {[
                      "How does UPI refund work?",
                      "What are the FD options?",
                      "Explain personal loan foreclosure."
                    ].map((item) => (
                      <button
                        key={item}
                        onClick={() => handleSend(item)}
                        disabled={loading}
                      >
                        {item} <ArrowUpRight size={14} />
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="message-list">
                  {messages.map((message, index) => (
                    <div
                      className={`message ${message.role}`}
                      key={index}
                    >
                      <div className="message-avatar">
                        {message.role === "assistant"
                          ? <Bot size={19} />
                          : <User size={19} />}
                      </div>

                      <div className="message-body">
                        <strong>
                          {message.role === "assistant"
                            ? "FinBase AI"
                            : "You"}
                        </strong>

                        <p>{message.content}</p>

                        {message.sources?.length > 0 && (
                          <div className="message-sources">
                            <strong>
                              <FileText size={15} /> Sources
                            </strong>

                            {message.sources.map((source, i) => (
                              <div key={i}>
                                {source.source}
                                {source.page
                                  ? ` · Page ${source.page}`
                                  : ""}
                                {source.section
                                  ? ` · ${source.section}`
                                  : ""}
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}

                  {loading && (
                    <div className="thinking">
                      <Sparkles size={17} />
                      FinBase AI is thinking...
                    </div>
                  )}
                </div>
              )}
            </div>

            <form
              className="premium-input"
              onSubmit={(e) => {
                e.preventDefault();
                handleSend();
              }}
            >
              <input
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ask anything about FinBase..."
                disabled={loading}
              />

              <button
                type="submit"
                disabled={loading || !question.trim()}
              >
                <Send size={18} />
                {loading ? "Sending..." : "Send"}
              </button>
            </form>

            <div className="chat-footnote">
              <ShieldCheck size={14} />
              Responses are grounded in the available FinBase knowledge base.
            </div>
          </section>

          <footer className="footer">
            © 2026 FinBase AI · Intelligent Financial Customer Support
          </footer>

        </div>
      </main>
    </div>
  );
}

export default Home;
