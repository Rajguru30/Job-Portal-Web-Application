import React, { useState } from "react";
import { createJob } from "../services/api";

export default function RecruiterDashboard({ user }) {
  const [title, setTitle] = useState("");
  const [desc, setDesc] = useState("");
  const [skills, setSkills] = useState("");
  const handleCreate = async () => {
    await createJob(user.token, { title, description: desc, skills });
    alert("job created");
  };
  return (
    <div style={{ padding: 20 }}>
      <h2>Recruiter Dashboard</h2>
      <input placeholder="Title" value={title} onChange={e=>setTitle(e.target.value)} /><br/>
      <textarea placeholder="Description" value={desc} onChange={e=>setDesc(e.target.value)} /><br/>
      <input placeholder="skills (comma separated)" value={skills} onChange={e=>setSkills(e.target.value)} /><br/>
      <button onClick={handleCreate}>Create Job</button>
    </div>
  );
}
