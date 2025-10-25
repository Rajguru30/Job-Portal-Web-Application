import React, { useEffect, useState } from "react";
import { listJobs, recommend, applyJob } from "../services/api";
import UploadResume from "./UploadResume";

export default function CandidateDashboard({ user }) {
  const [jobs, setJobs] = useState([]);
  const [recs, setRecs] = useState([]);
  useEffect(()=>{ listJobs().then(r=>setJobs(r.data)); }, []);
  const refreshRecs = async () => {
    const r = await recommend(user.id);
    setRecs(r.data);
  };
  const apply = async (jobId) => {
    await applyJob(user.token, jobId);
    alert("Applied");
  };
  return (
    <div>
      <h2>Hi {user.name} (Candidate)</h2>
      <UploadResume token={user.token} onUploaded={refreshRecs} />
      <button onClick={refreshRecs}>Get Recommendations</button>
      <h3>Recommended Jobs</h3>
      <ul>{recs.map(j => <li key={j.job_id}>{j.title} — {Math.round(j.score*100)}% <button onClick={()=>apply(j.job_id)}>Apply</button></li>)}</ul>
      <h3>All Jobs</h3>
      <ul>{jobs.map(j => <li key={j.id}>{j.title}</li>)}</ul>
    </div>
  );
}
