import { useState } from "react";

export function App() {
  const [message, setMessage] = useState("");

  return (
    <div style={{ fontFamily: "system-ui", padding: "2rem", maxWidth: 960, margin: "0 auto" }}>
      <h1>ECS — HVAC CAD Agent</h1>
      <p style={{ color: "#666" }}>
        Describe an HVAC system and watch it materialize as a 2D schematic and a 3D model.
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem", marginTop: "2rem" }}>
        <section style={{ border: "1px solid #ddd", padding: "1rem", borderRadius: 8 }}>
          <h2 style={{ marginTop: 0 }}>Chat</h2>
          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="e.g. one AHU, 20ft of 10in round duct, one diffuser"
            rows={6}
            style={{ width: "100%", fontFamily: "inherit" }}
          />
          <button disabled style={{ marginTop: "0.5rem" }}>
            Send (backend not wired yet)
          </button>
        </section>

        <section style={{ border: "1px solid #ddd", padding: "1rem", borderRadius: 8 }}>
          <h2 style={{ marginTop: 0 }}>Preview</h2>
          <p style={{ color: "#999" }}>2D schematic and 3D viewer will render here.</p>
        </section>
      </div>
    </div>
  );
}
