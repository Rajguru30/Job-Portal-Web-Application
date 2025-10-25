import React, { useState } from "react";
import { uploadResume } from "../services/api";

export default function UploadResume({ token, onUploaded }) {
  const [file, setFile] = useState(null);
  const upload = async () => {
    if (!file) return alert("choose file");
    const res = await uploadResume(token, file);
    onUploaded(res.data);
    alert("Uploaded: skills: " + res.data.skills);
  };
  return (
    <div>
      <input type="file" accept=".pdf,.docx" onChange={e => setFile(e.target.files[0])} />
      <button onClick={upload}>Upload Resume</button>
    </div>
  );
}
