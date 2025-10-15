import { useState } from "react";
import ChartComponent from "../components/ChartComponent";

export default function Home() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [parsed, setParsed] = useState({});
  const [loading, setLoading] = useState(false);
  const [fhirRequest, setFhirRequest] = useState({});

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query) return;
    setLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      });

      if (!res.ok) {
        throw new Error("Failed to fetch from backend");
      }

      const data = await res.json();
      setResults(data.results);
      setParsed(data.parsed);
      setFhirRequest(data.fhir_request);
    } catch (err) {
      console.error(err);
      alert("Error fetching results from backend");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: "2rem", fontFamily: "Arial, sans-serif" }}>
      <h1>AI-on-FHIR Query Tool</h1>

      <form onSubmit={handleSearch} style={{ marginBottom: "1rem" }}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Type your query e.g. 'diabetic patients over 50'"
          style={{
            width: "300px",
            padding: "0.5rem",
            marginRight: "0.5rem",
            borderRadius: "4px",
            border: "1px solid #ccc",
          }}
        />
        <button
          type="submit"
          style={{
            padding: "0.5rem 1rem",
            borderRadius: "4px",
            border: "none",
            backgroundColor: "#0070f3",
            color: "white",
            cursor: "pointer",
          }}
          disabled={loading}
        >
          {loading ? "Loading..." : "Search"}
        </button>
      </form>

      {results.length > 0 && (
        <>
          <h2>Results Table</h2>
          <table
            border="1"
            cellPadding="8"
            style={{ borderCollapse: "collapse", marginBottom: "2rem" }}
          >
            <thead>
              <tr>
                <th>Name</th>
                <th>Age</th>
                <th>Condition</th>
              </tr>
            </thead>
            <tbody>
              {results.map((p, idx) => (
                <tr key={idx}>
                  <td>{p.name}</td>
                  <td>{p.age}</td>
                  <td>{p.condition}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <h2>Results Chart</h2>
          <ChartComponent entries={results} />
        </>
      )}

      {results.length === 0 && !loading && <p>No results yet. Try a query above.</p>}
    </div>
  );
}
