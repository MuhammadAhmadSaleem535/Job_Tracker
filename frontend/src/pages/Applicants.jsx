import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { DragDropContext } from "@hello-pangea/dnd";
import Column from "../components/Column";
import Navbar from "../components/Navbar";
import ApplicantModal from "../components/ApplicantModal";
import { getJob } from "../api/jobs";
import { addApplicantNote, getApplications, moveApplication } from "../api/applications";
import { STATUSES } from "../utils/constants";
import { errorText } from "../utils/errors";

function groupByStatus(apps) {
  const grouped = Object.fromEntries(STATUSES.map((s) => [s.key, []]));
  apps.forEach((a) => grouped[a.status]?.push(a));
  Object.values(grouped).forEach((list) => list.sort((a, b) => a.position - b.position));
  return grouped;
}

// Returns a new columns object with one applicant moved
function moveInColumns(columns, appId, fromStatus, toStatus, toIndex) {
  const next = { ...columns };
  const from = [...next[fromStatus]];
  const fromIndex = from.findIndex((a) => a.id === appId);
  if (fromIndex === -1) return columns;
  const [moved] = from.splice(fromIndex, 1);
  const to = fromStatus === toStatus ? from : [...next[toStatus]];
  to.splice(toIndex, 0, { ...moved, status: toStatus });
  next[fromStatus] = from;
  next[toStatus] = to;
  return next;
}

export default function Applicants() {
  const { id } = useParams();
  const [job, setJob] = useState(null);
  const [columns, setColumns] = useState(() => groupByStatus([]));
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedId, setSelectedId] = useState(null);
  const [query, setQuery] = useState("");

  useEffect(() => {
    Promise.all([getJob(id), getApplications({ job: id })])
      .then(([j, apps]) => {
        setJob(j);
        setColumns(groupByStatus(apps));
      })
      .catch(() => setError("Could not load applicants. Is the backend running?"))
      .finally(() => setLoading(false));
  }, [id]);

  // Optimistic move with rollback. Returns true on success.
  const move = async (appId, fromStatus, toStatus, toIndex) => {
    const snapshot = columns;
    setColumns(moveInColumns(columns, appId, fromStatus, toStatus, toIndex));
    try {
      await moveApplication(appId, toStatus, toIndex);
      return true;
    } catch (err) {
      setColumns(snapshot);
      setError(errorText(err));
      return false;
    }
  };

  const handleDragEnd = (result) => {
    const { source, destination, draggableId } = result;
    if (!destination) return;
    if (source.droppableId === destination.droppableId && source.index === destination.index) return;
    setError("");
    move(Number(draggableId), source.droppableId, destination.droppableId, destination.index);
  };

  // From the modal's status dropdown: send the applicant to the end of that column
  const handleStatusChange = (app, status) => {
    if (status === app.status) return Promise.resolve(true);
    return move(app.id, app.status, status, columns[status].length);
  };

  const handleAddNote = async (app, text) => {
    const note = await addApplicantNote(app.id, text);
    setColumns((prev) =>
      Object.fromEntries(
        Object.entries(prev).map(([key, list]) => [
          key,
          list.map((a) => (a.id === app.id ? { ...a, notes: [note, ...(a.notes || [])] } : a)),
        ])
      )
    );
  };

  const q = query.trim().toLowerCase();
  const visible = Object.fromEntries(
    Object.entries(columns).map(([key, list]) => [
      key,
      q ? list.filter((a) => a.candidate_name.toLowerCase().includes(q)) : list,
    ])
  );
  const all = Object.values(columns).flat();
  const selected = all.find((a) => a.id === selectedId) || null;

  return (
    <div className="board-page">
      <Navbar />
      <div className="jobs-page wide">
        <Link to="/employer/jobs" className="back-link">← Back to my jobs</Link>

        <div className="page-head">
          <div>
            <h2>{job ? job.title : "Applicants"}</h2>
            {job && (
              <p className="muted">
                {job.company_name} · {all.length} applicant{all.length === 1 ? "" : "s"}
              </p>
            )}
          </div>
          <input
            className="search-input"
            type="search"
            placeholder="Search applicants..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>

        {error && <p className="error">{error}</p>}
        {loading && <p className="muted">Loading...</p>}

        {!loading && (
          <>
            {all.length === 0 && !error && (
              <p className="muted">No one has applied to this job yet.</p>
            )}
            <DragDropContext onDragEnd={handleDragEnd}>
              <div className="board board-5">
                {STATUSES.map((s) => (
                  <Column
                    key={s.key}
                    status={s}
                    apps={visible[s.key]}
                    onCardClick={(a) => setSelectedId(a.id)}
                    dragDisabled={!!q}
                  />
                ))}
              </div>
            </DragDropContext>
          </>
        )}
      </div>

      {selected && (
        <ApplicantModal
          key={selected.id}
          app={selected}
          onClose={() => setSelectedId(null)}
          onStatusChange={handleStatusChange}
          onAddNote={handleAddNote}
        />
      )}
    </div>
  );
}