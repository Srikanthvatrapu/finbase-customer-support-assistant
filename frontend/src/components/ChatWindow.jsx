import { Bot, User } from "lucide-react";
import SourceReferences from "./SourceReferences";

function ChatWindow({ messages, loading }) {
  return (
    <div className="chat-window">
      {messages.map((message, index) => (
        <div
          className={`message ${message.role}`}
          key={index}
        >
          <div className="message-icon">
            {message.role === "assistant" ? (
              <Bot size={20} />
            ) : (
              <User size={20} />
            )}
          </div>

          <div className="message-content">
            <strong>
              {message.role === "assistant" ? "FinBase AI" : "You"}
            </strong>

            <p>{message.content}</p>

            {message.role === "assistant" && (
              <SourceReferences sources={message.sources || []} />
            )}
          </div>
        </div>
      ))}

      {loading && (
        <div className="loading-message">
          FinBase AI is preparing your answer...
        </div>
      )}
    </div>
  );
}

export default ChatWindow;