import { useState } from "react";

export default function App() {
  const [repoPath, setRepoPath] = useState("");
  const [q, setQ] = useState("");
  const [results, setResults] = useState([]);
  const [status, setStatus] = useState("");

  const ingest = async () => {
    setStatus("Indexing...");
    const res = await fetch("http://127.0.0.1:5000/ingest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ repo_path: repoPath })
    });
    const data = await res.json();
    setStatus(`Indexed ${data.files_indexed} files.`);
  };

  const search = async () => {
    const res = await fetch(
      `http://127.0.0.1:5000/query?q=${encodeURIComponent(q)}`
    );
    const data = await res.json();
    setResults(data);
  };

  return (
    <div style={{ padding: "20px", fontFamily: "sans-serif" }}>
      <h1>📂 Repo Onboard AI</h1>

      <div>
        <input
          value={repoPath}
          onChange={(e) => setRepoPath(e.target.value)}
          placeholder="Enter repo path (e.g. C:/Users/me/project)"
          style={{ width: "60%", padding: "6px" }}
        />
        <button onClick={ingest} style={{ marginLeft: "10px" }}>
          Ingest Repo
        </button>
      </div>
      <p>{status}</p>

      <div style={{ marginTop: "20px" }}>
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Ask a question..."
          style={{ width: "60%", padding: "6px" }}
        />
        <button onClick={search} style={{ marginLeft: "10px" }}>
          Search
        </button>
      </div>

      <div style={{ marginTop: "20px" }}>
        {results.map((r, i) => (
          <div key={i} style={{ marginBottom: "15px" }}>
            <h3>{r.path}</h3>
            <pre
              style={{
                background: "#f5f5f5",
                padding: "10px",
                borderRadius: "5px",
                overflowX: "auto"
              }}
            >
              {r.snippet}
            </pre>
          </div>
        ))}
      </div>
    </div>
  );
}
