
import { Send } from "lucide-react";

function ChatInput({ question, setQuestion, onSend, loading }) {
  const handleSubmit = (event) => {
    event.preventDefault();

    if (question.trim() && !loading) {
      onSend();
    }
  };

  return (
    <form className="chat-input" onSubmit={handleSubmit}>
      <input
        type="text"
        placeholder="Ask about FD, UPI, loans, cards or KYC..."
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        disabled={loading}
      />

      <button
        type="submit"
        disabled={loading || !question.trim()}
      >
        <Send size={18} />
        Send
      </button>
    </form>
  );
}

export default ChatInput;
