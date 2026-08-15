import { useEffect, useState } from "react";
import Settings from "./Settings";
import Dashboard from "./Dashboard";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export default function App() {
  const [me, setMe] = useState(null);
  const [view, setView] = useState("home")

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
    <div style={{ padding: 40 }}>                    {/* ★textAlignを外す */}
      <h1 style={{ textAlign: "center" }}>カレンダー統合リマインド</h1>

      {me.authenticated ? (
        <>
          <div style={{ textAlign: "center" }}>
            <p>ログイン中: {me.email}</p>
            <button onClick={() => setView(view === "settings" ? "home" : "settings")}>
              {view === "settings" ? "戻る" : "設定"}
            </button>
          </div>

          {view === "settings" ? <Settings /> : <Dashboard />}   {/* ★変更 */}
        </>
      ) : (
        <div style={{ textAlign: "center" }}>
          <button onClick={login}>Googleでログイン</button>
        </div>
      )}
    </div>
  );
}