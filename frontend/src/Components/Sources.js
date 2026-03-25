function Sources({ sources }) {
  return (
    <div style={{ marginTop: "15px" }}>
      <strong>Sources :</strong>
      <ul>
        {sources.map((s, i) => (
          <li key={i}>📄 {s}</li>
        ))}
      </ul>
    </div>
  );
}

export default Sources;