import { ShieldCheck, Sparkles } from "lucide-react";

function Header() {
  return (
    <header className="header">
      <div className="brand">
        <ShieldCheck size={30} />
        <div>
          <h2>FinBase AI</h2>
          <p>Intelligent Financial Support</p>
        </div>
      </div>

      <div className="status">
        <span className="online-dot"></span>
        AI Assistant
        <Sparkles size={18} />
      </div>
    </header>
  );
}

export default Header;