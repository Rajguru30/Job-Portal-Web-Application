import React, { useState } from "react";
import { login, register } from "../services/api";

export default function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [pass, setPass] = useState("");
  const [name, setName] = useState("");
  const [mode, setMode] = useState("login"); // login or register
  const [role, setRole] = useState("candidate");

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      if (mode === "login") {
        const r = await login({ email, password: pass });
        onLogin({ ...r.data.user, token: r.data.access_token });
      } else {
        const r = await register({ name, email, password: pass, role });
        onLogin({ ...r.data.user, token: r.data.access_token });
      }
    } catch (err) {
      alert("Auth failed");
    }
  }
  return (
    <div style={{ padding: 20 }}>
      <h2>{mode}</h2>
      <form onSubmit={handleSubmit}>
        {mode==="register" && <>
          <input placeholder="Name" value={name} onChange={e=>setName(e.target.value)} /><br/>
          <select value={role} onChange={e=>setRole(e.target.value)}>
            <option value="candidate">Candidate</option>
            <option value="recruiter">Recruiter</option>
          </select><br/>
        </>}
        <input placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} /><br/>
        <input placeholder="Password" type="password" value={pass} onChange={e=>setPass(e.target.value)} /><br/>
        <button type="submit">Submit</button>
      </form>
      <button onClick={()=>setMode(mode==="login"?"register":"login")}>Switch</button>
    </div>
  );
}
