import { useEffect, useState } from "react";

const API = "http://localhost:8000";

export default function App() {
  const [me, setMe] = useState(null);

  useEffect(() => {
    fetch(`${API}/api/me`, { credentials: "include" })
      .then((r) => r.json())
      .then(setMe)
      .catch(() => setMe({ authenticated: false }));
  }, []);

  const login = () => {
    window.location.href = `${API}/api/auth/google`;
  };

  if (me === null) return <p>読み込み中...</p>;

  return (
    <div style={{ padding: 40, textAlign: "center" }}>
      <h1>カレンダー統合リマインド</h1>
      {me.authenticated ? (
        <p>ログイン中: {me.email}</p>
      ) : (
        <button onClick={login}>Googleでログイン</button>
      )}
    </div>
  );
}