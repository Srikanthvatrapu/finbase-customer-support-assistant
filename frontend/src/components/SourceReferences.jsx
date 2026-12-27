import { FileText } from "lucide-react";

function SourceReferences({ sources = [] }) {
  if (!sources.length) return null;

  return (
    <div className="sources">
      <h4>
        <FileText size={16} /> Sources
      </h4>

      {sources.map((source, index) => (
        <div className="source-item" key={index}>
          <strong>{source.source}</strong>
          {source.page && <span>Page {source.page}</span>}
          {source.section && <p>{source.section}</p>}
        </div>
      ))}
    </div>
  );
}

export default SourceReferences;