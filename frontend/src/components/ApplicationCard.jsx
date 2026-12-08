import { Draggable } from "@hello-pangea/dnd";

export default function ApplicationCard({ app, index, onClick, dragDisabled }) {
  return (
    <Draggable draggableId={String(app.id)} index={index} isDragDisabled={dragDisabled}>
      {(provided, snapshot) => (
        <div
          ref={provided.innerRef}
          {...provided.draggableProps}
          {...provided.dragHandleProps}
          className={`card ${snapshot.isDragging ? "dragging" : ""} ${dragDisabled ? "no-drag" : ""}`}
          onClick={() => onClick(app)}
        >
          <div className="card-company">{app.candidate_name}</div>
          <div className="card-role">Applied {new Date(app.created_at).toLocaleDateString()}</div>
          {app.cover_letter && <div className="card-snippet">{app.cover_letter}</div>}
        </div>
      )}
    </Draggable>
  );
}