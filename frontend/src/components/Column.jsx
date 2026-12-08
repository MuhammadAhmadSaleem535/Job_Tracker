import { Droppable } from "@hello-pangea/dnd";
import ApplicationCard from "./ApplicationCard";

export default function Column({ status, apps, onCardClick, dragDisabled }) {
  return (
    <div className="column">
      <div className="column-header" style={{ borderTopColor: status.color }}>
        <span>{status.label}</span>
        <span className="count">{apps.length}</span>
      </div>
      <Droppable droppableId={status.key}>
        {(provided, snapshot) => (
          <div
            ref={provided.innerRef}
            {...provided.droppableProps}
            className={`column-body ${snapshot.isDraggingOver ? "over" : ""}`}
          >
            {apps.length === 0 && !snapshot.isDraggingOver && (
              <p className="empty">{dragDisabled ? "No matches" : "Nothing here yet"}</p>
            )}
            {apps.map((app, index) => (
              <ApplicationCard
                key={app.id}
                app={app}
                index={index}
                onClick={onCardClick}
                dragDisabled={dragDisabled}
              />
            ))}
            {provided.placeholder}
          </div>
        )}
      </Droppable>
    </div>
  );
}