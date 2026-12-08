import { useState } from "react";

export default function NotesList({ notes, onAdd }) {
  const [text, setText] = useState("");

  const handleAdd = async () => {
    if (!text.trim()) return;
    await onAdd(text.trim());
    setText("");
  };

  return (
    <div className="section">
      <h4>Notes</h4>
      <div className="inline-add">
        <input
          placeholder="Add a note..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), handleAdd())}
        />
        <button type="button" className="btn-primary" onClick={handleAdd}>Add</button>
      </div>
      {notes.length === 0 && <p className="muted">No notes yet.</p>}
      {notes.map((n) => (
        <div key={n.id} className="note">
          <div>{n.text}</div>
          <small className="muted">{new Date(n.created_at).toLocaleString()}</small>
        </div>
      ))}
    </div>
  );
}