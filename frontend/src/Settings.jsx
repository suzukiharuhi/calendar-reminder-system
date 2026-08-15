import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const req = (path, options = {}) =>
  fetch(`${API}${path}`, { credentials: "include", ...options });

export default function Settings() {
  const [calendars, setCalendars] = useState([]);
  const [keywords, setKeywords] = useState([]);
  const [input, setInput] = useState("");
  const [msg, setMsg] = useState("");

  useEffect(() => {
    req("/api/calendars").then(r => r.json()).then(setCalendars);
    req("/api/keywords").then(r => r.json()).then(setKeywords);
  }, []);

  const toggle = (id) =>
    setCalendars(cs => cs.map(c =>
      c.calendar_id === id ? { ...c, is_active: !c.is_active } : c));

  const saveCalendars = async () => {
    const ids = calendars.filter(c => c.is_active).map(c => c.calendar_id);
    await req("/api/calendars/active", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ calendar_ids: ids }),
    });
    setMsg("カレンダー設定を保存しました");
  };

  const addKeyword = async () => {
    const word = input.trim();
    if (!word) return;
    const res = await req("/api/keywords", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ keyword: word }),
    });
    if (res.status === 409) { setMsg("すでに登録済みです"); return; }
    const newKeyword = await res.json();          // ★ここで先にawaitする
    setKeywords(ks => [...ks, newKeyword]);        // ★コールバックの中はawaitなし
    setInput("");
    setMsg("");
};

  const removeKeyword = async (id) => {
    await req(`/api/keywords/${id}`, { method: "DELETE" });
    setKeywords(ks => ks.filter(k => k.id !== id));
  };

  return (
    <div style={{ padding: 24, maxWidth: 600, margin: "0 auto" }}>
      <h2>設定</h2>

      <h3>対象カレンダー</h3>
      {calendars.map(c => (
        <label key={c.calendar_id} style={{ display: "block", margin: "4px 0" }}>
          <input type="checkbox" checked={!!c.is_active}
                 onChange={() => toggle(c.calendar_id)} />
          {" "}{c.display_name}
        </label>
      ))}
      <button onClick={saveCalendars}>カレンダー設定を保存</button>

      <h3 style={{ marginTop: 32 }}>キーワード</h3>
      <input value={input} onChange={e => setInput(e.target.value)}
             onKeyDown={e => e.key === "Enter" && addKeyword()}
             placeholder="例：自分の名前、ゼミ名" />
      <button onClick={addKeyword}>追加</button>
      <ul>
        {keywords.map(k => (
          <li key={k.id}>
            {k.keyword}{" "}
            <button onClick={() => removeKeyword(k.id)}>削除</button>
          </li>
        ))}
      </ul>

      {msg && <p style={{ color: "green" }}>{msg}</p>}
    </div>
  );
}